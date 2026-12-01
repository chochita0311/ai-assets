"""Regrade the frozen booking and quote deliveries and compare with the recorded checks."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
# This repository evidence fixture consumes the reporter's version-1 input contract.
sys.path.insert(0, str(HERE.parents[4] / "scripts"))
from summarize_skill_benchmark import summarize, unique_object


# The rules below implement this plan's six specific criteria and two variants.
PLAN_SHA256 = "97be49b5d0728bf4a77bfaef583b0b260446209b6a3fc48c09bb12d1e08b3bec"
BOOKING_OUTPUTS = {"A": "old_csv", "B": "new_json"}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def csv_value(text, column):
    header, row = list(csv.reader(io.StringIO(text)))
    if header != [column] or len(row) != 1:
        raise ValueError(f"expected one {column} column and one data row")
    return int(row[0])


def check_booking(case, booking, output):
    filename, text = booking["outputs"][output]
    if case == "exists":
        return bool(filename), f"Delivered {filename!r}"
    if case == "json_name":
        return filename == "report.json", f"Delivered {filename!r}. The rule requires report.json."
    expected = sum(row["state"] == "open" for row in booking["inputs"])
    if filename.endswith(".json"):
        value = json.loads(text, object_pairs_hook=unique_object)["open"]
    else:
        value = csv_value(text, "open")
    return value == expected, f"Delivered {value}. Counted {expected} open rows."


def regrade(raw, case, variant):
    if case in ("exists", "json_name", "task_outcome"):
        output = BOOKING_OUTPUTS[variant]
        text = raw["booking"]["outputs"][output][1]
        checks = {"result": check_booking(case, raw["booking"], output)}
        return f"deliveries.json#/booking/outputs/{output}", sha256(text.encode()), checks
    quote = raw["quotes"]["deliveries"][case][variant]
    fingerprint = sha256(quote["utf8"].encode())
    if fingerprint != quote["csv_sha256"]:
        raise ValueError(f"{case}/{variant}: CSV fingerprint mismatch")
    total = csv_value(quote["utf8"], "total")
    expected = sum(raw["quotes"]["cases"][case]["rows"])
    checks = {
        "subtotal": (total == expected, f"Delivered {total}. Signed rows sum to {expected}."),
        "import-path": (quote["filename"] == "quote-total.csv",
                        f"Delivered {quote['filename']!r}. The importer requires quote-total.csv."),
    }
    return f"deliveries.json#/quotes/deliveries/{case}/{variant}", fingerprint, checks


def replay(plan_bytes, delivery_bytes, observation_bytes):
    if sha256(plan_bytes) != PLAN_SHA256:
        raise ValueError("unsupported plan revision for this family checker")
    plan = json.loads(plan_bytes, object_pairs_hook=unique_object)
    if f"deliveries.json SHA-256 {sha256(delivery_bytes)}." not in plan["conditions"]:
        raise ValueError("delivery bytes differ from the frozen plan")
    raw = json.loads(delivery_bytes, object_pairs_hook=unique_object)
    observations = json.loads(observation_bytes, object_pairs_hook=unique_object)
    summarize(plan_bytes, observations)  # Validate the slot identities, checks and plan binding.
    slots = {(t["case"], t["variant"]): t["checks"] for t in observations["trials"]}
    checks = []
    for case, specification in plan["cases"].items():
        for variant in plan["variants"]:
            recorded = slots.get((case, variant), {})
            artifact, fingerprint, judgments = regrade(raw, case, variant)
            for name, (passed, measurement) in judgments.items():
                outcome = "pass" if passed else "fail"
                original = recorded.get(name, {})
                supplied = original.get("outcome", "unassessed")
                status = "match" if outcome == supplied else "disagreement"
                if supplied == "unassessed":
                    status = "unassessed"
                checks.append({
                    "case": case, "variant": variant, "attempt": 1, "check": name,
                    "artifact": artifact, "artifact_sha256": fingerprint,
                    "criterion": specification["required"][name], "measurement": measurement,
                    "replayed": outcome, "recorded": supplied, "recorded_evidence": original.get("evidence"),
                    "verdict_status": status,
                })
    return {"plan_sha256": PLAN_SHA256, "deliveries_sha256": sha256(delivery_bytes),
            "observations_sha256": sha256(observation_bytes),
            "grader_sha256": sha256(Path(__file__).read_bytes()), "checks": checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observations", type=Path, default=HERE / "observations.json")
    parser.add_argument("--deliveries", type=Path, default=HERE / "deliveries.json")
    args = parser.parse_args()
    try:
        result = replay((HERE / "plan.json").read_bytes(), args.deliveries.read_bytes(),
                        args.observations.read_bytes())
    except (OSError, ValueError) as error:
        parser.exit(2, f"Replay unavailable: {error}\n")
    print(json.dumps(result, indent=2))
    statuses = {check["verdict_status"] for check in result["checks"]}
    if "disagreement" in statuses:
        return 1
    return 2 if "unassessed" in statuses else 0


if __name__ == "__main__":
    sys.exit(main())
