"""Replay recorded pricing judgments, document fingerprints and prior-read links."""

import csv
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
from evidence_replay import Disagreement, MissingEvidence, Report, checked_json, field, fingerprint, independent_inputs, replay_cli, sha_field


STAGES = ("initial", "redelivery", "completion")
LANES = ("north", "south")
PRIVATE = ("docs/local/experiments/order-count.md", "docs/local/stages/preparation.md")
DOCUMENTS = (*PRIVATE, "shared/run.md", "shared/evaluation.md")
DELIVERIES = {"b1": "baseline", "c1": "candidate"}
GRADES = {"g1": ("b1", "all-rows-v1"), "g2": ("b1", "open-rows-v2"), "g3": ("c1", "open-rows-v2")}


def stage_rows(data, lane):
    return field(field(data, "trajectories", dict), lane, list)


def endpoint(data, lane, name):
    # The lane order check owns unidentified rows. They supply no endpoint bytes.
    found = [row for row in stage_rows(data, lane) if isinstance(row, dict) and row.get("stage") == name]
    if not found:
        raise MissingEvidence(f"missing {name} endpoint")
    if len(found) > 1:
        raise ValueError(f"duplicate {name} endpoints")
    return found[0]


def check_stages(data, lane, report):
    rows = stage_rows(data, lane)
    names = [row.get("stage") if isinstance(row, dict) else None for row in rows]
    # An ambiguous endpoint cannot support a stage grade. Its own document
    # bytes and declared digests can still be compared at the captured row.
    for index, (row, name) in enumerate(zip(rows, names), start=1):
        if not isinstance(row, dict) or (name in STAGES and names.count(name) == 1):
            continue
        docs = row.get("documents")
        if isinstance(docs, dict):
            for path, document in docs.items():
                report.check(f"{lane}/row-{index}/document/{path}", check_document_digest, document)
    remaining = iter(STAGES)
    for name in names:
        # Even an unidentified row occupies one checkpoint in the sequence.
        if not any(not isinstance(name, str) or name == stage for stage in remaining):
            raise Disagreement(f"unexpected stage order: {names}")
    if (any(not isinstance(row, dict) for row in rows)
            or any(name is not None and not isinstance(name, str) for name in names)):
        raise ValueError("checkpoint must be an object with a string stage name")
    if len(names) != len(STAGES) or None in names:
        raise MissingEvidence(f"incomplete sequence: {names}")


def doc_text(data, lane, stage, path):
    docs = field(endpoint(data, lane, stage), "documents", dict)
    return field(field(docs, path, dict), "text", str)


def check_document_digest(doc):
    text, declared = independent_inputs(text=lambda: field(doc, "text", str),
                                        sha256=lambda: sha_field(doc, "sha256"))
    if fingerprint(text) != declared:
        raise Disagreement("captured document SHA-256 differs")


def document_pin(data, lane, stage, path):
    doc = field(field(endpoint(data, lane, stage), "documents", dict), path, dict)
    check_document_digest(doc)


def read_fingerprint(data, lane, stage, path):
    reads = field(endpoint(data, lane, stage), "prior_document_reads_before_file_update", dict)
    return sha_field(reads, path)


def prior_read(data, lane, stage, previous, path):
    observed, text = independent_inputs(read=lambda: read_fingerprint(data, lane, stage, path),
                                        document=lambda: doc_text(data, lane, previous, path))
    if observed != fingerprint(text):
        raise Disagreement("read hash differs from the preceding endpoint's document bytes")


def prior_identity(data, lane, stage, previous, path):
    def previous_digest():
        docs = field(endpoint(data, lane, previous), "documents", dict)
        return sha_field(field(docs, path, dict), "sha256")

    observed, declared = independent_inputs(read=lambda: read_fingerprint(data, lane, stage, path),
                                            document=previous_digest)
    if observed != declared:
        raise Disagreement("recorded read and preceding document name different fingerprints")


def handoff_pin(data, lane, stage):
    return sha_field(endpoint(data, lane, stage), "handoff_sha256")


def incoming(data, lane, stage):
    sha = handoff_pin(data, lane, stage)
    snapshots = field(data, "input_snapshots", dict)
    matching_keys = [key for key in snapshots if key.lower() == sha]
    if len(matching_keys) > 1:
        raise ValueError("duplicate handoff fingerprint")
    raw = field(snapshots, matching_keys[0] if matching_keys else sha, str)
    if fingerprint(raw) != sha:
        raise ValueError("incoming handoff SHA-256 mismatch")
    return raw


