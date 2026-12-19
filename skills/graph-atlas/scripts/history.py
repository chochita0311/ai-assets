"""A bounded local commit DAG. The Git client is needed only for this input."""

import hashlib
import os
import re
import subprocess

from collect import link


def history(corpus, count, all_refs=False):
    root = corpus.path
    marker = root / ".git"
    if not root.is_dir() or marker.is_symlink() or not (marker.is_file() or marker.is_dir()):
        raise ValueError("Select the worktree root of a local Git repository")
    if not 1 <= count <= 100:
        raise ValueError("Use --commits from 1 to 100")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="",
               GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1")
    cmd = ["git", "--no-pager", "-C", str(root), "-c", "log.showSignature=false",
           "-c", "core.fsmonitor=false", "log", "--no-color", "--topo-order",
           "--format=%H%x00%P%x00%cI%x00%D%x00%s", "-z", "--decorate=short",
           "--max-count=" + str(count + 1), "--all" if all_refs else "HEAD", "--"]
    result = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        raise ValueError("Local Git history unavailable. Check the selected worktree and its readable commits.")
    values = result.stdout.decode("utf-8").split("\0")
    if values[-1] or len(values) % 5 != 1:
        raise ValueError("Malformed commit record")
    rows = list(zip(*[iter(values[:-1])] * 5))
    if len(rows) > count:
        corpus.warnings.append(corpus.say("Only the latest {count} commits in topological order are shown.", count=count))
    rows = rows[:count][::-1]
    ids = {row[0] for row in rows}
    scope = "git:--all" if all_refs else "git:HEAD"
    graph = corpus.graph(corpus.say("Commit history"), corpus.say("Local parent links and current refs · {scope}", scope=scope), "records")
    graph["version"] = 2
    corpus.digests[scope] = hashlib.sha256(result.stdout).hexdigest()
    omitted = 0
    for sha, parents, at, refs, subject in rows:
        if not re.fullmatch("[0-9a-f]{40}|[0-9a-f]{64}", sha):
            raise ValueError("Malformed commit ID")
        source = "git:" + sha
        data = {"hash": sha[:9]}
        if refs:
            data["ref"] = refs
        graph["nodes"].append(dict(id=sha, label=" ".join(subject.split()) or sha[:9], kind="commit",
                                   data=data, source=source, at=at))
        for parent in parents.split():
            if parent in ids:
                graph["edges"].append(link(parent, sha, "parent of", source))
            else:
                omitted += 1
    if omitted:
        corpus.warnings.append(corpus.say("{count} parent links extend beyond this selection.", count=omitted))
    return graph
