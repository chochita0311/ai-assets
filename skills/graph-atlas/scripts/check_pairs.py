"""Score a small, fully labeled document sample without changing the reader or any decisions."""

import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
from string import ascii_uppercase

CLASSES = ("related", "borderline", "unrelated", "written")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_fields(fields):
    result = dict(fields)
    require(len(result) == len(fields), "Duplicate JSON key")
    return result


def sources(report):
    coverage = report["coverage"]
    inputs = report["inputs"]
    require(report["format"] == "graph-atlas.analysis.v1" and report["mode"] == "concepts",
            "Use a concepts analysis.json")
    require(isinstance(inputs, dict) and 2 <= len(inputs) <= len(ascii_uppercase),
            "Use a sample of 2–26 documents")
    require(not coverage["failures"] and coverage["read"] == len(inputs)
            and inputs == coverage["fingerprints"] and not report["reviews"] and not report["accepted"],
            "Use a complete automatic run without aliases, suggestions or earlier decisions")
    require(all(isinstance(name, str) and name and re.fullmatch("[0-9a-f]{64}", digest)
                for name, digest in inputs.items()), "Missing source fingerprint")
    require(all(item["status"] == "observed" for item in report["relations"]),
            "Use just the written relations, without --show-candidates")
    # Older reports could overwrite an auxiliary fingerprint with the
    # identical source fingerprint. Check the surviving match evidence too.
    require(all(item["matches"] and all(m["via"] not in {"alias", "context"} for m in item["matches"])
                for bucket in ("candidates", "overlaps") for item in report[bucket]),
            "Assisted or missing evidence cannot count as an automatic match")
    return inputs


def blank(report):
    files = dict(zip(ascii_uppercase, sorted(sources(report).items())))
    return {"files": files, "pairs": {a + b: "" for a, b in combinations(files, 2)}}


def classify(report, files, labels):
    paths = {path: letter for letter, (path, _) in files.items()}
    expected = {path: digest for path, digest in files.values()}
    require(len(paths) == len(files) and sources(report) == expected, "File names or fingerprints changed")

    def pair(item, keys):
        return "".join(sorted(paths[item[key]] for key in keys))

    links = {pair(r, ("from", "to")) for r in report["relations"] if r["from"] != r["to"]}
    require(links == labels["written"], "Reconcile written links before scoring unlinked pairs")
    proposed = [pair(r, ("left", "right")) for r in report["candidates"]]
    found = set(proposed)
    weak = {pair(r, ("left", "right")) for r in report["overlaps"]}
    eligible = labels["related"] | labels["borderline"] | labels["unrelated"]
    require(len(proposed) == len(found) and len(weak) == len(report["overlaps"])
            and (found | weak) <= eligible and not found & weak,
            "Duplicate, self-linked, written or conflicting candidate")
    missed = labels["related"] - found
    return {
        "hits": sorted(found & labels["related"]), "missed": sorted(missed),
        "missed_in_overlaps": sorted(weak & missed),
        "borderline": sorted(found & labels["borderline"]),
        "false_positives": sorted(found & labels["unrelated"]),
        "warnings": len(report["warnings"])
    }


def compare(rubric, before, after):
    files, pairs = rubric["files"], rubric["pairs"]
    require(set(files) == set(ascii_uppercase[:len(files)]), "Use consecutive uppercase document letters from A")
    require([files[key][0] for key in sorted(files)] == sorted(before["inputs"]),
            "Keep the file order from the blank sheet")
    expected = {a + b for a, b in combinations(sorted(files), 2)}
    require(set(pairs) == expected and all(label in CLASSES for label in pairs.values()),
            "Label every unordered pair exactly once as related, borderline, unrelated or written")
    labels = {kind: {key for key in pairs if pairs[key] == kind} for kind in CLASSES}
    old, new = (classify(report, files, labels) for report in (before, after))

    def written(report):
        return Counter((r["from"], r["to"], r["label"], r["source"], r.get("detail")) for r in report["relations"])

    require(written(before) == written(after), "Written link direction, occurrences or source changed")
    lost = sorted(set(old["hits"]) - set(new["hits"]))
    extra = sorted(set(new["false_positives"]) - set(old["false_positives"]))
    digest = hashlib.sha256(json.dumps(rubric, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return {"rubric_sha256": digest, "totals": {kind: len(labels[kind]) for kind in CLASSES},
            "before": old, "after": new,
            "lost_hits": lost, "new_false_positives": extra}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("blank", help="Print an unlabeled sheet with input hashes").add_argument("report", type=Path)
    check = actions.add_parser("compare", help="Print pair identities and exit 1 on any regression")
    for name in ("rubric", "before", "after"):
        check.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        def read(path):
            return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)

        result = blank(read(args.report)) if args.action == "blank" else compare(
            read(args.rubric), read(args.before), read(args.after))
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
        parser.error(f"Cannot score this sample ({exc})")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(bool(result.get("lost_hits") or result.get("new_false_positives")))


if __name__ == "__main__":
    raise SystemExit(main())
