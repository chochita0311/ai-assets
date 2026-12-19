# Scoped analysis

Use the smallest source that can answer the question. A supplied [model or table](records.md) can go straight to a requested view. A diagram recommendation can end at advice or `--review-only`. Trigger the following collectors only for a question that needs them. For a survey of explicit document links, module imports, SQL keys or an exported session, see [the basic collectors](inputs-and-outputs.md#choose-the-input).

[Outputs and examples](#inspect-before-drawing) · [Calls and changes](#static-code-and-change-impact) · [Document evidence](#meaning-across-documents) · [Compare suggestions](#compare-automatic-suggestions) · [Cross-source and quantitative questions](#cross-source-and-quantitative-questions)

## Inspect before drawing

Run from the skill directory. Replace the sample paths and IDs. Choose a new private [output directory](../SKILL.md#make-and-deliver) for each run, outside the input tree or in a subtree excluded from the scan.

```sh
python3 -B scripts/atlas.py calls /path/to/src --language python --analysis-only --out /path/to/definitions
python3 -B scripts/atlas.py calls /path/to/src --language python --impact 'orders.py::submit' --out /path/to/callers
python3 -B scripts/atlas.py changes /path/to/after --before /path/to/before --analysis-only --out /path/to/compare
python3 -B scripts/atlas.py /path/to/compare/graph.json --layout delta --out /path/to/difference
python3 -B scripts/atlas.py concepts /path/to/notes --analysis-only --out /path/to/topics
python3 -B scripts/atlas.py cross /path/to/project --session-export /path/to/focus.json --analysis-only --out /path/to/mixed
```

For a small, reproducible check try the synthetic [checkout source](../assets/examples/analysis/after/orders.py), [prior revision](../assets/examples/analysis/before/orders.py), [candidate explanations](../assets/examples/analysis/suggestions.json), [session](../assets/examples/analysis/session.json) and [explicit bridge](../assets/examples/analysis/bridges.json).

```sh
python3 -B scripts/atlas.py calls assets/examples/analysis/after --impact 'orders.py::lookup' --analysis-only --out /path/to/retry-callers
python3 -B scripts/atlas.py changes assets/examples/analysis/after --before assets/examples/analysis/before --out /path/to/retry-change
python3 -B scripts/atlas.py cross assets/examples/analysis/after --suggestions assets/examples/analysis/suggestions.json --session-export assets/examples/analysis/session.json --bridges assets/examples/analysis/bridges.json --out /path/to/retry-map
```

The lookup has one direct caller, `submit`, and an indirect caller, `checkout`. The earlier revision had no lookup. Compare the [checkout rule](../assets/examples/analysis/after/checkout.md) with [retry behavior](../assets/examples/analysis/after/retry.md) and the [capacity note](../assets/examples/analysis/after/capacity.md). Only sequential reuse has support. There is no evidence of concurrent safety.

- `--analysis-only` writes `analysis.json` and a reusable `graph.json` for a nonempty model. A study with no indexed definitions or changes can return the report alone. Check coverage before concluding that nothing exists. No Node.js process or layout computation is needed. With neither output flag, these four collectors also build a reader for a drawable model. For ordinary inputs, request the report explicitly. [Review only](inputs-and-outputs.md#read-a-preview) produces a layout preview without an analysis report.
- `analysis.json` records the method, mode, input fingerprints, object locators, sourced relations, warnings and a summary. A relation ID identifies endpoints, verb, direction, source and occurrence within that snapshot. A new location can change its ID. Compare fingerprints when refreshing a snapshot. A source can have the same name as an auxiliary input such as `aliases/terms.md`. In a collision the auxiliary key gains a `.auxiliary/` prefix so both revisions survive.
- For code and document studies, inspect `coverage` for files read, pruned directories, excluded or unsupported files, failed paths and unresolved sites where applicable. A pruned directory counts once. Its contents were not counted. Coverage of parsed files does not measure resolution accuracy. Check both snapshots in a comparison. Document links, declarations, imports and calls have separate metrics where applicable. Counts distinguish occurrences from distinct directed pairs. Incoming and outgoing counts use distinct pairs. Cycle lists identify strongly connected groups.
- A view limit constrains drawing. Impact, metrics and review decisions operate on the selected source scope before that limit. Read the actual source before using a candidate for a decision. A saved report can contain names, paths and excerpts beyond the visible view. Share only after checking the complete output.

For a large collection, start with `--analysis-only` and check the number of files, link occurrences, distinct pairs and warnings. The two JSON files can exceed the size of the input. Narrow the source root or exclude generated subtrees before making a reader. If the term index reached its limit, repeat the topic search within relevant folders. Keep a broader pass for explicit links between folders. A missing target in a narrow pass may be outside the chosen scope.

## Static code and change impact

`calls` and `changes` read supported files or directories. `cross` also reads Markdown. Narrow the source with `--exclude` or select `--language python`, `javascript` or `rust`. For a Python source tree with a separate import root, set `--python-root` relative to the input directory. These collectors do not import or execute project code.

| Source | Local evidence | Important blind spots |
| --- | --- | --- |
| Python (`.py`) | Syntax tree, scoped function and method definitions, direct calls and resolvable local imports. A plain method can resolve `self.method()` to a unique, unmodified declaration on the same ordinary top-level class. | The installed Python parser determines accepted syntax. A `local-method` binding is a lexical candidate. Dynamic dispatch, patching, inherited implementations, decorators and uncertain or reassigned bindings can hide or redirect a target. |
| JavaScript (`.js`, `.mjs`, `.cjs`) | Named bodies, lexical bindings and supported explicit relative imports. | Token-based subset. No general type, package or runtime module resolution. Anonymous callbacks and template expressions can be missed. TypeScript is outside this collector. |
| Rust (`.rs`) | Named functions and a subset of local paths and imports. Match raw identifiers such as `r#match` as names, including in module paths. | Token-based subset. No compilation, type dispatch, feature selection, macro expansion or visibility checks. |

Python call edges originate in named function or method bodies. Calls at module or class scope and calls in decorators, default arguments and other definition-time expressions go into `code.unresolved`. Check these sites before interpreting an empty caller list. For example, a top-level `charge()` will not appear as an incoming edge to `charge`.

For Python, a unique definition in the same conditional arm can support a later use inside that arm. Avoid carrying a conditional definition into a different arm or beyond the join. The collector considers calls in a simple synchronous generator when it is the sole argument of an unshadowed bare `all`, `any`, `dict`, `frozenset`, `list`, `max`, `min`, `set`, `sorted`, `sum` or `tuple` without keyword arguments. Short-circuiting still affects execution. Deferred generators, complex comprehensions and dynamic replacement of built-ins require inspection. See the [scope cases](../scripts/test_python_calls.py) and [module cases](../scripts/test_module_calls.py).

Inspect `code.symbols`, `calls`, `imports`, `unresolved` and `failures` inside the code report. A call site is one possible caller → callee relation with a source line. It is **inferred**. Repeated sites are not invocation counts. Imported modules are not calls. Check ambiguous targets, external bindings, shadowing and runtime behavior separately. Use the distinct Git collector in [record views](records.md) for commit ancestry.

Give `--impact` an exact definition ID from `code.symbols`. Traversal starts at that definition and follows resolved calls backward. Each reached caller has a minimum hop count and one witness toward the target in `code.impact`. The graph contains this subset while the report retains the broader index. For a directed route between definitions, use the caller as `--focus`, the target as `--to` and include `--all-evidence` deliberately. The default comparison excludes inferred calls.

`changes AFTER --before BEFORE` compares two local files or two directory snapshots using relative path and qualified name. Supply snapshots with corresponding roots. A different filename is a different identity. Read `before.code`, current `code` and `comparison` together.

1. Check the one-based inclusive ranges in `files`. An absent side is null. Very large differences use a single enclosing range marked `coarse`. A failed path on either side is omitted on both.
2. Separate added, removed and textually modified definitions from callers whose resolved targets changed. Source edits can include comments and formatting. Unique body, name and kind matches across disappeared and new IDs are possible moves only.
3. Compare `lost_calls` and `gained_calls` as distinct pairs. Check actual sites for repeated calls. Inspect `impact_before` and `impact_after` separately. A changed definition or caller is a root. Its direct targets on either side remain visible for context without becoming impact roots themselves.
4. The default comparison uses `delta` for a complete small scenario. Membership and changed content are independent. A modified component exists on both sides. For a larger scope choose a map layout or a focused subset. To explore neighborhoods from a saved model, collect the changes with `--layout links --analysis-only`, then draw the saved map with `--focus`. A saved delta contains records and cannot be filtered into a neighborhood. The combined map can contain links from different revisions. Verify a path in one snapshot before claiming it ever existed.

## Meaning across documents

Start from written links. For likely unlinked topics, `concepts` and `cross` rank bounded lexical cues such as distinctive identifiers, phrases and supplied aliases. They skip document pairs already linked in either direction. A common technical term can produce many false matches. Paraphrases may share no words. A score is a reading priority, never a probability or proof of equivalent meaning.

Automatic topic indexing skips body lines longer than 4,096 characters. It also drops ordinary terms and inline spellings found in more than `min(8, max(3, ceil(N / 4)))` documents, where `N` is the number of documents indexed. For example, a cue shared by all four documents in a four-document sample cannot by itself surface a pair. Check the coverage notes and inspect the original passages when a shared term is central to the question.

The review queue gives supplied passages and aliases priority. A case-sensitive numbered reference such as `ADR-031`, `RFC 9110` or `PEP 8` can also point to a unique matching level-one title. The label takes a space or hyphen and one to eight digits. At most eight documents may mention that label in their bodies before the frequency filter drops it. Check the cited title and the reason for mentioning it. Two documents citing a third do not acquire a topic link on that basis.

Two kinds of technical correspondence can supply additional evidence. Inspect the actual snippets in `matches[].support`.

- **Notation.** A prose phrase and an inline spelling can refer to the same subject. Each form needs distinct excerpts from at least two documents and at least one document unique to that form. One prose excerpt must mention the inline name. A different source must use the inline form with the corresponding noun. The two forms must have a unique correspondence and cover at most eight sources in total. There is no chaining. Check the supporting paths in `sources`. Changes to any contributing document invalidate that proposal's revision.
- **Worked examples.** Two Markdown tables may show the same named case, receiver and simple no-argument method call. Each source must also explain it outside the outcome row, in distinct wording. The first letter of a method may vary in case. An indexed example can use another receiver in prose when the index and method agree. Check each recorded outcome separately. Identical examples can describe different results.

For ordinary text, look for a shared phrase, a distinctive name or two distinct cues together on a line in each source. A lone phrase alongside unrelated inline snippets is weak. If only one indexed body reaches 800 characters, a lone prose cue must recur there. When both reach 800, look for supporting evidence on different lines in both sources, such as a code name or recurring expression. Repeated table rows alone are weak. Inspect repeat locations in `left_again` and `right_again` when present.

For each complete 4,096 characters of the geometric mean of the indexed lengths, require one pair of excerpts sharing at least three substantive words, up to four pairs. For prose alone, a cue must recur in a qualifying passage or two different phrases of three successive content words must occur in separately worded passages on different lines on both sides. Below the first length step, an inline setting with the same property and hyphenated value can corroborate a phrase from separate lines.

A second route recognizes two technical cues on separate lines in both sources. Each can be a shared hyphenated option in backticks or a supported underscore or camel-case callable with a call on one side and a call or backticked name on the other. Template directives and common test outcomes provide little evidence. Boilerplate can still qualify, and paraphrases and translations can be missed.

Weaker matches remain in `overlaps`. They have no decision ID or graph edge even with `--show-candidates`. If closer reading supports one of them, supply the exact passages with `--suggestions` for review. Consult the [pairing cases](../scripts/test_concepts.py) for ambiguous titles, missing support, stale reviews and scope limits.

- Optional `--aliases` takes a JSON dictionary such as `{"request key":["idempotency token","deduplication key"]}`. Use only domain-checked spellings. Resolve ambiguous aliases before running. The glossary reserves index slots for its canonical terms, with at most 256 spellings including alternatives. A term shared by more than 20 documents is skipped with a warning. Narrow the source or specify the actual passages. Pair limits still apply.
- For semantic interpretation, read both originals and locate the precise claims, including subjects, conditions, exceptions, time and polarity. Document why a shared topic matters and what would disprove the relationship. Use `--suggestions` to provide this reasoning for an unlinked pair. The collector validates the location and retains excerpts. The reviewer validates the meaning. For a supplied diagram, image, recording or PDF, use an authorized, reviewed Markdown transcription with page, region or time locators. The collector has no built-in media extraction or embedding model.
- Provide up to 200 suggestions, at most one per pair. Use exact relative paths and count physical lines from 1, including blank lines. Each cited line must contain text. Both text fields below allow up to 240 printable characters. For example, if each cited line states the corresponding rule, the file can contain

```json
[
  {
    "left": {"path": "checkout.md", "line": 3},
    "right": {"path": "retries.md", "line": 7},
    "term": "repeat submission",
    "reason": "Both specify reuse of a prior result after the same purchase is submitted twice."
  }
]
```

Inspect `candidates`, `matches`, both excerpts and the full passages. Automatic pairing is bounded to 50,000 ordinary terms, 512 inline forms, 512 worked cases, 25,000 pair expansions and 200 retained pairs with at most four excerpted matches each. If the ordinary or inline index is incomplete, spelling inference is disabled. When qualifying evidence needs more space, independent supporting passages keep their excerpts. Open the extra line pairs in `context_lines` in the corresponding originals. Check warnings for omitted evidence. Do not treat shortened excerpts as complete claims.

For a repeated document template, take a known relevant pair and a similar-looking negative as controls. If the first run misses the positive, compare the actual vocabulary in the two originals. Retry with a scoped glossary only when both sides establish the terminology. Literal punctuation, including inline code delimiters, can matter. Keep the assisted results separate from automatic discovery and inspect fresh negatives for ambiguous names. An empty queue cannot establish that the sources are unrelated.

```sh
python3 -B scripts/atlas.py concepts /path/to/notes --suggestions /path/to/pairs.json --analysis-only --out /path/to/review-1
python3 -B scripts/atlas.py concepts /path/to/notes --suggestions /path/to/pairs.json --prior /path/to/review-1/analysis.json --decide PAIR_ID=accept --reason "Both lines cover the same retry rule" --out /path/to/review-2
```

Use the ID in the earlier report. Pass the same source scope and auxiliary inputs again. Repeat `--decide` for decisions sharing the given reason, or run separate passes with the latest `--prior`.

| Decision | Evidence and visibility |
| --- | --- |
| Pending or `defer` | In the report, excluded from the default graph. `--show-candidates` includes a symmetric inferred topic link for review. |
| `accept` | A confirmed symmetric topic association. Confirming a topic establishes neither agreement nor causation. |
| `reject` | Suppressed from candidates and the graph. The journal retains the decision. |
| `undo` | Reverses the latest active decision for that pair and evidence revision. |

Replaying the journal checks both source fingerprints, method, match evidence and aliases. Stale decisions are counted and ignored. Refresh and review changed evidence. Keep a reviewed source of decisions. No global store is updated.

### Compare automatic suggestions

Use the [pair checker](../scripts/check_pairs.py) when revising discovery. Keep small, independently labeled samples of 2–26 documents outside the skill. Run each implementation on identical relative paths and bytes. Preserve the source tree, including paths used by relative links. Use fresh output directories and a new label file.

```sh
python3 -B /path/to/baseline/scripts/atlas.py concepts /path/to/sample --analysis-only --out /path/to/before
python3 -B scripts/check_pairs.py blank /path/to/before/analysis.json > /path/to/labels.json
```

Give a reader the sources and the blank sheet without either prediction. Leave the file letters and hashes unchanged. Mark every unordered pair. Use `written` for an explicit link in either direction, `related` for substantive coverage of the same operation or its worked application, `borderline` for a narrower shared point with different primary purposes and `unrelated` for incidental vocabulary or no overlap. Reconcile written links against source lines. A filename alone is insufficient. Freeze the labels and keep the supporting locations before scoring.

```sh
python3 -B scripts/atlas.py concepts /path/to/sample --analysis-only --out /path/to/after
python3 -B scripts/check_pairs.py compare /path/to/labels.json /path/to/before/analysis.json /path/to/after/analysis.json
```

Check `rubric_sha256` against the earlier run when reusing a sheet. Exit 1 identifies any lost hit or new unrelated suggestion even if totals stay equal. Exit 2 means the comparison is invalid. Resolve changed inputs, unreadable files, incomplete labels, assisted evidence, review decisions or changed written links before comparing. Exit 0 describes these pairs only. Inspect the reports' warnings, the original evidence for changed matches, misses in `overlaps`, and borderline pairs separately. A successful check cannot validate labels, rule out truncation or establish general accuracy. Keep glossary and supplied-passage runs separate.

## Cross-source and quantitative questions

`cross` keeps files, definitions, explicit document links, static calls, topic evidence and optional session records distinct. Supply only an authorized [session projection](inputs-and-outputs.md#choose-the-input) with `--session-export`. Use `--case` only with a named fixture. An exact path match to a session resource creates an inferred, symmetric association. It proves neither a read nor an execution. A session source is optional.

For a directed statement such as “this requirement motivates this definition,” use `--bridges` with a JSON array of [sourced edges](inputs-and-outputs.md#author-a-model). Inspect IDs in a first pass. Allowed labels are `mentions`, `documents`, `motivates`, `contradicts`, `supersedes`, `implements` and `explains`. Preserve status and any conditions. A bridge never contributes to reverse call impact.

For [CSV or typed records](records.md), `--analysis-only` retains the source rows and reports the summaries supported by the selected data.

- When every row has `value` and no row has `action`, the report summarizes the values. This excludes journey ratings. If every row also has `group`, the report adds a summary for each group.
- When every row has `samples`, the report summarizes each object's raw sample separately. Both value and sample summaries include count, sum, mean, minimum, interpolated quartiles, median and maximum.
- When every row has `state`, the report counts rows in each state.
- When there are links and all have `value`, the report totals incoming and outgoing quantities by endpoint and reports separate source and sink totals. Summing every ribbon can count the same unit more than once.

Validate row selection, units and denominators before interpreting a total.
