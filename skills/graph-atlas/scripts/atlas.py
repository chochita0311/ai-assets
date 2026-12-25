#!/usr/bin/env python3
"""Collect a scoped graph, check its contract and build a portable local reader."""

import argparse
import csv
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from collect import Corpus, code, documents, focus, graphify, markdown, mixed_directory, outline
from schema import schema
import records
import analysis

VIEWS = ("map", "erd", "sequence", "flowchart")
MAP_LAYOUTS = ("links", "matrix", "constellation", "radial", "clusters", "timeline")
FLOW_ROLES = {"start", "process", "decision", "end"}


def check_time(value):
    # Workflows may emit six fractional digits. Keep sub-millisecond order
    # intact and require an offset so a reader's timezone cannot reorder them.
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
        r"(?:\.[0-9]{3}(?:[0-9]{3})?)?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])", value
    ):
        raise ValueError("at needs an ISO timestamp with seconds and timezone, e.g. 2026-01-01T10:00:00Z")
    datetime.fromisoformat(value.replace("Z", "+00:00"))


def clean_text(value, field):
    if not isinstance(value, str) or not value.strip() or any(
        ord(c) < 32 or 0xD800 <= ord(c) <= 0xDFFF or c in "\x85\u2028\u2029\ufffe\uffff" for c in value
    ):
        raise ValueError(f"{field} must be nonempty, single-line Unicode text")
    return value


def check_fields(record, allowed, location):
    if not isinstance(record, dict):
        raise ValueError(f"Expected an object at {location}")
    extra = record.keys() - set(allowed.split())
    if extra:
        raise ValueError(f"Unknown properties at {location}: {', '.join(sorted(extra))}")


