"""Opt-in local analysis. No source execution, server, persistent store or drawing."""

import hashlib
import json
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from collect import documents, focus, link, markdown
from records import require

METHOD = "atlas-evidence-2"
LANGUAGES = {".py": "python", ".js": "javascript", ".mjs": "javascript", ".cjs": "javascript", ".rs": "rust"}
MODES = ("calls", "concepts", "cross", "changes")


def fingerprint(*parts):
    payload = json.dumps(parts, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def scope(corpus, mode, language):
    """Read once and keep parser failures separate from empty successful results."""
    counts = Counter(pruned_directories=0, excluded_files=0, unsupported_files=0)
    files, errors = {}, []
    docs = mode in ("cross", "concepts")
    code = mode != "concepts"

    def matches(key):
        extension = Path(key).suffix
        return ((docs and markdown(key)) or
                (code and extension in LANGUAGES and (not language or LANGUAGES[extension] == language)))

    if corpus.path.is_dir():
        items = corpus.paths(matches, counts)
    else:
        require(matches(corpus.path.name), "Select supported source files for this analysis")
        items = [(corpus.path.name, corpus.path)]
    for path, source in items:
        try:
            files[path] = corpus.read(source)
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append(dict(path=path, reason=type(exc).__name__))
    return files, dict(**counts, read=len(files), failures=errors, fingerprints=corpus.digests)


def code_index(files, root):
    from module_calls import scan as modules
    from python_calls import scan as python

    result = python(files, root)
    others = modules(files)
    for key in result:
        result[key].extend(others[key])
    result["languages"] = dict(Counter(LANGUAGES[Path(p).suffix] for p in files if not markdown(p)))
    return result


def affected(calls, targets):
    """Reverse only resolved static call edges. No presentation limit applies."""
    incoming = defaultdict(list)
    for site in calls:
        incoming[site["callee"]].append(site)
    queue = list(dict.fromkeys(sorted(targets)))
    found = {key: dict(id=key, hops=0) for key in queue}
    for key in queue:
        for site in incoming[key]:
            sender = site["caller"]
            if sender not in found:
                found[sender] = dict(id=sender, hops=found[key]["hops"] + 1, via=key,
                                     source=f"{site['path']}:{site['line']}")
                queue.append(sender)
    return list(found.values())


def functions(index, impact, corpus):
    nodes = {s["id"]: dict(id=s["id"], label=s["name"], kind=s["kind"],
                           source=f"{s['path']}:{s['start']}-{s['end']}") for s in index["symbols"]}
    if impact:
        require(impact in nodes, "Use an exact definition ID from analysis.json for --impact")
        index["impact"] = affected(index["calls"], [impact])
        nodes = {row["id"]: nodes[row["id"]] for row in index["impact"]}
        for row in index["impact"]:
            nodes[row["id"]]["detail"] = corpus.say("Caller distance · {count}", count=row["hops"])
    edges = []
    for site in index["calls"]:
        if site["caller"] in nodes and site["callee"] in nodes:
            edge = link(site["caller"], site["callee"], "calls", f"{site['path']}:{site['line']}", "inferred")
            if site.get("binding") == "local-method":
                edge["detail"] = corpus.say("Method declared in this class. Runtime dispatch may differ.")
            edges.append(edge)
    return list(nodes.values()), edges


def cycles(pairs):
    """Iterative SCC traversal. Return each cyclic component once, including loops."""
    forward, reverse = defaultdict(list), defaultdict(list)
    for a, b in pairs:
        forward[a].append(b)
        reverse[b].append(a)
    seen, order = set(), []
    for vertex in list(forward):
        todo = [(vertex, False)]
        while todo:
            node, finish = todo.pop()
            if finish:
                order.append(node)
            elif node not in seen:
                seen.add(node)
                todo.append((node, True))
                todo.extend((child, False) for child in forward[node] if child not in seen)
    result = []
    while order:
        key = order.pop()
        if key not in seen:
            continue
        component = [key]
        seen.remove(key)
        for vertex in component:
            for parent in reverse[vertex]:
                if parent in seen:
                    seen.remove(parent)
                    component.append(parent)
        if len(component) > 1 or key in forward[key]:
            result.append(sorted(component))
    return sorted(result)


def metrics(pairs):
    distinct = sorted(set(pairs))
    return dict(occurrences=len(pairs), distinct=len(distinct),
                incoming=dict(Counter(b for _, b in distinct)), outgoing=dict(Counter(a for a, _ in distinct)),
                cycles=cycles(distinct))


def distribution(values):
    """Interpolate at (n - 1) * p, as in the box plot. Avoid binary accumulation drift."""
    values = sorted(Fraction(str(v)) for v in values)
    count = len(values)
    total = sum(values)

    def quantile(q):
        i, remainder = divmod((count - 1) * q, 4)
        if not remainder:
            return float(values[i])
        return float((values[i] * (4 - remainder) + values[i+1] * remainder) / 4)

    return dict(count=count, minimum=quantile(0), q1=quantile(1), median=quantile(2),
                q3=quantile(3), maximum=quantile(4), sum=float(total), mean=float(total/count))


def summarize(graph):
    """Evidence counts never mix possible, rejected or symmetric links into a directed cycle."""
    edges = graph["edges"]
    report = dict(objects=len(graph["nodes"]), links=len(edges), evidence=dict(Counter(e["status"] for e in edges)))
    if graph["view"] == "records":
        rows = [n.get("data", {}) for n in graph["nodes"]]
        report["unit"] = graph.get("unit")
        if rows and all("value" in row for row in rows) and not any("action" in row for row in rows):
            report["values"] = distribution(r["value"] for r in rows)
            if all("group" in r for r in rows):
                groups = defaultdict(list)
                for r in rows:
                    groups[r["group"]].append(r["value"])
                report["groups"] = {name: distribution(group) for name, group in groups.items()}
        if rows and all("samples" in row for row in rows):
            report["samples"] = {n["id"]: distribution(n["data"]["samples"]) for n in graph["nodes"]}
        if rows and all("state" in row for row in rows):
            report["states"] = dict(Counter(r["state"] for r in rows))
        if edges and all("value" in edge for edge in edges):
            incoming, outgoing = Counter(), Counter()
            for e in edges:
                incoming[e["to"]] += Fraction(str(e["value"]))
                outgoing[e["from"]] += Fraction(str(e["value"]))
            report["flow"] = dict(incoming={k:float(v) for k,v in incoming.items()},
                                  outgoing={k:float(v) for k,v in outgoing.items()},
                                  source_total=float(sum(outgoing[k] for k in outgoing.keys() - incoming.keys())),
                                  sink_total=float(sum(incoming[k] for k in incoming.keys() - outgoing.keys())))
    return report


def remember_auxiliary(graph, category, file):
    """Keep both fingerprints when a source occupies the usual auxiliary key."""
    name = file.path.name
    key = category + "/" + name
    if key in graph["inputs"]:
        # Source walks exclude dot directories. Preserve older keys elsewhere.
        key = ".auxiliary/" + key
    graph["inputs"][key] = file.digests[name]


def file_candidates(graph, docs, report, corpus, args, load_json):
    """Bind review decisions to both source revisions, match evidence and method."""
    from concepts import candidates

    def auxiliary(path, category, default=None):
        if not path:
            return default
        file, payload = load_json(path)
        remember_auxiliary(graph, category, file)
        require(payload is not None, "Expected a review input, found null")
        return payload

    aliases = auxiliary(args.aliases, "aliases")
    prior = auxiliary(args.prior, "prior")
    suggestions = auxiliary(args.suggestions, "suggestions", [])
    result = candidates(docs, ((e["from"], e["to"]) for e in graph["edges"]), aliases, suggestions)
    corpus.warnings.extend(result["warnings"])
    report["overlaps"] = result["overlaps"]
    if report["overlaps"]:
        corpus.warnings.append(corpus.say("{count} weak vocabulary matches were kept separate from topic candidates.",
                                          count=len(report["overlaps"])))
    candidates_by_id = {}
    for pair in result["pairs"]:
        a, b = pair["left"], pair["right"]
        key = fingerprint("pair", a, b)[:20]
        # A notation proposal depends on more than its two endpoints. Bind
        # the extra evidence without expiring reviews of unchanged pairs.
        sources = {path for match in pair["matches"] for path in match.get("sources", ())}
        if sources:
            pair["notation_revisions"] = {path: corpus.digests[path] for path in sorted(sources)}
        pair.update(id=key, revision=fingerprint(METHOD, pair, corpus.digests[a], corpus.digests[b], aliases))
        candidates_by_id[key] = pair
    journal = []
    current = defaultdict(list)
    if prior is not None:
        require(isinstance(prior, dict) and prior.get("format") == "graph-atlas.analysis.v1"
                and prior.get("mode") in ("concepts", "cross") and isinstance(prior.get("revisions"), dict)
                and isinstance(prior.get("reviews"), list), "Use a previous concepts or cross analysis.json")
        for action in prior["reviews"]:
            require(isinstance(action, dict) and set(action) == {"id", "revision", "action", "reason"}
                    and all(isinstance(x, str) and (not x or x.isprintable()) for x in action.values())
                    and action["action"] in {"accept", "reject", "defer", "undo"}, "Malformed review history")
            journal.append(action)
    else:
        require(not args.decide, "Inspect candidates first and supply --prior analysis.json with --decide")

    def replay(entry):
        key = entry["id"]
        if key not in candidates_by_id or entry["revision"] != candidates_by_id[key]["revision"]:
            return
        stack = current[key]
        if entry["action"] == "undo":
            require(stack, f"No decision to undo for {key}")
            stack.pop()
        else:
            require(entry["action"] in {"accept", "reject", "defer"}, "Use accept, reject, defer or undo")
            stack.append(entry)

    for action in journal:
        replay(action)
    for arg in args.decide:
        key, sep, decision = arg.partition("=")
        require(sep and key in candidates_by_id, "Use a current candidate id with --decide ID=action")
        revision = candidates_by_id[key]["revision"]
        require(prior.get("revisions", {}).get(key) == revision,
                "Evidence changed. Refresh and inspect both sources before deciding")
        entry = dict(id=key, revision=revision, action=decision, reason=args.reason or "")
        replay(entry)
        journal.append(entry)
    report["reviews"] = journal
    report["revisions"] = {k: pair["revision"] for k, pair in candidates_by_id.items()}
    report["stale_reviews"] = sum(report["revisions"].get(a["id"]) != a["revision"] for a in journal)
    report["candidates"] = []
    report["accepted"] = []
    for key, pair in candidates_by_id.items():
        choice = current[key][-1] if current[key] else {}
        outcome = pair["decision"] = choice.get("action", "pending")
        if outcome == "reject":
            continue
        accepted = outcome == "accept"
        report["accepted" if accepted else "candidates"].append(pair)
        if not accepted and not args.show_candidates:
            continue
        match = pair["matches"][0]
        source = f"{pair['left']}:{match['left']} · {pair['right']}:{match['right']}"
        terms = ", ".join(item["term"] for item in pair["matches"])
        support = ", ".join(f"{s['path']}:{s['line']}" for s in match.get("support", ()))
        detail = " · ".join(filter(None, [terms, outcome, match.get("reason"), support, choice.get("reason")]))
        graph["edges"].append(link(pair["left"], pair["right"],
                                   "related topic" if accepted else "candidate topic", source,
                                   "confirmed" if accepted else "inferred", directed=False, detail=detail))
    if report["candidates"] and not args.show_candidates:
        corpus.warnings.append(corpus.say("{count} topic candidates were held for review. Use --analysis-only to inspect them."
                                          if args.review_only else "{count} topic candidates are in analysis.json for review.",
                                          count=len(report["candidates"])))


def attach_sessions(graph, corpus, payload, case):
    """Keep reference identity separate. A matching path is a candidate, never a read."""
    child, data = payload
    session = focus(child, data, case)
    corpus.warnings.extend(child.warnings)
    files = {n["id"] for n in graph["nodes"] if n["kind"] in {"document", "code"}}
    for n in session["nodes"]:
        if n["id"].startswith("ref:") and n["label"] in files:
            graph["edges"].append(link(n["id"], n["label"], "matching path", n["source"],
                                       "inferred", directed=False))
    graph["nodes"].extend(session["nodes"])
    graph["edges"].extend(session["edges"])
    if "anchor" in session:
        graph["anchor"] = session["anchor"]
    remember_auxiliary(graph, "session", child)


def analyze(corpus, args, load_json):
    mode = args.mode
    files, coverage = scope(corpus, mode, args.language)
    docs = {k: v for k, v in files.items() if markdown(k)}
    code = {k: v for k, v in files.items() if k not in docs}
    report = dict(format="graph-atlas.analysis.v1", method=METHOD, mode=mode, coverage=coverage)
    if not files:
        corpus.warnings.append(corpus.say("No supported source files were read in this scope."))
    graph = corpus.graph(corpus.say("Static call sites"), corpus.say(
        "Arrows point from caller to possible target in the selected source. Execution is unverified."))
    graph["inputs"] = dict(corpus.digests)
    if mode in ("cross", "concepts"):
        written = documents(corpus, False, code.keys(), sources=docs)
        graph["title"] = corpus.say("Evidence across sources" if mode == "cross" else "Document review")
        graph["summary"] = corpus.say("Written links, candidate topics and review decisions are distinct.")
        graph["nodes"] = written["nodes"]
        graph["edges"] = written["edges"]
        report["document_links"] = metrics([(e["from"], e["to"]) for e in written["edges"]])
        file_candidates(graph, docs, report, corpus, args, load_json)
    if mode != "concepts":
        index = report["code"] = code_index(code, args.python_root)
        coverage["failures"].extend(index["failures"])
        coverage["unresolved"] = len(index["unresolved"])
        index["call_metrics"] = metrics([(a["caller"], a["callee"]) for a in index["calls"]])
        index["import_metrics"] = metrics([(a["path"], a["target"]) for a in index["imports"]])
        if index["unresolved"]:
            corpus.warnings.append(corpus.say(
                "{count} unresolved sites or bindings. Use --analysis-only for details." if args.review_only else
                "{count} unresolved sites or bindings. See analysis.json before drawing conclusions.",
                count=len(index["unresolved"])))
        if mode == "changes":
            from changes import compare
            graph = compare(corpus, args, code, index, report)
        else:
            functions_found, calls = functions(index, args.impact, corpus)
            graph["nodes"].extend(functions_found)
            graph["edges"].extend(calls)
            if args.impact:
                graph["anchor"] = args.impact
            if mode == "cross":
                for path in code:
                    graph["nodes"].append(dict(id=path, label=Path(path).name, source=path, kind="code"))
                for s in index["symbols"]:
                    graph["edges"].append(link(s["path"], s["id"], "declares", f"{s['path']}:{s['start']}"))
                index["declaration_metrics"] = metrics([(s["path"], s["id"]) for s in index["symbols"]])
                for item in index["imports"]:
                    graph["edges"].append(link(item["path"], item["target"], "imports",
                                               f"{item['path']}:{item['line']}"))
                if args.session_export:
                    attach_sessions(graph, corpus, load_json(args.session_export), args.case)
                if args.bridges:
                    item, connections = load_json(args.bridges)
                    require(isinstance(connections, list), "Use an array of sourced cross-references")
                    for e in connections:
                        require(isinstance(e, dict) and e.get("label") in {"mentions", "documents", "motivates",
                                "contradicts", "supersedes", "implements", "explains"},
                                "Bridge records need a documented cross-reference verb")
                    graph["edges"].extend(connections)
                    remember_auxiliary(graph, "bridges", item)
    coverage["failed_files"] = len({f["path"] for f in coverage["failures"]})
    if coverage["failed_files"]:
        corpus.warnings.append(corpus.say("{count} files failed. Coverage is partial.", count=coverage["failed_files"]))
    return graph, report


def describe_graph(graph, report):
    report["summary"] = summarize(graph)
    report["warnings"] = list(graph.get("warnings", []))
    report["inputs"] = graph.get("inputs", {})
    report["objects"] = [dict(id=n["id"], location=n["source"]) for n in graph["nodes"]]
    seen = Counter()
    report["relations"] = []
    for edge in graph["edges"]:
        key = fingerprint(edge["from"], edge["to"], edge["label"], edge["source"],
                          edge.get("directed", True))
        seen[key] += 1
        report["relations"].append(dict(id=f"{key}:{seen[key]}", **edge))
