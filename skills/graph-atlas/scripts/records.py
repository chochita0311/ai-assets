"""Checks for complete, ordered or measured records independent of presentation.

A record is an ordinary sourced object with a closed data dictionary. Only
compatible projections are offered to the reader. A palette never enters this module.
"""

import csv
import io
import math
import re
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction

from collect import link


# Stable keys, menu labels, selection reasons and reading rules. Menu order is independent of the
# numbered design reference. Keep graph data free of localized presentation hints.
FORMATS = {
    "git": ("Git graph", "Commit records in parent-first order",
             "Parent to child. Only named refs are known. Lanes do not prove branch names."),
    "uml": ("UML class", "Class and interface declarations",
             "Read members above operations. Hollow triangles point to supertypes. Diamonds sit at the whole."),
    "state": ("State machine", "Explicit state and transition roles",
             "Arrows are possible transitions. Read each event or guard before changing state."),
    "swimlane": ("Swimlane", "Process steps assigned to owners",
             "Lanes identify owners. Follow the labeled handoffs, including returns."),
    "dataflow": ("Data flow", "Named flows through processes",
             "Follow the named data from entities through processes and stores."),
    "deployment": ("Deployment", "Artifacts assigned to hosts and zones",
             "Zones contain hosts and their deployed artifacts. Lines are declared connections."),
    "delta": ("Architecture changes", "Membership in two snapshots",
             "Compare the same components before and after. A missing connection is not a proven deletion outside this scope."),
    "fishbone": ("Fishbone", "Grouped causes with a single effect",
             "Read each category toward the effect. Possible causes require separate verification."),
    "bar": ("Bar chart", "One value per observation for comparison",
             "Bar lengths share a zero baseline. Read the sign and unit."),
    "line": ("Line chart", "Ordered values from one series",
             "Numeric x positions are scaled. Without x, successive points follow input order at equal spacing."),
    "scatter": ("Scatter plot", "Two numeric coordinates per observation",
             "Each point is a paired observation. Association alone does not establish cause."),
    "heatmap": ("Heatmap", "One measurement per group and label pair",
             "Read the value at each row and column. A dash marks missing data, not zero."),
    "treemap": ("Treemap", "Positive amounts suitable for area comparison",
             "Area is proportional to quantity. Groups partition the total."),
    "sankey": ("Sankey", "Weighted flows balance at every intermediate node",
             "Read left to right. Each ribbon width represents a quantity in the same unit."),
    "waterfall": ("Waterfall", "Signed amounts in input order",
             "Each signed change starts at the previous total. The last bar is the resulting sum."),
    "radar": ("Radar", "Values on a common 0–100 scale",
             "Axes share a scale from 0 to 100. Compare points on each axis, not polygon area."),
    "boxplot": ("Box plot", "A sample distribution for each object",
             "Boxes show interpolated quartiles and the median. Whiskers span the minimum and maximum."),
    "gantt": ("Gantt", "Tasks with start and end dates",
             "Dates are inclusive calendar days. Arrows mark declared finish-to-start dependencies."),
    "kanban": ("Kanban", "A recorded work state for each item",
             "Columns group work by recorded state. Their order does not establish transitions."),
    "schedule": ("Schedule network", "Durations and finish-to-start scheduling",
             "Finish-to-start dependencies use elapsed units from zero. Zero float marks a critical task."),
    "org": ("Organization chart", "Reporting roles with at most one manager",
             "Read manager to direct report. Separate roots need no inferred supervisor."),
    "traceability": ("Requirement traceability", "Requirements with ordered delivery roles",
             "Read requirements through design or implementation to tests. A link does not establish a passing test."),
    "journey": ("User journey", "User actions with touchpoints and ratings",
             "Stages follow the supplied order. Sentiment runs from −2 to +2 and requires a source."),
    "blueprint-service": ("Service blueprint", "User actions linked to visible and internal work",
             "Read one stage down through the line of visibility, then across stages."),
    "wardley": ("Wardley map", "Visibility and evolution for each component",
             "Higher positions are more visible to the user. Evolution increases to the right. Links follow dependencies."),
}

