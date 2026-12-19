"""Check literal evidence, exclusions and deterministic bounds using synthetic notes."""

import unittest
from unittest.mock import patch

import concepts
from concepts import candidates


def notation_notes():
    # No glossary. Each pair of names is attested in two different contexts.
    filler = "the a " * 200 + "\n"
    return {name + ".md": filler + text for name, text in {
        "a": "Inspect `--drain` before queue evacuation starts.",
        "b": "Estimate the cost of queue evacuation.",
        "c": "Delay `--drain` evacuation on weekends.",
        "d": "Protect queues during `--drain` evacuation.",
    }.items()}


class Concepts(unittest.TestCase):
    def test_notation_needs_two_forms_with_reciprocal_context(self):
        files = notation_notes()
        result = candidates(files, linked=[("d.md", "c.md")])
        self.assertEqual(len(result["pairs"]), 5)
        self.assertEqual(result, candidates(dict(reversed(list(files.items()))), linked=[("c.md", "d.md")]))
        pair = next(r for r in result["pairs"] if (r["left"], r["right"]) == ("b.md", "c.md"))
        cue = pair["matches"][0]
        self.assertEqual((cue["via"], cue["term"]), ("notation", "queue evacuation"))
        self.assertEqual(cue["sources"], sorted(files))
        self.assertEqual([(s["path"], s["line"]) for s in cue["support"]], [("a.md", 2), ("d.md", 2)])
        for s in cue["support"]:
            self.assertEqual(s["text"], files[s["path"]].splitlines()[s["line"] - 1])
        self.assertIn("`--drain` evacuation", cue["right_text"])
        self.assertIn("queue evacuation", cue["left_text"])

    def test_notation_does_not_infer_from_a_single_hint_or_hidden_text(self):
        for replacement in ["", "[queue](where)", "![queue](url)", "<!--queue-->", "`queue`"]:
            with self.subTest(replacement=replacement):
                files = notation_notes()
                files["d.md"] = files["d.md"].replace("queues", replacement)
                self.assertFalse(candidates(files)["pairs"])
        for replacement in ["", "[`--drain`](where)", "![`--drain`](url)", "<!--`--drain`-->",
                            "``--drain``", "\\`--drain`", "`--Drain`", "`--drain` " + "the " * 68]:
            with self.subTest(replacement=replacement):
                files = notation_notes()
                files["a.md"] = files["a.md"].replace("`--drain`", replacement)
                self.assertFalse(candidates(files)["pairs"])

    def test_dropped_duplicate_or_ambiguous_spellings_do_not_bridge_notes(self):
        files = notation_notes()
        for extra in ({"a.md": files["b.md"]}, {"c.md": files["d.md"]},
                      {"c.md": ""}, {"b.md": ""}):
            self.assertFalse(candidates({**files, **extra})["pairs"])
        files.update({
            "e.md": "Enable `--flush` for queue evacuation.",
            "f.md": "Keep queues available during `--flush` evacuation.",
            "g.md": "Block `--flush` evacuation while busy."
        })
        self.assertFalse(any(m["via"] == "notation" for p in candidates(files)["pairs"] for m in p["matches"]))

    def test_declared_terms_and_budgets_take_precedence_over_notation(self):
        files = notation_notes()
        result = candidates(files, aliases={"emergency": ["queue evacuation", "`--drain` evacuation"]})
        self.assertEqual(len(result["pairs"]), 6)
        self.assertTrue(all(p["matches"][0]["via"] == "alias" for p in result["pairs"]))
        with patch.object(concepts, "MAX_NOTATIONS", 0):
            limited = candidates(files)
            self.assertFalse(limited["pairs"])
            self.assertTrue(any("Skipped spelling" in w for w in limited["warnings"]))
        with patch.object(concepts, "MAX_EXPANSIONS", 1):
            self.assertEqual(len(candidates(files)["pairs"]), 1)

    def test_masked_copies_and_multi_delimited_code_are_not_independent_prose(self):
        files = notation_notes()
        files["d.md"] = files["d.md"].replace("queues", "``queue``")
        self.assertFalse(candidates(files)["pairs"])
        files = notation_notes()
        files["c.md"] = files["d.md"] + ' [text](https://example.invalid "alt")'
        files["d.md"] += " [text](https://example.invalid 'alt')"
        self.assertFalse(candidates(files)["pairs"])

    def test_a_dropped_competing_spelling_cannot_revive_a_link(self):
        files = notation_notes()
        files["a.md"] = files["a.md"].replace("`--drain`", "`--drain` or `--flush`")
        def active():
            return any((p["left"], p["right"]) == ("b.md", "c.md") for p in candidates(files)["pairs"])

        self.assertTrue(active())
        files["e.md"] = "Protect queues during `--flush` evacuation."
        files["f.md"] = "Delay `--flush` evacuation on holidays."
        self.assertFalse(active())
        files["g.md"] = "Measure `--flush` evacuation for a minute."
        files["h.md"] = "Repeat `--flush` evacuation after lunch."
        self.assertFalse(active())

    def test_named_example_requires_an_independent_explanation_on_both_sides(self):
        filler = "the a " * 200 + "\n"
        row = "| `cacheExpiry` | ok | `store[1].evict();` |"
        notes = {"a": filler + row + "\nExpire an idle token with `store[1].evict()` after hours.",
                 "b": filler + row.replace("evict", "Evict") + "\nCall `items[1].Evict()` after a missed heartbeat.",
                 "c": filler + row + "\n| `store[1].evict()` | ok | `store[1].evict()` |",
                 "d": filler + row + "\nA prose explanation for another index `store[0].evict()`.",
                 "e": filler + row + "\nAn example inside a link [`store[1].evict()`](sample.md).",
                 "f": filler + row + "\nA change to a different method `store[1].replace()`."}
        result = candidates(notes)
        pair, = result["pairs"]
        self.assertEqual((pair["left"], pair["right"]), ("a", "b"))
        match = pair["matches"][0]
        self.assertEqual((match["via"], match["left"], match["right"]), ("example", 3, 3))
        self.assertEqual([s["line"] for s in match["support"]], [2, 2])
        self.assertIn("store[1].Evict()", match["support"][1]["text"])
        self.assertIn("items[1].Evict()", match["right_text"])
        self.assertFalse(candidates(notes, linked=[("b", "a")])["pairs"])

    def test_example_matching_keeps_the_name_state_and_scope(self):
        row = "| `loadKeys` | pending | `client.keys()` |"
        body = "\nWait for `client.keys()` to finish before shutdown."
        a = row + body
        b = row.replace("pending", "failed") + "\nCall `client.keys()` even when indexing fails."
        def worked(first, second):
            r = candidates({"a": first, "b": second})
            return [m for p in r["pairs"] for m in p["matches"] if m["via"] == "example"]

        match, = worked(a, b)
        self.assertIn("failed", match["support"][1]["text"])
        self.assertFalse(worked(a, a))
        self.assertFalse(worked(a, a + " <!-- editorial note -->"))
        self.assertFalse(worked(a, a.replace("for ", "for <!-- note --> ")))
        self.assertFalse(worked(a, b.replace("loadKeys", "listKeys")))
        self.assertFalse(worked(a, b.replace("client", "cache")))
        self.assertFalse(worked(a, b.split("\n")[0]))
        self.assertFalse(worked(a, b + "\n" + row.replace("loadKeys", "listKeys")))

    def test_verification_words_alone_do_not_identify_a_shared_task(self):
        filler = ("the a " * 345 + "\n") * 3
        a = filler + "Focused checks passed.\nTests passed with BROWSER_PATH.\nFocused checks repeated."
        b = filler + "Focused checks passed.\nRun with BROWSER_PATH.\nMore focused checks passed."
        self.assertFalse(candidates({"a": a, "b": b})["pairs"])
        note = "\nVerify a shared retry threshold with RetryGate."
        self.assertEqual(len(candidates({"a": a + note, "b": b + note})["pairs"]), 1)

    def test_citation_requires_a_unique_address_and_never_pairs_two_referrers(self):
        files = {"policy.md": "# ADR 0002 — Limits\nReset after an hour.",
                 "a.md": "See ADR 0002.", "b.md": "Never follow ADR 0002 for guests.",
                 "hidden.md": "<!-- ADR 0002 -->\n[details](<ADR 0002>)\n[ADR 0002](notes.md)\n```\nADR 0002\n```",
                 "other.md": "Use ADR 00021 or ADR 0002a."}
        result = candidates(files)
        self.assertEqual({(p["left"], p["right"]) for p in result["pairs"]},
                         {("a.md", "policy.md"), ("b.md", "policy.md")})
        for pair in result["pairs"]:
            match, = pair["matches"]
            self.assertEqual((match["term"], match["via"], match["right"]), ("ADR 0002", "citation", 1))
            self.assertEqual(match["right_text"], files["policy.md"].splitlines()[0])
        self.assertEqual(len(candidates(files, [("policy.md", "a.md")])["pairs"]), 1)
        self.assertEqual(len(candidates(files, aliases={"unrelated": ["ADR 0002"]},
                                        linked=[("a.md", "b.md")])["pairs"]), 2)
        for title in ("# ADR 0002: Another project", "# **ADR 0002**: Another project",
                      "ADR 0002: Another project\n==="):
            self.assertFalse(candidates({**files, "conflict.md": title})["pairs"])

    def test_numbered_heading_preserves_markup_without_joining_digits(self):
        for raw in ("# ADR-03`1: Limits", "# ADR-03``1``: Limits", "# ADR-03<!--x-->1: Limits"):
            docs = {"a": raw, "b": "See ADR-031."}
            self.assertFalse(candidates(docs)["pairs"])
        for raw in ("# `ADR-031`: Limits", "# **ADR-031**: Limits", "`ADR-031`: Limits\n==="):
            pair, = candidates({"a": raw, "b": "See ADR-031."})["pairs"]
            match, = pair["matches"]
            self.assertEqual(match["term"], "ADR-031")
            self.assertEqual(match["left_text"], raw.splitlines()[0])

    def test_reference_image_alt_text_is_not_a_citation(self):
        files = {"a": "# ADR 0123: Limits", "b": "![ADR 0123][diagram]\n\n[diagram]: file.png"}
        self.assertFalse(candidates(files)["pairs"])

    def test_common_numbered_reference_still_requires_a_single_matching_title(self):
        files = {str(i): "See RFC 1234." for i in range(5)}
        self.assertFalse(candidates(files)["pairs"])
        files["target"] = "# RFC 1234"
        pairs = candidates(files)["pairs"]
        self.assertEqual({(p["left"], p["right"]) for p in pairs}, {(str(i), "target") for i in range(5)})
        files["duplicate"] = "# RFC 1234"
        self.assertFalse(candidates(files)["pairs"])

    def test_long_notes_need_independent_passages_except_for_explicit_evidence(self):
        files = {"a.md": "Review the annual report on renewal.\n" + "the a " * 165,
                 "b.md": "Include an annual report on renewal.\n" + "the b " * 165}
        result = candidates(files)
        self.assertFalse(result["pairs"])
        self.assertEqual(len(result["overlaps"]), 1)
        self.assertEqual(len(candidates(files, aliases={"renewal": []})["pairs"]), 1)
        files["a.md"] += "\nDo we satisfy the renewal clause?\nCheck the annual report."
        files["b.md"] += "\nThe renewal clause has exceptions.\nRead the renewal clause."
        pair, = candidates(files)["pairs"]
        first, second = pair["matches"][:2]
        for key in ("left", "right"):
            self.assertNotEqual(first[key], second[key])
        self.assertEqual(first["left_again"], 4)
        self.assertEqual(second["right_again"], 4)

    def test_crossing_lines_can_corroborate_when_the_first_match_cannot(self):
        files = {"a": "Use alpha_id and beta_id.\nSet gamma_id.\n" + "the a " * 150,
                 "b": "Use alpha_id and gamma_id.\nRead beta_id.\n" + "the b " * 150}
        pair, = candidates(files)["pairs"]
        self.assertEqual([m["term"] for m in pair["matches"]], ["alpha_id", "beta_id", "gamma_id"])

    def test_substantial_notes_require_local_context_and_count_each_passage_once(self):
        filler = ("the a " * 350 + "\n") * 4
        files = {"a": "List one_key.\nList two_key.\n" + filler,
                 "b": "Archive one_key.\nArchive two_key.\n" + filler}
        self.assertEqual(len(candidates(files)["overlaps"]), 1)
        for name in files:
            files[name] += "A retry window controls entry and maximum delay.\n"
        self.assertEqual(len(candidates(files)["overlaps"]), 1)
        for name in files:
            files[name] += "An expired window suppresses further retries."
        pair, = candidates(files)["pairs"]
        self.assertEqual({m["left"] for m in pair["matches"][:2]}, {7, 8})
        self.assertEqual({m["right"] for m in pair["matches"][:2]}, {7, 8})

    def test_independent_api_entries_survive_a_change_of_vocabulary(self):
        filler = ("the a " * 350 + "\n") * 5
        source = "parse_order(payload)\nwrite_order(id)\n" + filler
        note = "Use `parse_order` when reading requests.\nCommit through `write_order`."
        pair, = candidates({"a": source, "b": note + "\n" + filler})["pairs"]
        self.assertEqual([m["term"] for m in pair["matches"]], ["parse_order", "write_order"])
        for weak in (note.replace("\n", " "), note.replace("`", ""), note.splitlines()[0]):
            self.assertFalse(candidates({"a": source, "b": weak + "\n" + filler})["pairs"])

    def test_incidental_terms_do_not_displace_the_actual_review_evidence(self):
        files = {"a.md": "CLI\nAST\nUTF-8\nJDK\nSARIF\nUse refund window.",
                 "b.md": "CLI\nAST\nUTF-8\nJDK\nSARIF\nCheck the refund window.",
                 "c.md": "AST\nCLI\nJDK"}
        result = candidates(files)
        pair, = result["pairs"]
        self.assertEqual(pair["matches"][0]["term"], "refund window")
        self.assertEqual(len(pair["matches"]), 4)
        self.assertEqual(len(result["overlaps"]), 2)
        witnesses = candidates({"one": "ABC and DEF", "two": "DEF and ABC"})
        self.assertEqual(len(witnesses["pairs"]), 1)

    def test_context_limit_keeps_independent_support_and_every_required_location(self):
        filler = ("the a " * 350 + "\n") * 8
        lines = ["marble cedar crystal", "bronze willow copper", "silver birch cobalt", "amber maple quartz"]
        tail = "\nalpha_id()\nbeta_id()\n" + filler
        files = {"a": "; ".join(lines) + tail, "b": ".\n".join(lines) + tail}
        pair, = candidates(files)["pairs"]
        self.assertEqual(len(pair["matches"]), 4)
        self.assertTrue({"alpha_id", "beta_id"} <= {m["term"] for m in pair["matches"]})
        locations = {(m["left"], m["right"]) for m in pair["matches"] + pair["context_lines"]}
        self.assertEqual(locations, {(1, 1), (1, 2), (1, 3), (1, 4), (2, 5), (3, 6)})

    def test_identifier_and_evidence_lines_use_the_original_paths_and_case(self):
        result = candidates({
            "b/pay.md": "Send the request to ledger.recordDebit().",
            "a/pay.md": "# Ledger\r\n\r\nUse `ledger.recordDebit`.",
            "c/pay.md": "Never call ledger.recorddebit().",
        })
        self.assertEqual(result["pairs"], [dict(
            left="a/pay.md", right="b/pay.md", matches=[dict(
                term="ledger.recordDebit", via="identifier", left=3, right=1,
                left_text="Use `ledger.recordDebit`.", right_text="Send the request to ledger.recordDebit().")])])

    def test_shared_template_macros_are_not_technical_evidence(self):
        for form in ['{{ NOTE_STATUS("item") }}', '{# {{ NOTE_STATUS("item") }} #}', '{% NOTE_STATUS %}']:
            docs = {"a": form + "\nChoose colors.", "b": form.replace("item", "other") + "\nAdd entries."}
            self.assertFalse(candidates(docs)["pairs"])
        # Preserve prose between separate inline template expressions.
        sentence = "{{name}} asks for installment rates at {{bank}}"
        self.assertTrue(candidates({"a": sentence, "b": "Check installment rates."})["pairs"])

    def test_different_samples_weaken_one_incidental_phrase(self):
        texts = {"a": "Use feature detection for `socket.open()`.",
                 "b": "Check `timer.once()` with feature detection."}
        result = candidates(texts)
        self.assertFalse(result["pairs"])
        self.assertEqual(result["overlaps"][0]["matches"][0]["term"], "feature detection")
        self.assertTrue(candidates(texts, aliases={"feature detection": []})["pairs"])

    def test_option_names_need_two_separate_explicit_sources_on_each_side(self):
        filler = "the a " * 240 + "\n"
        a = filler + "Prefer `inline-size`.\nTry `block-size`."
        b = filler + "Set `block-size` here.\nDetermine `inline-size`."
        self.assertTrue(candidates({"a": a, "b": b})["pairs"])
        for bad in [b.replace("here.\n", "there. "), b.replace("`inline-size`", "inline-size"),
                    b.replace("`block-size`", "``block-size``"), b.replace("`block-size`", "[`block-size`](x)")]:
            self.assertFalse(candidates({"a": a, "b": bad})["pairs"])

    def test_configuration_evidence_matches_both_field_and_value_plus_independent_prose(self):
        filler = "the a " * 180 + "\n"
        a = filler + "Use `position: anchor-center`.\nThis solves placement drift."
        b = filler + "Measure placement drift.\nTest `supports('position: anchor-center')`."
        pair, = candidates({"a": a, "b": b})["pairs"]
        self.assertEqual({m["term"] for m in pair["matches"][:2]}, {"anchor-center", "placement drift"})
        for bad in [b.replace("position:", "alignment:"), b.replace("anchor-center", "anchor-bottom"),
                    b.replace("drift.\n", "drift. "), b.replace("placement", "temperature")]:
            self.assertFalse(candidates({"a": a, "b": bad})["pairs"])

    def test_disconnected_boilerplate_and_recurring_nouns_cannot_combine(self):
        filler = ("the a " * 360 + "\n") * 2
        common = "Shared visual parameter contract.\n"
        a = filler + common + "Inspect desktop placement.\nGroup desktop placement.\nReview visual identity."
        b = filler + common + "Test desktop placement.\nValidate visual identity.\nRetain visual identity."
        self.assertFalse(candidates({"a": a, "b": b})["pairs"])
        self.assertTrue(candidates({"a": a + "\nShared visual parameter settings.", "b": b})["pairs"])

    def test_two_specific_phrases_require_different_explanations_on_separate_lines(self):
        filler = ("the a " * 360 + "\n") * 2
        first, second = "chilled cargo inspection", "warehouse delivery window"
        a = filler + "Ask about cold storage.\nRepeat cold storage.\nMeet the pickup team.\n"
        b = filler + "Arrange cold storage.\nCall the pickup team.\nJoin the pickup team.\n"
        guide = a + f"Schedule {first} before departure.\nBook a {second} nearby."
        rule = f"Reject a late {first}.\nExtend the {second} tomorrow."
        candidate, = candidates({"a": guide, "b": b + rule})["pairs"]
        self.assertEqual(len({m["left"] for m in candidate["matches"][:2]}), 2)
        self.assertEqual(len({m["right"] for m in candidate["matches"][:2]}), 2)
        for weaker in (rule.replace("\n", " "), rule.replace("delivery", "dispatch"),
                       rule.replace("Extend the", "Book a").replace("tomorrow", "nearby"),
                       rule.replace("cargo", "cargo [see](link)")):
            with self.subTest(weaker=weaker):
                self.assertFalse(candidates({"a": guide, "b": b + weaker})["pairs"])

    def test_dotted_initials_in_prose_do_not_supply_symbols(self):
        for token in ["e.g.", "i.e.", "U.S.", "U.S.A."]:
            files = {"a": f"Shipping, {token} bikes.", "b": f"Reviews ({token} hotels)."}
            self.assertEqual(candidates(files)["pairs"], [])
        for token in ["`x.y`.", "x.y()", "ledger.id."]:
            self.assertTrue(candidates({"a": f"Shipping uses {token}", "b": f"Call {token}"})["pairs"])

    def test_one_incidental_phrase_is_weak_against_a_long_guide(self):
        short = "Try a reverse proxy."
        guide = "Trace requests to the reverse proxy.\n" + "the a " * 150
        for a, b in [("a", "b"), ("b", "a")]:
            files = {a: short, b: guide}
            result = candidates(files)
            self.assertEqual(result["pairs"], [])
            self.assertEqual(result["overlaps"][0]["matches"][0]["term"], "reverse proxy")
            files[b] += "\nRestart the reverse proxy."
            match = candidates(files)["pairs"][0]["matches"][0]
            self.assertEqual(match["right_again" if b == "b" else "left_again"], 3)
            files[b] = guide.replace("reverse proxy", "load balancer") + "\nCall ledger.write()."
            files[a] = "Inspect ledger.write()."
            self.assertTrue(candidates(files)["pairs"])

    def test_shared_prose_phrase_and_long_term(self):
        result = candidates({"a.md": "Retry budget controls backpressure.",
                             "b.md": "Measure backpressure before reducing the retry budget."})
        pair, = result["pairs"]
        self.assertEqual({(m["via"], m["term"]) for m in pair["matches"]},
                         {("term", "retry budget"), ("term", "backpressure")})
        self.assertEqual(pair["matches"][0]["term"], "retry budget")

    def test_uppercase_prose_and_source_tabs(self):
        files = {"a.md": "Renew the SESSION TOKEN.", "b.md": "The session\ttoken expires."}
        match = candidates(files)["pairs"][0]["matches"][0]
        self.assertEqual(match["term"], "session token")
        self.assertEqual(match["right_text"], "The session token expires.")

    def test_literal_aliases_match_phrases_and_korean_particles(self):
        aliases = {"Retry allowance": ["재시도 예산", "attempt cap", "retry.budget"], "retry": []}
        files = {"a.md": "The RETRY  allowance is optional.", "b.md": "재시도 예산은 공유하지 않는다.",
                 "c.md": "Use an attempt cap.", "d.md": "재시도 예산액이 바뀐다.", "e.md": "retryXbudget"}
        result = candidates(files, aliases=aliases)
        self.assertEqual({(p["left"], p["right"]) for p in result["pairs"]},
                         {("a.md", "b.md"), ("a.md", "c.md"), ("b.md", "c.md")})
        for pair in result["pairs"]:
            match, = pair["matches"]
            self.assertEqual((match["via"], match["term"]), ("alias", "Retry allowance"))
            self.assertEqual(match["left_text"], files[pair["left"]])
            self.assertEqual(match["right_text"], files[pair["right"]])
        self.assertEqual(result, candidates(files, aliases=dict(reversed(list(aliases.items())))))

    def test_supplied_glossary_survives_template_frequency_and_a_full_index(self):
        files = {"a": "NoiseAlpha NoiseBeta", "b": "Dispatch policy", "c": "Dispatch policy",
                 "d": "Use `send()` rules", "e": "Check `send()` rules"}
        files = {path: text + "\n" + "the a " * 140 for path, text in files.items()}
        self.assertFalse(candidates(files)["pairs"])
        with patch.object(concepts, "MAX_TERMS", 2):
            result = candidates(files, [("e", "d")], aliases={"dispatch policy": ["`send()` rules"]})
        self.assertEqual(len(result["pairs"]), 5)
        for pair in result["pairs"]:
            self.assertNotEqual((pair["left"], pair["right"]), ("d", "e"))
            self.assertEqual(pair["matches"][0]["via"], "alias")
        self.assertTrue(any("Index limited" in note for note in result["warnings"]))

    def test_overbroad_glossary_reports_the_limit_instead_of_sampling_a_prefix(self):
        aliases = {"dispatch": []}
        files = {str(i): "Dispatch" for i in range(20)}
        self.assertEqual(len(candidates(files, aliases=aliases)["pairs"]), 190)
        result = candidates({**files, "z": "Dispatch"}, aliases=aliases)
        self.assertFalse(result["pairs"])
        self.assertTrue(any("20 documents" in note for note in result["warnings"]))

    def test_invalid_or_ambiguous_aliases_fail_before_matching(self):
        for aliases in ([], {"a": "bad"}, {"a": [1]}, {"": []}, {"a": ["invalid\nvalue"]},
                        {"a": ["one"], "b": ["ONE"]}, {"a": ["long" * 21]}, {"a": ["x"] * 256}):
            with self.subTest(aliases=aliases), self.assertRaises(ValueError):
                candidates({}, aliases=aliases)

    def test_existing_links_in_either_direction_are_excluded(self):
        files = dict.fromkeys(["a.md", "b.md", "c.md"], "Inspect `retry_limit`.")
        linked = iter([("a.md", "b.md"), ("c.md", "a.md"), ("b.md", "b.md")])
        pair, = candidates(files, linked)["pairs"]
        self.assertEqual((pair["left"], pair["right"]), ("b.md", "c.md"))

    def test_same_name_can_have_conflicting_definitions(self):
        result = candidates({
            "database.md": "Inspect `LeaseKey`.\n`LeaseKey` means a row lock.",
            "housing.md": "Ask for LeaseKey.\nLeaseKey is a physical door key.",
        })
        pair, = result["pairs"]
        match, = pair["matches"]
        self.assertEqual((match["left"], match["right"]), (2, 2))
        self.assertIn("row lock", match["left_text"])
        self.assertIn("physical door key", match["right_text"])
        self.assertTrue(any("Identical names" in warning for warning in result["warnings"]))
        self.assertNotIn("status", pair)

    def test_negation_and_warning_take_priority_over_earlier_mentions(self):
        result = candidates({"a.md": "Inspect RetryGate.\nRetryGate is a latch.\nDo not use RetryGate.",
                             "b.md": "Call RetryGate.\nWarning: enable RetryGate only if paused."})
        match = result["pairs"][0]["matches"][0]
        self.assertEqual((match["left"], match["right"]), (3, 2))
        self.assertEqual(match["left_text"], "Do not use RetryGate.")
        self.assertEqual(match["right_text"], "Warning: enable RetryGate only if paused.")

    def test_markup_example_code_and_headings_do_not_create_candidates(self):
        hidden = """---
tags: LedgerSync
---
# `LedgerSync`
LedgerSync
==========
```py
LedgerSync()
```
~~~md
LedgerSync
~~~
    LedgerSync()
<!--
LedgerSync
-->
[note](LedgerSync.md)
[[LedgerSync]]
![chart](LedgerSync)
[ref]: LedgerSync
https://example.org/LedgerSync
Ledger<!-- hidden -->Sync
"""
        result = candidates({"a.md": "Call LedgerSync.", "b.md": hidden}, aliases={"LedgerSync": []})
        self.assertEqual(result["pairs"], [])

    def test_common_prose_numbers_and_substrings_do_not_join_notes(self):
        files = {"a.md": "See the documentation for the API. Order 12345.\nUse the gate. Additional details.",
                 "b.md": "Read the documentation for the API. Page 12345.\nOpen the gateway. Additional notes."}
        self.assertEqual(candidates(files, aliases={"gate": []})["pairs"], [])

    def test_comments_do_not_leak_or_join_their_neighbors(self):
        files = {"a.md": "HiddenName and retry budget",
                 "b.md": "   <!--\nHiddenName\n-->\nretry<!--comment-->budget"}
        self.assertEqual(candidates(files, aliases={"retry budget": []})["pairs"], [])

    def test_a_phrase_must_fit_in_the_excerpt(self):
        files = {"a.md": "Retry budget", "b.md": "Retry" + " " * 300 + "budget"}
        self.assertEqual(candidates(files, aliases={"retry budget": []})["pairs"], [])
        self.assertEqual(candidates(files)["pairs"], [])

    def test_long_heading_does_not_reach_the_inline_span_scanner(self):
        files = {"a.md": "# " + "`" * 10000 + "\nCall RetryGate.", "b.md": "Inspect RetryGate."}
        self.assertEqual(candidates(files)["pairs"][0]["matches"][0]["left"], 2)

    def test_large_common_posting_list_is_dropped_without_hiding_a_rare_pair(self):
        files = {f"{i}.md": "Use SharedName." for i in range(2000)}
        files["a.md"] = "Use SharedName. See rare_key."
        files["b.md"] = "Inspect rare_key and SharedName."
        result = candidates(files)
        pair, = result["pairs"]
        self.assertEqual((pair["left"], pair["right"]), ("a.md", "b.md"))
        self.assertTrue(any("high-frequency" in message for message in result["warnings"]))

    def test_excerpts_keep_the_matching_literal_and_limits_are_visible(self):
        result = candidates({"a.md": "x" * 500 + " do not use `rare_signal`.\n" + "x" * 4097,
                             "b.md": "Record rare_signal."})
        match = result["pairs"][0]["matches"][0]
        self.assertLessEqual(len(match["left_text"]), concepts.MAX_EXCERPT)
        self.assertIn("do not use `rare_signal`", match["left_text"])
        self.assertTrue(any("4096" in message for message in result["warnings"]))

    def test_output_is_bounded_and_deterministic(self):
        files = {f"{i:03}-{side}.md": " ".join(f"sample_{i}_{j}" for j in range(6))
                 for i in range(201) for side in ("a", "b")}
        files.update({"z1.md": "admission cap", "z2.md": "진입 한도"})
        aliases = {"admission cap": ["진입 한도"]}
        result = candidates(files, aliases=aliases)
        self.assertEqual(result, candidates(dict(reversed(list(files.items()))), aliases=aliases))
        self.assertEqual(len(result["pairs"]), 200)
        self.assertEqual(result["pairs"][0]["matches"][0]["via"], "alias")
        self.assertEqual(len(result["pairs"][1]["matches"]), 4)
        self.assertTrue(any("200 of 202" in message for message in result["warnings"]))
        self.assertTrue(any("4 evidence" in message for message in result["warnings"]))
        self.assertTrue(all(len(message.splitlines()) == 1 for message in result["warnings"]))

    def test_budget_exhaustion_is_reported(self):
        files = dict.fromkeys(["a.md", "b.md", "c.md"], "SignalA SignalB SignalC")
        with patch.object(concepts, "MAX_TERMS", 2), patch.object(concepts, "MAX_EXPANSIONS", 1):
            result = candidates(files)
        self.assertEqual(len(result["pairs"]), 1)
        self.assertTrue(any("Index limited" in message for message in result["warnings"]))
        self.assertTrue(any("Coverage is partial" in message for message in result["warnings"]))


if __name__ == "__main__":
    unittest.main()
