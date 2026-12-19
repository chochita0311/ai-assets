"""Conservative static call sites in selected Rust and JavaScript source text.

Only named bodies own calls. Resolve lexical bindings and explicit relative
imports after indexing definitions. A match is a source-level candidate. This
does not evaluate code, expand macros, type-check, load packages or verify
module visibility, compilation, build flags or execution. Anonymous callbacks,
template literals (including interpolation) and macro payloads are opaque.
"""

import posixpath
import re
from collections import defaultdict


JS = (".js", ".mjs", ".cjs")
PAIRS = {"(": ")", "[": "]", "{": "}"}
IDENT = re.compile(r"(?:[^\W\d]|\$)[\w$]*")
TOKEN = re.compile(r"\s+|[\w$]+|::|=>|\?\.|\.\.\.|==+|!=+|&&=?|\|\|=?|\?\?=|->|\+\+|--|[+*/%&|^-]=|.", re.S)
RAW = re.compile(r'(?:br|cr|r)(#*)"')
CHAR = re.compile(r"""'(?:\\(?:x[\da-fA-F]{2}|u\{[^}]+\}|.)|[^'\\\n])'""")
REGEX_START = {"", "=", "(", "[", "{", ",", ":", ";", "!", "?", "=>", "&&", "||",
               "return", "throw", "yield", "case", "else", "do", "typeof", "void"}
JS_CONTROL = {"if", "while", "for", "switch", "catch", "with", "return", "throw", "typeof",
              "void", "delete", "new", "yield", "await", "function", "let", "const", "var",
              "in", "else", "break", "continue"}
RUST_CONTROL = {"if", "while", "for", "return", "await", "fn", "match", "loop", "let", "const",
                "pub", "in", "else", "as", "break", "continue"}


def quoted_end(text, start):
    """Skip escapes, regexp character classes and nested template literals."""
    quote = text[start]
    i, in_class = start + 1, False
    while i < len(text):
        if text[i] == "\\":
            i += 2
        elif quote == "`" and text.startswith("${", i):
            depth = 1
            for token, _, i in tokens(text, False, i + 2):
                depth += (token == "{") - (token == "}")
                if not depth:
                    break
            if depth:
                break
        elif text[i] == quote and not in_class:
            return i + 1
        else:
            if quote == "/":
                if text[i] in "\r\n":
                    break
                if text[i] in "[]":
                    in_class = text[i] == "["
            i += 1
    raise ValueError("unterminated literal")


def tokens(text, rust, i=0):
    previous = ""
    control_parens = []
    while i < len(text):
        start = i
        if text.startswith("//", i) or (not i and not rust and text.startswith("#!")):
            i = text.find("\n", i)
            if i < 0:
                return
            continue
        if text.startswith("/*", i):
            depth, i = 1, i + 2
            while depth:
                if i >= len(text):
                    raise ValueError("unterminated block comment")
                if rust and text.startswith("/*", i):
                    depth, i = depth + 1, i + 2
                elif text.startswith("*/", i):
                    depth, i = depth - 1, i + 2
                else:
                    i += 1
            continue
        if rust and (raw := RAW.match(text, i)):
            close = '"' + raw[1]
            i = text.find(close, raw.end())
            if i < 0:
                raise ValueError("unterminated raw string")
            i += len(close)
            word = "<literal>"
        elif rust and (char := CHAR.match(text, i)):
            word, i = "<literal>", char.end()
        elif rust and text.startswith("r#", i) and (raw_ident := IDENT.match(text, i + 2)):
            word, i = raw_ident[0], raw_ident.end()
        elif text[i] == '"' or (not rust and text[i] in "'`"):
            i = quoted_end(text, i)
            # Retain only regular JS string tokens for literal module specifiers.
            word = text[start:i] if not rust and text[start] != "`" else "<literal>"
        elif not rust and text[i] == "/" and (previous in REGEX_START or previous == "}"):
            try:
                i = quoted_end(text, i)
                word = "<literal>"
            except ValueError:
                # A closing block can start a regex statement, but an object
                # literal may also be the left operand of a division.
                if previous != "}":
                    raise
                i, word = i + 1, "/"
        else:
            match = TOKEN.match(text, i)
            word, i = match[0], match.end()
            if word.isspace():
                continue
        yield word, start, i
        if not rust and word == "(":
            control_parens.append(previous in {"if", "for", "while", "with", "catch", "switch"})
        if not rust and word == ")" and control_parens and control_parens.pop():
            # A statement following a control header can start with a regexp.
            previous = ""
            continue
        previous = word