MEASURES = frozenset("bar line scatter heatmap treemap waterfall radar boxplot".split())
NO_LINKS = MEASURES | {"kanban", "journey", "blueprint-service"}
NUMERIC = {"value", "x", "stage", "visibility", "duration"}
ARRAYS = {"attributes", "methods", "samples"}
TEXT = set("group state start end ref hash action touchpoint pain front back support zone host change".split())
ATTRS = TEXT | NUMERIC | ARRAYS
CHANGES = {"added", "removed", "unchanged"}
UML_LINKS = {"extends", "implements", "depends", "associates", "composes", "aggregates"}
RANKS = {"requirement": 0, "design": 1, "implementation": 2, "test": 3}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def number(value, key):
    require(type(value) in (int, float) and abs(value) <= 2**53 - 1 and math.isfinite(value),
            f"{key} needs a finite number within the safe integer range")
    return value


def validate_values(graph, clean_text):
    for key in ("unit", "xLabel", "yLabel", "groupLabel", "valueLabel"):
        if key in graph:
            clean_text(graph[key], key)
    for n in graph["nodes"]:
        attrs = n.get("data", {})
        require(isinstance(attrs, dict) and attrs.keys() <= ATTRS, f"Unknown data fields or non-object at {n['id']}")
        for key, value in attrs.items():
            if key in NUMERIC:
                number(value, key)
            elif key in ARRAYS:
                require(isinstance(value, list), f"{key} needs an array")
                if key == "samples":
                    require(value, "samples needs at least one observation")
                for item in value:
                    (number if key == "samples" else clean_text)(item, key)
            else:
                clean_text(value, key)
        if "stage" in attrs:
            require(type(attrs["stage"]) is int and 1 <= attrs["stage"] <= 4, "stage must be an integer from 1 to 4")
        if "visibility" in attrs:
            require(type(attrs["visibility"]) is int and 0 <= attrs["visibility"] <= 100,
                    "visibility must be an integer from 0 to 100")
        for field in ("start", "end"):
            if field in attrs:
                require(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", attrs[field]), f"{field} needs YYYY-MM-DD")
                require(date.fromisoformat(attrs[field]).year >= 100, "Use a calendar year of at least 0100")
        if "start" in attrs and "end" in attrs:
            require(attrs["start"] <= attrs["end"], "Task ends before it starts")
        if "change" in attrs:
            require(attrs["change"] in CHANGES or attrs["change"] == "modified", "Unknown component change")
    for edge in graph["edges"]:
        if "value" in edge:
            require(number(edge["value"], "value") > 0, "A flow quantity must be positive")
        if "change" in edge:
            require(edge["change"] in CHANGES, "Unknown link change")


def topological(ids, edges):
    """Return a stable ordering. A cycle is not a compressed schedule."""
    outgoing = defaultdict(list)
    degree = Counter()
    for e in edges:
        outgoing[e["from"]].append(e["to"])
        degree[e["to"]] += 1
    queue = [key for key in ids if not degree[key]]
    for key in queue:
        for dest in outgoing[key]:
            degree[dest] -= 1
            if degree[dest] == 0:
                queue.append(dest)
    require(len(queue) == len(ids), "This view requires an acyclic graph")
    return queue


def compatible(graph, layout, *, drawing=True):
    """Validate an entire scenario. Never take an arbitrary prefix of a total."""
    nodes, edges = graph["nodes"], graph["edges"]
    ids = {n["id"]: i for i, n in enumerate(nodes)}
    data = [n.get("data", {}) for n in nodes]
    by_id = {key: data[i] for key, i in ids.items()}
    kinds = {n["id"]: n["kind"] for n in nodes}
    n = len(nodes)
    e = len(edges)

    def needs(*names):
        for item, row in zip(nodes, data):
            for name in names:
                require(name in row, f"{item['id']} needs data.{name} for {layout}")

    def roles(*allowed):
        require(set(kinds.values()) <= set(allowed), f"{layout} requires kinds from {', '.join(allowed)}")

    def budget(objects, links=0):
        require(not drawing or (n <= objects and e <= links),
                f"Split {layout} into scoped figures of up to {objects} records and {links} links")

    if layout in NO_LINKS:
        require(not edges, f"{layout} needs independent rows without relationship links")
    if layout != "sankey":
        require(not any("value" in edge for edge in edges), "Weighted flows need Sankey")
    if layout != "delta":
        require(not any("change" in edge for edge in edges), "Changed links need an architecture comparison")
    if layout in {"schedule", "git", "gantt", "sankey", "org", "traceability", "wardley"}:
        topological(ids, edges)
    if layout in MEASURES:
        needs("samples" if layout == "boxplot" else "value")
        budget(400 if layout in {"heatmap", "scatter"} else 100)
        if layout == "line":
            require(n >= 2, "A line needs at least two points")
            if any("x" in row for row in data):
                needs("x")
                require(len({v["x"] for v in data}) == n, "Repeated x coordinates need aggregation or scatter")
            require(len({v.get("group") for v in data}) == 1, "Choose one series for a line")
        elif layout == "scatter":
            needs("x")
        elif layout == "heatmap":
            needs("group")
            require(not drawing or len({v["group"] for v in data}) * len({row["label"] for row in nodes}) <= 4096,
                    "Select up to 4,096 heatmap cells including empty cells")
            require(len({(v["group"], node["label"]) for v, node in zip(data, nodes)}) == n,
                    "A heatmap needs one value per group and label")
        elif layout == "treemap":
            require(all(v["value"] > 0 for v in data), "Treemap areas must be positive")
            number(sum(v["value"] for v in data), "total")
        elif layout == "waterfall":
            running = 0
            for row in data:
                running = number(running + row["value"], "running total")
        elif layout == "radar":
            require(3 <= n <= 16 and all(0 <= v["value"] <= 100 for v in data),
                    "Use 3–16 radar axes on a shared 0–100 scale")
    elif layout == "sankey":
        budget(48, 120)
        require(edges and all("value" in edge for edge in edges), "Sankey needs a positive value on every link")
        incoming, outgoing = Counter(), Counter()
        for edge in edges:
            incoming[edge["to"]] += Fraction(str(edge["value"]))
            outgoing[edge["from"]] += Fraction(str(edge["value"]))
        number(float(sum(outgoing.values())), "flow sum")
        for key in ids:
            require(incoming[key] or outgoing[key], f"Flow endpoint {key} has no quantity")
            if incoming[key] and outgoing[key]:
                require(incoming[key] == outgoing[key],
                        f"Unbalanced flow at {key}. Name the missing source or sink.")
    elif layout == "git":
        budget(100, 200)
        roles("commit", "revision")
        require(all(ids[x["from"]] < ids[x["to"]] for x in edges), "Order parent commits before children")
        require(len({(x["from"], x["to"]) for x in edges}) == e, "Duplicate parent link")
    elif layout == "gantt":
        budget(24, 32)
        needs("start", "end")
        span = date.fromisoformat(max(v["end"] for v in data)) - date.fromisoformat(min(v["start"] for v in data))
        require(not drawing or span.days <= 365, "Choose up to 366 calendar days")
        require(all(by_id[x["from"]]["end"] < by_id[x["to"]]["start"] for x in edges),
                "Finish-to-start links need separate inclusive dates")
    elif layout == "kanban":
        budget(40)
        needs("state")
        require(not drawing or len({v["state"] for v in data}) <= 8, "Use at most eight states")
    elif layout in {"journey", "blueprint-service"}:
        budget(12)
        if layout == "journey":
            needs("action", "touchpoint", "value")
            require(all(type(v["value"]) is int and abs(v["value"]) <= 2 for v in data),
                    "Journey sentiment must be an integer from −2 to 2")
        else:
            needs("action", "front", "back", "support")
    elif layout == "wardley":
        budget(24, 32)
        needs("stage", "visibility")
    elif layout == "fishbone":
        budget(30, 29)
        roles("cause", "effect")
        heads = [key for key, k in kinds.items() if k == "effect"]
        require(len(heads) == 1 and n > 1, "Fishbone needs one effect and one or more causes")
        causes = ids.keys() - set(heads)
        require(all("group" in by_id[key] for key in causes), "Each cause needs a category in data.group")
        require(e == len(causes) and {x["from"] for x in edges} == causes and all(x["to"] == heads[0] for x in edges),
                "Link each cause to the effect exactly once")
    elif layout == "swimlane":
        budget(36, 50)
        roles("process", "start", "decision", "end")
        needs("group")
        require(edges, "Supply at least one handoff or step transition")
        for key, role in kinds.items():
            outgoing = {x["label"] for x in edges if x["from"] == key}
            if role == "decision":
                require(len(outgoing) >= 2, "A decision needs two distinct branch labels")
            if role == "end":
                require(not outgoing, "End steps cannot have outgoing transitions")
    elif layout == "schedule":
        budget(40, 64)
        needs("duration")
        require(all(v["duration"] >= 0 for v in data), "Duration must be nonnegative")
        number(sum(v["duration"] for v in data), "duration sum")
    elif layout == "org":
        budget(60, 59)
        roles("person", "role", "team")
        require(all(c <= 1 for c in Counter(x["to"] for x in edges).values()), "Each report needs a single manager")
    elif layout == "traceability":
        budget(48, 96)
        roles(*RANKS)
        require("requirement" in kinds.values(), "Provide a requirement")
        require(all(RANKS[kinds[x["from"]]] < RANKS[kinds[x["to"]]] for x in edges),
                "Trace forward from requirements through design or implementation to tests")
    elif layout == "uml":
        budget(32, 64)
        roles("class", "interface")
        require(all(x["label"] in UML_LINKS for x in edges), "UML needs named class relations")
        topological(ids, [x for x in edges if x["label"] in {"implements", "extends"}])
    elif layout == "state":
        budget(32, 64)
        roles("state", "initial", "final")
        require(all(kinds[x["from"]] != "final" and kinds[x["to"]] != "initial" for x in edges),
                "No transitions into an initial state or out of a final state")
    elif layout == "dataflow":
        budget(40, 64)
        roles("external", "process", "store")
        require(edges and all("process" in (kinds[x["from"]], kinds[x["to"]]) for x in edges),
                "Name the process on each data flow")
    elif layout == "deployment":
        budget(40, 64)
        needs("zone", "host")
    elif layout == "delta":
        budget(40, 80)
        needs("change")
        for x in edges:
            require("change" in x, "Declare the change on every link")
            for key in ("from", "to"):
                c = by_id[x[key]]["change"]
                require(c in ("unchanged", "modified") or c == x["change"], "A link cannot outlive its endpoint")
    else:
        raise ValueError(f"Unknown layout {layout}")


def choices(graph, requested="auto", *, drawing=True):
    """Return only valid alternatives. Domain-specific records take priority."""
    first = graph["nodes"][0]
    fields = set().union(*(n.get("data", {}) for n in graph["nodes"]))
    if any("value" in x for x in graph["edges"]):
        plans = ["sankey"]
    elif "change" in fields:
        plans = ["delta"]
    elif "stage" in fields or "visibility" in fields:
        plans = ["wardley"]
    elif "action" in fields:
        plans = ["blueprint-service", "journey"] if "front" in fields else ["journey", "blueprint-service"]
    elif "start" in fields or "end" in fields or "duration" in fields or "state" in fields:
        plans = ["gantt", "kanban", "schedule"]
    elif "samples" in fields:
        plans = ["boxplot"]
    elif "value" in fields:
        # Do not guess a categorical chart from incomplete coordinates.
        # An explicit layout validates the fields it actually uses below.
        if requested == "auto" and "x" in fields:
            require(all("x" in n.get("data", {}) for n in graph["nodes"]),
                    "Incomplete x coordinates. Supply every pair or select only categorical columns.")
        plans = (["scatter", "line"] if "x" in fields else ["heatmap"] if "group" in fields else [])
        if "x" not in fields:
            plans += ["bar", "line", "treemap", "waterfall", "radar"]
    elif "host" in fields or "zone" in fields:
        plans = ["deployment"]
    elif first["kind"] in ("cause", "effect"):
        plans = ["fishbone"]
    elif "group" in fields and first["kind"] in {"process", "start", "decision", "end"}:
        plans = ["swimlane"]
    else:
        plans = ["git", "uml", "state", "dataflow", "org", "traceability"]
    if requested != "auto":
        # Explicit intent may use a different facet of the same complete data.
        # Keep auto first so the reader can always return to its starting rule.
        compatible(graph, requested, drawing=drawing)
        if requested not in plans:
            plans.append(requested)
    available = {}
    reasons = []
    for name in dict.fromkeys(plans):
        try:
            compatible(graph, name, drawing=drawing)
        except ValueError as err:
            reasons.append(str(err))
        else:
            label, reason, guide = FORMATS[name]
            family = ("measures" if name in MEASURES else "sankey" if name == "sankey"
                      else "flows" if name in {"git", "swimlane", "fishbone"}
                      else "work" if name in {"gantt", "kanban", "journey", "blueprint-service", "wardley"}
                      else "structures")
            available[name] = dict(name=label, reason=reason, guide=guide, family=family)
    if not available:
        raise ValueError("No compatible record view. " + " / ".join(reasons))
    return available


def parse_cell(key, value):
    if key in NUMERIC or key == "samples":
        if key == "samples":
            return [parse_cell("value", item.strip()) for item in value.split("|")]
        if re.fullmatch(r"[+-]?[0-9]+", value):
            return int(value)
        if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", value):
            raise ValueError(f"Invalid number for {key}: {value}")
        return float(value)
    if key in ARRAYS:
        return [item.strip() for item in value.split("|")]
    return value


def table(corpus, column_map):
    """Import only named columns. Physical CSV line numbers survive quoted fields."""
    own = corpus.path.name
    reader = csv.reader(io.StringIO(corpus.read(corpus.path), newline=""), strict=True)
    headers = [key.strip() for key in next(reader, [])]
    require(headers and all(headers) and len(set(headers)) == len(headers), "Use distinct nonempty CSV headers")
    allowed = ATTRS | {"id", "label", "kind", "detail", "at", "from", "to", "relation", "status", "parents"}
    mapping = {h: h for h in headers if h in allowed}
    if column_map:
        # An explicit mapping is an allowlist, so unrelated source columns do not leak.
        mapping = {}
        for arg in column_map:
            key, sep, header = arg.partition("=")
            require(sep and header in headers and key in allowed and key not in mapping.values()
                    and header not in mapping, f"Expected a unique --column field=header pair: {arg}")
            mapping[header] = key
    else:
        require(len(mapping) == len(headers), "Unrecognized CSV columns. Select explicitly with --column field=header")
    selected = set(mapping.values())
    flows = {"from", "to", "value"} <= selected
    if flows:
        require(selected <= {"from", "to", "value", "relation", "status", "detail"},
                "Use from,to,value and optional relation,status,detail for weighted flows")
    else:
        require("label" in selected and not ({"from", "to"} & selected), "Expected label or from,to,value columns")
        require("parents" in selected or not ({"relation", "status"} & selected), "Relation fields need parents")
    graph = corpus.graph(corpus.path.stem, corpus.say("Source rows in {name}", name=own), "records")
    graph["version"] = 2
    seen = set()
    while True:
        line = reader.line_num + 1
        values = next(reader, None)
        if values is None:
            break
        if not values:
            continue
        loc = f"{own}:{line}"
        require(len(values) == len(headers), f"Wrong number of columns at {loc}")
        row = {mapping[h]: s.strip() for h, s in zip(headers, values) if h in mapping and s.strip()}
        status = row.pop("status", "observed")
        if flows:
            require({"from", "to", "value"} <= row.keys(), f"Incomplete flow at {loc}")
            for key in ("from", "to"):
                if row[key] not in seen:
                    seen.add(row[key])
                    graph["nodes"].append(dict(id=row[key], label=row[key], kind="endpoint", source=loc))
            graph["edges"].append(link(row["from"], row["to"], row.get("relation", "flows to"), loc,
                                       status, value=parse_cell("value", row["value"]),
                                       **({"detail": row["detail"]} if "detail" in row else {})))
        else:
            require("label" in row, f"Missing label at {loc}")
            require("id" not in selected or "id" in row, f"Missing id at {loc}")
            key = row.get("id", str(line))
            node = dict(id=key, label=row["label"], kind=row.get("kind", "record"), source=loc)
            node.update({k: row[k] for k in ("at", "detail") if k in row})
            node["data"] = {k: parse_cell(k, v) for k, v in row.items() if k in ATTRS}
            graph["nodes"].append(node)
            if "parents" in row:
                require("id" in selected, "Rows with parents need explicit id values")
                for parent in row["parents"].split("|"):
                    graph["edges"].append(link(parent.strip(), key, row.get("relation", "precedes"), loc, status))
    return graph