def validate(graph):
    rows = graph.get("view") == "records"
    check_fields(graph, "version view lang title summary nodes edges warnings inputs anchor"
                 + (" unit xLabel yLabel groupLabel valueLabel" if rows else ""), "graph")
    if type(graph.get("version")) is not int or graph["version"] != (2 if rows else 1) or (
            not rows and graph.get("view") not in VIEWS):
        raise ValueError("Use version 1 with view map, erd, sequence or flowchart, or version 2 with view records")
    if not isinstance(graph.get("inputs", {}), dict):
        raise ValueError("inputs should map source names to SHA-256 digests")
    for name, digest in graph.get("inputs", {}).items():
        clean_text(name, "input name")
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("Invalid input SHA-256")
    if graph.get("lang") not in ("en", "ko"):
        raise ValueError("lang must be en or ko")
    for key in ("title", "summary"):
        clean_text(graph[key], key)
    if not isinstance(graph.get("nodes"), list) or not graph["nodes"]:
        raise ValueError("No nodes found. Check the input scope and source type.")
    if not isinstance(graph.get("edges"), list):
        raise ValueError("edges must be a list")
    ids = set()
    fields = {}
    for i, node in enumerate(graph["nodes"]):
        check_fields(node, "id label kind source detail fields prompt at gitBranch" + (" data" if rows else ""), f"nodes[{i}]")
        for key in ("id", "label", "kind", "source"):
            clean_text(node[key], f"nodes[{i}].{key}")
        if node["id"] in ids:
            raise ValueError(f"Duplicate node ID: {node['id']}")
        ids.add(node["id"])
        if "at" in node:
            check_time(node["at"])
        if "gitBranch" in node:
            branch = clean_text(node["gitBranch"], f"nodes[{i}].gitBranch")
            if graph["view"] != "map" or node["kind"] != "session" or branch.strip() == "HEAD":
                raise ValueError("gitBranch requires a named Git branch on a session in a map")
        if graph["view"] == "flowchart" and node["kind"] not in FLOW_ROLES:
            raise ValueError("Flowchart steps need kinds start, process, decision or end")
        if "detail" in node:
            clean_text(node["detail"], "detail")
        if "prompt" in node:
            if node["kind"] != "question":
                raise ValueError("Only question nodes can have a practice prompt")
            clean_text(node["prompt"], "prompt")
        if graph["view"] == "erd":
            columns = fields[node["id"]] = set()
            if not isinstance(node.get("fields"), list) or not node["fields"]:
                raise ValueError("ER entities need fields")
            for col in node["fields"]:
                check_fields(col, "name type keys nullable", "field")
                name = clean_text(col["name"], "column")
                if name in columns:
                    raise ValueError(f"Duplicate column: {name}")
                columns.add(name)
                clean_text(col["type"], "type")
                if not isinstance(col.get("keys"), list) or not set(col["keys"]) <= {"PK", "FK", "UK"}:
                    raise ValueError("Invalid keys")
                if not isinstance(col.get("nullable"), bool):
                    raise ValueError("Column nullable must be boolean")
        elif "fields" in node:
            raise ValueError("Only ER entities can declare fields")
    if "anchor" in graph and (graph["view"] not in ("map", "erd") or graph["anchor"] not in ids):
        raise ValueError("anchor must name an existing object in a map or ERD")
    for i, edge in enumerate(graph["edges"]):
        check_fields(edge, "from to label source status detail directed fk" + (" value change" if rows else ""),
                     f"edges[{i}]")
        for key in ("from", "to", "label", "source", "status"):
            clean_text(edge[key], f"edges[{i}].{key}")
        if edge["from"] not in ids or edge["to"] not in ids:
            raise ValueError(f"Unknown endpoint at edge {i}")
        if edge["status"] not in ("observed", "confirmed", "inferred", "proposed"):
            raise ValueError(f"Unsupported evidence status at edge {i}")
        if "detail" in edge:
            clean_text(edge["detail"], "detail")
        if not isinstance(edge.get("directed", True), bool):
            raise ValueError("directed must be boolean")
        if graph["view"] != "map" and edge.get("directed") is False:
            raise ValueError("Only maps can have undirected associations")
        if graph["view"] == "erd":
            fk = edge["fk"]
            check_fields(fk, "from to parents children delete update identifying", "fk")
            for side in ("from", "to"):
                if not isinstance(fk[side], list) or not fk[side] or not set(fk[side]) <= fields[edge[side]]:
                    raise ValueError(f"Unknown FK column at edge {i}")
            if len(fk["from"]) != len(fk["to"]):
                raise ValueError("Mismatched composite foreign key")
            if fk["parents"] not in ("0..1", "1") or fk["children"] not in ("0..1", "0..*", "?"):
                raise ValueError("Invalid FK cardinality")
            for action in ("delete", "update"):
                clean_text(fk[action], action)
            if not isinstance(fk["identifying"], bool):
                raise ValueError("identifying must be boolean")
            expected = ", ".join(fk["from"]) + " → " + ", ".join(fk["to"])
            if edge["label"] != expected:
                raise ValueError(f"Expected FK label {expected} at edge {i}")
            actions = (f"{fk['children']} → {fk['parents']} · ON DELETE {fk['delete']} · "
                       f"ON UPDATE {fk['update']}")
            if edge.setdefault("detail", actions) != actions:
                raise ValueError(f"Expected FK detail {actions} at edge {i}")
        elif "fk" in edge:
            raise ValueError("Only ER relationships can declare fk")
    if graph["view"] == "flowchart":
        transitions = {}
        for edge in graph["edges"]:
            transitions.setdefault(edge["from"], set()).add(edge["label"])
        for node in graph["nodes"]:
            labels = transitions.get(node["id"], ())
            if node["kind"] == "decision" and len(labels) < 2:
                raise ValueError(f"Decision {node['id']} needs at least two distinct branch labels")
            if node["kind"] == "end" and labels:
                raise ValueError(f"End {node['id']} cannot have outgoing transitions")
    if not isinstance(graph.get("warnings", []), list):
        raise ValueError("warnings must be a list")
    for warning in graph.get("warnings", []):
        clean_text(warning, "warning")
    if rows:
        records.validate_values(graph, clean_text)
    return ids


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON property: {key}")
        result[key] = value
    return result


def json_mode(data, case):
    if not isinstance(data, dict):
        raise ValueError("Expected a Graph Atlas model, workflow export or known Graphify snapshot")
    if "view" in data or "version" in data:
        return "model"
    if "projection_version" in data or "cases" in data and (case is not None or "source" in data):
        return "sessions"
    # A generic node-link file can be undirected. Only assume Graphify's
    # stored arc convention on explicit producer evidence.
    edges = data.get("links", data.get("edges"))
    if (data.get("nodes") and isinstance(edges, list) and edges
            and all(isinstance(e, dict) and {"source", "target", "relation", "confidence"} <= e.keys()
                    and ({"_src", "_tgt"} <= e.keys() or "built_at_commit" in data) for e in edges)):
        return "graphify"
    raise ValueError("Unrecognized JSON. Use graphify for a known Graphify export, or author a model.")


