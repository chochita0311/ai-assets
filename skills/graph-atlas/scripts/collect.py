"""Read local sources without importing project code or following links on disk."""

import ast
import hashlib
import json
import os
import posixpath
import re
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit


class Corpus:
    def __init__(self, path, lang="en", exclude=()):
        if path.is_symlink():
            raise ValueError("Supply the intended source directly, not a symlink")
        self.path = path.resolve(strict=True)
        self.root = self.path if self.path.is_dir() else self.path.parent
        self.lang = lang
        self.messages = {}
        if lang == "ko":
            catalog = Path(__file__).resolve().parents[1] / "assets/locales/collector.ko.json"
            self.messages = json.loads(catalog.read_text(encoding="utf-8"))
        self.digests = {}
        self.warnings = []
        self.exclude = set()
        for value in exclude:
            item = Path(value)
            if item.is_absolute() or ".." in item.parts or not item.parts:
                raise ValueError(f"Expected a relative file or subtree: {value}")
            self.exclude.add(item)
            self.warnings.append(self.say("Excluded · {item}", item=item))

    def say(self, message, **values):
        return self.messages.get(message, message).format(**values)

    def read(self, path):
        if not path.is_file() or path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Expected a regular file inside the selected root: {path.name}")
        raw = path.read_bytes()
        self.digests[path.relative_to(self.root).as_posix()] = hashlib.sha256(raw).hexdigest()
        return raw.decode("utf-8-sig")

    def paths(self, match, skipped=None):
        if not self.path.is_dir():
            raise ValueError("Supply a source directory")
        skip = {"node_modules", "target", "dist", "build", "vendor", "__pycache__", "venv", "coverage"}

        def fail(error):
            raise error

        for base, dirs, names in os.walk(self.root, onerror=fail):
            folder = Path(base)
            rel = folder.relative_to(self.root)
            previous = len(dirs)
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in skip
                             and rel / d not in self.exclude and not (folder / d).is_symlink())
            if skipped is not None:
                skipped["pruned_directories"] += previous - len(dirs)
            for name in sorted(names):
                if name.startswith(".") or rel / name in self.exclude or (folder / name).is_symlink():
                    if skipped is not None:
                        skipped["excluded_files"] += 1
                elif match(name):
                    path = folder / name
                    yield path.relative_to(self.root).as_posix(), path
                elif skipped is not None:
                    skipped["unsupported_files"] += 1

    def files(self, match):
        for key, path in self.paths(match):
            yield key, self.read(path)

    def graph(self, title, summary, view="map"):
        return dict(version=1, title=title, summary=summary, view=view, lang=self.lang,
                    nodes=[], edges=[], warnings=self.warnings)


def link(start, end, label, source, status="observed", **extra):
    return {"from": start, "to": end, "label": label, "source": source, "status": status, **extra}


