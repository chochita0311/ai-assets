"""Reproduce the ten file fingerprints for the synthetic handoff checkouts."""

import argparse
import hashlib
import json
import posixpath
import re
import subprocess
import sys
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from evidence_replay import MissingEvidence, Report, checked_json, field, independent_inputs

MANIFEST_SHA256 = "65523593b56d5db68c276d727bc6d0911db52e3c84c8bff22c3008512d6943d7"
SOURCE_COMMIT = "7541dd8d1ce1f296116d7821238bbdcd5f5e99fb"
OPERATION = "harness/operations/harness-improvement.md"
# The retention pair comes from the same verified registration as baseline
# (the trial manifest) and authority (the decision plans' previous version).
RETENTION_OPERATION = ["7c9df4beb49e96ac767d6139a7472a66c5b3e45919bc672de3d5c2ec7112c8f6",
                       "72e68af0a915d73e24804ce69d9cb5b9350e82b8ea63f27027fd2c3ea8493fd2"]
PLAN_SHA256 = {"decision": "0be387d67880614e739792440efc0a8e9cec37c1bca65d556122bd784db09aed",
               "continuation": "d82c5e8f595bdc7137adae354d5ddd2941756064480f271ce52485f8e096777d"}
# Independent parts of those registered plans. Preserve their original JSON
# order when hashing the metadata left after removing the three operation fields.
PLAN_METADATA_SHA256 = {"decision": "ae7096bfef1b67a01f8ae6dee8433a579588920607b6e12a0e8be6e040bff107",
                        "continuation": "4e0ae55f4b571c41ae06649f0e39a5ee86904ac0b183f5d752b7c406e55d8236"}
CASE_REVISION = {
    "J6D615205": "previous", "JC3527AF8": "previous", "J1A8FF751": "previous", "J4335D03C": "previous",
    "JAAFA606B": "revised", "JB9A58946": "revised", "JEBD00C70": "revised", "J30E52B40": "revised",
    "K52E28A61": "revised", "K735244D2": "revised", "KD3EAB082": "revised", "K39866766": "revised",
}
# Read from the fingerprint-verified plans. These pairs permit field-level
# checks even when a checkout cannot reconstruct the operation bytes.
PLAN_OPERATIONS = {
    "previous": ["c2dfb9a5f6d33dac27949fc6b7d0aab09650e3e23334cdb8d17dacf80d0e24fe",
                 "71fd8219f394fa2089bf4727054eeb3908a7cf3d1a8b9c0300f6b2d2c41d4312"],
    "revised": ["6526e0c698e15ea9ad9ca3b0ee406fba92c51fb05a7573d7bd1deb187cea7260",
                "3ba5056a5f3b6246db12a26849cdd6e0e72f2009c054946819305e0b7a18d90a"],
}
# The original fixture also matched link-shaped text inside Markdown examples.
LINK = re.compile(r"\[([^\[\]]+)\]\(([^()\s]+)\)")


def fingerprint(data):
    return hashlib.sha256(data).hexdigest()


def render(source, content, destinations):
    if not source.endswith(".md"):
        return content

    def rewrite(match):
        label, href = match.groups()
        if href.startswith(("https://", "#")):
            return match.group()
        path, separator, fragment = href.partition("#")
        target = posixpath.normpath(posixpath.join(posixpath.dirname(source), path))
        if target not in destinations:
            return f"{label} (optional source reference)"
        relative = posixpath.relpath(destinations[target], posixpath.dirname(destinations[source]))
        return f"[{label}]({relative}{separator}{fragment})"

    return LINK.sub(rewrite, content.decode("utf-8")).encode("utf-8")


def fixture_assets():
    manifest = (HERE / "trial-boundary.json").read_bytes()
    if fingerprint(manifest) != MANIFEST_SHA256:
        raise ValueError("trial manifest differs from the recorded handoff fixture")
    return json.loads(manifest)["installed_assets"]


def historical_source(source):
    if source == "harness/templates/harness-experiment.md":
        return (HERE / "recorded-experiment-template.txt").read_bytes()
    blob = subprocess.run(["git", "--no-replace-objects", "-C", str(ROOT), "cat-file",
                           "blob", f"{SOURCE_COMMIT}:{source}"], capture_output=True)
    if blob.returncode:
        raise MissingEvidence(f"historical file unavailable: {SOURCE_COMMIT}:{source}")
    return blob.stdout


def patched_operation(original, patch):
    if not patch:
        return original
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory).resolve()
        target = root / OPERATION
        target.parent.mkdir(parents=True)
        target.write_bytes(original)
        # Keep Git independent of an enclosing checkout, even if TMPDIR is inside one.
        git = ["git", f"--git-dir={root / '.git'}", f"--work-tree={root}", "apply"]
        patch_bytes = patch.encode("utf-8")
        names = subprocess.run([*git, "--numstat", "--summary", "-z", "-"], cwd=root,
                               input=patch_bytes, capture_output=True)
        operation_stat = rb"[0-9]+\t[0-9]+\t" + re.escape(OPERATION.encode())
        entries = names.stdout.split(b"\0")
        if (names.returncode or entries[-1] or len(entries) < 2
                or any(not re.fullmatch(operation_stat, entry) for entry in entries[:-1])):
            raise ValueError("patch must be a content change to the single registered operation")
        applied = subprocess.run([*git, "--whitespace=nowarn", f"--include={OPERATION}", "-"], cwd=root,
                                 input=patch_bytes, capture_output=True)
        if applied.returncode:
            raise ValueError("operation patch does not apply to its declared source")
        return target.read_bytes()


