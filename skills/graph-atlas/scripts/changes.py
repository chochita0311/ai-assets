"""Compare static evidence across two local snapshots. No checkout or execution."""

from collections import defaultdict
from difflib import SequenceMatcher

from analysis import affected, code_index, fingerprint, metrics, scope
from collect import Corpus, link
from records import require


def line_edits(before, after):
    """One-based inclusive ranges. A side with no lines has no fabricated location."""
    changes = []
    for path in sorted(before.keys() | after.keys()):
        old, new = before.get(path, []), after.get(path, [])
        if path in before and path in after and old == new:
            continue
        # Trim equal ends first. Bound the middle for generated or repetitive
        # files. The symbol and call comparison below always uses both snapshots.
        a, b, start = len(old), len(new), 0
        while start < min(a, b) and old[start] == new[start]:
            start += 1
        while start < min(a, b) and old[a-1] == new[b-1]:
            a -= 1
            b -= 1
        coarse = (a - start) * (b - start) > 4_000_000
        if coarse:
            opcodes = [("replace", start, a, start, b)]
        else:
            matcher = SequenceMatcher(None, old[start:a], new[start:b], autojunk=False)
            opcodes = [(op, i+start, j+start, k+start, m+start)
                       for op, i, j, k, m in matcher.get_opcodes()]
        changes.append(dict(path=path, change="added" if path not in before else
                            "removed" if path not in after else "modified",
                            coarse=coarse,
                            ranges=[dict(before=[a+1, b] if a < b else None,
                                         after=[c+1, d] if c < d else None)
                                    for op, a, b, c, d in opcodes if op != "equal"]))
    return changes


def symbols(index, lines, failed):
    records = {}
    for s in index["symbols"]:
        if s["path"] not in failed:
            source = lines[s["path"]][s["start"]-1:s["end"]]
            records[s["id"]] = dict(**s, body=fingerprint(source))
    return records


def possible_moves(old, new):
    """Suggest only unique matches. A move never silently combines two identities."""
    def by_body(snapshot):
        result = defaultdict(list)
        for key, s in snapshot.items():
            result[s["name"], s["kind"], s["body"]].append(key)
        return result
    a, b = by_body(old), by_body(new)
    return [dict(before=a[key][0], after=b[key][0], status="inferred")
            for key in sorted(a.keys() & b.keys()) if len(a[key]) == len(b[key]) == 1
            and a[key][0] not in new and b[key][0] not in old]


def sites(index, known):
    pairs = defaultdict(list)
    for site in index["calls"]:
        if site["caller"] in known and site["callee"] in known:
            pairs[site["caller"], site["callee"]].append(f"{site['path']}:{site['line']}")
    return pairs