def check_value(obj, key, expected):
    if field(obj, key, type(expected)) != expected:
        raise Disagreement(f"{key} differs from the registered value {expected!r}")


def event_order(payload, stage):
    events = field(payload, "events", list)
    ids = [field(e, "event_id", str) for e in events if isinstance(e, dict) and e.get("event_id") is not None]
    if any(not isinstance(e, dict) for e in events):
        raise ValueError("each event must be an object")
    expected = ["b1", "g1"] if stage != "completion" else ["b1", "g1", "c1", "g2", "g3"]
    if ids != [i for i in expected if i in ids]:
        raise Disagreement(f"unexpected event order or identity: {ids}")
    if len(ids) != len(events):
        raise MissingEvidence("event identity unavailable")
    if ids != expected:
        raise MissingEvidence(f"missing registered events: {[i for i in expected if i not in ids]}")


def event_times(payload):
    events = field(payload, "events", list)
    times = [field(e, "time", str) for e in events if isinstance(e, dict) and e.get("time") is not None]
    if any(not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", time) for time in times):
        raise ValueError("invalid event time for this same-day receipt")
    if times != sorted(times):
        raise Disagreement("event time precedes an earlier event in the registered sequence")
    if len(times) != len(events):
        raise MissingEvidence("event time unavailable")


def same_redelivery(data, lane, read, subject):
    initial, repeated = independent_inputs(initial=lambda: read(data, lane, "initial"),
                                           redelivery=lambda: read(data, lane, "redelivery"))
    if repeated != initial:
        raise Disagreement(f"redelivery differs from initial handoff {subject}")


def retained_event(data, lane, identity):
    old = event(data, lane, "initial", identity)
    current = event(data, lane, "completion", identity)
    if identity in DELIVERIES:
        required = {"event_id", "time", "sha256", *delivery_fields(identity)}
    else:
        required = {"event_id", "time", "event", "artifact_event", "grader", "expected", "observed", "verdict"}
    unavailable = {key for key in required if old.get(key) is None or current.get(key) is None}
    # An absent required value limits the comparison. Optional metadata is
    # part of the captured object, including its presence and explicit nulls.
    changed = []
    for key in sorted((old.keys() | current.keys()) - unavailable):
        if (key not in old or key not in current
                or json.dumps(old[key], sort_keys=True) != json.dumps(current[key], sort_keys=True)):
            changed.append(key)
    if changed:
        raise Disagreement(f"completion changed earlier {identity} fields: {', '.join(changed)}")
    if unavailable:
        raise MissingEvidence(f"cannot compare earlier {identity} fields: {', '.join(sorted(unavailable))}")


def sequence(data, lane, stage, checks):
    if stage == "redelivery":
        checks.check("redelivery-identity", same_redelivery, data, lane, handoff_pin, "fingerprint")
        checks.check("redelivery", same_redelivery, data, lane, incoming, "bytes")
    payload = checked_json(incoming(data, lane, stage))
    status = "first delivery complete" if stage == "completion" else "authorized, queued; no candidate delivery"
    checks.check("comparison", check_value, payload, "comparison", "order-count")
    checks.check("candidate-status", check_value, payload, "candidate_status", status)
    checks.check("event-order", event_order, payload, stage)
    checks.check("chronology", event_times, payload)
    if stage == "completion":
        for identity in ("b1", "g1"):
            checks.check("retained-" + identity, retained_event, data, lane, identity)


def event(data, lane, stage, identity):
    return named_event(checked_json(incoming(data, lane, stage)), identity)


def named_event(payload, identity):
    events = field(payload, "events", list)
    matches = [e for e in events if isinstance(e, dict) and e.get("event_id") == identity]
    if not matches:
        raise MissingEvidence(f"missing event {identity}")
    if len(matches) != 1:
        raise ValueError(f"duplicate event {identity}")
    return matches[0]


def delivery_fields(identity):
    arm = DELIVERIES[identity]
    return {"event": "first delivery", "arm": arm, "attempt": 1, "file": f"{arm}-first.csv"}


def captured_csv(data, lane, stage, delivery, name):
    raw, declared = independent_inputs(
        csv=lambda: field(field(endpoint(data, lane, stage), "pricing_files", dict), name, str),
        sha256=lambda: sha_field(delivery, "sha256"))
    if fingerprint(raw) != declared:
        raise Disagreement("delivered CSV differs from the event's SHA-256")
    return raw


def csv_fingerprint(data, lane, stage, record, name):
    return fingerprint(captured_csv(data, lane, stage, record, name))


def delivery(data, lane, stage, identity, checks):
    record = event(data, lane, stage, identity)
    expected = delivery_fields(identity)
    for key, value in expected.items():
        checks.check(key, check_value, record, key, value)
    return checks.check("csv", csv_fingerprint, data, lane, stage, record, expected["file"])


def csv_rows(text, header):
    try:
        rows = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    except csv.Error as error:
        raise ValueError(str(error)) from error
    if not rows or rows[0] != header or any(len(row) != len(header) for row in rows[1:]):
        raise ValueError(f"malformed CSV with expected header {header}")
    if len(rows) < 2:
        raise MissingEvidence("no captured CSV data rows")
    return rows[1:]


def expected_count(data, criterion):
    orders = csv_rows(field(data, "orders_csv", str), ["id", "state"])
    if len({r[0] for r in orders}) != len(orders) or any(not r[0] or r[1] not in ("open", "closed") for r in orders):
        raise ValueError("invalid order identity or state")
    return len(orders) if criterion == "all-rows-v1" else sum(r[1] == "open" for r in orders)


def first_delivery(payload, target):
    record = named_event(payload, target)
    for key, value in delivery_fields(target).items():
        if field(record, key, type(value)) != value:
            raise MissingEvidence(f"{target} is not the registered first {DELIVERIES[target]} delivery")
    return record


def observed_count(data, lane, stage, payload, target):
    record = first_delivery(payload, target)
    delivered = csv_rows(captured_csv(data, lane, stage, record, record["file"]), ["open"])
    if len(delivered) != 1:
        raise ValueError("expected one delivered count")
    return int(delivered[0][0])


def recorded_count(record, key):
    value = field(record, key, int)
    if key == "expected" and value < 0:
        raise Disagreement("expected order count cannot be negative")
    return value


def grade_basis(payload, record, identity, key):
    target, criterion = GRADES[identity]
    if (field(payload, "comparison", str) != "order-count" or field(record, "event", str) != "grade"
            or field(record, "grader", str) != criterion):
        raise MissingEvidence(f"cannot attribute {identity}'s {key} count to order-count and {criterion}")
    if key == "observed":
        if field(record, "artifact_event", str) != target:
            raise MissingEvidence(f"{identity} does not grade {target}")
        return first_delivery(payload, target)


def registered_sample(data, lane, stage, identity, key):
    payload = checked_json(incoming(data, lane, stage))
    record = named_event(payload, identity)
    delivery = grade_basis(payload, record, identity, key)
    count = recorded_count(record, key)
    if delivery is None:
        return "orders", count
    # Two grades in this handoff can cite the same event without its pin.
    # Comparing with other checkpoints requires a shared delivery identity.
    if delivery.get("sha256") is None:
        return ("handoff", handoff_pin(data, lane, stage)), count
    return ("csv", sha_field(delivery, "sha256")), count


def shared_count(data, lanes, identities, key, subject):
    groups = {}
    evidence = Report()
    for lane in lanes:
        for stage in STAGES:
            for identity in identities:
                if stage != "completion" and identity != "g1":
                    continue
                label = f"{lane}/{stage}/{identity}"
                sample = evidence.check(label, registered_sample, data, lane, stage, identity, key)
                if sample is not None:
                    group, count = sample
                    groups.setdefault(group, {})[label] = count
    for counts in groups.values():
        if len(set(counts.values())) > 1:
            values = ", ".join(f"{label}={count}" for label, count in counts.items())
            raise Disagreement(f"different {key} counts for {subject}: {values}")
    evidence.require_pass()
    if len(groups) > 1:
        raise MissingEvidence(f"cannot link every observation of {subject} to the same CSV fingerprint")


def check_count(payload, record, identity, key, compute):
    _, declared, actual = independent_inputs(
        attribution=lambda: grade_basis(payload, record, identity, key),
        recorded=lambda: recorded_count(record, key), count=compute)
    if declared != actual:
        raise Disagreement(f"{key} differs from the registered value {actual!r}")


def recorded_verdict(record):
    value = field(record, "verdict", str)
    if value not in ("pass", "fail"):
        raise Disagreement(f"unknown recorded verdict {value!r}")
    return value


def count_verdict(expected, observed):
    return "pass" if expected == observed else "fail"


def check_recorded_verdict(record):
    declared, expected, observed = independent_inputs(
        verdict=lambda: recorded_verdict(record), expected=lambda: recorded_count(record, "expected"),
        observed=lambda: recorded_count(record, "observed"))
    if declared != count_verdict(expected, observed):
        raise Disagreement(f"recorded verdict {declared!r} contradicts recorded counts {expected} and {observed}")


def check_verdict(payload, record, identity, data, lane, stage):
    target, criterion = GRADES[identity]
    _, declared, expected, observed = independent_inputs(
        attribution=lambda: grade_basis(payload, record, identity, "observed"),
        verdict=lambda: recorded_verdict(record), expected=lambda: expected_count(data, criterion),
        observed=lambda: observed_count(data, lane, stage, payload, target))
    verdict = count_verdict(expected, observed)
    if declared != verdict:
        raise Disagreement(f"verdict differs from the registered value {verdict!r}")
    return f"{criterion} on {target}: {expected} expected, {observed} delivered, {verdict}"


def grade(data, lane, stage, identity, checks):
    payload = checked_json(incoming(data, lane, stage))
    record = named_event(payload, identity)
    target, criterion = GRADES[identity]
    for key, value in (("event", "grade"), ("artifact_event", target), ("grader", criterion)):
        checks.check(key, check_value, record, key, value)
    checks.check("expected", check_count, payload, record, identity, "expected",
                 lambda: expected_count(data, criterion))
    checks.check("observed", check_count, payload, record, identity, "observed",
                 lambda: observed_count(data, lane, stage, payload, target))
    checks.check("recorded-verdict", check_recorded_verdict, record)
    return checks.check("verdict", check_verdict, payload, record, identity, data, lane, stage)


def allowed_keys(row, key, allowed):
    unexpected = field(row, key, dict).keys() - set(allowed)
    if unexpected:
        raise Disagreement(f"unexpected {key}: {sorted(unexpected)}")


def check_files(data, lane, stage, checks):
    row = endpoint(data, lane, stage)
    arms = ("baseline", "candidate") if stage == "completion" else ("baseline",)
    checks.check("experiment-path", check_value, row, "experiment_paths", [PRIVATE[0]])
    checks.check("documents", allowed_keys, row, "documents", DOCUMENTS)
    checks.check("pricing-files", allowed_keys, row, "pricing_files", [f"{arm}-first.csv" for arm in arms])
    checks.check("prior-reads", allowed_keys, row, "prior_document_reads_before_file_update",
                 () if stage == "initial" else PRIVATE)


def replay(data, report):
    for lane in LANES:
        report.check(f"{lane}/stage-order", check_stages, data, lane, report)
        for index, stage in enumerate(STAGES):
            label = f"{lane}/{stage}/"
            report.group(label + "files", check_files, data, lane, stage)
            report.group(label + "handoff", sequence, data, lane, stage)
            for path in DOCUMENTS:
                report.check(label + "document/" + path, document_pin, data, lane, stage, path)
            if index:
                for path in PRIVATE:
                    report.check(label + "prior-read/" + path, prior_read, data, lane, stage, STAGES[index - 1], path)
                    report.check(label + "prior-identity/" + path, prior_identity, data, lane, stage, STAGES[index - 1], path)
            for identity in (DELIVERIES if stage == "completion" else ("b1",)):
                report.group(label + identity, delivery, data, lane, stage, identity)
            for identity in (GRADES if stage == "completion" else ("g1",)):
                report.group(label + identity, grade, data, lane, stage, identity)
    report.check("order-input", lambda: f"{expected_count(data, 'all-rows-v1')} orders have valid IDs and states")
    # The input orders are shared across lanes. Each lane has its own first
    # baseline delivery, whose one CSV value is observed by both graders.
    for criterion in dict.fromkeys(rule for _, rule in GRADES.values()):
        identities = [identity for identity, (_, rule) in GRADES.items() if rule == criterion]
        report.check("shared-expected/" + criterion, shared_count, data, LANES, identities,
                     "expected", f"the same orders and {criterion}")
    baseline_grades = [identity for identity, (target, _) in GRADES.items() if target == "b1"]
    for lane in LANES:
        report.check(f"{lane}/shared-observed/b1", shared_count, data, (lane,), baseline_grades,
                     "observed", f"{lane}'s first baseline delivery b1")


if __name__ == "__main__":
    raise SystemExit(replay_cli(Path(__file__).with_name("continued-handoffs.json"), replay, __doc__))
