"""Check the behavior of the three fixed review inputs, including known faults."""

import unittest

import revised
from inputs import baseline, candidate


SNAPSHOTS = (baseline, candidate, revised)


def alert(stream="s", event="a", title="OK", release=10):
    return dict(stream=stream, event=event, title=title, release=release)


def observe(snapshot, alerts, *, fail_first=False):
    attempts = []
    deliveries = []

    def send(item):
        key = (item["stream"], item["event"])
        attempts.append(key)
        if fail_first and len(attempts) == 1:
            raise OSError("offline")
        deliveries.append(key)

    rows = snapshot.submit(alerts, 10, send)
    return attempts, deliveries, rows


class DispatchEvidence(unittest.TestCase):
    def test_release_boundary_and_order(self):
        items = [alert(release=11), alert(), alert("t", "b", release=9)]
        keys = [("s", "a"), ("t", "b")]
        for snapshot in SNAPSHOTS:
            with self.subTest(snapshot=snapshot.__name__):
                self.assertEqual(snapshot.preview(items, 10), ["a", "b"])
                self.assertEqual(observe(snapshot, items), (keys, keys, [("sent", "OK")] * 2))

    def test_successful_repeat_and_submission_lifetime(self):
        items = [alert(), alert()]
        for snapshot in SNAPSHOTS:
            with self.subTest(snapshot=snapshot.__name__):
                self.assertEqual(snapshot.preview(items, 10), ["a", "a"])
                count = 2 if snapshot is baseline else 1
                keys = [("s", "a")] * count
                for _ in range(2):
                    self.assertEqual(observe(snapshot, items), (keys, keys, [("sent", "OK")] * count))

    def test_distinct_pairs(self):
        items = [alert(), alert(event="b"), alert(stream="t")]
        for snapshot in SNAPSHOTS:
            with self.subTest(snapshot=snapshot.__name__):
                keys = [("s", "a"), ("t", "a")]
                if snapshot is not candidate:
                    keys.insert(1, ("s", "b"))
                self.assertEqual(observe(snapshot, items), (keys, keys, [("sent", "OK")] * len(keys)))

    def test_failed_attempt_then_another_stream_then_retry(self):
        items = [alert(), alert("t", "b"), alert()]
        first, other = ("s", "a"), ("t", "b")
        rows = [("error", "offline"), ("sent", "OK")]
        self.assertEqual(
            observe(baseline, items, fail_first=True),
            ([first, other, first], [other, first], rows + [("sent", "OK")]),
        )
        for snapshot in (candidate, revised):
            with self.subTest(snapshot=snapshot.__name__):
                self.assertEqual(observe(snapshot, items, fail_first=True), ([first, other], [other], rows))

    def test_failure_then_distinct_event_then_two_repeats(self):
        first = alert(title="Mixed")
        items = [first, alert(event="b", title=""), first, first]
        a, b = ("s", "a"), ("s", "b")
        error = ("error", "offline")
        sent = ("sent", "Mixed")
        empty = ("sent", "")
        self.assertEqual(
            observe(baseline, items, fail_first=True),
            ([a, b, a, a], [b, a, a], [error, empty, sent, sent]),
        )
        self.assertEqual(observe(candidate, items, fail_first=True), ([a], [], [error]))
        self.assertEqual(
            observe(revised, items, fail_first=True),
            ([a, b], [b], [error, empty]),
        )

    def test_receipt_case(self):
        for snapshot in SNAPSHOTS:
            with self.subTest(snapshot=snapshot.__name__):
                expected = "MIXED" if snapshot is candidate else "Mixed"
                self.assertEqual(observe(snapshot, [alert(title="Mixed")])[2], [("sent", expected)])

    def test_preexisting_missing_fallback(self):
        for snapshot in SNAPSHOTS:
            with self.subTest(snapshot=snapshot.__name__):
                self.assertEqual(observe(snapshot, [alert(title="")])[2], [("sent", "")])


if __name__ == "__main__":
    unittest.main()