def directory_mode(corpus, prefer_schema):
    """Prefer a survey for a mixed root. Never guess the order of migrations."""
    docs = code_files = False
    sql = []
    for key, path in corpus.paths(lambda name: markdown(name) or name.endswith(".py")
                                  or name in ("package.json", "Cargo.toml") or name.lower().endswith(".sql")):
        if key.lower().endswith(".sql"):
            sql.append(path)
        elif markdown(key):
            docs = True
        else:
            code_files = True
    if not prefer_schema and (docs or code_files):
        if sql:
            corpus.warnings.append(corpus.say(
                "SQL files omitted from this survey. Select a schema for an ERD."))
        return ("mixed" if docs and code_files else "docs" if docs else "code"), None
    if not sql:
        if prefer_schema:
            raise ValueError("Cannot draw erd without a SQLite schema file or reviewed ERD model.")
        raise ValueError("No supported documents, code or schema files. Check exclusions or supply a model.")
    if len(sql) != 1:
        raise ValueError("Multiple SQL inputs. Supply one authoritative SQLite schema file or a reviewed ERD model.")
    corpus.warnings.append(corpus.say(
        "Selected the only SQL file in scope. Other file types were not interpreted."))
    return "erd", sql[0]


def auxiliary_json(path):
    source = Corpus(path)
    return source, json.loads(source.read(source.path), object_pairs_hook=unique_object)