class Scope:
    """A lexical environment. None explicitly shadows any outer callable."""

    def __init__(self, parent=None, kind="block", prefix="", owner=None):
        self.parent = parent
        self.kind = kind
        self.prefix = prefix or (parent.prefix if parent else "")
        self.owner = owner or (parent.owner if parent else None)
        self.names = defaultdict(list)
        self.initialized = {}
        self.shadows = {}
        self.module = self if kind == "module" else parent.module

    def lookup(self, name, site=None):
        scope = self
        while scope:
            if site is not None and name in scope.shadows and site >= scope.shadows[name]:
                return [None]
            if name in scope.names:
                if site is not None and scope.owner == self.owner and site < scope.initialized.get(name, 0):
                    return [None]
                return scope.names[name]
            scope = scope.parent
        return []


def rust_module(path):
    parts = path[:-3].split("/")
    if parts[-1] in {"lib", "main", "mod"}:
        parts.pop()
    return tuple(parts)


class Source:
    """Index balanced token ranges and keep pending uses tied to their scope."""

    def __init__(self, path, text):
        self.path = path
        self.rust = path.endswith(".rs")
        self.root = Scope(kind="module")
        self.modules = {self.root: rust_module(path)} if self.rust else {}
        self.custom_paths = set()
        self.symbols, self.sites, self.imports, self.problems = [], [], [], []
        self.exports = defaultdict(list)
        self.commonjs = []
        self.writes = []
        # Keep the lexical escape for parsing. Definitions and imports still
        # compare the normalized names (e.g. r#type maps to type.rs).
        self.raw_names = set()
        # Sentinels allow short lookahead even at a truncated declaration.
        self.words, self.lines, self.ends, self.pair = [""], [1], [1], {}
        stack = []
        line, offset = 1, 0
        for word, start, stop in tokens(text, self.rust):
            line += text.count("\n", offset, start)
            offset = stop
            n = len(self.words)
            if self.rust and text.startswith("r#", start) and word != "<literal>":
                self.raw_names.add(n)
            self.words.append(word)
            self.lines.append(line)
            line += text.count("\n", start, stop)
            self.ends.append(line)
            if word in PAIRS:
                stack.append(n)
            elif word in PAIRS.values():
                if not stack or PAIRS[self.words[stack[-1]]] != word:
                    raise ValueError(f"unmatched delimiter on line {line}")
                self.pair[stack.pop()] = n
        if stack:
            raise ValueError(f"unclosed delimiter on line {self.lines[stack[-1]]}")
        end = len(self.words)
        self.words.extend([""] * 6)
        self.lines.extend([line] * 6)
        self.walk(self.root, 1, end)
        for obj, exported, local in self.commonjs:
            if obj not in self.root.names:
                self.exports[exported].append(local)

    def problem(self, i, name, reason, scope=None):
        row = dict(path=self.path, line=self.lines[i], name=name, reason=reason)
        if scope and scope.owner:
            row["caller"] = scope.owner
        self.problems.append(row)

    def until(self, i, end, stops):
        """Find a sibling token, jumping over entire balanced subexpressions."""
        while i < end and self.words[i] not in stops:
            i = self.pair.get(i, i) + 1
        return i

    def split(self, i, end):
        while i < end:
            j = self.until(i, end, {","})
            if i < j:
                yield i, j
            i = j + 1

    def bindings(self, start, end):
        """Extract parameter or variable names, ignoring default expressions."""
        w = self.words
        for i, j in self.split(start, end):
            j = self.until(i, j, {"="})
            if self.rust:
                j = self.until(i, j, {":"})
                yield from (s for s in w[i:j] if IDENT.fullmatch(s) and s not in {"ref", "mut"})
            else:
                if w[i] == "...":
                    i += 1
                if w[i] in {"{", "["}:
                    for a, b in self.split(i + 1, self.pair[i]):
                        colon = self.until(a, b, {":", "="})
                        yield from self.bindings(colon + 1 if w[colon] == ":" else a, b)
                elif i < j and IDENT.fullmatch(w[i]):
                    yield w[i]

    def define(self, scope, name, start, params, body, end, method=False, inner=None, dest=None):
        """Body bounds are inclusive for braces and exclusive for expressions."""
        sep = "::" if self.rust else "."
        qualified = scope.prefix + sep + name if scope.prefix else name
        key = f"{self.path}::{qualified}"
        block = self.words[body] == "{"
        last = self.pair[body] if block else end - 1
        self.symbols.append(dict(id=key, path=self.path, name=qualified, start=self.lines[start],
                                 end=self.ends[last], kind="method" if method else "function"))
        if not method:
            (dest or scope).names[name].append(key)
        child = Scope(scope, "function", qualified, key)
        if inner:
            child.names[inner].append(key)
        for param in self.bindings(*params):
            child.names[param].append(None)
        self.walk(child, body + 1 if block else body, last if block else end)
        return last + 1

    def rust_use(self, scope, start, i, end, prefix=()):
        w = self.words
        for a, b in self.split(i, end):
            group = self.until(a, b, {"{", "as"})
            parts = prefix + tuple(word for word in w[a:group] if word != "::")
            if w[group] == "{":
                self.rust_use(scope, start, group + 1, self.pair[group], parts)
                continue
            if prefix and parts[-1] == "self":
                parts = parts[:-1]
            if parts:
                alias = w[group + 1] if w[group] == "as" else parts[-1]
                self.imports.append((scope, start, parts, [(parts[-1], alias)]))

    def rust_match(self, scope, i, end):
        """Tuple patterns can introduce bindings and look exactly like calls."""
        w = self.words
        while i < end:
            arrow = self.until(i, end, {"=>"})
            if arrow == end:
                self.problem(i, "match", "unsupported match arm", scope)
                return
            guard = self.until(i, arrow, {"if"})
            arm = Scope(scope)
            for name in self.bindings(i, guard):
                arm.names[name].append(None)
            if guard < arrow:
                self.walk(arm, guard + 1, arrow)
            body = arrow + 1
            stop = self.pair[body] + 1 if w[body] == "{" else self.until(body, end, {","})
            self.walk(arm, body, stop)
            i = stop + (w[stop] == ",")

    def rust_item(self, scope, i, end):
        w, word = self.words, self.words[i]
        if (IDENT.fullmatch(word) and (word not in RUST_CONTROL or i in self.raw_names)
                and w[i + 1] == "!" and w[i + 2] in PAIRS):
            self.problem(i, word + "!", "unsupported macro", scope)
            return self.pair[i + 2] + 1
        if i in self.raw_names:
            return None
        if word == "#" and w[i + 1] in {"[", "!"}:
            bracket = i + 1 + (w[i + 1] == "!")
            stop = self.pair.get(bracket, bracket) + 1
            if w[bracket + 1] in {"path", "cfg_attr"} and "path" in w[bracket + 1:stop]:
                # A different source may own this module even if name.rs also exists.
                j = stop
                while w[j:j + 2] == ["#", "["]:
                    j = self.pair[j + 1] + 1
                if w[j] == "pub":
                    j = self.pair.get(j + 1, j) + 1
                if w[j] == "mod" and w[j + 2] == ";":
                    self.custom_paths.add(self.modules[scope.module] + (w[j + 1],))
                    self.problem(j, w[j + 1], "unsupported module path attribute")
                    return j + 3
            return stop
        if word == "use":
            j = self.until(i, end, {";"})
            self.rust_use(scope, i, i + 1, j)
            return j + 1
        if word == "mod" and IDENT.fullmatch(w[i + 1]):
            name = w[i + 1]
            if w[i + 2] == ";":
                self.imports.append((scope, i, ("self", name), [(None, name)]))
                return i + 3
            if w[i + 2] == "{":
                prefix = scope.prefix + "::" + name if scope.prefix else name
                child = Scope(kind="module", prefix=prefix)
                self.modules[child] = self.modules[scope.module] + (name,)
                scope.names[name].append(child)
                self.walk(child, i + 3, self.pair[i + 2])
                return self.pair[i + 2] + 1
        if word in {"impl", "trait", "struct", "enum", "union"}:
            j = self.until(i + 1, end, {"{", ";"})
            if w[j] == "{":
                if word == "impl" and j == i + 2 and IDENT.fullmatch(w[i + 1]):
                    name = w[i + 1]
                    prefix = scope.prefix + "::" + name if scope.prefix else name
                    self.walk(Scope(scope, "impl", prefix), j + 1, self.pair[j])
                elif word in {"impl", "trait"}:
                    self.problem(i, word, "unsupported trait or generic implementation")
                return self.pair[j] + 1
            return j + 1
        if word == "fn" and IDENT.fullmatch(w[i + 1]):
            args = i + 2
            if w[args] == "<":
                # A generic bound can itself contain a parenthesized Fn signature.
                depth, args = 1, args + 1
                while args < end and depth:
                    depth += (w[args] == "<") - (w[args] == ">")
                    args = self.pair.get(args, args) + 1
            body = self.until(args, end, {"{", ";"})
            if w[args] == "(" and w[body] == "{":
                return self.define(scope, w[i + 1], i, (args + 1, self.pair[args]), body, end,
                                   method=scope.kind == "impl")
            return body + 1
        if word == "match":
            body = self.until(i + 1, end, {"{"})
            if body < end:
                self.walk(scope, i + 1, body)
                self.rust_match(scope, body + 1, self.pair[body])
                return self.pair[body] + 1
        if word == "let":
            j = self.until(i + 1, end, {"=", ";"})
            names = list(self.bindings(i + 1, j))
            if w[i - 1] in {"if", "while"}:
                body = self.until(j + 1, end, {"{"})
                if body < end:
                    child = Scope(scope)
                    for name in names:
                        child.names[name].append(None)
                    self.walk(scope, j + 1, body)
                    self.walk(child, body + 1, self.pair[body])
                    return self.pair[body] + 1
            # Rust let bindings start after the initializer, unlike JS block declarations.
            stop = self.until(j, end, {";"})
            for name in names:
                scope.shadows.setdefault(name, stop)
            return j + 1
        if word == "for" and scope.owner:
            marker = self.until(i + 1, end, {"in", "{"})
            body = self.until(marker + 1, end, {"{"})
            if w[marker] == "in" and body < end:
                child = Scope(scope)
                for name in self.bindings(i + 1, marker):
                    child.names[name].append(None)
                self.walk(scope, marker + 1, body)
                self.walk(child, body + 1, self.pair[body])
                return self.pair[body] + 1
        if word == "macro_rules" and w[i + 1] == "!" and w[i + 3] in PAIRS:
            return self.pair[i + 3] + 1
        if word in {"|", "||"} and w[i - 1] in {"(", "=", "[", "{", ",", "=>", "move", "return", "&"}:
            body = i + 1 if word == "||" else self.until(i + 1, end, {"|"}) + 1
            return self.expression_end(body, end)
        return None

    def expression_end(self, start, end):
        """Keep simple expressions inside a declaration or callback argument."""
        w, i = self.words, start
        while i < end and w[i] not in {",", ";"}:
            if (not self.rust and i > start and self.lines[i] > self.lines[i - 1]
                    and (IDENT.fullmatch(w[i]) or w[i] in {"++", "--"})
                    and (w[i - 1] in {")", "]", "}", "<literal>"} or IDENT.fullmatch(w[i - 1]))
                    and w[i - 1] not in {"new", "await", "async", "typeof", "void", "instanceof"}):
                break
            i = self.pair.get(i, i) + 1
        return i

    def arrow(self, i):
        w = self.words
        if w[i] == "(" and w[self.pair[i] + 1] == "=>":
            return (i + 1, self.pair[i]), self.pair[i] + 2
        if IDENT.fullmatch(w[i]) and w[i + 1] == "=>":
            return (i, i + 1), i + 2
        return None

    def js_function(self, scope, i, end, binding=None, dest=None):
        w = self.words
        j = i + 1 + (w[i + 1] == "*")
        name = w[j] if IDENT.fullmatch(w[j]) else None
        args = j + bool(name)
        if w[args] != "(" or w[self.pair[args] + 1] != "{":
            raise ValueError(f"unsupported function syntax on line {self.lines[i]}")
        body = self.pair[args] + 1
        if binding:
            if self.pair[body] + 1 != end:
                dest.names[binding].append(None)
                return self.pair[body] + 1
            return self.define(scope, binding, i, (args + 1, self.pair[args]), body, end,
                               inner=name, dest=dest)
        previous = i - 2 if w[i - 1] == "async" else i - 1
        if not name or w[previous] in {"=", "(", ",", ":", "return", "[", "=>", "?", "||", "&&"}:
            return self.pair[body] + 1
        return self.define(scope, name, i, (args + 1, self.pair[args]), body, end)

    def js_declaration(self, scope, i, end):
        w = self.words
        dest = scope
        if w[i] == "var":
            while dest.kind not in {"function", "module"}:
                dest = dest.parent
        exported = w[i - 1] == "export" and scope is self.root
        j = i + 1
        while j < end:
            assignment = self.pair.get(j, j) + 1
            simple = IDENT.fullmatch(w[j])
            name = w[j] if simple else None
            names = list(self.bindings(j, assignment))
            for local in names:
                dest.initialized[local] = j
            if exported:
                for local in names:
                    self.exports[local].append(local)
            if w[assignment] != "=":
                for local in names:
                    dest.names[local].append(None)
                stop = assignment
            else:
                start = assignment + 1
                stop = self.expression_end(start, end)
                expr = start + (w[start] == "async" and w[start + 1] != "=>")
                if name and w[expr] == "function":
                    self.js_function(scope, expr, stop, name, dest)
                elif name and (arrow := self.arrow(expr)):
                    params, body = arrow
                    if body >= stop:
                        raise ValueError(f"missing arrow body on line {self.lines[j]}")
                    self.define(scope, name, j, params, body, stop, dest=dest)
                elif (w[start:start + 2] == ["require", "("] and w[start + 2].startswith(("'", '"'))
                      and w[start + 3] == ")" and start + 4 == stop):
                    pairs = [(None, name)] if name else [
                        (w[a], w[b - 1]) for a, b in self.split(j + 1, assignment - 1)
                        if w[j] == "{" and (b - a == 1 or (b - a == 3 and w[a + 1] == ":"))]
                    for local in set(names) - {local for _, local in pairs}:
                        dest.names[local].append(None)
                    self.imports.append((dest, start, w[start + 2][1:-1], pairs))
                else:
                    for local in names:
                        dest.names[local].append(None)
                    self.walk(scope, start, stop)
            if w[stop] != "," or stop >= end:
                return stop
            j = stop + 1
        return end

    def js_import(self, i, end):
        w = self.words
        j, pairs = i + 1, []
        if IDENT.fullmatch(w[j]):
            pairs.append(("default", w[j]))
            j += 1
            if w[j] == ",":
                j += 1
        if w[j] == "{":
            pairs.extend((w[a], w[b - 1]) for a, b in self.split(j + 1, self.pair[j])
                         if b == a + 1 or (b == a + 3 and w[a + 1] == "as"))
            j = self.pair[j] + 1
        elif w[j:j + 2] == ["*", "as"]:
            pairs.append((None, w[j + 2]))
            j += 3
        if w[j] == "from":
            j += 1
        if j >= end or not w[j].startswith(("'", '"')):
            raise ValueError(f"unsupported import syntax on line {self.lines[i]}")
        self.imports.append((self.root, i, w[j][1:-1], pairs))
        return j + 1

    def js_export(self, i, end):
        w = self.words
        j = i + 1
        if w[j] == "{":
            stop = self.pair[j] + 1
            if w[stop] == "from":
                self.problem(i, "export", "unsupported re-export")
                return stop + 2
            for a, b in self.split(j + 1, stop - 1):
                self.exports[w[b - 1]].append(w[a])
            return stop
        default = w[j] == "default"
        j += default
        if w[j] == "async":
            j += 1
        if w[j] == "function":
            name = w[j + 1 + (w[j + 1] == "*")]
            if IDENT.fullmatch(name):
                self.exports["default" if default else name].append(name)
        elif default and IDENT.fullmatch(w[j]) and self.expression_end(j, end) == j + 1:
            self.exports["default"].append(w[j])
        elif w[j] == "*":
            self.problem(i, "export", "unsupported re-export")
        return i + 1

    def js_item(self, scope, i, end):
        w, word = self.words, self.words[i]
        if w[i + 1] == ":" or w[i - 1] in {".", "?."}:
            return None
        if word in {"{", "["} and w[self.pair[i] + 1] == "=":
            self.writes.extend((scope, name) for name in self.bindings(i, self.pair[i] + 1))
        if word == "import" and w[i + 1] not in {"(", "."} and scope is self.root:
            return self.js_import(i, end)
        if word == "export" and scope is self.root:
            return self.js_export(i, end)
        if scope is self.root and word == "exports" and w[i - 1] != ".":
            if w[i + 1] == "." and w[i + 3] == "=" and self.expression_end(i + 4, end) == i + 5:
                self.commonjs.append(("exports", w[i + 2], w[i + 4]))
        if scope is self.root and w[i:i + 5] == ["module", ".", "exports", "=", "{"]:
            for a, b in self.split(i + 5, self.pair[i + 4]):
                if b - a == 1 or (b - a == 3 and w[a + 1] == ":"):
                    self.commonjs.append(("module", w[a], w[b - 1]))
            return self.pair[i + 4] + 1
        if word in {"const", "let", "var"}:
            return self.js_declaration(scope, i, end)
        if word == "function":
            return self.js_function(scope, i, end)
        if word == "class" and IDENT.fullmatch(w[i + 1]):
            body = self.until(i + 2, end, {"{"})
            if body < end:
                name = w[i + 1]
                scope.names[name].append(None)
                prefix = scope.prefix + "." + name if scope.prefix else name
                self.walk(Scope(scope, "class", prefix), body + 1, self.pair[body])
                return self.pair[body] + 1
        if word == "with" and w[i + 1] == "(":
            self.problem(i, word, "unsupported dynamic scope", scope)
            body = self.pair[i + 1] + 1
            return self.pair[body] + 1 if w[body] == "{" else self.until(body, end, {";"})
        if word in {"catch", "for"} and w[i + 1] == "(":
            block = Scope(scope)
            body = self.pair[i + 1] + 1
            if word == "catch":
                for name in self.bindings(i + 2, body - 1):
                    block.names[name].append(None)
            else:
                self.walk(block, i + 2, body - 1)
            if w[body] == "{":
                self.walk(block, body + 1, self.pair[body])
                return self.pair[body] + 1
            stop = self.until(body, end, {";"})
            self.walk(block, body, stop)
            return stop
        if arrow := self.arrow(i):
            _, body = arrow
            return self.expression_end(body, end)
        if IDENT.fullmatch(word) and w[i + 1] == "(" and word not in JS_CONTROL:
            body = self.pair[i + 1] + 1
            if w[body] == "{":
                if scope.kind == "class":
                    return self.define(scope, word, i, (i + 2, body - 1), body, end, method=True)
                # A concise object method is not a call or part of its enclosing function.
                return self.pair[body] + 1
        if IDENT.fullmatch(word) and (
                w[i + 1] in {"=", "++", "--", "+=", "-=", "/=", "*=", "%=", "&=", "|=", "^=", "&&=", "||=", "??="}
                or w[i - 1] in {"++", "--"} or (w[i + 1] == "." and w[i + 3] == "=")):
            self.writes.append((scope, word))
        return None

    def walk(self, scope, i, end):
        w = self.words
        item = self.rust_item if self.rust else self.js_item
        control = RUST_CONTROL if self.rust else JS_CONTROL
        while i < end:
            word = w[i]
            next_i = item(scope, i, end)
            if next_i is not None:
                i = next_i
                continue
            if word in PAIRS:
                if word == "(" and scope.owner and w[i - 1] in {"]", ")", "?."}:
                    self.problem(i, w[i - 1] + "()", "unsupported dynamic call", scope)
                self.walk(Scope(scope) if word == "{" else scope, i + 1, self.pair[i])
                i = self.pair[i] + 1
                continue
            if scope.owner and IDENT.fullmatch(word) and (word not in control or i in self.raw_names) and w[i + 1] == "(":
                start = i
                if self.rust:
                    while w[start - 1] == "::" and IDENT.fullmatch(w[start - 2]):
                        start -= 2
                elif w[i - 1] == "." and IDENT.fullmatch(w[i - 2]):
                    start -= 2
                parts = tuple(w[start:i + 1:2])
                if w[start - 1] in {".", "?.", "::", "new", "#"} or (not self.rust and word == "import"):
                    self.problem(i, word, "unsupported receiver or dynamic call", scope)
                else:
                    self.sites.append((scope, start, parts))
            i += 1