def starting_archive(receipt, decisions):
    if field(decisions, "starting_archive", str) != "out-of-order-handoffs.json":
        raise ValueError("unexpected starting archive")
    raw = (receipt.parent / "out-of-order-handoffs.json").read_bytes()
    if fingerprint(raw) != field(decisions, "starting_archive_sha256", str):
        raise ValueError("starting archive fingerprint differs")
    return checked_json(raw)


def read_revision_archives(receipt):
    decisions = checked_json(receipt.read_text(encoding="utf-8"))
    return starting_archive(receipt, decisions), decisions


def check_cohort_registration(cohort, plan, metadata_only=False):
    expected = PLAN_SHA256
    if metadata_only:
        expected = PLAN_METADATA_SHA256
        cases = {}
        for identity, case in plan["cases"].items():
            if not isinstance(case, dict):
                raise ValueError(f"{identity}: expected a plan case object")
            cases[identity] = {k: v for k, v in case.items()
                               if k not in ("revision", "source_operation_sha256", "installed_operation_sha256")}
        plan = {**plan, "cases": cases}
    registered_bytes = (json.dumps(plan, ensure_ascii=False, indent=2) + "\n").encode()
    if fingerprint(registered_bytes) != expected[cohort]:
        raise ValueError(f"{cohort}: decision plan differs from registration")


def check_plan_registration(plans):
    if plans.keys() != PLAN_SHA256.keys():
        raise ValueError("decision plan cohorts differ from registration")
    for cohort, plan in plans.items():
        check_cohort_registration(cohort, plan)


def operation_pair(source, destinations):
    return [fingerprint(source), fingerprint(render(OPERATION, source, destinations))]


def check_registered_value(record, key, expected):
    if field(record, key, type(expected)) != expected:
        raise ValueError(f"{key} differs from registration")


def rebuild_historical_operation(original, patch, destinations, expected):
    source = patched_operation(original, patch)
    if operation_pair(source, destinations) != expected:
        raise ValueError("historical operation fingerprints differ from their named revisions")
    return source


def registered_historical_source(earlier):
    independent_inputs(
        manifest=lambda: check_registered_value(earlier, "historical_manifest", "trial-boundary.json"),
        commit=lambda: check_registered_value(earlier, "source_operation_baseline_commit", SOURCE_COMMIT))
    return historical_source(OPERATION)


def check_revision_names(records, registered):
    difference = records.keys() ^ registered.keys()
    if difference:
        raise ValueError(f"historical revision names differ from registration: {sorted(difference)}")


def check_asset_fingerprint(pair, index, expected):
    if index >= len(pair) or pair[index] is None:
        raise MissingEvidence("fingerprint unavailable")
    if not isinstance(pair[index], str) or not re.fullmatch(r"[0-9a-f]{64}", pair[index]):
        raise ValueError("expected a lowercase SHA-256 fingerprint")
    if pair[index] != expected:
        raise ValueError("fingerprint differs from registration")


def check_asset_pair(assets, path, registered, checks):
    if path not in registered:
        raise ValueError("unregistered asset")
    pair = field(assets, path, list)
    for index, kind in enumerate(("source", "installed")):
        checks.check(f"{path}/{kind}", check_asset_fingerprint, pair, index, registered[path][index])
    if len(pair) > 2:
        raise ValueError("asset contains more than its source and installed fingerprints")


def check_registered_assets(record, registered):
    assets = field(record, "assets", dict)
    checks = Report()
    for path in sorted(registered.keys() | assets.keys()):
        checks.check(path, check_asset_pair, assets, path, registered, checks)
    checks.require_pass()


def historical_operations(earlier, checks):
    assets = fixture_assets()
    destinations = {asset["source"]: asset["mapped_target"] for asset in assets}
    base_pairs = {asset["source"]: [asset["source_sha256"], asset["installed_sha256"]] for asset in assets}
    registered = {"baseline": base_pairs[OPERATION], "retention": RETENTION_OPERATION,
                  "authority": PLAN_OPERATIONS["previous"]}
    original = checks.check("historical source", registered_historical_source, earlier)
    records = field(earlier, "source_and_rendered_revision_fingerprints", dict)
    checks.check("historical registrations", check_revision_names, records, registered)
    authority = None
    for revision, pair in registered.items():
        record = checks.check(revision, field, records, revision, dict)
        if record is None:
            continue
        checks.check(revision + "/assets", check_registered_assets, record, {**base_pairs, OPERATION: pair})
        checks.check(revision + "/installed", check_registered_value, record, "installed_operation_sha256", pair[1])
        checks.check(revision + "/renderer", check_registered_value, record, "renderer", "replay_install.py")
        patch = checks.check(revision + "/patch", field, record, "source_operation_patch_from_baseline", str)
        if original is not None and patch is not None:
            source = checks.check(revision + "/operation", rebuild_historical_operation, original, patch, destinations, pair)
            if revision == "authority":
                authority = source
    return len(records), authority, destinations