def compare(corpus, args, files, index, report):
    before = Corpus(args.before, corpus.lang, args.exclude)
    require(before.path.is_dir() == corpus.path.is_dir(), "Compare two directories or two files")
    previous, coverage = scope(before, "changes", args.language)
    prior = code_index(previous, args.python_root)
    coverage["failures"].extend(prior["failures"])
    coverage["failed_files"] = len({row["path"] for row in coverage["failures"]})
    coverage["unresolved"] = len(prior["unresolved"])
    prior["call_metrics"] = metrics([(s["caller"], s["callee"]) for s in prior["calls"]])
    prior["import_metrics"] = metrics([(s["path"], s["target"]) for s in prior["imports"]])
    report["before"] = dict(coverage=coverage, code=prior)
    failed = {r["path"] for c in (coverage, report["coverage"]) for r in c["failures"]}
    if failed:
        corpus.warnings.append(corpus.say("Comparison omits failed files on both sides. Caller coverage is partial."))
    if coverage["unresolved"]:
        corpus.warnings.append(corpus.say("Before · {count} unresolved sites or bindings.", count=coverage["unresolved"]))
    left, right = ({k: v.splitlines() for k, v in snapshot.items() if k not in failed}
                   for snapshot in (previous, files))
    old, new = symbols(prior, left, failed), symbols(index, right, failed)
    removed, added = old.keys() - new.keys(), new.keys() - old.keys()
    modified = {k for k in old.keys() & new.keys() if old[k]["body"] != new[k]["body"]}
    earlier, later = sites(prior, old), sites(index, new)
    # Unchanged source can resolve differently when an import or definition changes.
    changed_links = earlier.keys() ^ later.keys()
    changed_targets = {a for a, _ in changed_links}
    roots = removed | added | modified | changed_targets
    upstream = affected([s for s in prior["calls"] if (s["caller"], s["callee"]) in earlier], roots & old.keys())
    downstream = affected([s for s in index["calls"] if (s["caller"], s["callee"]) in later], roots & new.keys())
    diff = report["comparison"] = dict(
        files=line_edits(left, right), omitted=sorted(failed), added=sorted(added), removed=sorted(removed),
        modified=sorted(modified), possible_moves=possible_moves(old, new),
        changed_callers=sorted(changed_targets), impact_before=upstream, impact_after=downstream,
        gained_calls=sorted(later.keys() - earlier.keys()), lost_calls=sorted(earlier.keys() - later.keys()))
    if any(row["coarse"] for row in diff["files"]):
        corpus.warnings.append(corpus.say("Large edits use enclosing line ranges." if args.review_only else
                                         "Large edits use enclosing line ranges. See coarse in analysis.json."))
    delta = args.layout == "delta" or (args.layout == "auto" and not
            (args.focus or args.limit or args.relation or args.hide_self or args.observed_only))
    graph = corpus.graph(corpus.say("Static call changes"),
                         corpus.say("Changes in indexed definitions and possible calls. Missing sites do not prove runtime removal."),
                         "records" if delta else "map")
    if not delta:
        corpus.warnings.append(corpus.say("This map combines snapshots. Check a path in one revision before relying on it."))
    graph["inputs"] = {prefix + "/" + k: v for prefix, snapshot in
                       (("before", before), ("after", corpus)) for k, v in snapshot.digests.items()}
    if delta:
        graph["version"] = 2
    impact = {r["id"] for r in upstream + downstream}
    # Retain the direct dependencies of each changed definition. Otherwise a
    # new guard can look as if it replaced an existing call that still runs.
    # These targets provide context and never expand the reverse impact set.
    neighbors = {target for caller, target in earlier.keys() | later.keys() if caller in roots}
    scope_ids = impact | neighbors
    if not scope_ids:
        corpus.warnings.append(corpus.say("No changed indexed definitions or call targets. Inspect file ranges in analysis.json."))
        if not args.analysis_only:
            raise ValueError("No indexed changes to draw. Use --analysis-only for the file comparison.")
    for key in sorted(scope_ids):
        item = new.get(key) or old[key]
        state = ("added" if key in added else "removed" if key in removed else
                 "modified" if key in roots else "unchanged")
        locations = [f"{side}/{s['path']}:{s['start']}-{s['end']}" for side, s in
                     (("before", old.get(key)), ("after", new.get(key))) if s]
        value = ("Added" if key in added else "Removed" if key in removed else "Modified" if key in modified
                 else "Changed targets" if key in changed_targets else "Potential caller" if key in impact
                 else "Call target")
        node = dict(id=key, label=item["name"], kind=item["kind"], source=" · ".join(locations))
        if not delta or value in ("Changed targets", "Potential caller", "Call target"):
            node["detail"] = corpus.say(value)
        if delta:
            node["data"] = dict(change=state)
        graph["nodes"].append(node)
    for a, b in sorted(earlier.keys() | later.keys()):
        if a not in scope_ids or b not in scope_ids:
            continue
        state = "removed" if (a, b) not in later else "added" if (a, b) not in earlier else "unchanged"
        locations = [side + "/" + loc for side, snapshot in (("before", earlier), ("after", later))
                     for loc in snapshot.get((a, b), [])]
        label = "calls" if delta or state == "unchanged" else state + " call"
        edge = link(a, b, label, " · ".join(locations), "inferred")
        if delta:
            edge["change"] = state
        graph["edges"].append(edge)
    diff["scope"] = sorted(scope_ids)
    return graph
