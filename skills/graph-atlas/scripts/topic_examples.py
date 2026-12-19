"""Supplement lexical topic matches with a named example and a second explanation.

This recognizes a deliberately small Markdown convention. It never parses or
executes a snippet, resolves a call, or declares two implementations equal.
"""

import re

MAX_CASES = 512
# Small plain member invocations only. Retain the exact case key, receiver
# and index in the table. Prose may use a different indexed receiver.
MEMBER = re.compile(
    r"(?<![`\\])`([A-Za-z_]\w{0,31}(?:\.[A-Za-z_]\w{0,31}){0,3})"
    r"(\[\d{1,6}\])?\.([A-Za-z_]\w{0,31})\(\);?`(?!`)"
)
CODE = re.compile(r"`[^`]*`")
CASE = re.compile(r"\|\s*`([\w.-]{2,48})`\s*\|\s*[^\s|`][^|`]{0,42}\|\s*")
WORD = re.compile(r"[^\W\d_]{3,}")


def example_row(line):
    """A compact outcome row with sample code is insufficient on its own."""
    return (line.startswith("|") and line.endswith("|") and line.count("`") >= 4
            and len(WORD.findall(CODE.sub(" ", line))) <= 2)


class Examples:
    def __init__(self, skipped):
        self.rows = {}
        self.passages = {}
        self.ambiguous = set()
        self.skipped = skipped

    def observe(self, text, passage):
        if "()" not in text or "`" not in text:
            return
        header = CASE.match(text)
        if header is None and len(WORD.findall(CODE.sub(" ", text))) < 4:
            return
        for member in MEMBER.finditer(text):
            receiver, index, name = member.groups()
            method = name[0].lower() + name[1:] + "()"
            shape = (index or receiver) + "." + method
            if header:
                if header.end() != member.start() or text[member.end():].strip() != "|":
                    continue
                key = header[1] + " · " + receiver + (index or "") + "." + method
                if len(key) > 80:
                    continue
                if shape in self.rows and self.rows[shape][0] != key:
                    self.ambiguous.add(shape)
            target = self.rows if header else self.passages
            if shape not in target and len(target) >= MAX_CASES:
                self.skipped["examples"] += 1
                continue
            hit = passage(member.start())
            if header:
                self.rows[shape] = (key, hit)
            elif shape not in target or hit.priority < target[shape].priority:
                target[shape] = hit

    def contribute(self, path, groups, limit):
        for shape, (key, row) in self.rows.items():
            if shape in self.ambiguous or shape not in self.passages:
                continue
            if key not in groups and len(groups) >= MAX_CASES:
                self.skipped["examples"] += 1
                continue
            hits = groups.setdefault(key, {})
            if hits is None:
                continue
            if len(hits) >= limit:
                groups[key] = None
                self.skipped["frequent"] += 1
                continue
            hits[path] = (self.passages[shape], row)