def check_revised_operation(previous, patch, destinations):
    if operation_pair(patched_operation(previous, patch), destinations) != PLAN_OPERATIONS["revised"]:
        raise ValueError("revised operation differs from the registered plan fingerprints")


def check_plan_revision(case, registered):
    revision = field(case, "revision", str)
    if revision != registered:
        raise ValueError(f"operation revision {revision!r} differs from the registered {registered!r}")


def check_plan_pin(case, kind, expected):
    value = field(case, f"{kind}_operation_sha256", str)
    if value != expected:
        raise ValueError(f"operation {kind} fingerprint mismatch")


def check_plan_case(identity, case, checks):
    if identity not in CASE_REVISION:
        raise ValueError(f"unregistered case {identity!r}")
    revision = CASE_REVISION[identity]
    checks.check(f"{identity}/revision", check_plan_revision, case, revision)
    for kind, expected in zip(("source", "installed"), PLAN_OPERATIONS[revision]):
        checks.check(f"{identity}/{kind}", check_plan_pin, case, kind, expected)


def check_planned_cohort(plans, cohort):
    if cohort not in PLAN_SHA256:
        raise ValueError(f"unregistered plan cohort {cohort!r}")
    plan = field(plans, cohort, dict)
    cases = field(plan, "cases", dict)
    checks = Report()
    for identity, case in cases.items():
        checks.check(identity, check_plan_case, identity, case, checks)
    incomplete = any(row["status"] == "unassessed" for row in checks.checks)
    checks.check("plan metadata" if incomplete else "registration", check_cohort_registration,
                 cohort, plan, incomplete)
    checks.require_pass()
    return len(cases)


def verify_operation_revisions(receipt):
    decisions = checked_json(receipt.read_text(encoding="utf-8"))
    checks = Report()
    earlier = checks.check("starting archive", starting_archive, receipt, decisions)
    history = checks.check("historical operations", historical_operations, earlier, checks) if earlier is not None else None
    patch = checks.check("revised patch", field, decisions, "source_operation_patch_from_previous", str)
    if history is not None and history[1] is not None and patch is not None:
        _, previous, destinations = history
        checks.check("revised operation", check_revised_operation, previous, patch, destinations)
    plans = checks.check("plans", field, decisions, "plans", dict)
    count = 0
    if plans is not None:
        for cohort in sorted(plans.keys() | PLAN_SHA256.keys()):
            count += checks.check(cohort, check_planned_cohort, plans, cohort) or 0
    checks.require_pass()
    return history[0], count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--historical", action="store_true",
                      help="use the trial commit and the captured working-tree experiment template")
    mode.add_argument("--revisions", type=Path, nargs="?", const=HERE / "decision-handoffs.json", metavar="DECISIONS",
                      help="reconstruct the archived operation revisions and verify each decision plan")
    args = parser.parse_args()
    if args.revisions:
        try:
            revisions, cases = verify_operation_revisions(args.revisions)
        except FileNotFoundError as error:
            raise MissingEvidence(str(error)) from error
        print(f"Verified operation fingerprints for {revisions} historical revisions and {cases} planned handoffs.")
        return 0
    try:
        assets = fixture_assets()
    except FileNotFoundError as error:
        if args.historical:
            raise MissingEvidence(str(error)) from error
        raise
    destinations = {asset["source"]: asset["mapped_target"] for asset in assets}
    source_matches = rendered_matches = 0
    unavailable = 0
    for asset in assets:
        source = asset["source"]
        if args.historical:
            try:
                original = historical_source(source)
            except (MissingEvidence, FileNotFoundError) as error:
                print(f"UNASSESSED {source}: {error}")
                unavailable += 1
                continue
        else:
            original = (ROOT / source).read_bytes()
        source_ok = fingerprint(original) == asset["source_sha256"]
        rendered_ok = fingerprint(render(source, original, destinations)) == asset["installed_sha256"]
        source_matches += source_ok
        rendered_matches += rendered_ok
        if not source_ok:
            print(f"Source fingerprint mismatch: {source}")
        if not rendered_ok:
            print(f"Rendered fingerprint mismatch: {asset['mapped_target']}")
    count = len(assets)
    print(f"Matching fingerprints: source {source_matches}/{count}, rendered {rendered_matches}/{count}.")
    if source_matches != count - unavailable or rendered_matches != count - unavailable:
        return 1
    return 2 if unavailable else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except MissingEvidence as error:
        print(f"UNASSESSED: {error}")
        raise SystemExit(2)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
