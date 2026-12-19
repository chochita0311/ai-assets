"""Fingerprint the source bytes of evidence subjects, independent of runtime use."""

import hashlib
import json
import re
import subprocess


def git(root, *args):
    result = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(root), *args],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip() or "Git source unavailable")
    return result.stdout


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def is_package(key):
    return re.fullmatch(r"skills/[a-z0-9]+(?:-[a-z0-9]+)*", key) is not None


def package_hashes(key, files):
    """Use compact JSON for new packages. Keep earlier encodings readable."""
    if "SKILL.md" not in files:
        raise ValueError("package has no SKILL.md")
    compact = json.dumps(files, sort_keys=True, separators=(",", ":"))
    nul = "".join(f"{path}\0{files[path]}\n" for path in sorted(files))
    qualified = {key.split("/")[1] + "/" + name: digest for name, digest in files.items()}
    return {
        "package-v1": sha256(compact.encode()),
        "legacy-json": sha256(json.dumps(files, sort_keys=True).encode()),
        "legacy-nul": sha256(nul.encode()),
        "legacy-indented": sha256((json.dumps(qualified, sort_keys=True, indent=2) + "\n").encode()),
    }


def historical_package(root, key, revision):
    """Read regular tracked blobs in the original tree, including deleted packages."""
    files = {}
    for entry in git(root, "ls-tree", "-rz", revision, "--", key).split(b"\0"):
        if not entry:
            continue
        header, path = entry.split(b"\t", 1)
        mode, kind, oid = header.split()
        if mode not in (b"100644", b"100755") or kind != b"blob":
            raise ValueError("package contains a non-regular entry")
        relative = path.decode().removeprefix(key + "/")
        files[relative] = sha256(git(root, "cat-file", "blob", oid.decode()))
    if "SKILL.md" not in files:
        raise ValueError("package has no SKILL.md at this revision")
    return files


def worktree_hashes(root, paths, key):
    """Only inspect named checkout entries. Never resolve subject keys as arbitrary paths."""
    def digest(name):
        path = root / name
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"not a regular checkout file: {name}")
        return sha256(path.read_bytes())

    if key in paths:
        return {"file": digest(key)}
    if not is_package(key):
        raise ValueError("not a current source file or skill package")
    prefix = key + "/"
    return package_hashes(key, {name[len(prefix):]: digest(name)
                                for name in paths if name.startswith(prefix)})
