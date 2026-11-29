#!/usr/bin/env python3
"""Offline regression tests for gh_review_transaction.py."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Mapping
from contextlib import redirect_stderr
from dataclasses import replace
from io import StringIO
from pathlib import Path
from typing import Any
from unittest import mock

import gh_review_transaction as transaction

BASE_SHA = "a" * 40
HEAD_SHA = "b" * 40
NEW_HEAD_SHA = "c" * 40
PR_URL = "https://github.example.com/octo/widgets/pull/17"
PATCH = """@@ -1,2 +1,3 @@
 existing
+replacement
 retained
"""
MULTI_HUNK_PATCH = """@@ -3,6 +3,7 @@
 context 1
 context 2
 context 3
+addition 1
 context 4
 context 5
 context 6
@@ -14,8 +15,8 @@
 context 7
 context 8
 context 9
-deletion 1
 context 10
+addition 2
 context 11
 context 12
 context 13
@@ -53,7 +54,9 @@
 context 14
 context 15
 context 16
-deletion 2
+addition 3
+addition 4
+target
 context 17
 context 18
 context 19
"""


def make_summary(
    *,
    scope: str = "One human-authored changed file was reviewed end to end.",
    focus: tuple[str, ...] = ("failure atomicity", "recovery behavior"),
    evidence: tuple[transaction.ReviewEvidence, ...] | None = None,
    coverage_gaps: tuple[str, ...] = (),
    notes: tuple[transaction.ReviewNote, ...] = (),
) -> transaction.ReviewSummary:
    return transaction.ReviewSummary(
        overview=(
            "This PR replaces stored state and the review focused on failure "
            "atomicity and recovery behavior."
        ),
        scope=scope,
        focus=focus,
        evidence=evidence
        or (
            transaction.ReviewEvidence(
                "boundary-behavior",
                "Compared the changed replacement boundary against the base behavior.",
            ),
            transaction.ReviewEvidence(
                "integration-consumers",
                "Traced the updated state through its durable consumer.",
            ),
            transaction.ReviewEvidence(
                "tests-validation",
                "Checked the failure-path test and adversarial recovery case.",
            ),
        ),
        coverage_gaps=coverage_gaps,
        review_notes=notes,
    )


def make_plan(
    *,
    line: int = 2,
    comments: bool = True,
    profile: str = "balanced",
    summary: transaction.ReviewSummary | None = None,
) -> transaction.ReviewPlan:
    findings: tuple[transaction.CommentPlan, ...]
    if comments:
        findings = (
            transaction.CommentPlan(
                finding_id="preserve-existing-state",
                path="src/state.py",
                line=line,
                side="RIGHT",
                severity="high",
                confidence="high",
                disposition="blocking",
                category="data-integrity",
                body=(
                    "issue (blocking, high, data-integrity): Preserve existing state on failure\n\n"
                    "The replacement path deletes the durable value first. Store the new value "
                    "before removing the old one."
                ),
            ),
        )
    else:
        findings = ()
    return transaction.ReviewPlan(
        base_sha=BASE_SHA,
        head_sha=HEAD_SHA,
        profile=profile,
        summary=summary or make_summary(),
        comments=findings,
    )


def plan_payload(plan: transaction.ReviewPlan) -> dict[str, Any]:
    return {
        "schema_version": transaction.SCHEMA_VERSION,
        "base_sha": plan.base_sha,
        "head_sha": plan.head_sha,
        "profile": plan.profile,
        "summary": plan.summary.as_dict(),
        "comments": [comment.__dict__ for comment in plan.comments],
    }


def make_amendment(
    review_id: int, *, body: str | None = None
) -> transaction.AmendmentPlan:
    return transaction.AmendmentPlan(
        base_sha=BASE_SHA,
        head_sha=HEAD_SHA,
        review_id=review_id,
        finding_id="preserve-existing-state",
        body=body
        or (
            "issue (blocking, high, data-integrity): Clarify the failure path\n\n"
            "The changed exception propagation makes the failure reachable. "
            "Close the application context when initialization fails."
        ),
    )


def make_reply(review_id: int, *, body: str | None = None) -> transaction.ReplyPlan:
    return transaction.ReplyPlan(
        base_sha=BASE_SHA,
        head_sha=HEAD_SHA,
        review_id=review_id,
        finding_id="preserve-existing-state",
        body=body or "Applied the bounded startup fix.",
    )


class FakeGitHubClient:
    def __init__(self) -> None:
        self.base_sha = BASE_SHA
        self.head_sha = HEAD_SHA
        self.login = "review-bot"
        self.files: list[Mapping[str, Any]] = [
            {
                "filename": "src/state.py", "patch": PATCH, "status": "modified",
                "additions": 1, "deletions": 0,
            }
        ]
        self.comparison_files = [dict(row) for row in self.files]
        self.reviews: list[dict[str, Any]] = []
        self.comments: list[dict[str, Any]] = []
        self.next_review_id = 101
        self.next_comment_id = 501
        self.post_calls: list[str] = []
        self.patch_calls: list[str] = []
        self.delete_calls: list[str] = []
        self.create_failure: str | None = None
        self.submit_failure_after_apply = False
        self.head_after_create: str | None = None
        self.created_comment_overrides: dict[str, Any] = {}
        self.patch_failure_after_apply = False
        self.reply_failure_after_apply = False
        self.head_after_comment_list: str | None = None

    @staticmethod
    def pull_endpoint() -> str:
        return "repos/octo/widgets/pulls/17"

    def pull(self) -> Mapping[str, Any]:
        return {
            "state": "open",
            "draft": False,
            "changed_files": len(self.files),
            "base": {"sha": self.base_sha},
            "head": {"sha": self.head_sha},
        }

    def get(self, endpoint: str) -> Any:
        if endpoint == "user":
            return {"login": self.login}
        if endpoint == self.pull_endpoint():
            return self.pull()
        if endpoint == f"repos/octo/widgets/compare/{BASE_SHA}...{HEAD_SHA}?per_page=1":
            return {"files": self.comparison_files}
        comment_prefix = "repos/octo/widgets/pulls/comments/"
        if endpoint.startswith(comment_prefix) and endpoint[len(comment_prefix) :].isdigit():
            comment_id = int(endpoint[len(comment_prefix) :])
            for comment in self.comments:
                if comment["id"] == comment_id:
                    return dict(comment)
            raise transaction.GitHubError(f"comment {comment_id} not found")
        prefix = f"{self.pull_endpoint()}/reviews/"
        if endpoint.startswith(prefix) and endpoint[len(prefix) :].isdigit():
            review_id = int(endpoint[len(prefix) :])
            for review in self.reviews:
                if review["id"] == review_id:
                    return dict(review)
            raise transaction.GitHubError(f"review {review_id} not found")
        raise AssertionError(f"unexpected GET endpoint: {endpoint}")

    def paginate(self, endpoint: str) -> list[Mapping[str, Any]]:
        if endpoint == f"{self.pull_endpoint()}/files":
            return [dict(value) for value in self.files]
        review_comment_prefix = f"{self.pull_endpoint()}/reviews/"
        if endpoint.startswith(review_comment_prefix) and endpoint.endswith(
            "/comments"
        ):
            review_id = int(endpoint[len(review_comment_prefix) : -len("/comments")])
            return [
                dict(value)
                for value in self.comments
                if value["pull_request_review_id"] == review_id
            ]
        if endpoint == f"{self.pull_endpoint()}/reviews":
            return [dict(value) for value in self.reviews]
        if endpoint == f"{self.pull_endpoint()}/comments":
            comments = [dict(value) for value in self.comments]
            if self.head_after_comment_list:
                self.head_sha = self.head_after_comment_list
                self.head_after_comment_list = None
            return comments
        raise AssertionError(f"unexpected paginated endpoint: {endpoint}")

    def post(self, endpoint: str, payload: Mapping[str, Any]) -> Any:
        self.post_calls.append(endpoint)
        if endpoint == f"{self.pull_endpoint()}/reviews":
            if self.create_failure == "before":
                raise transaction.GitHubError("permission denied", ambiguous_write=True)
            review = {
                "id": self.next_review_id,
                "state": "PENDING",
                "commit_id": payload["commit_id"],
                "body": payload["body"],
                "html_url": f"https://github.example.com/review/{self.next_review_id}",
                "user": {"login": self.login},
            }
            self.next_review_id += 1
            self.reviews.append(review)
            for comment_payload in payload["comments"]:
                comment = {
                    "id": self.next_comment_id,
                    "pull_request_review_id": review["id"],
                    "html_url": f"https://github.example.com/comment/{self.next_comment_id}",
                    "user": {"login": self.login},
                    **comment_payload,
                    **self.created_comment_overrides,
                }
                self.next_comment_id += 1
                self.comments.append(comment)
            if self.head_after_create:
                self.head_sha = self.head_after_create
            if self.create_failure == "after":
                raise transaction.GitHubError("connection reset", ambiguous_write=True)
            return dict(review)

        event_suffix = "/events"
        if endpoint.startswith(
            f"{self.pull_endpoint()}/reviews/"
        ) and endpoint.endswith(event_suffix):
            review_id = int(endpoint.split("/")[-2])
            review = next(value for value in self.reviews if value["id"] == review_id)
            review["state"] = transaction.EVENT_STATES[payload["event"]]
            review["body"] = payload["body"]
            if self.submit_failure_after_apply:
                raise transaction.GitHubError("connection reset", ambiguous_write=True)
            return dict(review)
        reply_suffix = "/replies"
        if endpoint.startswith(f"{self.pull_endpoint()}/comments/") and endpoint.endswith(reply_suffix):
            target_comment_id = int(endpoint.split("/")[-2])
            target = next(
                value for value in self.comments if value["id"] == target_comment_id
            )
            comment = {
                "id": self.next_comment_id,
                "pull_request_review_id": target["pull_request_review_id"],
                "in_reply_to_id": target_comment_id,
                "body": payload["body"],
                "html_url": f"https://github.example.com/comment/{self.next_comment_id}",
                "user": {"login": self.login},
            }
            self.next_comment_id += 1
            self.comments.append(comment)
            if self.reply_failure_after_apply:
                raise transaction.GitHubError("connection reset", ambiguous_write=True)
            return dict(comment)
        raise AssertionError(f"unexpected POST endpoint: {endpoint}")

    def patch(self, endpoint: str, payload: Mapping[str, Any]) -> Any:
        self.patch_calls.append(endpoint)
        comment_id = int(endpoint.split("/")[-1])
        comment = next(value for value in self.comments if value["id"] == comment_id)
        comment["body"] = payload["body"]
        if self.patch_failure_after_apply:
            raise transaction.GitHubError("connection reset", ambiguous_write=True)
        return dict(comment)

    def delete(self, endpoint: str) -> None:
        self.delete_calls.append(endpoint)
        review_id = int(endpoint.split("/")[-1])
        self.reviews = [value for value in self.reviews if value["id"] != review_id]
        self.comments = [
            value
            for value in self.comments
            if value["pull_request_review_id"] != review_id
        ]

    def add_review(self, plan: transaction.ReviewPlan, state: str = "COMMENTED") -> int:
        review_id = self.next_review_id
        self.next_review_id += 1
        self.reviews.append(
            {
                "id": review_id,
                "state": state,
                "commit_id": plan.head_sha,
                "body": plan.rendered_summary(),
                "html_url": f"https://github.example.com/review/{review_id}",
                "user": {"login": self.login},
            }
        )
        for finding in plan.comments:
            self.comments.append(
                {
                    "id": self.next_comment_id,
                    "pull_request_review_id": review_id,
                    "path": finding.path,
                    "line": finding.line,
                    "side": finding.side,
                    "body": finding.rendered_body(plan),
                    "html_url": f"https://github.example.com/comment/{self.next_comment_id}",
                    "user": {"login": self.login},
                }
            )
            self.next_comment_id += 1
        return review_id


class TransactionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.ref = transaction.PullRequestRef.parse(PR_URL)
        self.lock_directory = tempfile.TemporaryDirectory(prefix="gh-review-test-locks-")
        self.addCleanup(self.lock_directory.cleanup)
        lock_root = mock.patch.object(
            transaction,
            "publication_lock_root",
            return_value=Path(self.lock_directory.name),
        )
        lock_root.start()
        self.addCleanup(lock_root.stop)

    def test_parse_pr_url_requires_canonical_full_url(self) -> None:
        self.assertEqual(self.ref.repository, "octo/widgets")
        with self.assertRaises(transaction.PlanError):
            transaction.PullRequestRef.parse(
                "https://github.example.com/octo/widgets/pull/17/files"
            )

    def test_cli_usage_errors_follow_the_json_error_contract(self) -> None:
        stderr = StringIO()
        with redirect_stderr(stderr):
            exit_code = transaction.main(["validate"])
        payload = json.loads(stderr.getvalue())
        self.assertEqual(exit_code, transaction.PlanError.exit_code)
        self.assertEqual(payload["status"], "error")
        self.assertEqual(payload["error"], "invalid-plan")

        value = "private-fixture-input"
        failures = ([value], ["audit", "--pr", PR_URL, value],
                    ["audit", "--pr", PR_URL, "--timeout", value])
        for args in failures:
            with self.subTest(args=args):
                stderr = StringIO()
                with redirect_stderr(stderr):
                    self.assertEqual(transaction.main(args), transaction.PlanError.exit_code)
                self.assertEqual(json.loads(stderr.getvalue())["error"], "invalid-plan")
                self.assertNotIn(value, stderr.getvalue())

    def test_malformed_pr_targets_return_sanitized_json_before_github(self) -> None:
        for url in (
            "https://example.invalid:text/org/repo/pull/1",
            "https://example.invalid:0/org/repo/pull/1",
            "https://[invalid/org/repo/pull/1",
            "https://example.invalid/org/repo/pull/²",
        ):
            with self.subTest(url=url):
                stderr = StringIO()
                with mock.patch.object(transaction, "GitHubClient") as client, redirect_stderr(stderr):
                    code = transaction.main(["audit", "--pr", url])
                self.assertEqual(code, transaction.PlanError.exit_code)
                self.assertEqual(json.loads(stderr.getvalue())["error"], "invalid-plan")
                self.assertNotIn(url, stderr.getvalue())
                client.assert_not_called()

    def test_cli_rejects_unreadable_json_content_before_provider_access(self) -> None:
        commands = (("validate", "--plan"), ("publish", "--plan"),
                    ("amend", "--amendment"), ("reply", "--reply"))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "request.json"
            for encoded in ("{}".encode("utf-16"), b"[" * 2000 + b"]" * 2000):
                path.write_bytes(encoded)
                for command, option in commands:
                    with self.subTest(command=command, bytes=len(encoded)):
                        output = StringIO()
                        with mock.patch.object(transaction, "GitHubClient") as client, redirect_stderr(output):
                            code = transaction.main([command, "--pr", PR_URL, option, str(path)])
                        self.assertEqual(code, transaction.PlanError.exit_code)
                        self.assertEqual(json.loads(output.getvalue())["error"], "invalid-plan")
                        self.assertEqual(client.return_value.mock_calls, [])

    def test_json_errors_preserve_private_paths_and_reject_unpaired_unicode(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "private-fixture-name.json"
            with self.assertRaises(transaction.PlanError) as missing:
                transaction.load_plan(path)
            self.assertNotIn(str(path), str(missing.exception))

            payload = plan_payload(make_plan())
            payload["summary"]["overview"] = "input " + chr(0xD800)
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(transaction.PlanError, "UTF-8"):
                transaction.load_plan(path)

            payload["summary"]["overview"] = "Valid Korean text and a supplementary character: 검증 🛰"
            path.write_text(json.dumps(payload), encoding="utf-8")
            self.assertEqual(transaction.load_plan(path).summary.overview, payload["summary"]["overview"])

    def test_patch_parser_only_exposes_changed_side(self) -> None:
        anchors = transaction.changed_line_positions({"patch": PATCH, "additions": 1, "deletions": 0})
        self.assertIsNotNone(anchors)
        self.assertIn((2, "RIGHT"), anchors)
        self.assertNotIn((2, "LEFT"), anchors)
        self.assertNotIn((1, "RIGHT"), anchors)

    def test_legacy_position_counts_later_hunk_headers(self) -> None:
        positions = transaction.changed_line_positions({
            "patch": MULTI_HUNK_PATCH, "additions": 5, "deletions": 2
        })
        self.assertIsNotNone(positions)
        self.assertEqual(positions[(59, "RIGHT")], 25)

    def test_positions_for_file_boundaries_and_literal_line_content(self) -> None:
        for patch, additions, deletions, expected in (
            ("@@ -0,0 +1 @@\n+one\u2028line\n", 1, 0, {(1, "RIGHT"): 1}),
            ("@@ -1 +0,0 @@\n-last\n\\ No newline at end of file", 0, 1, {(1, "LEFT"): 1}),
            ("@@ -2 +2 @@\n-old\n\\ No newline at end of file\n+new\n",
             1, 1, {(2, "LEFT"): 1, (2, "RIGHT"): 3}),
        ):
            with self.subTest(patch=patch):
                self.assertEqual(transaction.changed_line_positions({
                    "patch": patch, "additions": additions, "deletions": deletions,
                }), expected)

    def test_plan_loader_accepts_the_documented_schema(self) -> None:
        plan = make_plan()
        raw = plan_payload(plan)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            loaded = transaction.load_plan(path)
        self.assertEqual(loaded, plan)

    def test_rendered_summary_contains_a_structured_visible_receipt(self) -> None:
        summary = make_plan(
            summary=make_summary(
                notes=(
                    transaction.ReviewNote(
                        "positive", "The source and generated contract stay aligned."
                    ),
                )
            )
        ).summary_body()
        self.assertEqual(
            summary,
            """## Review summary

