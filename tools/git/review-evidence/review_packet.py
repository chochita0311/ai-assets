#!/usr/bin/env python3
"""Prepare or recheck private, read-only review inputs. Never execute a candidate."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import stat
import subprocess
import unicodedata

from unittest_log import analyze, summary


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def git(root, *args, stdin=None):
    command = ["git", "--no-optional-locks", "--no-replace-objects", "--no-lazy-fetch",
               "-c", "core.fsmonitor=false", *args]
    result = subprocess.run(command, cwd=root, input=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip() or "Git command failed")
    return result.stdout


def repository(path):
    if any(k in os.environ for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                                     "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY")):
        raise ValueError("use a checkout without Git directory or index overrides")
    root = path.resolve(strict=True)
    top = git(root, "rev-parse", "--show-toplevel").decode().removesuffix("\n")
    if root != Path(top).resolve():
        raise ValueError("--repo must be the checkout root")
    return root


@contextmanager
def destination(root, path):
    # Create only a new private child of an existing directory. Never reuse old output.
    out = path.parent.resolve(strict=True) / path.name
    common = git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    common_dir = Path(common.decode().removesuffix("\n")).resolve()
    if any((p / ".git").exists() or p.samefile(root) or p.samefile(common_dir) for p in out.parents):
        raise ValueError("choose new private output outside the checkout and its Git data")
    if any(((p / "packet.json").exists() and (p / "manifest.json").exists()) or
           ((p / "results.json").exists() and (p / "raw.log").exists()) for p in out.parents):
        raise ValueError("keep packets and results in separate directories")
    out.mkdir(mode=0o700)
    try:
        yield out
    except BaseException:
        shutil.rmtree(out)
        raise


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(data)
    path.chmod(0o400)


def regular(path):
    def open_file(name, flags):
        return os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK)

    with open(path, "rb", opener=open_file) as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError(f"expected regular file: {path}")
        return stream.read()


def commit(root, ref):
    if not ref.strip():
        raise ValueError("empty commit reference")
    return git(root, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()


def tree(root, oid):
    result = {}
    blobs = set()
    for row in git(root, "ls-tree", "-rz", "--full-tree", oid).split(b"\0"):
        if row:
            header, path = row.split(b"\t", 1)
            mode, kind, obj = header.decode().split()
            result[path.decode()] = {"mode": mode, "oid": obj}
            if kind == "blob":
                blobs.add(obj)
    # ls-tree alone can succeed in a partial clone with no local source blobs.
    requests = "".join(obj + "\n" for obj in sorted(blobs)).encode()
    types = git(root, "cat-file", "--buffer", "--batch-check=%(objecttype)", stdin=requests)
    if types != b"blob\n" * len(blobs):
        raise ValueError(f"missing local blob in {oid}")
    return result


def work_paths(root):
    paths = set()
    for row in git(root, "ls-files", "--stage", "-v", "-z").split(b"\0"):
        if not row:
            continue
        header, name = row.split(b"\t", 1)
        tag, mode, _, stage = header.split()
        if tag != b"H" or stage != b"0" or mode == b"160000":
            raise ValueError("worktree requires a full, merged index without hidden entries or submodules")
        paths.add(name.decode())
    for name in git(root, "ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
        if name.endswith(b"/"):
            raise ValueError("nested checkout requires separate review")
        if name:
            paths.add(name.decode())
    return sorted(paths)


def worktree(root, output=None):
    algorithm = git(root, "rev-parse", "--show-object-format").decode().strip()
    result = {}
    spellings = {}
    for name in work_paths(root):
        # Sorted paths put a replacement file or link before the former
        # directory's indexed children. They are gone. Never follow the link.
        if any(parent.as_posix() in result for parent in Path(name).parents):
            continue
        path = root / name
        if root not in path.parents or ".." in path.parts or path.parent.resolve() != path.parent:
            raise ValueError(f"unsafe worktree parent: {name}")
        try:
            mode = path.lstat().st_mode
        except (FileNotFoundError, NotADirectoryError):
            continue  # deleted relative to the index
        # Case-insensitive filesystems can resolve a stale index spelling.
        # Git on macOS may compose Unicode names returned decomposed by disk.
        entry = path
        while entry != root:
            if entry.parent not in spellings:
                spellings[entry.parent] = {unicodedata.normalize("NFC", s) for s in os.listdir(entry.parent)}
            if unicodedata.normalize("NFC", entry.name) not in spellings[entry.parent]:
                raise ValueError(f"index and on-disk path spelling differ: {name}")
            entry = entry.parent
        if stat.S_ISDIR(mode):
            continue  # tracked file replaced by a directory, children listed separately
        if stat.S_ISLNK(mode):
            data = os.readlink(os.fsencode(path))
            git_mode = "120000"
        else:
            if not stat.S_ISREG(mode):
                raise ValueError(f"unsupported worktree entry: {name}")
            data = regular(path)
            git_mode = "100755" if mode & stat.S_IXUSR else "100644"
        # Compare exact bytes with Git blobs, without clean filters or text conversions.
        obj = hashlib.new(algorithm, f"blob {len(data)}\0".encode())
        obj.update(data)
        result[name] = {"mode": git_mode, "oid": obj.hexdigest(), "sha256": digest(data)}
        if output:
            # Store link text as inert bytes. Do not create links or executable files.
            write(output / "candidate" / name, data)
    return result


def changes(before, after):
    result = {}
    for path in sorted(before.keys() | after.keys()):
        if path not in before:
            result[path] = "added"
        elif path not in after:
            result[path] = "deleted"
        elif any(before[path][k] != after[path][k] for k in ("mode", "oid")):
            result[path] = "modified"
    return result


def inputs(specs):
    files = {}
    for spec in specs:
        label, sep, path = spec.partition("=")
        if not sep or not path or not re.fullmatch(r"[a-zA-Z0-9_-]+", label) or label in files:
            raise ValueError("use unique --input NAME=FILE with simple names")
        files[label] = str(Path(path).absolute())
    return files


def capture(root, base, head, sources, out=None):
    base_oid = commit(root, base)
    head_oid = commit(root, head or "HEAD")
    baseline = tree(root, base_oid)
    candidate = tree(root, head_oid) if head else worktree(root, out)
    files = {}
    for name, path in sources.items():
        data = regular(Path(path))
        files[name] = {"path": path, "sha256": digest(data)}
        if out:
            write(out / "inputs" / name, data)
    manifest = {"base": baseline, "candidate": candidate}
    packet = {
        "version": 1, "repo": str(root),
        "base": {"ref": base, "commit": base_oid},
        "candidate": ({"ref": head, "commit": head_oid} if head else
                      {"worktree_on": head_oid}),
        "inputs": files, "changes": changes(baseline, candidate),
        "manifest_sha256": digest(encoded(manifest)),
        "collector": {"git": git(root, "--version").decode().strip(),
                      "python": platform.python_version(), "os": platform.system()},
    }
    if out:
        write(out / "manifest.json", encoded(manifest))
    return packet


def freeze(root, args):
    if args.head == "":
        raise ValueError("empty head reference")
    files = inputs(args.input)
    with destination(root, args.out) as out:
        packet = capture(root, args.base, args.head, files, out)
        if packet != capture(root, args.base, args.head, files):
            raise ValueError("inputs changed during capture")
        packet["captured_at"] = datetime.now(timezone.utc).isoformat()
        data = encoded(packet)
        write(out / "packet.json", data)
        return {"packet": str(out), "sha256": digest(data), "changes": len(packet["changes"]),
                "base": packet["base"], "candidate": packet["candidate"]}


def read_packet(root, folder, pin):
    folder = folder.resolve(strict=True)
    data = regular(folder / "packet.json")
    if digest(data) != pin:
        raise ValueError("packet differs from the supplied SHA-256")
    packet = json.loads(data)
    if packet["version"] != 1 or packet["repo"] != str(root):
        raise ValueError("wrong packet version or repository")
    raw_manifest = regular(folder / "manifest.json")
    if digest(raw_manifest) != packet["manifest_sha256"]:
        raise ValueError("manifest changed")
    manifest = json.loads(raw_manifest)
    expected = {"packet.json": pin, "manifest.json": packet["manifest_sha256"]}
    for name, item in packet["inputs"].items():
        expected["inputs/" + name] = item["sha256"]
    if "worktree_on" in packet["candidate"]:
        for name, entry in manifest["candidate"].items():
            expected["candidate/" + name] = entry["sha256"]
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"unexpected symlink in packet: {path}")
        if not path.is_dir():
            name = path.relative_to(folder).as_posix()
            if expected.pop(name, None) != digest(regular(path)):
                raise ValueError(f"changed or unexpected packet file: {name}")
    if expected:
        raise ValueError(f"missing packet file: {next(iter(expected))}")
    return packet, manifest


def verify_current(root, packet):
    sources = {k: v["path"] for k, v in packet["inputs"].items()}
    current = capture(root, packet["base"]["ref"], packet["candidate"].get("ref"), sources)
    # The collector interpreter is provenance. The actual test environment
    # belongs in explicit inputs and the test record.
    stale = [key for key in current if key != "collector" and current[key] != packet[key]]
    if stale:
        for name, item in current["inputs"].items():
            if item != packet["inputs"][name]:
                stale.append("inputs/" + name)
        raise ValueError("current inputs differ: " + ", ".join(stale))


def compare(root, args, packet, manifest):
    previous, earlier = read_packet(root, args.previous, args.previous_sha256)
    for side in ("base", "candidate"):
        oid = previous[side].get("commit")
        if oid and tree(root, oid) != earlier[side]:
            raise ValueError(f"historical {side} tree differs from its manifest")
    return {
        "sha256": args.sha256, "previous_sha256": args.previous_sha256,
        "base_paths": changes(earlier["base"], manifest["base"]),
        "candidate_paths": changes(earlier["candidate"], manifest["candidate"]),
        "changed_inputs": sorted(k for k in previous["inputs"].keys() | packet["inputs"].keys()
                                 if previous["inputs"].get(k) != packet["inputs"].get(k)),
        "changed_metadata": [k for k in ("base", "candidate", "collector") if previous[k] != packet[k]],
    }


def check_results(folder, args):
    data = regular(args.results / "results.json")
    if digest(data) != args.results_sha256:
        raise ValueError("results differ from the supplied SHA-256")
    report = json.loads(data)
    expected = regular(folder / "inputs" / "tests")
    raw = regular(args.results / "raw.log")
    if (report["packet_sha256"] != args.sha256 or report["raw_sha256"] != digest(raw)
            or report["expected_sha256"] != digest(expected)):
        raise ValueError("test evidence changed or belongs to another packet")
    index = analyze(expected, raw, report["exit_code"], report["row_format"])
    if any(report[key] != value for key, value in index.items()):
        raise ValueError("test index no longer matches raw results")
    return {"sha256": args.sha256, "results_sha256": args.results_sha256,
            "recorded_inputs_match": True, **summary(index)}, 1 if index["gaps"] else 0


def run(args):
    root = repository(args.repo)
    if args.action == "freeze":
        return freeze(root, args), 0
    folder = args.packet.resolve(strict=True)
    packet, manifest = read_packet(root, folder, args.sha256)
    verify_current(root, packet)
    if args.action == "compare":
        return compare(root, args, packet, manifest), 0
    if args.action == "verify":
        if args.results or args.results_sha256 is not None:
            if not args.results or not args.results_sha256:
                raise ValueError("supply both --results and --results-sha256")
            return check_results(folder, args)
        return {"sha256": args.sha256, "recorded_inputs_match": True}, 0
    expected = regular(folder / "inputs" / "tests")
    raw = regular(args.log)
    report = analyze(expected, raw, args.exit_code, args.row_format)
    if not args.command.strip() or not args.environment.strip():
        raise ValueError("record the command and test environment")
    report.update(packet_sha256=args.sha256, raw_sha256=digest(raw), expected_sha256=digest(expected),
                  command=args.command, environment=args.environment, exit_code=args.exit_code,
                  indexed_at=datetime.now(timezone.utc).isoformat())
    with destination(root, args.out) as out:
        write(out / "raw.log", raw)
        data = encoded(report)
        write(out / "results.json", data)
        return {"results": str(out), "sha256": digest(data), **summary(report)}, 1 if report["gaps"] else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    actions = parser.add_subparsers(dest="action", required=True)
    for name in ("freeze", "verify", "compare", "tests"):
        cmd = actions.add_parser(name, allow_abbrev=False)
        cmd.add_argument("--repo", type=Path, default=Path.cwd())
        if name in ("freeze", "tests"):
            cmd.add_argument("--out", required=True, type=Path)
        if name == "freeze":
            cmd.add_argument("--base", required=True)
            target = cmd.add_mutually_exclusive_group(required=True)
            target.add_argument("--head")
            target.add_argument("--worktree", action="store_true")
            cmd.add_argument("--input", action="append", default=[], metavar="NAME=FILE")
        else:
            cmd.add_argument("--packet", type=Path, required=True)
            cmd.add_argument("--sha256", required=True)
        if name == "verify":
            cmd.add_argument("--results", type=Path)
            cmd.add_argument("--results-sha256")
        if name == "compare":
            cmd.add_argument("--previous", type=Path, required=True)
            cmd.add_argument("--previous-sha256", required=True)
        if name == "tests":
            cmd.add_argument("--log", type=Path, required=True)
            cmd.add_argument("--row-format", choices=("class", "id"), required=True,
                             help="runner prints module.Class or module.Class.method in parentheses")
            cmd.add_argument("--exit-code", type=int, required=True)
            cmd.add_argument("--command", required=True)
            cmd.add_argument("--environment", required=True)
    try:
        result, code = run(parser.parse_args())
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as error:
        parser.exit(2, f"Review evidence unavailable: {error}\n")
    print(json.dumps(result, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
