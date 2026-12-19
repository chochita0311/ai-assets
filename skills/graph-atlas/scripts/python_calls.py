"""Static Python call sites in a supplied source snapshot. Never load project code.

An edge names a possible direct target, not an execution or a count of invocations.
Keep module imports separate from calls. A file may have symbols without callers.
"""

import ast
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import PurePosixPath


# Only these bare, unshadowed consumers evaluate an ordinary generator in
# this call. An arbitrary function can return it or save it for later.
_CONSUMERS = {"all", "any", "dict", "frozenset", "list", "max", "min", "set", "sorted", "sum", "tuple"}


class _Scope(ast.NodeVisitor):
    """Collect *all* bindings before resolving uses, including those after a call."""

    def __init__(self, path, node, parent=None):
        self.path = path
        self.node = node
        self.parent = parent
        self.in_class = parent is not None and (parent.kind == "class" or parent.in_class)
        self.name = ""
        self.kind = "module"
        if parent:
            self.name = f"{parent.name}.{node.name}" if parent.name else node.name
            self.kind = "method" if parent.kind == "class" else "function"
            if isinstance(node, ast.ClassDef):
                self.kind = "class"
        self.key = f"{path}::{self.name}"
        self.bindings = defaultdict(list)
        self.imports = []
        self.calls = []
        self.children = []
        self.declarations = []
        self.writes = set()
        self.direct = set(node.body)
        self.branch_ends = {}
        self.generators = {}
        self.consumed_by = {}
        if self.kind in ("function", "method"):
            for arg in ast.iter_child_nodes(node.args):
                if isinstance(arg, ast.arg):
                    self.block(arg.arg)
        for param in getattr(node, "type_params", ()):
            self.block(param.name)
        for stmt in node.body:
            self.visit(stmt)

    def scopes(self):
        yield self
        for child in self.children:
            yield from child.scopes()

    def bind(self, name, stmt, target):
        if stmt not in self.direct and stmt not in self.branch_ends:
            target = "unsupported conditional binding"
        self.bindings[name].append((stmt, target))

    def block(self, name):
        if name:
            self.bindings[name].append((None, "unsupported dynamic or shadowed binding"))

    def owner(self, name):
        # A method does not close over names in its containing class namespace.
        scope = self
        while scope:
            if scope.kind != "class" and (name in scope.bindings or "*" in scope.bindings):
                return scope
            scope = scope.parent

    def lookup(self, name, use=None, attrs=()):
        if "*" in self.bindings:
            return "ambiguous wildcard import"
        choices = self.bindings.get(name, ())
        if not choices:
            return "missing name in selected sources"
        if len(choices) > 1:
            # Plain imports of a.b and a.c share the package binding a.
            if not all(isinstance(stmt, ast.Import) and isinstance(value, ast.alias) and not value.asname
                       for stmt, value in choices):
                return "ambiguous or rebound name"
            dotted = ".".join((name, *attrs))
            matches = [(stmt, value) for stmt, value in choices if dotted.startswith(value.name + ".")]
            if not matches:
                return "unsupported attribute outside imported module"
            stmt, target = max(matches, key=lambda pair: len(pair[1].name))
        else:
            stmt, target = choices[0]
        if stmt in self.branch_ends:
            # A definition inside a conditional is usable later in this
            # exact arm. Its line alone cannot establish availability after
            # the join or inside a different lexical scope.
            end = self.branch_ends[stmt]
            if not use or not ((stmt.end_lineno, stmt.end_col_offset) <= (use.lineno, use.col_offset)
                               < (end.end_lineno, end.end_col_offset)):
                return "unsupported conditional binding"
        if stmt and use and (stmt.lineno, stmt.col_offset) > (use.lineno, use.col_offset):
            return "unsupported use before local binding"
        return target

    def visit_FunctionDef(self, node):
        # Defaults, decorators, bases and annotations are not part of the body.
        for child in ast.iter_child_nodes(node):
            if not isinstance(child, ast.stmt):
                self.outside_body(child)
        scope = _Scope(self.path, node, self)
        self.children.append(scope)
        self.bind(node.name, node, scope)

    visit_AsyncFunctionDef = visit_ClassDef = visit_FunctionDef

    def visit_If(self, node):
        if self.kind in ("function", "method"):
            for arm in (node.body, node.orelse):
                for stmt in arm:
                    if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        self.branch_ends[stmt] = arm[-1]
        self.generic_visit(node)

    def visit_Import(self, node):
        if isinstance(node, ast.ImportFrom) and node.module == "__future__" and not node.level:
            return
        self.imports.append(node)
        for alias in node.names:
            self.bind(alias.asname or alias.name.split(".")[0], node, alias)

    visit_ImportFrom = visit_Import

    def visit_Name(self, node):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            self.block(node.id)

    def visit_Attribute(self, node):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            self.writes.add(_call_name(node))
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        self.block(node.name)
        self.generic_visit(node)

    visit_MatchAs = visit_MatchStar = visit_ExceptHandler

    def visit_MatchMapping(self, node):
        self.block(node.rest)
        self.generic_visit(node)

    def visit_Global(self, node):
        self.declarations.append(node)

    visit_Nonlocal = visit_Global

    def block_writes(self, module):
        # Wait until all enclosing bindings are known, including later definitions.
        for node in self.declarations:
            for name in node.names:
                if name in self.bindings:
                    owner = module
                    if isinstance(node, ast.Nonlocal):
                        owner = self.parent and self.parent.owner(name)
                    if owner:
                        owner.block(name)
                self.block(name)
        for parts in self.writes:
            owner = self.owner(parts[0])
            if owner and owner is not self:
                owner.writes.add(parts)

    def outside_body(self, node):
        for item in ast.walk(node):
            if isinstance(item, ast.Call):
                self.calls.append((item, "unsupported call in a definition, lambda or comprehension"))
            elif isinstance(item, ast.NamedExpr):
                self.block(item.target.id)
            elif isinstance(item, (ast.ListComp, ast.DictComp, ast.SetComp, ast.GeneratorExp)):
                # A comprehension may write through an imported object, but a
                # loop binding of the same name belongs to the comprehension.
                targets = [target for loop in item.generators for target in ast.walk(loop.target)
                           if isinstance(getattr(target, "ctx", None), ast.Store)]
                local = {target.id for target in targets if isinstance(target, ast.Name)}
                for target in targets:
                    if isinstance(target, ast.Attribute) and _call_name(target)[0] not in local:
                        self.writes.add(_call_name(target))

    visit_Lambda = outside_body

    def visit_ListComp(self, node):
        # A comprehension has its own target bindings. Do not leak them to the
        # enclosing function or resolve through one to a same-named global.
        consumer = self.generators.get(node)
        if (self.kind not in ("function", "method") or (isinstance(node, ast.GeneratorExp) and not consumer)
                or any(isinstance(n, (ast.Lambda, ast.NamedExpr, ast.Await))
                       or (isinstance(n, (ast.Attribute, ast.Subscript)) and isinstance(n.ctx, ast.Store))
                       or (isinstance(n, ast.GeneratorExp) and n is not node)
                       or (isinstance(n, ast.comprehension) and n.is_async) for n in ast.walk(node))):
            return self.outside_body(node)
        local = {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        for item in ast.walk(node):
            if isinstance(item, ast.Call):
                reason = "shadowed comprehension target" if _call_name(item.func)[0] in local else None
                if consumer:
                    self.consumed_by[item] = consumer
                self.calls.append((item, reason))

    visit_DictComp = visit_SetComp = visit_GeneratorExp = visit_ListComp

    def visit_Call(self, node):
        reason = None if self.kind in ("function", "method") else "unsupported call outside a function"
        self.calls.append((node, reason))
        if (isinstance(node.func, ast.Name) and node.func.id in _CONSUMERS
                and len(node.args) == 1 and isinstance(node.args[0], ast.GeneratorExp) and not node.keywords):
            self.generators[node.args[0]] = node.func.id
        self.generic_visit(node)


@dataclass
class _Import:
    path: str
    # 'import a.b' binds a and requires the written .b at the call site.
    suffix: tuple = ()
    # 'from a import b' may instead bind a member of a.
    member: tuple = ()


def _module_index(paths, python_root):
    root = PurePosixPath(python_root or ".")
    if root.is_absolute() or ".." in root.parts:
        raise ValueError("--python-root must be a relative directory inside the selected tree")
    modules = defaultdict(list)
    packages = {}
    for path in paths:
        source = PurePosixPath(path)
        if root not in source.parents:
            continue
        parts = source.relative_to(root).with_suffix("").parts
        packages[path] = parts[:-1]
        if all(part.isidentifier() for part in parts):
            name = parts[:-1] if parts[-1] == "__init__" else parts
            if name:
                modules[name].append(path)
    if python_root is not None and not packages:
        raise ValueError("--python-root contains no selected Python files")
    return modules, packages


def _import_target(stmt, alias, package, modules, sources):
    suffix = member = ()
    if isinstance(stmt, ast.Import):
        name = tuple(alias.name.split("."))
        if not alias.asname:
            suffix = name[1:]
    else:
        if stmt.level > len(package):
            return "missing relative module outside import root"
        base = package[:len(package) + 1 - stmt.level] if stmt.level else ()
        name = base + (tuple(stmt.module.split(".")) if stmt.module else ())
        child = name + (alias.name,)
        if child in modules:
            # A package's own attribute can mask the child module.
            for path in modules.get(name, ()):
                package_scope = sources.get(path)
                if not package_scope:
                    return "unsupported unparsed package"
                exports = package_scope.bindings
                if "*" in exports or any(value is not alias for _, value in exports.get(alias.name, ())):
                    return "ambiguous package member and submodule"
            name = child
        else:
            member = (alias.name,)
    for length in range(1, len(name) + 1):
        choices = modules.get(name[:length], ())
        if len(choices) > 1:
            return "ambiguous module in selected sources"
        if length < len(name) and choices and not choices[0].endswith("/__init__.py"):
            return "ambiguous module and package"
    if name not in modules:
        return "missing module in selected sources"
    return _Import(modules[name][0], suffix, member)


def _import_name(stmt, alias):
    if isinstance(stmt, ast.Import):
        return alias.name
    prefix = stmt.module + "." if stmt.module else ""
    return "." * stmt.level + prefix + alias.name


def _private(name):
    return name.startswith("__") and not name.endswith("__")


def _transparent(target, imports):
    decorators = target.node.decorator_list
    if not decorators:
        return True
    if len(decorators) != 1:
        return False
    decorator = decorators[0]
    parent = target.parent
    if isinstance(decorator, ast.Name) and decorator.id in ("staticmethod", "classmethod"):
        return target.kind == "method" and not parent.owner(decorator.id) and decorator.id not in parent.bindings
    # A standard memoizer still refers to the wrapped definition. A local
    # functools module, rebinding or arbitrary same-named wrapper is not one.
    parts = _call_name(decorator.func if isinstance(decorator, ast.Call) else decorator)
    if len(parts) != 2 or parts[1] not in ("cache", "lru_cache") or parent.kind != "module":
        return False
    binding = parent.lookup(parts[0], decorator)
    return (isinstance(binding, ast.alias) and binding.name == "functools"
            and isinstance(parent.bindings[parts[0]][0][0], ast.Import)
            and imports[binding] == "missing module in selected sources" and parts not in parent.writes)


def _local_methods(cls):
    """Possible instance targets declared directly on an ordinary class.

    Skip descriptors and a locally visible replacement of a class or instance
    attribute. This only predicts a target for the declaring class, never
    the runtime type of an arbitrary object.
    """
    node = cls.node
    if (cls.parent.kind != "module" or node.bases or node.decorator_list or node.keywords
            or "__getattribute__" in cls.bindings or "__getattr__" in cls.bindings
            or cls.parent.lookup(node.name) is not cls):
        return {}
    blocked = {name for owner, name, *rest in cls.parent.writes
               if owner == node.name and not rest}
    for method in cls.children:
        if method.kind != "method":
            continue
        args = method.node.args
        params = args.posonlyargs + args.args
        if params:
            blocked.update(attr for owner, attr, *rest in method.writes
                           if owner == params[0].arg and not rest)
    return {child.node.name: child for child in cls.children
            if child.kind == "method" and not child.node.decorator_list
            and child.node.name not in blocked and cls.lookup(child.node.name) is child}


def _callee(scope, call, parts, imports, sources):
    """Resolve a lexical name, then only explicitly imported modules or named classes."""
    name, *attrs = parts
    if scope.in_class and any(_private(part) for part in parts):
        return "unsupported private name mangling"
    owner = scope.owner(name)
    if not owner:
        return "missing name in selected sources"
    if any(parts[:i] in owner.writes for i in range(2, len(parts) + 1)):
        return "ambiguous attribute assignment"
    if (scope.kind == "method" and owner is scope and name == "self" and len(attrs) == 1
            and not scope.node.decorator_list and len(scope.bindings[name]) == 1):
        args = scope.node.args
        params = args.posonlyargs + args.args
        if params and params[0].arg == name:
            return scope.parent.local_methods.get(attrs[0], "unsupported instance attribute")
    target = owner.lookup(name, call if owner is scope else None, attrs)
    if isinstance(target, ast.alias):
        ref = imports[target]
        if isinstance(ref, str):
            return ref
        if tuple(attrs[:len(ref.suffix)]) != ref.suffix:
            return "unsupported attribute outside imported module"
        attrs = [*ref.member, *attrs[len(ref.suffix):]]
        target = sources.get(ref.path)
        if not target:
            return "unsupported unparsed module"
        if any(tuple(attrs[:i]) in target.writes for i in range(2, len(attrs) + 1)):
            return "ambiguous attribute assignment"
    for attr in attrs:
        if isinstance(target, str):
            return target
        if isinstance(target, ast.alias):
            return "unsupported re-export"
        if target.kind not in ("module", "class"):
            return "unsupported dynamic receiver"
        if target.kind == "class" and not _transparent(target, imports):
            return "unsupported decorated binding"
        if target.kind == "class" and _private(attr):
            return "unsupported private name mangling"
        target = target.lookup(attr)
    if isinstance(target, ast.alias):
        return "unsupported re-export"
    if isinstance(target, _Scope) and target.kind not in ("function", "method"):
        return "unsupported callable object or constructor"
    if isinstance(target, _Scope) and not _transparent(target, imports):
        return "unsupported decorated binding"
    return target


def _call_name(node):
    attrs = []
    while isinstance(node, ast.Attribute):
        attrs.append(node.attr)
        node = node.value
    return (node.id if isinstance(node, ast.Name) else "<dynamic>", *reversed(attrs))


def scan(files, python_root=None):
    """Scan a mapping of relative POSIX .py paths to decoded source text.

    The single import root changes the module namespace only. Symbol IDs combine
    source paths and dotted lexical names. Repeated definitions with the same ID
    are excluded and diagnosed at each definition. Positions are one-based.

    Calls require one lexical binding or a direct import, optionally followed by
    explicit class names. A plain method calling self.method() in the same
    plain class has a possible lexical target, subject to visible rebindings.
    Unshadowed bare @staticmethod and @classmethod and a single module-qualified
    functools cache decorator are treated as transparent. An ordinary generator
    passed directly to a known unshadowed consumer can supply possible calls.
    Deferred generators, lambdas, complex comprehensions, defaults, annotations
    and decorators are excluded. No general dispatch, inferred object types, assignment
    aliases, re-export traversal, runtime path lookup or execution. A visible
    attribute write blocks that spelling through its lexical owner. No general
    monkey-patching, control flow, name mangling or decorator analysis.
    Unresolved sites distinguish missing evidence, ambiguous bindings and
    unsupported constructs. Parse failures leave other files available.
    """
    paths = sorted(path for path in files if path.endswith(".py"))
    modules, packages = _module_index(paths, python_root)
    result = {key: [] for key in ("symbols", "calls", "imports", "unresolved", "failures")}
    sources = {}
    for path in paths:
        try:
            sources[path] = _Scope(path, ast.parse(files[path], filename=path))
        except SyntaxError as exc:
            where = f" at line {exc.lineno}" if exc.lineno else ""
            result["failures"].append(dict(path=path, reason=f"syntax error{where}: {exc.msg}"))
        except (ValueError, RecursionError) as exc:
            result["failures"].append(dict(path=path, reason=f"parse failed: {exc}"))

    scopes = [scope for source in sources.values() for scope in source.scopes()]
    for scope in scopes:
        scope.block_writes(sources[scope.path])
    replaced_consumers = defaultdict(set)
    for scope in scopes:
        if scope.kind == "class":
            scope.local_methods = _local_methods(scope)
        # A directly visible write via "import builtins as ..." also makes
        # the bare consumer unreliable in this file.
        builtins = {alias.asname or alias.name for stmt in scope.imports if isinstance(stmt, ast.Import)
                    for alias in stmt.names if alias.name == "builtins"}
        for owner, name, *rest in scope.writes:
            if owner in builtins and not rest:
                replaced_consumers[scope.path].add(name)
    functions = [scope for scope in scopes if scope.kind in ("function", "method")]
    counts = Counter(scope.key for scope in functions)
    for scope in functions:
        node = scope.node
        if counts[scope.key] > 1:
            result["unresolved"].append(dict(path=scope.path, line=node.lineno, name=scope.name,
                                             reason="ambiguous duplicate definition"))
        else:
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            result["symbols"].append(dict(id=scope.key, path=scope.path, name=scope.name,
                                          start=start, end=node.end_lineno, kind=scope.kind))

    imports = {}
    for scope in scopes:
        for stmt in scope.imports:
            targets = set()
            for alias in stmt.names:
                ref = _import_target(stmt, alias, packages.get(scope.path, ()), modules, sources)
                imports[alias] = ref
                if isinstance(ref, _Import):
                    targets.add(ref.path)
                if isinstance(ref, str) or alias.name == "*":
                    why = ref if isinstance(ref, str) else "unsupported wildcard import"
                    result["unresolved"].append(dict(path=scope.path, line=stmt.lineno,
                                                     name=_import_name(stmt, alias), reason=why))
            for target in sorted(targets):
                result["imports"].append(dict(path=scope.path, target=target, line=stmt.lineno))

    for scope in scopes:
        for call, reason in scope.calls:
            parts = _call_name(call.func)
            site = dict(path=scope.path, line=call.lineno)
            consumer = scope.consumed_by.get(call)
            if consumer and (scope.owner(consumer) or consumer in replaced_consumers[scope.path]):
                reason = "shadowed generator consumer"
            if scope.kind in ("function", "method"):
                if counts[scope.key] == 1:
                    site["caller"] = scope.key
                else:
                    reason = "ambiguous caller definition"
            if not reason and parts[0] == "<dynamic>":
                reason = "unsupported dynamic call"
            if not reason:
                target = _callee(scope, call, parts, imports, sources)
                if isinstance(target, str):
                    reason = target
                elif counts[target.key] != 1:
                    reason = "ambiguous target definition"
                else:
                    if (scope.kind == "method" and parts[0] == "self" and len(parts) == 2
                            and scope.parent.local_methods.get(parts[1]) is target):
                        site["binding"] = "local-method"
                    result["calls"].append(dict(**site, callee=target.key))
            if reason:
                result["unresolved"].append(dict(**site, name=".".join(parts), reason=reason))
    for kind in ("imports", "calls", "unresolved"):
        result[kind].sort(key=lambda item: (item["path"], item["line"]))
    return result