This PR replaces stored state and the review focused on failure atomicity and recovery behavior.

### Review receipt

| Item | Result |
| --- | --- |
| Profile | `balanced` |
| Snapshot | `bbbbbbb` |
| Scope | One human-authored changed file was reviewed end to end. |
| Focus | failure atomicity; recovery behavior |
| Findings | **1 blocking** · 0 non-blocking · 0 questions · 0 suggestions |
| Coverage gaps | None recorded. |

### Review evidence

- **Boundary / behavior** — Compared the changed replacement boundary against the base behavior.
- **Integration / consumers** — Traced the updated state through its durable consumer.
- **Tests / validation** — Checked the failure-path test and adversarial recovery case.

### Review notes

- **Positive** — The source and generated contract stay aligned.""",
        )
        self.assertNotIn("[!WARNING]", summary)

    def test_rendered_summary_highlights_each_coverage_gap_on_its_own_line(self) -> None:
        summary = make_plan(
            comments=False,
            profile="focused",
            summary=make_summary(
                coverage_gaps=(
                    "One binary file was not reviewable.",
                    "The provider truncated one patch.",
                )
            ),
        ).summary_body()
        self.assertIn("| Coverage gaps | 2 recorded; see warning below. |", summary)
        self.assertEqual(summary.count("> [!WARNING]"), 1)
        self.assertIn(
            "> **Coverage gaps:**\n"
            ">\n"
            "> - One binary file was not reviewable.\n"
            "> - The provider truncated one patch.",
            summary,
        )
        self.assertNotIn(".;", summary)

    def test_rendered_summary_uses_a_singular_gap_label(self) -> None:
        summary = make_plan(
            comments=False,
            profile="focused",
            summary=make_summary(
                coverage_gaps=("The runtime smoke test was not available.",)
            ),
        ).summary_body()
        self.assertIn("| Coverage gaps | 1 recorded; see warning below. |", summary)
        self.assertIn(
            "> **Coverage gap:**\n"
            ">\n"
            "> - The runtime smoke test was not available.",
            summary,
        )
        self.assertNotIn("> **Coverage gaps:**", summary)

    def test_rendered_summary_escapes_table_cell_separators(self) -> None:
        plan = make_plan(
            summary=make_summary(
                scope="Reviewed src/a.py | src/b.py end to end.",
                focus=("read | write boundary",),
            )
        )
        raw = plan_payload(plan)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "table-cell-plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            loaded = transaction.load_plan(path)
        summary = loaded.summary_body()
        self.assertIn("Reviewed src/a.py \\| src/b.py end to end.", summary)
        self.assertIn("read \\| write boundary", summary)

    def test_reply_loader_returns_a_distinct_reply_plan(self) -> None:
        reply = make_reply(456)
        raw = {
            "schema_version": transaction.SCHEMA_VERSION,
            "base_sha": reply.base_sha,
            "head_sha": reply.head_sha,
            "review_id": reply.review_id,
            "finding_id": reply.finding_id,
            "body": reply.body,
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reply.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            loaded = transaction.load_reply(path)
        self.assertIsInstance(loaded, transaction.ReplyPlan)
        self.assertEqual(loaded, reply)

    def test_documented_plan_example_matches_the_loader(self) -> None:
        reference = (
            Path(__file__).parent.parent / "references" / "github-publishing.md"
        ).read_text(encoding="utf-8")
        match = re.search(r"```json\n(?P<plan>.*?)\n```", reference, re.DOTALL)
        self.assertIsNotNone(match)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "documented-plan.json"
            path.write_text(match.group("plan"), encoding="utf-8")
            loaded = transaction.load_plan(path)
        self.assertEqual(loaded.base_sha, "a" * 40)
        self.assertEqual(len(loaded.comments), 1)

    def test_documented_mutation_examples_match_the_loaders(self) -> None:
        reference = (
            Path(__file__).parent.parent / "references" / "github-publishing.md"
        ).read_text(encoding="utf-8")
        examples = re.findall(r"```json\n(?P<plan>.*?)\n```", reference, re.DOTALL)
        self.assertEqual(len(examples), 3)
        with tempfile.TemporaryDirectory() as directory:
            amendment_path = Path(directory) / "amendment.json"
            amendment_path.write_text(examples[1], encoding="utf-8")
            reply_path = Path(directory) / "reply.json"
            reply_path.write_text(examples[2], encoding="utf-8")
            amendment = transaction.load_amendment(amendment_path)
            reply = transaction.load_reply(reply_path)
        self.assertIsInstance(amendment, transaction.AmendmentPlan)
        self.assertIsInstance(reply, transaction.ReplyPlan)
        self.assertEqual(amendment.finding_id, reply.finding_id)

    def test_documented_statuses_cover_all_success_results(self) -> None:
        reference = (
            Path(__file__).parent.parent / "references" / "github-publishing.md"
        ).read_text(encoding="utf-8")
        statuses = (
            "audit",
            "valid",
            "resume-ready",
            "noop-existing-snapshot",
            "published",
            "published-reconciled",
            "amended",
            "amended-reconciled",
            "replied",
            "replied-reconciled",
            "noop-existing-reply",
        )
        for status in statuses:
            with self.subTest(status=status):
                self.assertIn(f"- `{status}`:", reference)

    def test_zero_finding_summary_requires_three_evidence_entries(self) -> None:
        plan = make_plan(
            comments=False,
            summary=make_summary(
                evidence=(
                    transaction.ReviewEvidence(
                        "boundary-behavior", "Checked boundaries."
                    ),
                    transaction.ReviewEvidence(
                        "tests-validation", "Checked tests."
                    ),
                )
            ),
        )
        raw = plan_payload(plan)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "thin-zero-plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(transaction.PlanError):
                transaction.load_plan(path)

    def test_plan_rejects_duplicate_evidence_areas(self) -> None:
        raw = plan_payload(make_plan())
        raw["summary"]["evidence"][1]["area"] = "boundary-behavior"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate-evidence-area-plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(transaction.PlanError):
                transaction.load_plan(path)

    def test_plan_loader_rejects_a_repeated_thread_title(self) -> None:
        original = make_plan()
        title = original.comments[0].body.splitlines()[0].split(": ", 1)[1]
        plan = make_plan(
            summary=make_summary(
                notes=(transaction.ReviewNote("optional", title),)
            )
        )
        raw = plan_payload(plan)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicated-summary-plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(transaction.PlanError):
                transaction.load_plan(path)

    def test_renderer_labels_are_not_reviewer_repetitions(self) -> None:
        plan = make_plan()
        raw = plan_payload(plan)
        raw["comments"][0]["body"] = raw["comments"][0]["body"].replace(
            "Preserve existing state on failure", "Scope"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            self.assertEqual(transaction.load_plan(path).comments[0].body, raw["comments"][0]["body"])
            raw["summary"]["scope"] = "Scope of recovery is documented."
            path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaisesRegex(transaction.PlanError, "repeat the inline title"):
                transaction.load_plan(path)
            raw["summary"]["scope"] = plan.summary.scope
            raw["comments"][0]["body"] = raw["comments"][0]["body"].replace("Scope", "; ".join(plan.summary.focus))
            path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaisesRegex(transaction.PlanError, "repeat the inline title"):
                transaction.load_plan(path)

    def test_focused_profile_rejects_review_notes(self) -> None:
        plan = make_plan(
            profile="focused",
            summary=make_summary(
                notes=(transaction.ReviewNote("positive", "The rollback stays bounded."),)
            ),
        )
        raw = plan_payload(plan)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "focused-notes-plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(transaction.PlanError):
                transaction.load_plan(path)

    def test_plan_rejects_an_unknown_feedback_profile(self) -> None:
        raw = plan_payload(make_plan())
        raw["profile"] = "verbose"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unknown-profile-plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(transaction.PlanError):
                transaction.load_plan(path)

    def test_summary_fields_cannot_inject_markdown_structure(self) -> None:
        injected_values = (
            "### Replacement heading",
            "```text",
            "<details>",
            "---",
            "> Hidden receipt",
        )
        for injected in injected_values:
            with self.subTest(injected=injected):
                raw = plan_payload(make_plan())
                raw["summary"]["overview"] = injected
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory) / "injected-summary-plan.json"
                    path.write_text(json.dumps(raw), encoding="utf-8")
                    with self.assertRaises(transaction.PlanError):
                        transaction.load_plan(path)

    def test_summary_accepts_one_trailing_validation_checkmark(self) -> None:
        raw = plan_payload(make_plan())
        raw["summary"]["evidence"][2]["detail"] += " ✅"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "validation-checkmark-plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            loaded = transaction.load_plan(path)
        self.assertIn("✅", loaded.summary_body())

    def test_summary_rejects_misplaced_or_repeated_checkmarks(self) -> None:
        invalid_summaries = []

        misplaced = plan_payload(make_plan())
        misplaced["summary"]["overview"] += " ✅"
        invalid_summaries.append(misplaced)

        repeated = plan_payload(make_plan())
        repeated["summary"]["evidence"][2]["detail"] += " ✅ ✅"
        invalid_summaries.append(repeated)

        leading = plan_payload(make_plan())
        leading["summary"]["evidence"][2]["detail"] = "✅ Ran the focused tests."
        invalid_summaries.append(leading)

        for index, raw in enumerate(invalid_summaries):
            with self.subTest(index=index), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "invalid-checkmark-plan.json"
                path.write_text(json.dumps(raw), encoding="utf-8")
                with self.assertRaises(transaction.PlanError):
                    transaction.load_plan(path)

    def test_assertive_profile_accepts_a_low_severity_suggestion(self) -> None:
        plan = make_plan(profile="assertive")
        raw = plan_payload(plan)
        raw["comments"][0].update(
            {
                "severity": "low",
                "disposition": "non-blocking",
                "category": "maintainability",
                "body": (
                    "suggestion (non-blocking, low, maintainability): Name the rollback phase\n\n"
                    "A named phase would make the recovery sequence easier to maintain."
                ),
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "assertive-suggestion-plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            loaded = transaction.load_plan(path)
        self.assertEqual(loaded.comments[0].severity, "low")
        self.assertIn(
            "| Findings | 0 blocking · 0 non-blocking · 0 questions · "
            "**1 suggestion** |",
            loaded.summary_body(),
        )

    def test_suggestion_only_review_still_requires_zero_finding_evidence(self) -> None:
        plan = make_plan(profile="assertive")
        raw = plan_payload(plan)
        raw["summary"]["evidence"] = raw["summary"]["evidence"][:2]
        raw["comments"][0].update(
            {
                "severity": "low",
                "disposition": "non-blocking",
                "category": "maintainability",
                "body": (
                    "suggestion (non-blocking, low, maintainability): Name the rollback phase\n\n"
                    "A named phase would make the recovery sequence easier to maintain."
                ),
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "thin-suggestion-only-plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(transaction.PlanError):
                transaction.load_plan(path)

    def test_balanced_profile_rejects_a_low_severity_suggestion(self) -> None:
        raw = plan_payload(make_plan())
        raw["comments"][0].update(
            {
                "severity": "low",
                "disposition": "non-blocking",
                "category": "maintainability",
                "body": (
                    "suggestion (non-blocking, low, maintainability): Name the rollback phase\n\n"
                    "A named phase would make the recovery sequence easier to maintain."
                ),
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "balanced-suggestion-plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(transaction.PlanError):
                transaction.load_plan(path)

    def test_low_severity_suggestion_cannot_block(self) -> None:
        raw = dict(make_plan().comments[0].__dict__)
        raw.update(
            {
                "severity": "low",
                "disposition": "blocking",
                "category": "maintainability",
                "body": (
                    "suggestion (blocking, low, maintainability): Name the rollback phase\n\n"
                    "A named phase would make the recovery sequence easier to maintain."
                ),
            }
        )
        with self.assertRaises(transaction.PlanError):
            transaction.parse_comment(raw, 0, "assertive")

    def test_same_snapshot_rerun_is_a_noop(self) -> None:
        client = FakeGitHubClient()
        plan = make_plan()
        review_id = client.add_review(plan)
        result = transaction.publish(client, self.ref, plan, "COMMENT")
        self.assertEqual(result["status"], "noop-existing-snapshot")
        self.assertEqual(result["review_id"], review_id)
        self.assertEqual(client.post_calls, [])

    def test_changed_findings_on_submitted_snapshot_keep_the_existing_receipt(self) -> None:
        for had_finding in (False, True):
            with self.subTest(had_finding=had_finding):
                client = FakeGitHubClient()
                submitted = make_plan(comments=had_finding)
                proposed = make_plan(comments=not had_finding)
                review_id = client.add_review(submitted)

                checked = transaction.preflight(client, self.ref, proposed)
                validation = transaction.validation_result(self.ref, proposed, checked)
                self.assertEqual(validation["status"], "noop-existing-snapshot")
                self.assertEqual(validation["planned_inline_count"], len(proposed.comments))
                self.assertEqual(validation["existing_inline_count"], len(submitted.comments))

                result = transaction.publish(client, self.ref, proposed, "COMMENT")

                self.assertEqual(result["status"], "noop-existing-snapshot")
                self.assertEqual(result["review_id"], review_id)
                self.assertEqual(result["inline_count"], len(submitted.comments))
                self.assertEqual(client.reviews[0]["body"], submitted.rendered_summary())
                self.assertEqual(client.post_calls, [])
                self.assertEqual(client.patch_calls, [])
                self.assertEqual(client.delete_calls, [])

    def test_same_snapshot_receipt_counts_threads_after_a_reply(self) -> None:
        client = FakeGitHubClient()
        plan = make_plan()
        review_id = client.add_review(plan)
        reply = transaction.reply_to_owned_finding(client, self.ref, make_reply(review_id))
        self.assertEqual(reply["status"], "replied")
        prior_posts = list(client.post_calls)

        checked = transaction.preflight(client, self.ref, plan)
        validation = transaction.validation_result(self.ref, plan, checked)
        publication = transaction.publish(client, self.ref, plan, "COMMENT")

        self.assertEqual(publication["status"], "noop-existing-snapshot")
        self.assertEqual(validation["existing_inline_count"], 1)
        self.assertEqual(publication["inline_count"], 1)
        self.assertEqual(client.post_calls, prior_posts)
        self.assertEqual(client.patch_calls, [])
        self.assertEqual(client.delete_calls, [])

    def test_final_readback_accepts_a_reply_to_a_planned_thread(self) -> None:
        for ambiguous, status in ((False, "published"), (True, "published-reconciled")):
            with self.subTest(ambiguous=ambiguous):
                client = FakeGitHubClient()
                client.submit_failure_after_apply = ambiguous
                paginate = client.paginate
                comments_endpoint = f"{self.ref.endpoint}/reviews/{client.next_review_id}/comments"

                def read_with_reply(endpoint: str) -> list[Mapping[str, Any]]:
                    rows = paginate(endpoint)
                    if endpoint == comments_endpoint and client.reviews[0]["state"] == "COMMENTED":
                        root = rows[0]
                        rows.append({
                            "id": 701,
                            "pull_request_review_id": root["pull_request_review_id"],
                            "in_reply_to_id": root["id"],
                            "body": "Confirmed by the reader.",
                        })
                    return rows

                with mock.patch.object(client, "paginate", side_effect=read_with_reply):
                    result = transaction.publish(client, self.ref, make_plan(), "COMMENT")
                self.assertEqual(result["status"], status)
                self.assertEqual(result["inline_count"], 1)
                self.assertEqual(len(client.reviews), 1)
                self.assertEqual(len(client.post_calls), 2)
                self.assertEqual(client.patch_calls, [])
                self.assertEqual(client.delete_calls, [])

    def test_unexpected_comments_still_fail_review_verification(self) -> None:
        cases = (
            ("unexpected root", "COMMENTED", 701, None, 101),
            ("unknown parent", "COMMENTED", 701, 888, 101),
            ("wrong review", "COMMENTED", 701, 501, 999),
            ("malformed parent", "COMMENTED", 701, "501", 101),
            ("reused root ID", "COMMENTED", 501, 501, 101),
            ("pending reply", "PENDING", 701, 501, 101),
        )
        for label, state, comment_id, parent, claimed_review in cases:
            with self.subTest(case=label):
                client = FakeGitHubClient()
                plan = make_plan()
                review_id = client.add_review(plan, state=state)
                endpoint = f"{self.ref.endpoint}/reviews/{review_id}/comments"
                extra = {
                    "id": comment_id, "in_reply_to_id": parent,
                    "pull_request_review_id": claimed_review, "body": "Reader comment",
                }
                rows = [*client.paginate(endpoint), extra]
                with mock.patch.object(client, "paginate", return_value=rows):
                    with self.assertRaises(transaction.VerificationError):
                        transaction.verify_review(
                            client, self.ref, plan, review_id,
                            transaction.validate_anchors(plan, client.files), expected_state=state,
                            check_head=state == "PENDING",
                        )
                    if state == "PENDING":
                        self.assertFalse(transaction.pending_is_exclusively_owned(
                            client, self.ref, plan, review_id
                        ))
                self.assertEqual(client.delete_calls, [])

    def test_competing_publisher_stops_before_stale_preflight_can_submit_twice(self) -> None:
        client = FakeGitHubClient()
        plan = make_plan()
        original_post = client.post
        competing_calls = []

        def interleaved_post(endpoint: str, payload: Mapping[str, Any]) -> Any:
            if endpoint == f"{self.ref.endpoint}/reviews" and not competing_calls:
                competing_calls.append(endpoint)
                with self.assertRaisesRegex(transaction.SafetyError, "publication lock"):
                    transaction.publish(client, self.ref, plan, "COMMENT")
            return original_post(endpoint, payload)

        client.post = interleaved_post
        result = transaction.publish(client, self.ref, plan, "COMMENT")

        self.assertEqual(result["status"], "published")
        self.assertEqual(len(competing_calls), 1)
        self.assertEqual(len(client.reviews), 1)
        self.assertEqual(client.reviews[0]["state"], "COMMENTED")
        self.assertEqual(len(client.post_calls), 2)
        rerun = transaction.publish(client, self.ref, plan, "COMMENT")
        self.assertEqual(rerun["status"], "noop-existing-snapshot")
        self.assertEqual(len(client.post_calls), 2)

    def test_publication_and_reply_locks_exclude_another_process_then_release(self) -> None:
        code = """
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import gh_review_transaction as transaction
from test_gh_review_transaction import make_reply
transaction.publication_lock_root = lambda: Path(sys.argv[2])
reply = make_reply(101) if sys.argv[4] == "reply" else None
try:
    with transaction.publication_lock(transaction.PullRequestRef.parse(sys.argv[3]), reply=reply):
        print('acquired')
