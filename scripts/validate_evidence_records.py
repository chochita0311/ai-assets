#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["jsonschema>=4.18,<5", "markdown-it-py>=3,<5", "html5lib>=1.1,<2"]
# ///
"""Check the public improvement-record collection and its historical subject hashes."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from evidence_subjects import historical_package, is_package, package_hashes


DOMAINS = {"agents", "harness", "policies", "skills"}
SECTIONS = (
    "context and applicability", "evidence and evaluation", "work and acceptance",
    "outcome and reuse", "history",
)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError(f"{value} is not a JSON value")


def narrative_content(html):
    """Find visible text, images and attachment links in the rendered fragment."""
    import html5lib

    elements = [html5lib.parseFragment(html, namespaceHTMLElements=False)]
    present, links = False, []
    while elements:
        node = elements.pop()
        if (not isinstance(node.tag, str) or node.tag in ("script", "style", "template")
                or "hidden" in node.attrib):
            continue
        # A child's tail belongs to its visible parent, even when the child is hidden.
        if (node.text or "").strip() or any((child.tail or "").strip() for child in node):
            present = True
        if node.tag in ("a", "img"):
            if node.tag == "img":
                present = True
            target = node.get("src" if node.tag == "img" else "href")
            if target:
                links.append((node.tag, target))
        elements.extend(reversed(node))
    return present, links


def markdown_sections(tokens):
    name = None
    start = 0
    first_line = 0
    for index, token in enumerate(tokens):
        if token.type != "heading_open" or token.level != 0 or token.tag not in ("h1", "h2"):
            continue
        if name is not None:
            yield name, tokens[start:index], slice(first_line, token.map[0])
        name = None
        if token.tag == "h2":
            title = tokens[index + 1].children
            name = "".join(t.content for t in title if t.type in ("text", "code_inline")).strip().casefold()
        start = index + 3  # heading_open, inline title, heading_close
        first_line = token.map[1]
    if name is not None:
        yield name, tokens[start:], slice(first_line, None)


def check_sections(body, links=None, sections=None):
    from markdown_it import MarkdownIt

    markdown = MarkdownIt("commonmark").enable("table")
    document = markdown.parse(body)
    required = [section for section in markdown_sections(document) if section[0] in SECTIONS]
    if tuple(name for name, _, _ in required) != SECTIONS:
        raise ValueError("missing, duplicate or out-of-order required narrative section")
    lines = body.split("\n")
    for name, tokens, source in required:
        present, _ = narrative_content(markdown.renderer.render(tokens, markdown.options, {}))
        if not present:
            raise ValueError(f"empty required section {name!r}")
        if sections is not None:
            # Reference definitions can sit after the last rendered block.
            sections[name] = "\n".join(lines[source]).strip("\n")
    if links is not None:
        _, rendered_links = narrative_content(markdown.renderer.render(document, markdown.options, {}))
        links.extend(rendered_links)


def read_record(text, validator, *, links=None, sections=None):
    parts = text.split("\n---\n", 1) if text.startswith("---\n") else []
    if len(parts) != 2:
        raise ValueError("expected JSON front matter between --- lines")
    metadata = json.loads(parts[0][4:], object_pairs_hook=unique_keys, parse_constant=invalid_constant)
    error = next(validator.iter_errors(metadata), None)
    if error:
        raise ValueError(f"{error.json_path}: {error.message}")
    if metadata["audience"] != "public" or metadata["adoption"]["public_fitness"] != "approved":
        raise ValueError("public records require public audience and approved public fitness")
    check_sections(parts[1], links, sections)
    return metadata


def attachment_paths(evidence, target, resolved):
    """Include each internal link whose retargeting can change the attachment."""
    paths = {target, resolved}
    pending = [target] if target != resolved else []
    visited = set()
    while pending:
        path = pending.pop()
        # Keep raw link components. In a destination like current/../report,
        # the filesystem follows current before taking the parent step.
        for prefix in (path, *path.parents):
            if prefix == evidence:
                break
            if not prefix.is_symlink():
                continue
            link = prefix.parent.resolve() / prefix.name
            if link in visited:
                continue
            visited.add(link)
            if link.is_relative_to(evidence):
                paths.add(link)
            pending.append(link.parent / link.readlink())
    return paths


def attachment_errors(evidence, record_path, links, attachments=None):
    for tag, href in sorted(set(links)):
        url = urlsplit(href)
        path = unquote(url.path)
        if url.scheme or url.netloc or not path or path.startswith("/"):
            continue
        target = Path(os.path.normpath(record_path.parent / path))
        if not target.is_relative_to(evidence):
            continue
        try:
            resolved = target.resolve()
            if not resolved.is_relative_to(evidence):
                yield f"evidence attachment resolves outside evidence/: {href}"
                continue
            if path.endswith("/"):
                present = tag != "img" and target.is_dir()
            else:
                present = target.is_file() or (tag == "a" and target.is_dir())
            if present and attachments is not None:
                attachments.update(p.relative_to(evidence.parent).as_posix()
                                   for p in attachment_paths(evidence, target, resolved))
        except (OSError, RuntimeError, ValueError):
            present = False
        if not present:
            yield f"unresolved evidence attachment: {href}"


def catalog_entries(path):
    from markdown_it import MarkdownIt

    rows = {}
    found_section = False
    catalog_url = path.resolve().as_uri()
    directory_url = catalog_url.rsplit("/", 1)[0] + "/"
    markdown = MarkdownIt("commonmark").enable("table")
    for name, tokens, _ in markdown_sections(markdown.parse(path.read_text(encoding="utf-8"))):
        if name != "select records":
            continue
        found_section = True
        for index, token in enumerate(tokens):
            # Only body rows of a top-level table belong to the catalog.
            if token.type != "tr_open" or token.level != 2 or tokens[index + 1].type != "td_open":
                continue
            cell = [part for part in tokens[index + 2].children or []
                    if part.type not in ("em_open", "em_close", "strong_open", "strong_close")
                    and not (part.type == "text" and not part.content)]
            if (len(cell) < 3 or cell[0].type != "link_open" or cell[-1].type != "link_close"
                    or any(part.type not in ("text", "code_inline") for part in cell[1:-1])):
                raise ValueError(f"line {token.map[0] + 1}: malformed record row")
            identity = "".join(part.content for part in cell[1:-1])
            if identity in rows:
                raise ValueError(f"line {token.map[0] + 1}: malformed or duplicate record row")
            href = cell[0].attrGet("href")
            url = urlsplit(href)
            if not (url.scheme or href.startswith("/") or url.query or url.fragment):
                href = urljoin(catalog_url, href).removeprefix(directory_url)
            rows[identity] = href
    if not found_section:
        raise ValueError("missing Select Records section in the public catalog")
    return rows


def git_object(root, operation, revision):
    return subprocess.run(
        ["git", "--no-replace-objects", "-C", str(root), "cat-file", operation, revision],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )


def check_pin(root, subject):
    revision, digest = subject["source_revision"], subject["content_sha256"]
    if revision is None or digest is None:
        return "no pair", ""
    key = subject["key"]
    commit = git_object(root, "-t", revision)
    if commit.returncode:
        return "unverified", f"{revision} unavailable in this checkout"
    if commit.stdout.strip() != b"commit":
        return "invalid", f"{revision} is not a commit"
    if is_package(key) and git_object(root, "-t", f"{revision}:{key}").stdout.strip() == b"tree":
        try:
            files = historical_package(root, key, revision)
        except (OSError, ValueError) as error:
            return "unverified", f"{key} at {revision}: {error}"
        if digest not in package_hashes(key, files).values():
            return "invalid", f"{key} at {revision}: package SHA-256 mismatch"
        return "verified", ""
    blob = git_object(root, "blob", f"{revision}:{key}")
    if blob.returncode:
        return "unverified", f"{key} at {revision} is not an available file blob"
    if hashlib.sha256(blob.stdout).hexdigest() != digest:
        return "invalid", f"{key} at {revision}: SHA-256 mismatch"
    return "verified", ""


def load_collection(root, validator):
    root = root.resolve()
    evidence = root / "evidence"
    catalog = catalog_entries(evidence / "README.md")
    records = {}
    relations = []
    errors, gaps = [], []
    pins = Counter()
    for path in sorted(evidence.rglob("*.md")):
        relative = path.relative_to(evidence)
        text = path.read_text(encoding="utf-8")
        if len(relative.parts) != 3 or relative.parts[0] not in DOMAINS:
            if text.startswith("---\n") and re.search(
                r'"format"\s*:\s*"ai-assets-improvement-record"', text.split("\n---\n", 1)[0]
            ):
                errors.append(f"{relative}: record outside a public owner/component directory")
            continue
        try:
            links = []
            sections = {}
            record = read_record(text, validator, links=links, sections=sections)
            attachments = set()
            errors.extend(f"{relative}: {error}"
                          for error in attachment_errors(evidence, path, links, attachments))
        except ValueError as error:
            errors.append(f"{relative}: {error}")
            continue
        identity = record["record_id"]
        if identity in records:
            errors.append(f"{relative}: duplicate ID {identity} also in {records[identity]['path']}")
        records[identity] = {"path": relative.as_posix(), "metadata": record,
                             "sections": sections, "attachments": attachments}
        for related in record["relations"].values():
            relations.extend((identity, target) for target in related)
        for subject in record["subjects"]:
            status, message = check_pin(root, subject)
            pins[status] += 1
            if status == "invalid":
                errors.append(f"{relative}: {message}")
            elif status == "unverified":
                gaps.append(f"{relative}: {message}")
    for identity in sorted(records.keys() | catalog.keys()):
        location = records.get(identity, {}).get("path")
        if location != catalog.get(identity):
            errors.append(f"{identity}: record {location!r}, catalog {catalog.get(identity)!r}")
    for identity, target in relations:
        if target not in records:
            errors.append(f"{identity}: unresolved related record {target}")
    return records, pins, errors, gaps


def validate(root, validator):
    records, pins, errors, gaps = load_collection(root, validator)
    return len(records), pins, errors, gaps


def record_validator(root):
    from jsonschema import Draft202012Validator

    schema = json.loads((root / "harness/schemas/improvement-record.schema.json").read_bytes(),
                        object_pairs_hook=unique_keys, parse_constant=invalid_constant)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def main():
    from jsonschema.exceptions import SchemaError

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1],
                        help="ai-assets checkout to check (default: this checkout)")
    root = parser.parse_args().root.resolve()
    try:
        count, pins, errors, gaps = validate(root, record_validator(root))
    except (OSError, ValueError, SchemaError) as error:
        parser.exit(1, f"ERROR: {error}\n")
    for issue in errors:
        print(f"ERROR: {issue}", file=sys.stderr)
    for gap in gaps:
        print(f"UNVERIFIED: {gap}", file=sys.stderr)
    print(f"{count} record IDs; subject hashes: {pins['verified']} verified, "
          f"{pins['no pair']} without a revision/digest pair, {len(gaps)} unavailable; "
          f"{len(errors)} errors.")
    return 1 if errors else 2 if gaps else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ModuleNotFoundError as error:
        if error.name not in ("jsonschema", "markdown_it", "html5lib"):
            raise
        sys.exit("Run with uv run scripts/validate_evidence_records.py to load its declared dependencies.")
