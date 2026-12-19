#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["jsonschema>=4.18,<5", "markdown-it-py>=3,<5", "html5lib>=1.1,<2"]
# ///
"""Find prior decisions and direct changes to review in the current checkout."""

import argparse
import json
from collections import Counter
from pathlib import Path
import sys

from evidence_subjects import git, is_package, worktree_hashes
from validate_evidence_records import DOMAINS, load_collection, record_validator


def paths(root, *args):
    return {p.decode() for p in git(root, *args).split(b"\0") if p}


def checkout(root, since):
    if Path(git(root, "rev-parse", "--show-toplevel").decode().rstrip("\n")).resolve() != root:
        raise ValueError("expected the Git checkout root")
    added = paths(root, "ls-files", "-z", "--others", "--exclude-standard")
    current = paths(root, "ls-files", "-z", "--cached") - paths(root, "ls-files", "-z", "--deleted")
    if since is None:
        return current | added, None, set()
    base = git(root, "rev-parse", "--verify", "--end-of-options", since + "^{commit}").decode().strip()
    changed = paths(root, "diff", "--no-ext-diff", "--no-textconv", "--no-renames",
                    "--name-only", "-z", base, "--")
    return current | added, base, changed | added


def under(path, key):
    return path == key or path.startswith(key + "/")


def compare(root, current, subject, cache):
    key = subject["key"]
    recorded = subject["content_sha256"]
    if not recorded:
        return dict(subject, comparison="unknown", reason="no recorded digest")
    if key not in cache:
        try:
            cache[key] = worktree_hashes(root, current, key)
        except (OSError, ValueError, RuntimeError) as error:
            cache[key] = {"error": str(error)}
    hashes = cache[key]
    if "error" in hashes:
        return dict(subject, comparison="unavailable", reason=hashes["error"])
    encoding = next((name for name, digest in hashes.items() if digest == recorded), None)
    status = "match" if encoding else "different"
    return dict(subject, comparison=status, matched_encoding=encoding,
                current_sha256=hashes.get("package-v1", hashes.get("file")))


def select(root, records, args):
    current, base, changed = checkout(root, args.since)
    if args.record and args.record not in records:
        raise ValueError(f"unknown record {args.record!r}")
    results, cache, specific = [], {}, set()
    for identity, record in sorted(records.items()):
        data = record["metadata"]
        work = data["work"]
        if args.record and args.record != identity:
            continue
        if args.domain and not under(record["path"], args.domain):
            continue
        if args.open and work["state"] not in ("open", "active"):
            continue
        keys = {s["key"] for s in data["subjects"]}
        if args.subject and not any(under(key, args.subject) or
                                    (is_package(key) and under(args.subject, key)) for key in keys):
            continue

        path = "evidence/" + record["path"]
        direct = {p for p in changed for key in keys if "/" in key and under(p, key)}
        broad = {p for p in changed for key in keys if "/" not in key and under(p, key)}
        linked = {p for p in changed for link in record["attachments"] | {path} if under(p, link)}
        if base and not (direct or broad or linked):
            continue
        specific.update(direct | linked)
        row = dict(data, path=path, subjects=[compare(root, current, s, cache) for s in data["subjects"]])
        if base:
            row["changes"] = {"subjects": sorted(direct), "evidence": sorted(linked),
                              "broad": sorted(broad - direct)}
        if args.record or args.details:
            row["decision"] = {key: record["sections"][key]
                               for key in ("work and acceptance", "outcome and reuse")}
        results.append(row)
    return {"base": base, "records": results, "without_specific_match": sorted(changed - specific)}


def display(report):
    if report["base"]:
        print(f"Direct changes from {report['base']} to working tree (including untracked files)")
    groups = Counter()
    for record in report["records"]:
        work, evidence, adoption = record["work"], record["evidence"], record["adoption"]
        groups[work["state"] + "/" + work["readiness"]] += 1
        print(f"{record['record_id']} r{record['revision']}  {record['path']}")
        print(f"  {work['state']}/{work['readiness']} ({work['basis']})  "
              f"knowledge={record['knowledge']['state']}  "
              f"{evidence['maturity']}/{evidence['execution']}/{evidence['coverage']}  "
              f"case={adoption['case_status']} rule={adoption['rule_status']}")
        for subject in record["subjects"]:
            detail = subject.get("matched_encoding") or subject.get("reason")
            revision = subject["source_revision"]
            digest = subject["content_sha256"]
            version = f"@{revision[:12]}" if revision else ""
            if digest:
                version += f"  sha256={digest[:12]}"
            print(f"  {subject['key']}{version}  {subject['comparison']}" + (f" ({detail})" if detail else ""))
        for kind, affected in record.get("changes", {}).items():
            if affected:
                print(f"  {kind} changed  " + ", ".join(affected))
        for section, body in record.get("decision", {}).items():
            print(f"\n## {section.title()}\n\n{body}\n")
    if report["without_specific_match"]:
        print("Changed paths without a specific match in this selection")
        for path in report["without_specific_match"]:
            print(f"  {path}")
    count = len(report["records"])
    label = "record" if count == 1 else "records"
    print(f"{count} {label}", *(f"{k}={n}" for k, n in sorted(groups.items())), sep="  ")
    print("Review applicability, dependencies, inputs, grader, environment and authority before reuse or replay.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--fingerprint", metavar="skills/NAME", help="print only the current package-v1 SHA-256")
    parser.add_argument("--domain", choices=sorted(DOMAINS), help="responsible owner domain")
    parser.add_argument("--subject", type=lambda s: s.rstrip("/"),
                        help="declared key, parent path or skill resource across owner domains")
    parser.add_argument("--record", help="exact record ID, including its decision sections")
    parser.add_argument("--open", action="store_true", help="only open or active work, regardless of readiness")
    parser.add_argument("--since", metavar="COMMIT", help="only direct subject, record or attachment hits")
    parser.add_argument("--details", action="store_true", help="include decision sections for every match")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    if args.subject == "" or args.since == "" or args.record == "":
        parser.error("provide a nonempty filter")
    if args.fingerprint is not None:
        if not is_package(args.fingerprint) or any((args.domain, args.subject, args.record, args.open,
                                                   args.since, args.details, args.json)):
            parser.error("use --fingerprint skills/NAME alone with optional --root")
        current, _, _ = checkout(root, None)
        if args.fingerprint in current:
            raise ValueError("expected a skill package directory")
        print(worktree_hashes(root, current, args.fingerprint)["package-v1"])
        return 0

    from jsonschema.exceptions import SchemaError
    try:
        records, pins, errors, gaps = load_collection(root, record_validator(root))
    except SchemaError as error:
        parser.exit(1, f"ERROR: {error}\n")
    for issue in errors:
        print(f"ERROR: {issue}", file=sys.stderr)
    for gap in gaps:
        print(f"UNVERIFIED: {gap}", file=sys.stderr)
    if errors:
        return 1
    report = select(root, records, args)
    report.update(historical_pins=pins, unverified=gaps)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        display(report)
    return 2 if gaps else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(f"ERROR: {error}")
    except ModuleNotFoundError as error:
        if error.name not in ("jsonschema", "markdown_it", "html5lib"):
            raise
        sys.exit("Run with uv run scripts/review_evidence.py to load its declared dependencies.")