except transaction.SafetyError:
    print('busy')
    sys.exit(3)
"""
        command = [
            sys.executable, "-B", "-c", code, str(Path(__file__).resolve().parent),
            self.lock_directory.name, PR_URL,
        ]
        for operation, reply in (("publish", None), ("reply", make_reply(101))):
            with self.subTest(operation=operation):
                child = [*command, operation]
                with transaction.publication_lock(self.ref, reply=reply):
                    blocked = subprocess.run(child, capture_output=True, text=True, timeout=10)
                acquired = subprocess.run(child, capture_output=True, text=True, timeout=10)
                self.assertEqual(blocked.returncode, 3, blocked.stderr)
                self.assertEqual(blocked.stdout.strip(), "busy")
                self.assertEqual(acquired.returncode, 0, acquired.stderr)
                self.assertEqual(acquired.stdout.strip(), "acquired")

    def test_publication_lock_matches_repository_case_aliases(self) -> None:
        alias = transaction.PullRequestRef.parse(
            "https://github.example.com/Octo/Widgets/pull/17"
        )
        with transaction.publication_lock(self.ref):
            with self.assertRaises(transaction.SafetyError):
                with transaction.publication_lock(alias):
                    self.fail("a case alias must not bypass the same PR lock")

    def test_publication_lock_does_not_block_a_different_pr(self) -> None:
        other = transaction.PullRequestRef.parse(
            "https://github.example.com/octo/widgets/pull/18"
        )
        with transaction.publication_lock(self.ref):
            with transaction.publication_lock(other):
                pass

    def test_publication_failure_releases_lock_for_reconciled_retry(self) -> None:
        client = FakeGitHubClient()
        client.create_failure = "before"
        with self.assertRaises(transaction.GitHubError):
            transaction.publish(client, self.ref, make_plan(), "COMMENT")
        client.create_failure = None

        result = transaction.publish(client, self.ref, make_plan(), "COMMENT")

        self.assertEqual(result["status"], "published")
        self.assertEqual(len(client.reviews), 1)

    def test_unavailable_lock_stops_before_review_api_calls(self) -> None:
        client = FakeGitHubClient()
        with mock.patch.object(Path, "mkdir", side_effect=PermissionError):
            with self.assertRaises(transaction.SafetyError):
                transaction.publish(client, self.ref, make_plan(), "COMMENT")
        self.assertEqual(client.post_calls, [])
        self.assertEqual(client.reviews, [])

    def test_new_snapshot_can_publish_after_prior_transaction_releases_lock(self) -> None:
        client = FakeGitHubClient()
        first = transaction.publish(client, self.ref, make_plan(comments=False), "COMMENT")
        client.head_sha = NEW_HEAD_SHA
        plan = transaction.ReviewPlan(
            BASE_SHA, NEW_HEAD_SHA, "balanced", make_summary(), (),
        )

        second = transaction.publish(client, self.ref, plan, "COMMENT")

        self.assertEqual(first["status"], "published")
        self.assertEqual(second["status"], "published")
        self.assertNotEqual(first["review_id"], second["review_id"])
        self.assertEqual(len(client.reviews), 2)

    def test_version_one_review_marker_still_blocks_same_snapshot_repost(self) -> None:
        client = FakeGitHubClient()
        plan = make_plan()
        review_id = client.add_review(plan)
        client.reviews[0]["body"] = client.reviews[0]["body"].replace(
            "gh-review-pr:review v=2", "gh-review-pr:review v=1"
        )

        result = transaction.publish(client, self.ref, plan, "COMMENT")

        self.assertEqual(result["status"], "noop-existing-snapshot")
        self.assertEqual(result["review_id"], review_id)
        self.assertEqual(client.post_calls, [])

    def test_owned_finding_body_can_be_amended_without_changing_marker(self) -> None:
        client = FakeGitHubClient()
        plan = make_plan()
        review_id = client.add_review(plan)
        original_marker = transaction.finding_marker_data(client.comments[0]["body"])

        result = transaction.amend_comment(
            client, self.ref, make_amendment(review_id)
        )

        self.assertEqual(result["status"], "amended")
        self.assertEqual(len(client.patch_calls), 1)
        self.assertEqual(
            transaction.finding_marker_data(client.comments[0]["body"]),
            original_marker,
        )
        self.assertEqual(
            transaction.without_marker(
                client.comments[0]["body"], transaction.FINDING_MARKER_RE
            ),
            make_amendment(review_id).body,
        )

    def test_one_character_title_is_publishable_and_amendable(self) -> None:
        client = FakeGitHubClient()
        plan = make_plan()
        raw = plan_payload(plan)
        body = raw["comments"][0]["body"].replace("Preserve existing state on failure", "값")
        raw["comments"][0]["body"] = body
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            published = transaction.publish(client, self.ref, transaction.load_plan(path), "COMMENT")
        replacement = transaction.validate_amendment_body(body.replace("값", "끝"))
        result = transaction.amend_comment(
            client, self.ref, make_amendment(published["review_id"], body=replacement)
        )
        self.assertEqual(result["status"], "amended")
        self.assertEqual(len(client.patch_calls), 1)

    def test_version_one_markers_remain_maintainable(self) -> None:
        client = FakeGitHubClient()
        review_id = client.add_review(make_plan())
        client.reviews[0]["body"] = client.reviews[0]["body"].replace(
            "gh-review-pr:review v=2", "gh-review-pr:review v=1"
        )
        client.comments[0]["body"] = client.comments[0]["body"].replace(
            "gh-review-pr:finding v=2", "gh-review-pr:finding v=1"
        )

        result = transaction.amend_comment(
            client, self.ref, make_amendment(review_id)
        )

        self.assertEqual(result["status"], "amended")
        marker = transaction.finding_marker_data(client.comments[0]["body"])
        self.assertEqual(marker["version"], "1")

    def test_ambiguous_amendment_reconciles_without_retry(self) -> None:
        client = FakeGitHubClient()
        review_id = client.add_review(make_plan())
        client.patch_failure_after_apply = True

        result = transaction.amend_comment(
            client, self.ref, make_amendment(review_id)
        )

        self.assertEqual(result["status"], "amended-reconciled")
        self.assertEqual(len(client.patch_calls), 1)

    def test_human_comment_cannot_be_amended(self) -> None:
        client = FakeGitHubClient()
        review_id = client.add_review(make_plan())
        client.comments[0]["body"] = "Human-authored note"

        with self.assertRaises(transaction.SafetyError):
            transaction.amend_comment(
                client, self.ref, make_amendment(review_id)
            )

        self.assertEqual(client.patch_calls, [])

    def test_amendment_cannot_change_finding_classification(self) -> None:
        replacements = (
            (
                "disposition",
                "issue (non-blocking, high, data-integrity): "
                "Clarify the failure path\n\n"
                "The changed exception propagation makes the failure reachable.",
            ),
            (
                "severity",
                "issue (blocking, medium, data-integrity): Clarify the failure path\n\n"
                "The changed exception propagation makes the failure reachable.",
            ),
            (
                "category",
                "issue (blocking, high, reliability): Clarify the failure path\n\n"
                "The changed exception propagation makes the failure reachable.",
            ),
        )
        for label, body in replacements:
            with self.subTest(label=label):
                client = FakeGitHubClient()
                review_id = client.add_review(make_plan())

                with self.assertRaises(transaction.SafetyError):
                    transaction.amend_comment(
                        client, self.ref, make_amendment(review_id, body=body)
                    )

                self.assertEqual(client.patch_calls, [])

    def test_amendment_stops_when_current_head_changes_before_write(self) -> None:
        client = FakeGitHubClient()
        review_id = client.add_review(make_plan())
        client.head_after_comment_list = NEW_HEAD_SHA

        with self.assertRaises(transaction.SafetyError):
            transaction.amend_comment(
                client, self.ref, make_amendment(review_id)
            )

        self.assertEqual(client.patch_calls, [])

    def test_owned_finding_can_receive_one_verified_reply(self) -> None:
        client = FakeGitHubClient()
        review_id = client.add_review(make_plan())
        reply = make_reply(review_id)

        result = transaction.reply_to_owned_finding(client, self.ref, reply)
        second = transaction.reply_to_owned_finding(client, self.ref, reply)

        self.assertEqual(result["status"], "replied")
        self.assertEqual(second["status"], "noop-existing-reply")
        self.assertEqual(result["review_head_sha"], HEAD_SHA)
        self.assertEqual(result["current_head_sha"], HEAD_SHA)
        reply_calls = [
            value for value in client.post_calls if value.endswith("/replies")
        ]
        self.assertEqual(len(reply_calls), 1)

    def test_overlapping_identical_replies_create_one_reply(self) -> None:
        client = FakeGitHubClient()
        reply = make_reply(client.add_review(make_plan()))
        post = client.post
        attempted = []

        def overlapping_post(endpoint: str, payload: Mapping[str, Any]) -> Any:
            if not attempted:
                attempted.append(endpoint)
                with mock.patch.object(client, "get", side_effect=AssertionError("unexpected read")):
                    with self.assertRaisesRegex(transaction.SafetyError, "lock"):
                        transaction.reply_to_owned_finding(client, self.ref, reply)
            return post(endpoint, payload)

        with mock.patch.object(client, "post", side_effect=overlapping_post):
            result = transaction.reply_to_owned_finding(client, self.ref, reply)
        rerun = transaction.reply_to_owned_finding(client, self.ref, reply)
        self.assertEqual(result["status"], "replied")
        self.assertEqual(rerun["status"], "noop-existing-reply")
        self.assertEqual(result["reply_comment_id"], rerun["reply_comment_id"])
        self.assertEqual(len(attempted), 1)
        self.assertEqual(client.post_calls, attempted)

    def test_reply_locks_distinguish_findings_and_review_publication(self) -> None:
        reply = make_reply(101)
        alias = transaction.PullRequestRef.parse(PR_URL.replace("octo/widgets", "Octo/Widgets"))
        with transaction.publication_lock(self.ref, reply=reply):
            with self.assertRaisesRegex(transaction.SafetyError, "reply lock"):
                with transaction.publication_lock(alias, reply=replace(reply, body="A different reply.")):
                    self.fail("replies to the same finding must share a lock")
            for independent in (None, replace(reply, finding_id="other-finding"), make_reply(102)):
                with transaction.publication_lock(self.ref, reply=independent):
                    pass

    def test_ambiguous_owned_reply_reconciles_without_retry(self) -> None:
        client = FakeGitHubClient()
        review_id = client.add_review(make_plan())
        client.reply_failure_after_apply = True
        reply = make_reply(review_id)

        result = transaction.reply_to_owned_finding(client, self.ref, reply)

        self.assertEqual(result["status"], "replied-reconciled")
        reply_calls = [
            value for value in client.post_calls if value.endswith("/replies")
        ]
        self.assertEqual(len(reply_calls), 1)

    def test_owned_finding_reply_allows_a_newer_pr_head(self) -> None:
        client = FakeGitHubClient()
        review_id = client.add_review(make_plan())
        client.head_sha = NEW_HEAD_SHA

        result = transaction.reply_to_owned_finding(
            client, self.ref, make_reply(review_id)
        )

        self.assertEqual(result["status"], "replied")
        self.assertEqual(result["review_head_sha"], HEAD_SHA)
        self.assertEqual(result["current_head_sha"], NEW_HEAD_SHA)

    def test_reply_stops_when_current_head_changes_before_write(self) -> None:
        client = FakeGitHubClient()
        review_id = client.add_review(make_plan())
        client.head_after_comment_list = NEW_HEAD_SHA

        with self.assertRaises(transaction.SafetyError):
            transaction.reply_to_owned_finding(
                client, self.ref, make_reply(review_id)
            )

        reply_calls = [
            value for value in client.post_calls if value.endswith("/replies")
        ]
        self.assertEqual(reply_calls, [])

    def test_human_comment_cannot_receive_an_owned_finding_reply(self) -> None:
        client = FakeGitHubClient()
        review_id = client.add_review(make_plan())
        client.comments[0]["body"] = "Human-authored note"

        with self.assertRaises(transaction.SafetyError):
            transaction.reply_to_owned_finding(
                client, self.ref, make_reply(review_id)
            )

        reply_calls = [
            value for value in client.post_calls if value.endswith("/replies")
        ]
        self.assertEqual(reply_calls, [])

    def test_multiple_same_snapshot_reviews_stop_without_another_write(self) -> None:
        client = FakeGitHubClient()
        plan = make_plan()
        client.add_review(plan)
        client.add_review(plan)
        with self.assertRaises(transaction.SafetyError):
            transaction.publish(client, self.ref, plan, "COMMENT")
        self.assertEqual(client.post_calls, [])

    def test_dismissed_same_snapshot_review_still_blocks_reposting(self) -> None:
        client = FakeGitHubClient()
        plan = make_plan()
        review_id = client.add_review(plan, state="DISMISSED")
        result = transaction.publish(client, self.ref, plan, "COMMENT")
        self.assertEqual(result["status"], "noop-existing-snapshot")
        self.assertEqual(result["review_id"], review_id)
        self.assertEqual(client.post_calls, [])

    def test_same_snapshot_noop_requires_consistent_submitted_review_metadata(self) -> None:
        plan = make_plan(comments=False)
        for overrides in (
            {"commit_id": NEW_HEAD_SHA}, {"state": "UNKNOWN"}, {"user": {}},
            {"body": "Historical excerpt\n\n```text\n" + transaction.review_marker(plan) + "\n```"},
            {"body": plan.rendered_summary() + "\n\n" + transaction.review_marker(plan)},
        ):
            with self.subTest(fields=tuple(overrides)):
                client = FakeGitHubClient()
                client.add_review(plan)
                client.reviews[0].update(overrides)
                with self.assertRaisesRegex(transaction.SafetyError, "101"):
                    transaction.publish(client, self.ref, plan, "COMMENT")
                self.assertEqual(client.post_calls, [])
                self.assertEqual(client.delete_calls, [])

        client = FakeGitHubClient()
        client.add_review(plan)
        client.reviews[0]["user"] = {"login": "another-reviewer"}
        result = transaction.publish(client, self.ref, plan, "COMMENT")
        self.assertEqual(result["status"], "noop-existing-snapshot")
        self.assertEqual(client.post_calls, [])

    def test_same_head_with_a_different_base_is_a_new_snapshot(self) -> None:
        client = FakeGitHubClient()
        plan = make_plan(comments=False)
        prior_plan = transaction.ReviewPlan(
            "d" * 40, plan.head_sha, plan.profile, plan.summary, ()
        )
        client.add_review(prior_plan)

        result = transaction.publish(client, self.ref, plan, "COMMENT")

        self.assertEqual(result["status"], "published")
        self.assertEqual(len(client.reviews), 2)

    def test_invalid_anchor_submits_nothing(self) -> None:
        client = FakeGitHubClient()
        with self.assertRaises(transaction.SafetyError):
            transaction.publish(client, self.ref, make_plan(line=99), "COMMENT")
        self.assertEqual(client.post_calls, [])
        self.assertEqual(client.reviews, [])

    def test_null_line_is_rejected_before_any_remote_call(self) -> None:
        raw = dict(make_plan().comments[0].__dict__)
        raw["line"] = None
        with self.assertRaises(transaction.PlanError):
            transaction.parse_comment(raw, 0)

    def test_head_change_deletes_owned_pending_and_stops(self) -> None:
        client = FakeGitHubClient()
        client.head_after_create = NEW_HEAD_SHA
        with self.assertRaises(transaction.VerificationError):
            transaction.publish(client, self.ref, make_plan(), "COMMENT")
        self.assertEqual(len(client.delete_calls), 1)
        self.assertEqual(client.reviews, [])
        self.assertEqual(client.comments, [])

    def test_head_change_while_resuming_cleans_up_only_during_publish(self) -> None:
        plan = make_plan()
        for publish in (False, True):
            with self.subTest(publish=publish):
                client = FakeGitHubClient()
                review_id = client.add_review(plan, state="PENDING")
                client.head_after_comment_list = NEW_HEAD_SHA
                with self.assertRaises(transaction.VerificationError) as raised:
                    if publish:
                        transaction.publish(client, self.ref, plan, "COMMENT")
                    else:
                        transaction.preflight(client, self.ref, plan)
                self.assertEqual(client.post_calls, [])
                if publish:
                    self.assertEqual(client.reviews, [])
                    self.assertEqual(client.delete_calls, [f"{self.ref.endpoint}/reviews/{review_id}"])
                    fresh = replace(plan, head_sha=NEW_HEAD_SHA, comments=())
                    self.assertEqual(transaction.publish(client, self.ref, fresh, "COMMENT")["status"], "published")
                else:
                    self.assertIn(f"review {review_id}", str(raised.exception))
                    self.assertIn("Audit", str(raised.exception))
                    self.assertEqual([r["state"] for r in client.reviews], ["PENDING"])
                    self.assertEqual(client.delete_calls, [])

    def test_pending_conflicts_depend_on_marked_pair_run_and_author(self) -> None:
        plan = make_plan(comments=False)
        different_run = replace(plan, summary=make_summary(scope="Reviewed a different scope."))
        older = replace(plan, base_sha="d" * 40)
        cases = (
            (plan, True, True, "resume-ready"), (plan, False, True, "safety-stop"),
            (different_run, True, True, "safety-stop"), (different_run, False, True, "safety-stop"),
            (older, True, True, "safety-stop"), (older, False, True, "valid"),
            (plan, True, False, "safety-stop"), (plan, False, False, "valid"),
            (older, True, False, "safety-stop"), (older, False, False, "valid"),
        )
        for existing, current_author, marked, expected in cases:
            with self.subTest(pair=existing.base_sha, current_author=current_author, marked=marked, expected=expected):
                client = FakeGitHubClient()
                client.add_review(existing, "PENDING")
                if not current_author:
                    client.reviews[0]["user"] = {"login": "other-reviewer"}
                if not marked:
                    client.reviews[0]["body"] = "Work in progress."
                if expected == "safety-stop":
                    with self.assertRaises(transaction.SafetyError):
                        transaction.preflight(client, self.ref, plan)
                else:
                    self.assertEqual(transaction.preflight(client, self.ref, plan).status, expected)
                self.assertEqual(client.post_calls, [])
                self.assertEqual(client.delete_calls, [])
        client = FakeGitHubClient()
        client.add_review(plan, "PENDING")
        client.add_review(plan, "PENDING")
        with self.assertRaisesRegex(transaction.SafetyError, "multiple"):
            transaction.preflight(client, self.ref, plan)

    def test_unavailable_resumed_review_preserves_github_error_and_pending_id(self) -> None:
        for command in ("validate", "publish"):
            with self.subTest(command=command), tempfile.TemporaryDirectory() as directory:
                plan = make_plan()
                path = Path(directory) / "plan.json"
                path.write_text(json.dumps(plan_payload(plan)), encoding="utf-8")
                client = FakeGitHubClient()
                review_id = client.add_review(plan, state="PENDING")
                get = client.get

                def deny_review_read(endpoint: str) -> Any:
                    if endpoint == f"{self.ref.endpoint}/reviews/{review_id}":
                        raise transaction.GitHubError("review read unavailable")
                    return get(endpoint)

                output = StringIO()
                with mock.patch.object(transaction, "GitHubClient", return_value=client), \
                        mock.patch.object(client, "get", side_effect=deny_review_read), redirect_stderr(output):
                    code = transaction.main([command, "--pr", PR_URL, "--plan", str(path)])
                error = json.loads(output.getvalue())
                self.assertEqual(code, transaction.GitHubError.exit_code)
                self.assertEqual(error["error"], "github-error")
                self.assertIn("review read unavailable", error["message"])
                self.assertIn(str(review_id), error["message"])
                self.assertIn("audit", error["message"].lower())
                self.assertEqual(client.post_calls, [])
                self.assertEqual(client.delete_calls, [])
                self.assertEqual([r["state"] for r in client.reviews], ["PENDING"])

    def test_final_modern_anchor_uses_proven_original_location(self) -> None:
        for lost_response, status in ((False, "published"), (True, "published-reconciled")):
            for current_line in (3, None):
                with self.subTest(lost_response=lost_response, current_line=current_line):
                    client = FakeGitHubClient()
                    client.submit_failure_after_apply = lost_response
                    post = client.post

                    def advance_head(endpoint: str, payload: Mapping[str, Any]) -> Any:
                        try:
                            return post(endpoint, payload)
                        finally:
                            if endpoint.endswith("/events"):
                                client.head_sha = NEW_HEAD_SHA
                                client.comments[0].update(
                                    line=current_line, commit_id=NEW_HEAD_SHA,
                                    original_commit_id=HEAD_SHA, original_line=2,
                                )

                    with mock.patch.object(client, "post", side_effect=advance_head):
                        result = transaction.publish(client, self.ref, make_plan(), "COMMENT")
                    self.assertEqual(result["status"], status)
                    self.assertEqual([r["state"] for r in client.reviews], ["COMMENTED"])
                    self.assertEqual(len(client.post_calls), 2)
                    self.assertEqual(client.delete_calls, [])

    def test_receipt_keeps_reviewed_pair_if_base_moves_at_submission(self) -> None:
        client = FakeGitHubClient()
        post = client.post

        def move_base(endpoint: str, payload: Mapping[str, Any]) -> Any:
            if endpoint.endswith("/events"):
                client.base_sha = "d" * 40
                self.assertEqual(set(payload), {"event", "body"})
            return post(endpoint, payload)

        with mock.patch.object(client, "post", side_effect=move_base):
            result = transaction.publish(client, self.ref, make_plan(), "COMMENT")
        self.assertEqual((result["base_sha"], result["head_sha"]), (BASE_SHA, HEAD_SHA))
        self.assertEqual(result["status"], "published")
        self.assertEqual(len(client.post_calls), 2)

    def test_unverifiable_submitted_anchor_reports_review_without_resubmission(self) -> None:
        client = FakeGitHubClient()
        post = client.post

        def lose_original_location(endpoint: str, payload: Mapping[str, Any]) -> Any:
            response = post(endpoint, payload)
            if endpoint.endswith("/events"):
                client.comments[0].update(line=3, commit_id=NEW_HEAD_SHA)
            return response

        with mock.patch.object(client, "post", side_effect=lose_original_location):
            with self.assertRaisesRegex(transaction.VerificationError, "review 101 was submitted"):
                transaction.publish(client, self.ref, make_plan(), "COMMENT")
        self.assertEqual([r["state"] for r in client.reviews], ["COMMENTED"])
        self.assertEqual(len(client.post_calls), 2)
        self.assertEqual(client.delete_calls, [])

    def test_modern_anchor_rejects_unproven_or_contradictory_frozen_locations(self) -> None:
        plan = make_plan()
        for state, fields in (
            ("PENDING", dict(line=3, original_commit_id=HEAD_SHA, original_line=2)),
            ("COMMENTED", dict(line=3, original_line=2)),
            ("COMMENTED", dict(line=3, original_commit_id=NEW_HEAD_SHA, original_line=2)),
            ("COMMENTED", dict(line=3, original_commit_id=HEAD_SHA, original_line=2, side="LEFT")),
            ("COMMENTED", dict(line=2, original_commit_id=HEAD_SHA, original_line=7)),
            ("COMMENTED", dict(line=3, original_commit_id=HEAD_SHA, original_line=2, original_start_line=1)),
        ):
            with self.subTest(state=state, fields=fields):
                client = FakeGitHubClient()
                review_id = client.add_review(plan, state=state)
                client.comments[0].update(fields)
                with self.assertRaises(transaction.VerificationError):
                    transaction.verify_review(
                        client, self.ref, plan, review_id, transaction.validate_anchors(plan, client.files),
                        expected_state=state, check_head=state == "PENDING",
                    )

    def test_pending_cleanup_preserves_comments_of_uncertain_ownership(self) -> None:
        plan = make_plan()
        for fields in (
            {"user": {"login": "human-reviewer"}}, {"in_reply_to_id": 501},
            {"body": "A separate draft note\n\n" + plan.comments[0].rendered_body(plan)},
            {"body": "    " + plan.comments[0].rendered_body(plan)},
            {"body": transaction.finding_marker(plan, plan.comments[0].finding_id) + "\n\n" + plan.comments[0].body},
        ):
            with self.subTest(fields=fields):
                client = FakeGitHubClient()
                review_id = client.add_review(plan, state="PENDING")
                client.comments[0].update(fields)
                client.head_after_comment_list = NEW_HEAD_SHA
                with self.assertRaisesRegex(transaction.VerificationError, str(review_id)):
                    transaction.publish(client, self.ref, plan, "COMMENT")
                self.assertEqual(client.delete_calls, [])
                self.assertEqual([r["state"] for r in client.reviews], ["PENDING"])

    def test_pending_body_verification_preserves_markdown_and_accepts_provider_newlines(self) -> None:
        for target in ("summary", "comment"):
            for edit in ("indent", "line endings"):
                with self.subTest(target=target, edit=edit):
                    client = FakeGitHubClient()
                    plan = make_plan()
                    client.add_review(plan, state="PENDING")
                    row = client.reviews[0] if target == "summary" else client.comments[0]
                    if edit == "indent":
                        row["body"] = "    " + row["body"]
                        with self.assertRaises(transaction.VerificationError):
                            transaction.publish(client, self.ref, plan, "COMMENT")
                        self.assertEqual([r["state"] for r in client.reviews], ["PENDING"])
                        self.assertEqual(client.post_calls, [])
                    else:
                        row["body"] = row["body"].replace("\n", "\r\n") + "\r\n"
                        self.assertEqual(transaction.publish(client, self.ref, plan, "COMMENT")["status"], "published")
                    self.assertEqual(client.delete_calls, [])

    def test_legacy_position_is_verified_when_line_and_side_are_null(self) -> None:
        client = FakeGitHubClient()
        client.created_comment_overrides = {
            "line": None,
            "original_line": 2,
            "side": None,
            "position": 2,
            "original_position": 2,
            "commit_id": HEAD_SHA,
            "original_commit_id": HEAD_SHA,
        }

        result = transaction.publish(client, self.ref, make_plan(), "COMMENT")

        self.assertEqual(result["status"], "published")
        self.assertEqual(result["inline_count"], 1)
        self.assertEqual(client.delete_calls, [])

    def test_legacy_final_verification_uses_original_pair_after_base_advance(self) -> None:
        for lost_response, expected in ((False, "published"), (True, "published-reconciled")):
            with self.subTest(lost_response=lost_response):
                client = FakeGitHubClient()
                client.created_comment_overrides = {
                    "line": None, "side": None,
                    "original_commit_id": HEAD_SHA, "original_position": 2,
                }
                client.submit_failure_after_apply = lost_response
                post = client.post

                def advance_base(endpoint: str, payload: Mapping[str, Any]) -> Any:
                    try:
                        return post(endpoint, payload)
                    finally:
                        if endpoint.endswith("/events"):
                            client.base_sha = "d" * 40
                            client.files = [{
                                **client.files[0], "deletions": 1,
                                "patch": "@@ -1,3 +1,3 @@\n-extra\n existing\n+replacement\n retained\n",
                            }]

                with mock.patch.object(client, "paginate", wraps=client.paginate) as reads:
                    with mock.patch.object(client, "post", side_effect=advance_base):
                        result = transaction.publish(client, self.ref, make_plan(), "COMMENT")
                self.assertEqual(result["status"], expected)
                self.assertEqual(result["base_sha"], BASE_SHA)
                self.assertEqual(client.reviews[0]["state"], "COMMENTED")
                self.assertEqual(len(client.post_calls), 2)
                self.assertEqual(client.delete_calls, [])
                self.assertEqual(reads.call_args_list.count(mock.call(f"{self.ref.endpoint}/files")), 1)

    def test_legacy_pending_resume_reuses_the_preflight_positions(self) -> None:
        client = FakeGitHubClient()
        plan = make_plan()
        review_id = client.add_review(plan, state="PENDING")
        client.comments[0].update(line=None, side=None, original_commit_id=HEAD_SHA, original_position=2)
        self.assertEqual(transaction.preflight(client, self.ref, plan).status, "resume-ready")
        with mock.patch.object(client, "paginate", wraps=client.paginate) as reads:
            result = transaction.publish(client, self.ref, plan, "COMMENT")
        self.assertEqual(result["status"], "published")
        self.assertEqual(client.post_calls, [f"{self.ref.endpoint}/reviews/{review_id}/events"])
        self.assertEqual(reads.call_args_list.count(mock.call(f"{self.ref.endpoint}/files")), 1)

    def test_target_patch_must_cover_hunk_ranges_and_all_file_changes(self) -> None:
        for delta in (
            {"patch": PATCH.removesuffix(" retained\n")},
            {"additions": 2},
            {"deletions": None},
            {"patch": PATCH + PATCH, "additions": 2},
        ):
            with self.subTest(delta=delta):
                client = FakeGitHubClient()
                client.files = [{**client.files[0], **delta}]
                with self.assertRaises(transaction.SafetyError):
                    transaction.publish(client, self.ref, make_plan(), "COMMENT")
                self.assertEqual(client.post_calls, [])

    def test_pair_change_during_patch_capture_stops_before_a_write(self) -> None:
        for field in ("base_sha", "head_sha"):
            with self.subTest(field=field):
                client = FakeGitHubClient()
                paginate = client.paginate

                def mutate_during_capture(endpoint: str) -> list[Mapping[str, Any]]:
                    rows = paginate(endpoint)
                    if endpoint.endswith("/files"):
                        setattr(client, field, "d" * 40)
                    return rows

                with mock.patch.object(client, "paginate", side_effect=mutate_during_capture):
                    with self.assertRaisesRegex(transaction.SafetyError, "capturing"):
                        transaction.publish(client, self.ref, make_plan(), "COMMENT")
                self.assertEqual(client.post_calls, [])
                self.assertEqual(client.reviews, [])

    def test_intervening_patch_cannot_be_bound_to_a_restored_pair(self) -> None:
        original = hashlib.sha256(PATCH.encode()).hexdigest()
        for proof in (None, {"src/state.py": original}):
            with self.subTest(proof=proof):
                client = FakeGitHubClient()
                plan = replace(make_plan(), reviewed_patch_sha256=proof)
                paginate = client.paginate

                def read_transient_files(endpoint: str) -> list[Mapping[str, Any]]:
                    if endpoint.endswith("/files"):
                        client.base_sha = "d" * 40
                        rows = [{
                            **client.files[0], "deletions": 1,
                            "patch": "@@ -1,3 +1,3 @@\n-other\n existing\n+replacement\n retained\n",
                        }]
                        client.base_sha = BASE_SHA
                        return rows
                    return paginate(endpoint)

                with mock.patch.object(client, "paginate", side_effect=read_transient_files):
                    with self.assertRaisesRegex(transaction.SafetyError, "differs"):
                        transaction.publish(client, self.ref, plan, "COMMENT")
                self.assertEqual(client.post_calls, [])
                self.assertEqual(client.delete_calls, [])

    def test_retained_pr_patch_proof_supports_targets_missing_from_comparison(self) -> None:
        client = FakeGitHubClient()
        client.comparison_files = []
        plan = make_plan()
        with self.assertRaises(transaction.SafetyError):
            transaction.publish(client, self.ref, plan, "COMMENT")
        self.assertEqual(client.post_calls, [])
        raw = plan_payload(plan)
        raw["reviewed_patch_sha256"] = {"src/state.py": hashlib.sha256(PATCH.encode()).hexdigest()}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plan.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            retained = transaction.load_plan(path)
        self.assertEqual(retained.run_id, plan.run_id)
        with mock.patch.object(client, "get", wraps=client.get) as reads:
            result = transaction.publish(client, self.ref, retained, "COMMENT")
        self.assertEqual(result["status"], "published")
        self.assertFalse(any("/compare/" in call.args[0] for call in reads.call_args_list))

    def test_reviewed_patch_proof_must_cover_exact_target_paths(self) -> None:
        raw = plan_payload(make_plan())
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plan.json"
            for invalid in (None, {}, {"other.py": "a" * 64}, {"src/state.py": "invalid"}):
                with self.subTest(invalid=invalid):
                    raw["reviewed_patch_sha256"] = invalid
                    path.write_text(json.dumps(raw), encoding="utf-8")
                    with self.assertRaisesRegex(transaction.PlanError, "reviewed_patch_sha256"):
                        transaction.load_plan(path)

    def test_wrong_legacy_position_reports_locators_and_deletes_pending(self) -> None:
        client = FakeGitHubClient()
        client.created_comment_overrides = {
            "line": None,
            "original_line": None,
            "side": None,
            "position": 4,
            "original_position": 4,
            "commit_id": HEAD_SHA,
            "original_commit_id": HEAD_SHA,
        }

        with self.assertRaises(transaction.VerificationError) as raised:
            transaction.publish(client, self.ref, make_plan(), "COMMENT")

        message = str(raised.exception)
        self.assertIn('"line":null', message)
        self.assertIn('"original_position":4', message)
        self.assertNotIn("Preserve existing state", message)
        self.assertEqual(len(client.delete_calls), 1)
        self.assertEqual(client.reviews, [])
        self.assertEqual(client.comments, [])

    def test_legacy_position_from_another_commit_is_rejected(self) -> None:
        client = FakeGitHubClient()
        client.created_comment_overrides = {
            "line": None,
            "side": None,
            "position": 2,
            "original_position": 2,
            "commit_id": NEW_HEAD_SHA,
            "original_commit_id": NEW_HEAD_SHA,
        }

        with self.assertRaises(transaction.VerificationError):
            transaction.publish(client, self.ref, make_plan(), "COMMENT")

        self.assertEqual(len(client.delete_calls), 1)
        self.assertEqual(client.reviews, [])

    def test_permission_failure_has_no_fallback_write(self) -> None:
        client = FakeGitHubClient()
        client.create_failure = "before"
        with self.assertRaises(transaction.GitHubError):
            transaction.publish(client, self.ref, make_plan(), "COMMENT")
        self.assertEqual(client.post_calls, [f"{client.pull_endpoint()}/reviews"])
        self.assertEqual(client.reviews, [])
        self.assertEqual(client.comments, [])

    def test_ambiguous_create_reconciles_existing_pending(self) -> None:
        client = FakeGitHubClient()
        client.create_failure = "after"
        result = transaction.publish(client, self.ref, make_plan(), "COMMENT")
        self.assertEqual(result["status"], "published")
        self.assertEqual(client.reviews[0]["state"], "COMMENTED")
        self.assertEqual(len(client.reviews), 1)

    def test_ambiguous_submit_reconciles_final_state_without_retry(self) -> None:
        client = FakeGitHubClient()
        client.submit_failure_after_apply = True
        result = transaction.publish(client, self.ref, make_plan(), "COMMENT")
        self.assertEqual(result["status"], "published-reconciled")
        event_calls = [
            value for value in client.post_calls if value.endswith("/events")
        ]
        self.assertEqual(len(event_calls), 1)

    def test_human_pending_review_is_untouched(self) -> None:
        client = FakeGitHubClient()
        client.reviews.append(
            {
                "id": 73,
                "state": "PENDING",
                "commit_id": HEAD_SHA,
                "body": "My draft notes",
                "user": {"login": client.login},
            }
        )
        with self.assertRaises(transaction.SafetyError):
            transaction.publish(client, self.ref, make_plan(), "COMMENT")
        self.assertEqual(client.post_calls, [])
        self.assertEqual(client.delete_calls, [])
        self.assertEqual(client.reviews[0]["body"], "My draft notes")

    def test_missing_parent_review_is_never_a_pending_resume_exemption(self) -> None:
        plan = make_plan()
        client = FakeGitHubClient()
        client.comments.append({"body": plan.comments[0].rendered_body(plan), "pull_request_review_id": None})
        with self.assertRaisesRegex(transaction.SafetyError, "finding_id already exists"):
            transaction.publish(client, self.ref, plan, "COMMENT")
        self.assertEqual(client.post_calls, [])

    def test_audit_preserves_unattributed_pending_candidates(self) -> None:
        client = FakeGitHubClient()
        plan = make_plan(comments=False)
        ids = [client.add_review(plan, "PENDING") for _ in range(3)]
        client.reviews[0]["body"] = "Work in progress"
        client.reviews[1]["body"] += "\n\n" + transaction.review_marker(plan)
        state = transaction.fetch_state(client, self.ref, include_files=False)
        result = transaction.audit_result(self.ref, state)
        self.assertEqual(result["human_pending_review_ids"], ids[:2])
        self.assertEqual([row["id"] for row in result["owned_reviews"]], ids[2:])
        self.assertEqual(client.post_calls, [])
        self.assertEqual(client.delete_calls, [])

    def test_maintenance_requires_original_root_with_its_own_marker_footer(self) -> None:
        for operation in ("amend", "reply"):
            for target in ("reply", "quoted-marker"):
                with self.subTest(operation=operation, target=target):
                    client = FakeGitHubClient()
                    plan = make_plan()
                    review_id = client.add_review(plan)
                    comment = client.comments[0]
                    if target == "reply":
                        comment["in_reply_to_id"] = 42
                    else:
                        comment["body"] += "\n\nDiscussion continues after the quoted finding."
                    with self.assertRaises(transaction.SafetyError):
                        if operation == "amend":
                            transaction.amend_comment(client, self.ref, make_amendment(review_id))
                        else:
                            transaction.reply_to_owned_finding(client, self.ref, make_reply(review_id))
                    self.assertEqual(client.post_calls, [])
                    self.assertEqual(client.patch_calls, [])

    def test_prior_finding_id_blocks_repost_on_new_head(self) -> None:
        client = FakeGitHubClient()
        old_plan = transaction.ReviewPlan(
            BASE_SHA,
            NEW_HEAD_SHA,
            make_plan().profile,
            make_plan().summary,
            make_plan().comments,
        )
        client.add_review(old_plan)
        with self.assertRaises(transaction.SafetyError):
            transaction.publish(client, self.ref, make_plan(), "COMMENT")
        self.assertEqual(client.post_calls, [])

    def test_zero_finding_review_is_valid(self) -> None:
        client = FakeGitHubClient()
        result = transaction.publish(
            client, self.ref, make_plan(comments=False), "COMMENT"
        )
        self.assertEqual(result["status"], "published")
        self.assertEqual(result["profile"], "balanced")
        self.assertEqual(result["inline_count"], 0)
        self.assertEqual(client.comments, [])

    def test_request_changes_requires_a_blocking_finding(self) -> None:
        client = FakeGitHubClient()
        with self.assertRaises(transaction.PlanError):
            transaction.publish(
                client, self.ref, make_plan(comments=False), "REQUEST_CHANGES"
            )
        self.assertEqual(client.post_calls, [])

    def test_approve_rejects_a_blocking_finding(self) -> None:
        client = FakeGitHubClient()
        with self.assertRaises(transaction.PlanError):
            transaction.publish(client, self.ref, make_plan(), "APPROVE")
        self.assertEqual(client.post_calls, [])

    def test_probable_secret_literal_is_rejected(self) -> None:
        raw = {
            "finding_id": "redact-live-secret",
            "path": "src/config.py",
            "line": 2,
            "side": "RIGHT",
            "severity": "critical",
            "confidence": "high",
            "disposition": "blocking",
            "category": "security",
            "body": (
                "issue (blocking, critical, security): Remove the embedded credential\n\n"
                "The new value sets password = 'super-secret-value-12345'. Redact and rotate it."
            ),
        }
        with self.assertRaises(transaction.PlanError):
            transaction.parse_comment(raw, 0)


if __name__ == "__main__":
    unittest.main()