class Index:
    """Resolve only within the caller's lexical environment or a named module."""

    def __init__(self, sources, failures):
        self.sources = sources
        self.failed = {row["path"] for row in failures}
        self.rust = defaultdict(list)
        self.custom_paths = set()
        # A file that failed parsing must not make a competing candidate unique.
        for path in self.failed:
            if path.endswith(".rs"):
                self.rust[rust_module(path)].append(None)
        self.paths = {}
        self.roots = set()
        self.imports = set()
        self.symbols = defaultdict(list)
        for source in sources.values():
            self.custom_paths.update(source.custom_paths)
            for symbol in source.symbols:
                self.symbols[symbol["id"]].append(symbol)
            self.paths[source.root] = source.path
            for scope, key in source.modules.items():
                self.rust[key].append(scope)
                self.paths[scope] = source.path
                if posixpath.basename(source.path) in {"main.rs", "lib.rs"} and scope is source.root:
                    self.roots.add(key)

    def rust_targets(self, source, scope, parts):
        base = source.modules[scope.module]
        roots = [key for key in self.roots if base[:len(key)] == key]
        root = max(roots, key=len, default=None)
        first = parts[0]
        if first == "crate":
            if root is None:
                return []
            base, parts = root, parts[1:]
        elif first == "self":
            parts = parts[1:]
        elif first == "super":
            while parts and parts[0] == "super":
                if not base or base == root:
                    return []
                base, parts = base[:-1], parts[1:]
        else:
            # An unqualified prefix must be explicitly introduced in this scope.
            bindings = scope.lookup(first)
            if len(bindings) != 1 or not isinstance(bindings[0], Scope):
                return []
            module = bindings[0]
            base = self.sources[self.paths[module]].modules[module]
            parts = parts[1:]
        key = base + parts
        if any(key[:len(custom)] == custom for custom in self.custom_paths):
            return []
        if key == source.modules[scope.module]:
            return [scope.module]
        return self.rust.get(key, [])

    def js_targets(self, source, spec):
        if not spec.startswith(("./", "../")) or "\\" in spec:
            return []
        base = posixpath.normpath(posixpath.join(posixpath.dirname(source.path), spec))
        choices = [base] if base.endswith(JS) else [
            path + ext for path in (base, posixpath.join(base, "index")) for ext in JS]
        return [self.sources[path].root if path in self.sources else None
                for path in choices if path in self.sources or path in self.failed]

    def members(self, module, name):
        source = self.sources[self.paths[module]]
        if source.rust:
            return module.names.get(name, [])
        return [value for local in source.exports.get(name, []) for value in module.names.get(local, [])]

    def bind(self, source, scope, i, spec, pairs):
        w = source.words
        if source.rust:
            name = "::".join(spec)
            targets = self.rust_targets(source, scope, spec)
            if targets:
                pairs = [(None, pairs[0][1])]
            elif len(spec) > 1 and w[i] != "mod":
                targets = self.rust_targets(source, scope, spec[:-1])
        else:
            name = spec
            targets = self.js_targets(source, spec) if not (
                w[i] == "require" and scope.lookup("require")) else []
        if targets == [None]:
            source.problem(i, name, "unsupported unparsed module")
            targets = []
        elif len(targets) == 1:
            module = targets[0]
            self.imports.add((source.path, source.lines[i], self.paths[module]))
        else:
            reason = "ambiguous module" if targets else "missing or unsupported module"
            source.problem(i, name, reason)
        for remote, local in pairs:
            if local == "*":
                source.problem(i, name, "unsupported wildcard import")
                continue
            values = []
            if len(targets) == 1:
                # Defer member reads until all files' assignments have been indexed.
                values = [module] if remote is None else [(module, remote)]
            scope.names[local].extend(values or [None])

    def call(self, source, scope, i, parts):
        name = ("::" if source.rust else ".").join(parts)
        if len(parts) == 1:
            values = scope.lookup(parts[0], i)
            if len(values) == 1 and isinstance(values[0], tuple):
                values = self.members(*values[0])
        else:
            if source.rust:
                modules = self.rust_targets(source, scope, parts[:-1])
            else:
                modules = scope.lookup(parts[0], i)
                if len(modules) != 1 or not isinstance(modules[0], Scope):
                    source.problem(i, name, "unsupported receiver call", scope)
                    return None
            if modules == [None]:
                source.problem(i, name, "unsupported unparsed module", scope)
                return None
            if len(modules) != 1:
                reason = "ambiguous module" if modules else "missing or unsupported module"
                source.problem(i, name, reason, scope)
                return None
            values = self.members(modules[0], parts[-1])
        if not values:
            reason = "missing local definition"
        elif any(not isinstance(value, str) for value in values):
            reason = "unsupported shadowed or dynamic binding"
        elif len(values) != 1 or len(self.symbols.get(values[0], [])) != 1:
            reason = "ambiguous definition"
        else:
            return dict(caller=scope.owner, callee=values[0], path=source.path, line=source.lines[i])
        source.problem(i, name, reason, scope)
        return None

    def resolve(self, result):
        for definitions in self.symbols.values():
            if len(definitions) == 1:
                result["symbols"].append(definitions[0])
            else:
                for row in definitions:
                    result["unresolved"].append(dict(path=row["path"], line=row["start"],
                                                     name=row["name"], reason="ambiguous definition"))
        for source in self.sources.values():
            # Declare file modules before resolving "use child::function".
            for binding in sorted(source.imports, key=lambda entry: source.words[entry[1]] != "mod"):
                self.bind(source, *binding)
            for scope, name in source.writes:
                scope.lookup(name).append(None)
        result["imports"] = [dict(path=path, target=target, line=line)
                             for path, line, target in sorted(self.imports)]
        for source in self.sources.values():
            for scope, i, parts in source.sites:
                if len(self.symbols[scope.owner]) == 1:
                    call = self.call(source, scope, i, parts)
                    if call:
                        result["calls"].append(call)
            result["unresolved"].extend(row for row in source.problems if
                                        "caller" not in row or len(self.symbols[row["caller"]]) == 1)
        result["unresolved"].sort(key=lambda row: (row["path"], row["line"]))


def scan(files):
    """Return symbols, direct calls, imports, unresolved sites and file failures.

    Input is a mapping of relative POSIX paths to text. No filesystem access.
    Only selected modules can contribute targets. Locations are one-based.
    """
    result = {key: [] for key in ("symbols", "calls", "imports", "unresolved", "failures")}
    sources = {}
    for path in sorted(files):
        if path.endswith(JS + (".rs",)):
            try:
                sources[path] = Source(path, files[path])
            except (ValueError, RecursionError) as error:
                result["failures"].append(dict(path=path, reason=str(error)))
    Index(sources, result["failures"]).resolve(result)
    return result