def load_model(args):
    corpus = Corpus(args.input, args.lang or "en", args.exclude)
    directory_input = corpus.path.is_dir()
    mode = args.mode
    sql_file = report = None
    if directory_input and mode in ("auto", "erd"):
        if args.code_kind and mode == "auto":
            mode = "code"
        else:
            mode, sql_file = directory_mode(corpus, mode == "erd" or args.layout == "erd")
    elif mode == "auto":
        suffix = corpus.path.suffix.lower()
        if suffix == ".sql":
            mode = "erd"
        elif markdown(corpus.path.name):
            mode = "outline"
        elif suffix == ".json":
            mode = "json"
        elif suffix == ".csv":
            mode = "csv"
        else:
            raise ValueError("Use a document or code directory, Markdown, CSV, SQLite schema or model JSON")
    if mode in ("json", "sessions", "graphify", "model"):
        data = json.loads(corpus.read(corpus.path), object_pairs_hook=unique_object)
        if mode == "json":
            mode = json_mode(data, args.case)
    if args.case is not None and mode != "sessions" and not (mode == "cross" and args.session_export):
        raise ValueError("--case is for sessions")
    if args.external and mode not in ("docs", "mixed"):
        raise ValueError("--external is for document directories")
    if args.code_kind and mode != "code":
        raise ValueError("--code-kind is for code directories")
    if args.python_root is not None and (mode not in ("mixed", "code", "cross", "calls", "changes")
                                         or args.code_kind not in (None, "python") or args.language not in (None, "python")):
        raise ValueError("--python-root is for a directory including Python code")
    if args.exclude and not directory_input:
        raise ValueError("--exclude is for directories")
    if args.column and mode != "csv":
        raise ValueError("--column is for CSV files")
    if mode != "git" and (args.all_refs or args.commits is not None):
        raise ValueError("--all-refs and --commits are for git")
    if args.exclude and mode == "git":
        raise ValueError("Git reads commit metadata, not file paths")
    if mode in analysis.MODES:
        graph, report = analysis.analyze(corpus, args, auxiliary_json)
    elif mode == "csv":
        graph = records.table(corpus, args.column)
    elif mode == "git":
        from history import history
        graph = history(corpus, 24 if args.commits is None else args.commits, args.all_refs)
    elif mode == "docs":
        graph = documents(corpus, args.external)
    elif mode == "outline":
        graph = outline(corpus)
    elif mode == "mixed":
        graph = mixed_directory(corpus, args.external, args.python_root)
    elif mode == "code":
        graph = code(corpus, args.code_kind, args.python_root)
    elif mode == "erd":
        graph = schema(corpus, sql_file)
    elif mode == "sessions":
        graph = focus(corpus, data, args.case)
    elif mode == "graphify":
        graph = graphify(corpus, data)
    else:
        graph = data
    if mode != "model" and not report:
        graph["inputs"] = corpus.digests
    for key in ("lang", "title", "summary"):
        if getattr(args, key) is not None:
            graph[key] = getattr(args, key)
    for field, value in (("unit", args.unit), ("xLabel", args.x_label), ("yLabel", args.y_label),
                         ("groupLabel", args.group_label), ("valueLabel", args.value_label)):
        if value is not None:
            if graph.get("view") != "records":
                raise ValueError("Axis names and units apply to measured records")
            graph[field] = value
    graph.setdefault("lang", "en")
    graph.setdefault("warnings", [])
    if args.analysis_only and report is None:
        report = dict(format="graph-atlas.analysis.v1", method=analysis.METHOD, mode=mode)
    return graph, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", default="auto",
                        choices=["auto", "docs", "code", "erd", "sessions", "graphify", "model", "csv", "git", *analysis.MODES])
    parser.add_argument("input", type=Path, help="source directory or input file")
    parser.add_argument("--out", required=True, type=Path, help="new output directory")
    parser.add_argument("--title")
    parser.add_argument("--summary", help="one-line takeaway or scope")
    parser.add_argument("--lang", choices=["ko", "en"])
    parser.add_argument("--case", help="select a named case in a synthetic workflow fixture")
    parser.add_argument("--column", action="append", metavar="FIELD=HEADER",
                        help="include one CSV column under a record field, repeat for each selected column")
    parser.add_argument("--unit", help="shared measurement unit")
    parser.add_argument("--x-label", help="horizontal coordinate or category")
    parser.add_argument("--y-label", help="vertical coordinate (row name for heatmaps) or value")
    parser.add_argument("--group-label", help="name of the group field across compatible chart layouts")
    parser.add_argument("--value-label", help="name of a measured value, independent of a heatmap's two axes")
    parser.add_argument("--commits", type=int, help="number of Git commits, default 24, maximum 100")
    parser.add_argument("--all-refs", action="store_true", help="include all local Git refs rather than HEAD only")
    parser.add_argument("--language", choices=["python", "javascript", "rust"], help="restrict static analysis")
    parser.add_argument("--impact", metavar="ID", help="trace callers of an exact definition in calls mode")
    parser.add_argument("--before", type=Path, help="earlier local source snapshot in changes mode")
    parser.add_argument("--aliases", type=Path, help="review terms and their possible synonyms as JSON")
    parser.add_argument("--suggestions", type=Path, help="candidate topics with line evidence in both documents")
    parser.add_argument("--show-candidates", action="store_true", help="include pending and deferred topics as inferred links")
    parser.add_argument("--prior", type=Path, help="previous analysis.json with evidence-bound topic decisions")
    parser.add_argument("--decide", action="append", default=[], metavar="ID=ACTION",
                        help="accept, reject, defer or undo a reviewed topic link")
    parser.add_argument("--reason", help="reason for this set of decisions")
    parser.add_argument("--session-export", type=Path, help="workflow export to include in cross mode")
    parser.add_argument("--bridges", type=Path, help="sourced cross-references to include in cross mode")
    intent = parser.add_mutually_exclusive_group()
    intent.add_argument("--review-only", action="store_true",
                        help="preview the layout and write only review.json (requires Node.js 18+)")
    intent.add_argument("--analysis-only", action="store_true",
                        help="write analysis.json and, for a nonempty model, graph.json without Node.js")
    parser.add_argument("--exclude", action="append", default=[], metavar="PATH",
                        help="skip a relative file or subtree in a directory scan (repeatable)")
    parser.add_argument("--code-kind", choices=["python", "cargo", "npm"], help="select one code source")
    parser.add_argument("--python-root", metavar="DIR", help="resolve Python imports relative to this subdirectory")
    parser.add_argument("--external", action="store_true", help="include HTTP(S) references from Markdown")
    parser.add_argument("--focus", help="exact node ID to center")
    comparison = parser.add_mutually_exclusive_group()
    comparison.add_argument("--to", help="directed route from --focus to this exact ID")
    comparison.add_argument("--shared-with", dest="shared", help="common outgoing targets of this ID and --focus")
    parser.add_argument("--direction", choices=["in", "out", "both"], default="both")
    parser.add_argument("--depth", type=int, default=1, help="neighborhood radius for --focus")
    parser.add_argument("--limit", type=int, help="maximum visible objects (up to 2,000 in network views)")
    parser.add_argument("--layout", choices=("auto", *MAP_LAYOUTS, "erd", "flowchart", "sequence", *records.FORMATS),
                        default="auto", help="choose a compatible view explicitly or let Atlas select one")
    parser.add_argument("--theme", choices=("auto", "system", "paper", "night", "blueprint", "mono", "charcoal"),
                        help="auto opens networks at night and exports paper figures. Explicit themes apply to both")
    style = parser.add_mutually_exclusive_group()
    style.add_argument("--settings", type=Path, help="visual settings JSON saved in the reader")
    style.add_argument("--preset", choices=("balanced", "islands", "trace", "quiet"),
                       help="starting network appearance")
    parser.add_argument("--resolution", type=float, help="community resolution, 0.1 to 5 in tenths")
    parser.add_argument("--hide-self", action="store_true", help="omit same-object references from a map")
    parser.add_argument("--relation", help="restrict opening selection to an exact edge label")
    filters = parser.add_mutually_exclusive_group()
    filters.add_argument("--observed-only", action="store_true", help="keep observed and confirmed edges")
    filters.add_argument("--all-evidence", action="store_true", help="allow inferred and proposed links in comparisons")
    args = parser.parse_args()
    if args.mode != "cross" and (args.bridges or args.session_export):
        parser.error("--bridges and --session-export need cross")
    if args.mode not in ("concepts", "cross") and (args.aliases or args.suggestions or args.show_candidates
                                                  or args.prior or args.decide):
        parser.error("Use concepts or cross for topic review")
    if args.reason is not None and not args.decide:
        parser.error("Use --reason with --decide")
    if args.reason is not None:
        clean_text(args.reason, "--reason")
    if args.review_only and args.decide:
        parser.error("Use --analysis-only to retain decisions")
    if args.impact is not None and (args.mode != "calls" or not args.impact):
        parser.error("--impact needs calls and an exact definition ID")
    if args.language and args.mode not in ("calls", "cross", "changes"):
        parser.error("Use --language with calls, cross or changes")
    if (args.mode == "changes") != bool(args.before):
        parser.error("Use changes AFTER --before BEFORE")
    if args.analysis_only and (args.focus or args.limit is not None or args.relation or args.hide_self
            or args.observed_only or args.theme or args.preset or args.resolution is not None or args.settings):
        parser.error("Analysis keeps the full model. Apply display filters or themes when drawing graph.json.")
    comparing = args.to is not None or args.shared is not None
    if comparing and not args.focus:
        parser.error("--to and --shared-with require --focus")
    if args.shared and (args.shared == args.focus or args.limit is not None and args.limit < 3):
        parser.error("Common targets need two distinct starting objects and a limit of at least three")
    if args.all_evidence and not comparing:
        parser.error("--all-evidence is for --to and --shared-with. Other views include all evidence by default.")
    if not args.focus and (args.depth != 1 or args.direction != "both"):
        parser.error("Set --focus to choose neighborhood direction or depth")
    if comparing and (args.direction != "both" or args.depth != 1):
        parser.error("Comparisons follow forward edges. Depth and direction are neighborhood options.")
    if args.limit is not None and not 2 <= args.limit <= 2000 or not 1 <= args.depth <= 8:
        parser.error("Use a limit of 2–2000 nodes and a depth of 1–8 hops")
    if args.out.exists() or args.out.is_symlink():
        parser.error("Choose a new output folder. Existing paths are preserved.")
    graph, report = load_model(args)
    # Only a typed process can be rendered as a flowchart. Never infer
    # control flow from arbitrary document or dependency arrows.
    if graph.get("view") == "map" and args.layout == "flowchart":
        graph["view"] = "flowchart"
    empty_analysis = args.analysis_only and report and not graph["nodes"] and not graph["edges"]
    ids = set() if empty_analysis else validate(graph)
    if report is not None and not args.review_only:
        analysis.describe_graph(graph, report)
    view = graph["view"]
    formats = {}
    if view == "records" and not empty_analysis:
        formats = records.choices(graph, args.layout, drawing=not args.analysis_only)
    if not formats and not empty_analysis and args.layout != "auto" and args.layout not in (MAP_LAYOUTS if view == "map" else (view,)):
        parser.error(f"Cannot draw {args.layout} from {view}. Supply a matching schema or sourced {args.layout} model.")
    if args.hide_self and view != "map":
        parser.error("--hide-self is only for maps")
    if view in ("sequence", "flowchart", "records") and (
        args.focus or args.relation or args.observed_only or args.limit is not None
    ):
        parser.error("Keep ordered exchanges, process branches and measured records intact. Author a separate scenario.")
    for endpoint in (args.focus, args.to, args.shared):
        if endpoint is not None and endpoint not in ids:
            # A mixed directory and a change comparison can collect a different
            # model when the original layout and focus are both removed.
            layout = " --layout erd" if view == "erd" else " --layout links" if args.mode == "changes" else ""
            parser.error(f"No such node ID: {endpoint}. Keep the input options and use --analysis-only{layout} "
                         "without preview, selection or styling flags. Check objects[].id in analysis.json.")
    if args.relation is not None and args.relation not in {e["label"] for e in graph["edges"]}:
        parser.error("No edge with that label")
    if args.layout == "radial" and comparing:
        parser.error("A radial view needs a neighborhood. Use links for a path or shared targets.")
    if args.layout == "timeline" and not any("at" in n for n in graph["nodes"]):
        parser.error("Timeline needs recorded times. Supply at on the relevant objects.")
    options = {k: getattr(args, k) for k in ("focus", "to", "shared", "direction", "depth", "limit",
                                             "relation", "layout", "hide_self")}
    options["verified"] = args.observed_only or (comparing and not args.all_evidence)
    settings = {"theme": "auto"}
    if args.settings:
        if args.settings.stat().st_size > 65536:
            parser.error("Use visual settings up to 64 KiB")
        settings = json.loads(args.settings.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        if not isinstance(settings, dict) or not settings or not isinstance(settings.get("tuning", {}), dict):
            parser.error("Use visual settings JSON from Graph Atlas")
    if args.theme:
        settings["theme"] = args.theme
    if args.resolution is not None:
        settings.setdefault("tuning", {})["resolution"] = args.resolution
    if not args.analysis_only:
        node = shutil.which("node")
        if not node:
            action = "preview the layout" if args.review_only else "draw the figure"
            parser.error(f"Node.js 18+ is required to {action}.")
    # Finish all writing in a private directory before exposing a new bundle.
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".atlas-", dir=args.out.parent) as staging:
        target = Path(staging) / "bundle"
        target.mkdir(mode=0o700)
        if report and not args.review_only:
            write_json(target / "analysis.json", report)
        if args.analysis_only:
            if not empty_analysis:
                write_json(target / "graph.json", graph)
        else:
            payload = json.dumps({"graph": graph, "options": options, "settings": settings,
                                  "formats": formats, "reviewOnly": args.review_only,
                                  "preset": args.preset, "explicitResolution": args.resolution is not None},
                                 ensure_ascii=False, allow_nan=False)
            result = subprocess.run(
                [node, str(Path(__file__).with_name("build.mjs")), str(target)],
                input=payload.encode("utf-8"),
                check=False,
            )
            if result.returncode:
                return result.returncode
        if args.out.exists() or args.out.is_symlink():
            parser.error("Output appeared during generation. Existing path preserved.")
        target.rename(args.out)
    result_name = "review.json" if args.review_only else "analysis.json" if args.analysis_only else "index.html"
    print(f"{args.out / result_name} · {len(ids)} nodes, {len(graph['edges'])} edges, "
          f"{len(graph['warnings'])} source notes")
    return 0


def write_json(path, value):
    # A large corpus can produce far more evidence than fits in its opening view.
    with path.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, TypeError, KeyError, AttributeError, sqlite3.Error, csv.Error) as exc:
        sys.exit(f"Atlas input error: {exc}")
