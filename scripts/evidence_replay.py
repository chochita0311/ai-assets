"""Common input and exit semantics for component-owned public receipt replays."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


class MissingEvidence(Exception):
    """The captured inputs do not support this judgment."""


class Disagreement(Exception):
    """An output or recorded relationship contradicts its independent check."""


def field(obj, key, kind):
    if not isinstance(obj, dict):
        raise ValueError(f"expected object containing {key!r}")
    if key not in obj or obj[key] is None:
        raise MissingEvidence(f"missing {key!r}")
    value = obj[key]
    if type(value) is not kind:
        raise ValueError(f"{key!r} must be {kind.__name__}")
    return value


def fingerprint(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha_field(obj, key, *, lowercase_only=False):
    value = field(obj, key, str)
    if not lowercase_only:
        value = value.lower()
    if not re.fullmatch(r"[a-f0-9]{64}", value):
        spelling = "lowercase " if lowercase_only else ""
        raise ValueError(f"{key!r} must contain a {spelling}SHA-256 fingerprint")
    return value


def checked_json(text):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate JSON member")
        return result

    def invalid(number):
        raise ValueError(f"invalid JSON number {number}")

    return json.loads(text, object_pairs_hook=unique, parse_constant=invalid)


class Report:
    def __init__(self):
        self.checks = []

    def check(self, label, evaluate, *args):
        try:
            detail = evaluate(*args)
            status = "pass"
        except (MissingEvidence, FileNotFoundError) as error:
            status, detail = "unassessed", str(error)
        except Disagreement as error:
            status, detail = "fail", str(error)
        except (ValueError, OSError) as error:
            status, detail = "invalid", str(error)
        self.checks.append({"check": label, "status": status, "detail": detail or ""})
        if status == "pass":
            return detail

    def group(self, label, evaluate, *args):
        """Keep the existing summary check and expose each independent criterion."""
        children = Report()
        self.check(label, evaluate, *args, children)
        summary = self.checks[-1]
        priority = {"pass": 0, "unassessed": 1, "invalid": 2, "fail": 3}
        for child in children.checks:
            self.checks.append({**child, "check": f"{label}/{child['check']}"})
            if priority[child["status"]] > priority[summary["status"]]:
                summary.update(status=child["status"], detail=child["detail"])

    def require_pass(self):
        problems = [c for c in self.checks if c["status"] != "pass"]
        if problems:
            detail = "\n".join(f"{c['status'].upper()} {c['check']}: {c['detail']}" for c in problems)
            statuses = {c["status"] for c in problems}
            if "fail" in statuses:
                raise Disagreement(detail)
            if "invalid" in statuses:
                raise ValueError(detail)
            raise MissingEvidence(detail)


def independent_inputs(**readers):
    """Read every operand of a comparison, including when a sibling is unavailable."""
    report = Report()
    values = [report.check(name, read) for name, read in readers.items()]
    report.require_pass()
    return values


def replay_cli(default_receipt, replay, description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--receipt", type=Path, default=default_receipt)
    parser.add_argument("--json", action="store_true", help="include every check and its status")
    args = parser.parse_args()
    report = Report()

    def read_and_replay():
        data = checked_json(args.receipt.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("expected a JSON receipt object")
        replay(data, report)

    report.check("receipt", read_and_replay)
    totals = Counter(c["status"] for c in report.checks)
    if args.json:
        print(json.dumps({"checks": report.checks, "counts": totals}, indent=2))
    else:
        for row in report.checks:
            if row["status"] != "pass":
                print(f"{row['status'].upper()} {row['check']}: {row['detail']}")
        print(", ".join(f"{n} {status}" for status, n in sorted(totals.items())))
    return 1 if totals["fail"] or totals["invalid"] else 2 if totals["unassessed"] else 0