# Deliberately line-oriented. Preserve line numbers for evidence and report unsupported links.
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
QUOTE = re.compile(r"(?: {0,3}>[ \t]?)+")
# A code example in a label can contain an index such as items[0].
LABEL_TEXT = r"(?:[^\[\]\n]|\[[^\[\]\n]*\])"
INLINE = re.compile(
    rf"(?<![!\\])(?:\[\[([^\[\]\n]+)\]\]|\[{LABEL_TEXT}*\]\("
    r"(?:<([^>]+)>|((?:[^()\s]|\([^()]*\))+))"
    rf"""(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)|\[({LABEL_TEXT}+)\]\[([^\[\]]*)\])"""
)
DEFINITION = re.compile(
    r"^ {0,3}\[([^\[\]]+)\]:\s*(?:<([^>]+)>|(\S+?))"
    r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^)]*\)))?\s*$"""
)


def reference_id(label):
    return " ".join(label.casefold().split())


def visible_lines(text, headings=False, *, literal_headings=False):
    fence = None
    fence_depth = 0
    comment = False
    for line_no, line in enumerate(text.splitlines(), 1):
        # A fence in a quote ends with its container. A nested marker in
        # sample code must not close a fence at a shallower quote depth.
        quote = QUOTE.match(line)
        depth = quote[0].count(">") if quote else 0
        content = line[quote.end():] if quote else line
        if fence and depth < fence_depth:
            fence = None
        if fence:
            if depth == fence_depth and re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", content):
                fence = None
            continue
        if not comment and (match := FENCE.match(content)):
            fence, fence_depth = match[1], depth
            continue
        if comment:
            if "-->" not in line:
                continue
            line = line.split("-->", 1)[1]
            comment = False
        if line.startswith(("    ", "\t")):
            continue
        # Recognize a real heading before stripping inline formatting.
        # A quoted example such as `## Sample` is ordinary body text.
        if not headings or (not literal_headings and re.match(r" {0,3}#{1,6}\s", line)):
            line = re.sub(r"(`+)(.*?)\1", r"\2" if headings else "", line)
        line = re.sub(r"<!--.*?-->", "", line)
        if "<!--" in line:
            line = line.split("<!--", 1)[0]
            comment = True
        yield line_no, line


def markdown(name):
    return name.lower().endswith((".md", ".markdown"))


def outline(corpus):
    """Use only the named document. A heading hierarchy says nothing about step order."""
    graph = corpus.graph(
        corpus.path.stem,
        corpus.say("Outline of one file. Arrows show heading containment. Other files were not read."))
    name = corpus.path.name
    graph["nodes"].append(dict(id=name, label=name, kind="document", source=name))
    stack = [(0, name)]
    for number, line in visible_lines(corpus.read(corpus.path), True):
        match = re.fullmatch(r" {0,3}(#{1,6})\s+(.+?)\s*", line)
        if not match:
            continue
        level = len(match[1])
        title = re.sub(r"\s+#+$", "", match[2]).strip()
        if not title:
            continue
        while stack[-1][0] >= level:
            stack.pop()
        key = f"{name}:{number}"
        graph["nodes"].append(dict(id=key, label=title, kind="section", source=key))
        graph["edges"].append(link(stack[-1][1], key, "contains", key))
        stack.append((level, key))
    if not graph["edges"]:
        graph["warnings"].append(corpus.say("No # headings. Review the text to model its claims."))
    return graph


def documents(corpus, external, code_ids=(), *, sources=None):
    graph = corpus.graph(
        corpus.say("Document links"),
        corpus.say("Arrows follow written links. A link does not establish agreement."))
    docs = dict(corpus.files(markdown)) if sources is None else sources
    paths = defaultdict(list)
    linked = set()
    for key, text in docs.items():
        path = PurePosixPath(key)
        paths[path.stem].append(key)
        title = next(((n, re.sub(r"\s+#+\s*$", "", line[2:]).strip()) for n, line in visible_lines(text, True)
                      if line.startswith("# ") and line[2:].strip()), (1, path.stem))
        graph["nodes"].append(dict(id=key, label=title[1] or path.stem, kind="document",
                                   source=f"{key}:{title[0]}"))
    titles = Counter(node["label"] for node in graph["nodes"])
    copies = Counter((node["label"], PurePosixPath(node["id"]).name) for node in graph["nodes"])
    for node in graph["nodes"]:
        title = node["label"]
        if titles[title] > 1:
            filename = PurePosixPath(node["id"]).name
            node["label"] += " · " + (node["id"] if copies[title, filename] > 1 else filename)
    ignored_urls = 0
    for key, content in docs.items():
        definitions = {}
        lines = list(visible_lines(content))
        for n, line in lines:
            if match := DEFINITION.fullmatch(line):
                ident, bracketed, plain = match.groups()
                definitions.setdefault(reference_id(ident), (bracketed or plain, n))
        for n, line in lines:
            if DEFINITION.fullmatch(line):
                continue
            origin = f"{key}:{n}"
            for match in INLINE.finditer(line):
                wiki, bracketed, plain, label, ref = match.groups()
                source = origin
                if label is not None:
                    ident = reference_id(ref or label)
                    if ident not in definitions:
                        corpus.warnings.append(f"{origin} · unresolved reference label")
                        continue
                    raw, line_number = definitions[ident]
                    source += f" · {key}:{line_number}"
                else:
                    raw = wiki.split("|", 1)[0].strip() if wiki else bracketed or plain
                try:
                    parts = urlsplit(raw)
                except ValueError:
                    corpus.warnings.append(f"{origin} · malformed target")
                    continue
                if parts.scheme or parts.netloc:
                    if not external or parts.scheme not in ("http", "https") or not parts.hostname:
                        ignored_urls += 1
                        continue
                    # Keep different URL identities separate even when their displayed host is the same.
                    dest = "url:" + hashlib.sha256(raw.encode()).hexdigest()
                    if dest not in linked:
                        linked.add(dest)
                        graph["nodes"].append(dict(id=dest, label=parts.hostname, kind="URL",
                                                   source=source, detail=dest[:12]))
                    graph["edges"].append(link(key, dest, "links", source))
                    continue
                path = unquote(parts.path)
                if path.startswith("/") or "\\" in path:
                    corpus.warnings.append(f"{origin} · outside relative-link scope")
                    continue
                base = posixpath.dirname(key)
                dest = posixpath.normpath(posixpath.join(base, path)) if path else key
                if wiki and path:
                    choices = {p for p in (dest, dest + ".md", path, path + ".md") if p in docs}
                    if "/" not in path:
                        choices.update(paths[PurePosixPath(path).stem])
                    if len(choices) != 1:
                        corpus.warnings.append(f"{origin} · wiki target matches {len(choices)} files")
                        continue
                    dest = choices.pop()
                if dest not in docs and dest not in code_ids:
                    readme = posixpath.normpath(posixpath.join(dest, "README.md"))
                    if readme in docs:
                        dest = readme
                    else:
                        corpus.warnings.append(f"{origin} · missing or outside selected documents")
                        continue
                detail = ("#" + parts.fragment) if parts.fragment else ""
                relation = "within-page" if dest == key and detail else "wiki" if wiki else "links"
                graph["edges"].append(link(key, dest, relation, source,
                                           **({"detail": detail} if detail else {})))
    if ignored_urls:
        message = "{count} nonlocal link excluded" if ignored_urls == 1 else "{count} nonlocal links excluded"
        corpus.warnings.append(corpus.say(message, count=ignored_urls))
    return graph


def python_edges(files, corpus, import_root=None):
    root = PurePosixPath(import_root or ".")
    if root.is_absolute() or ".." in root.parts:
        raise ValueError("--python-root must be a relative directory inside the selected tree")
    modules = defaultdict(list)
    packages = {}
    for path in files:
        if path.endswith(".py") and root in PurePosixPath(path).parents:
            parts = PurePosixPath(path).relative_to(root).with_suffix("").parts
            packages[path] = list(parts[:-1])
            if not all(part.isidentifier() for part in parts):
                continue
            name = ".".join(parts)
            modules[name.removesuffix(".__init__")].append(path)
    if import_root is not None and not packages:
        raise ValueError("--python-root contains no selected Python files")
    if root.parts:
        corpus.warnings.append(corpus.say("Python import root · {root}", root=root))
    for path, text in files.items():
        if not path.endswith(".py"):
            continue
        try:
            tree = ast.parse(text, filename=path)
        except SyntaxError as exc:
            corpus.warnings.append(f"{path}:{exc.lineno} · Python parse failed")
            continue
        package = packages.get(path, [])
        for stmt in ast.walk(tree):
            if isinstance(stmt, ast.Import):
                names = [a.name for a in stmt.names]
            elif isinstance(stmt, ast.ImportFrom):
                if stmt.level > len(package):
                    corpus.warnings.append(f"{path}:{stmt.lineno} · relative import outside root")
                    continue
                prefix = package[:len(package) + 1 - stmt.level] if stmt.level else []
                if stmt.module:
                    prefix.append(stmt.module)
                # A name imported from a module may be an attribute. Only name a child
                # directly for "from . import child" when an actual child file exists.
                names = [".".join(prefix)] if stmt.module else [
                    ".".join(prefix + [a.name]) for a in stmt.names]
            else:
                continue
            for name in names:
                files_for_name = modules.get(name, [])
                if len(files_for_name) == 1:
                    yield link(path, files_for_name[0], "imports", f"{path}:{stmt.lineno}", detail=name)
                elif len(files_for_name) > 1:
                    corpus.warnings.append(f"{path}:{stmt.lineno} · ambiguous module {name}")


def code(corpus, kind_filter=None, python_root=None):
    graph = corpus.graph(
        corpus.say("Local dependencies"),
        corpus.say("Static Python imports, local package declarations and Cargo paths. No runtime calls."))
    if kind_filter:
        graph["summary"] = {
            "cargo": corpus.say("Arrows follow local Cargo path declarations."),
            "python": corpus.say("Arrows follow local Python imports. Execution is unverified."),
            "npm": corpus.say("Package names match. Verify resolution with the lockfile.")
        }[kind_filter]

    def match(name):
        kind = {"package.json": "npm", "Cargo.toml": "cargo"}.get(name)
        if name.endswith(".py"):
            kind = "python"
        return kind is not None and kind_filter in (None, kind)

    files = dict(corpus.files(match))
    packages = defaultdict(list)
    manifests = {}
    for path, text in files.items():
        if path.endswith(".py"):
            parts = PurePosixPath(path).with_suffix("").parts
            label = ".".join(parts) if all(p.isidentifier() for p in parts) else path
            kind = "Python"
        elif path.endswith("package.json"):
            data = json.loads(text)
            label = data.get("name") or path
            if data.get("name"):
                packages[label].append(path)
            manifests[path] = data
            kind = "npm"
        else:
            try:
                import tomllib
            except ImportError:
                raise ValueError("Cargo.toml requires Python 3.11 or later") from None
            data = tomllib.loads(text)
            if "package" not in data:
                continue
            manifests[path] = data
            label = data["package"]["name"]
            kind = "Cargo"
        graph["nodes"].append(dict(id=path, label=label, kind=kind, source=path))
    graph["edges"].extend(python_edges(files, corpus, python_root))
    for path, data in manifests.items():
        cargo = path.endswith("Cargo.toml")
        sections = (("dependencies", "dev-dependencies", "build-dependencies") if cargo else
                    ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"))
        for section in sections:
            for name, spec in data.get(section, {}).items():
                if cargo:
                    if not isinstance(spec, dict) or not spec.get("path"):
                        continue
                    dest = posixpath.normpath(posixpath.join(posixpath.dirname(path), spec["path"], "Cargo.toml"))
                    if dest not in manifests:
                        corpus.warnings.append(f"{path} · dependency outside selected packages: {name}")
                        continue
                    status = "observed"
                else:
                    if not packages.get(name):
                        continue
                    if len(packages[name]) != 1:
                        corpus.warnings.append(f"{path} · ambiguous package {name}")
                        continue
                    dest = packages[name][0]
                    # Name equality does not prove the package manager resolved this workspace copy.
                    status = "inferred"
                graph["edges"].append(link(path, dest, section, f"{path} · {section}.{name}", status))
    return graph


def mixed_directory(corpus, external=False, python_root=None):
    """Combine supported source families only where a literal link connects them."""
    packages = code(corpus, python_root=python_root)
    graph = documents(corpus, external, {n["id"] for n in packages["nodes"]})
    graph["nodes"].extend(packages["nodes"])
    graph["edges"].extend(packages["edges"])
    graph["title"] = corpus.say("Documents and code")
    graph["summary"] = corpus.say(
        "Written links and local static dependencies. Package name matches need resolution checks.")
    return graph


def focus(corpus, data, case):
    """Project an exported LocalBrain focus, never its backing DB or setup SQL."""
    locator = corpus.path.name
    if case is None and "cases" in data:
        raise ValueError("Select a workflow fixture with --case NAME")
    if case is not None:
        matches = [c for c in data["cases"] if c["name"] == case]
        if len(matches) != 1:
            raise ValueError("Select exactly one named fixture case")
        data = matches[0]["expected"]
        locator += f" · {case} · expected"
    if data.get("projection_version") != "localbrain.workflow-focus.v1" or data.get("status") != "ready":
        raise ValueError("Expected a ready localbrain.workflow-focus.v1 projection")
    graph = corpus.graph(
        corpus.say("Sessions and their sources"),
        corpus.say("Follow recorded references. A suggested continuation is a candidate."))
    authorities = {"observed": "observed", "deterministic-candidate": "inferred",
                   "user-confirmed": "confirmed", "explicit-organization": "confirmed"}
    changes = defaultdict(list)
    for i, assertion in enumerate(data.get("assertions", [])):
        pair = (assertion["source_episode_key"], assertion.get("target_episode_key"))
        action = "undo" if assertion.get("is_undo") else assertion["assertion_kind"]
        changes[pair].append(f"assertions[{i}] · {action} · {assertion['resolution']} · "
                             f"{assertion['before_meaning']} → {assertion['after_meaning']}")
    keys = {}
    for i, row in enumerate(data["episodes"]):
        episode = row["episode"]
        sid = f"session:{episode['session_id']}"
        if episode["episode_key"] in keys:
            raise ValueError("Duplicate episode key")
        keys[episode["episode_key"]] = sid
        branch = episode.get("git_branch")
        if branch is not None and not isinstance(branch, str):
            raise ValueError(f"Expected a branch name at episodes[{i}].episode.git_branch")
        branch = (branch or "").strip()
        workspace = episode.get("workspace_name")
        detail = " · ".join(str(s) for s in (corpus.say("Workspace · {name}", name=workspace) if workspace else None,
                                             corpus.say("Checkout ref · HEAD") if branch == "HEAD" else None,
                                             episode.get("lifecycle_state"),
                                             episode.get("closure_reason"), episode.get("authority"),
                                             *changes.pop((episode["episode_key"], None), [])) if s)
        started = episode.get("observed_start_at")
        graph["nodes"].append(dict(id=sid, label=episode.get("display_title") or sid,
                                   kind="session", source=f"{locator} · episodes[{i}]",
                                   **({"gitBranch": branch} if branch and branch != "HEAD" else {}),
                                   **({"at": started} if started else {}),
                                   **({"detail": detail} if detail else {})))
    selected = data.get("selected_episode_key")
    if selected in keys:
        graph["anchor"] = keys[selected]
    elif selected:
        corpus.warnings.append("Selected episode is outside the retained set")
    for item in ("episode", "candidate", "branch_root"):
        observed = data.get(f"{item}_observed_total")
        retained = data.get(f"{item}_retained_total")
        if retained != observed:
            corpus.warnings.append(f"{item} · {retained}/{observed} retained")
    if data.get("diagnostics") or data.get("assertion_diagnostics"):
        corpus.warnings.append("Input reports diagnostics. Inspect the projection before sharing.")
    for i, edge in enumerate(data["relations"]):
        # The source and target in the effective projection win over chronological guesses.
        pair = (edge["source_episode_key"], edge["target_episode_key"])
        why = [r["kind"] for r in edge["reasons"]]
        graph["edges"].append(link(keys[edge["source_episode_key"]], keys[edge["target_episode_key"]],
                                   edge["kind"], f"{locator} · relations[{i}]", authorities[edge["authority"]],
                                   detail=" · ".join([edge["authority"], *why, *changes.pop(pair, [])])))
    if changes:
        corpus.warnings.append("Some assertions have no matching effective relation. See the focus export.")
    resources = {}
    for i, row in enumerate(data["episodes"]):
        sid = keys[row["episode"]["episode_key"]]
        if row.get("evidence_partial"):
            corpus.warnings.append(f"{sid} · partial evidence ({row.get('evidence_retained_total')}"
                                   f"/{row.get('evidence_observed_total')})")
        for j, group in enumerate(row["evidence_groups"]):
            family = group["source_family"]
            for limit in ("stale", "partial"):
                if group.get(limit):
                    corpus.warnings.append(f"{sid} · {family} · {limit}")
            for k, item in enumerate(group["items"]):
                loc = f"{locator} · episodes[{i}].evidence_groups[{j}].items[{k}]"
                identity = (family, item.get("source_id"), item["evidence_key"])
                if identity not in resources:
                    rid = "ref:" + hashlib.sha256(json.dumps(identity).encode()).hexdigest()
                    resources[identity] = rid
                    graph["nodes"].append(dict(id=rid, label=item.get("identity") or item["evidence_key"],
                                               kind=family, source=loc))
                info = [item["authority"], item.get("availability"), item.get("observed_at"),
                        "stale" if group.get("stale") else None]
                graph["edges"].append(link(sid, resources[identity], item["evidence_kind"], loc,
                                           authorities[item["authority"]],
                                           detail=" · ".join(x for x in info if x)))
    return graph


def graphify(corpus, data):
    """Read Graphify's node-link snapshots, including legacy direction markers."""
    graph = corpus.graph(
        corpus.say("Graphify snapshot"),
        corpus.say("Recorded graph relationships. Recheck the corresponding source revision."))
    collection = "links" if "links" in data else "edges"
    if "links" in data and "edges" in data:
        raise ValueError("Ambiguous Graphify edge collections")
    if data.get("hyperedges"):
        corpus.warnings.append("Hyperedges are outside the pairwise view")
    if data.get("built_at_commit"):
        corpus.warnings.append(f"Graphify revision · {data['built_at_commit']}")

    def location(item, index):
        return " · ".join(str(x) for x in (f"{corpus.path.name} · {index}",
                                           item.get("source_file"), item.get("source_location")) if x)

    for i, node in enumerate(data["nodes"]):
        graph["nodes"].append(dict(id=node["id"], label=node.get("label") or node["id"],
                                   kind=node.get("file_type") or "item", source=location(node, f"nodes[{i}]")))
    for i, edge in enumerate(data[collection]):
        source, target = edge["source"], edge["target"]
        if "_src" in edge or "_tgt" in edge:
            if {edge["_src"], edge["_tgt"]} != {source, target}:
                raise ValueError(f"Inconsistent Graphify endpoints at {i}")
            source, target = edge["_src"], edge["_tgt"]
        confidence = edge.get("confidence", "unknown")
        status = "observed" if confidence == "EXTRACTED" else "inferred"
        graph["edges"].append(link(source, target, edge["relation"], location(edge, f"{collection}[{i}]"),
                                   status, detail=f"Graphify · {confidence}"))
    return graph
