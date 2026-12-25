"""Index plain, single-run unittest -v logs without guessing about missing evidence."""

from collections import Counter
import re


ROW = re.compile(r"(\S+) \((\S+)\)(?: \.\.\. (.*))?")
OUTCOME = re.compile(r"ok|skipped .+|FAIL|ERROR|expected failure|unexpected success")
TOTAL = re.compile(r"Ran (\d+) tests? in [0-9]+(?:\.[0-9]+)?s")


def valid_part(part):
    # Python identifiers may include combining marks outside regex \w.
    # Discovery can also return word-like names such as numbered modules.
    return part.isidentifier() or re.fullmatch(r"\w+", part) is not None


def qualified(name, minimum):
    parts = name.split(".")
    # A class declared inside a test factory has <locals> in its qualname.
    return len(parts) >= minimum and all(
        valid_part(part) or (part == "<locals>" and 0 < index < len(parts) - 1)
        for index, part in enumerate(parts)
    )


def raw_lines(data):
    # Preserve raw.log line numbers even if a diagnostic contains U+2028.
    return data.decode().replace("\r\n", "\n").removesuffix("\n").split("\n")


def analyze(expected, log, exit_code, row_format):
    if row_format not in ("class", "id"):
        raise ValueError("identify whether the runner prints the class or full test ID")
    names = raw_lines(expected)
    if any(not qualified(name, 3) for name in names):
        raise ValueError("expected one fully qualified unittest ID per line")
    if len(names) != len(set(names)):
        raise ValueError("duplicate ID in expected inventory")

    gaps, rows, other = [], [], []
    if exit_code != 0:
        gaps.append("nonzero exit")
    try:
        lines = raw_lines(log)
    except UnicodeDecodeError:
        gaps.append("non-UTF-8 log")
        lines = []

    # Only a contiguous list of known result rows followed by the exact success
    # footer can establish complete mechanical coverage. Keep other output visible.
    for number, text in enumerate(lines, 1):
        match = ROW.fullmatch(text)
        if match and valid_part(match[1]) and qualified(match[2], 2):
            method, owner, outcome = match.groups()
            # A class can have the same name as its method. Suffix guessing
            # could count a different test as the required one.
            if row_format == "id" and not owner.endswith("." + method):
                other.append(number)
                continue
            name = owner if row_format == "id" else owner + "." + method
            # A docstring, warning or interruption can split a result. Retain
            # the observed identity without inferring a pass from a later line.
            if not OUTCOME.fullmatch(outcome or ""):
                outcome = "unclassified"
            row = {"id": name, "line": number, "status": outcome}
            if outcome.startswith("skipped "):
                row.update(status="skipped", reason=outcome.removeprefix("skipped "))
            rows.append(row)
        elif text:
            other.append(number)

    observed = Counter(row["id"] for row in rows)
    missing = sorted(set(names) - observed.keys())
    unexpected = sorted(observed.keys() - set(names))
    duplicates = sorted(key for key, count in observed.items() if count > 1)
    counts = Counter(row["status"] for row in rows)
    if missing:
        gaps.append("missing IDs")
    if unexpected:
        gaps.append("unexpected IDs")
    if duplicates:
        gaps.append("duplicate IDs")
    if counts["ok"] != len(rows):
        gaps.append("non-passing tests")

    footer = lines[len(rows):]
    total = TOTAL.fullmatch(footer[2]) if len(footer) == 5 else None
    if (not total or int(total[1]) != len(rows) or footer[0] or footer[3]
            or not re.fullmatch("-+", footer[1]) or footer[4] != "OK"
            or any(row["line"] != i for i, row in enumerate(rows, 1))):
        gaps.append("inspect raw output and run summary")
    return {"row_format": row_format, "expected_count": len(names), "counts": dict(counts), "gaps": gaps,
            "missing": missing, "unexpected": unexpected, "duplicates": duplicates,
            "rows": rows, "other_nonempty_lines": other}


def summary(report):
    """Show a bounded list of leads. The complete index stays beside the raw log."""
    result = {k: report[k] for k in ("expected_count", "counts", "gaps")}
    if not report["gaps"]:
        return result
    attention = set(report["unexpected"] + report["duplicates"])
    lines = [r["line"] for r in report["rows"] if r["status"] != "ok" or r["id"] in attention]
    for name, items in (("missing", report["missing"]), ("unexpected", report["unexpected"]),
                        ("duplicates", report["duplicates"]), ("result_lines", lines),
                        ("other_nonempty_lines", report["other_nonempty_lines"])):
        if items:
            result[name] = {"count": len(items), "first": items[:5]}
    return result
