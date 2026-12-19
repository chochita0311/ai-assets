"""Small source snapshots for the static Python call resolver."""

import sys
import unittest

from python_calls import scan


class PythonCalls(unittest.TestCase):
    def test_generators_with_mutating_targets_or_async_values_stay_unresolved(self):
        for expression in ("all(lib.check() for lib.check in rows)",
                           "[lib.check() for lib.check in rows]",
                           "(lib.check() for lib.check in rows)"):
            files = {"lib.py": "def check(): pass",
                     "app.py": f"import lib\ndef run(rows):\n    result = {expression}\n    return lib.check()"}
            with self.subTest(expression=expression):
                self.assertFalse(scan(files)["calls"])
        source = "async def check(x): pass\nasync def run(xs): return all(await check(x) for x in xs)"
        self.assertFalse(scan({"x.py": source})["calls"])

    def test_local_comprehension_writes_do_not_block_an_unrelated_import(self):
        for snippet in ("[None for lib in rows for lib.check in rows]",
                        "all(None for lib in rows for lib.check in rows)"):
            files = {"lib.py": "def check(): pass",
                     "app.py": f"import lib\ndef run(rows):\n    {snippet}\n    return lib.check()"}
            with self.subTest(snippet=snippet):
                call, = scan(files)["calls"]
                self.assertEqual((call["line"], call["callee"]), (4, "lib.py::check"))

    def test_visible_replacement_of_the_consumer_blocks_immediate_evaluation(self):
        source = """import builtins as runtime
def keep(iterator): return iterator
runtime.any = keep
def valid(x): return True
def run(xs): return any(valid(x) for x in xs)
"""
        result = scan({"app.py": source})
        self.assertFalse(result["calls"])
        self.assertIn(("valid", "shadowed generator consumer"),
                      [(s["name"], s["reason"]) for s in result["unresolved"]])

    def test_self_is_a_candidate_only_for_an_ordinary_unshadowed_local_method(self):
        source = """class Cart:
    def place(self, /): self.reserve()
    def reserve(self): pass
"""
        calls = scan({"cart.py": source})["calls"]
        self.assertEqual(calls, [dict(path="cart.py", line=2, caller="cart.py::Cart.place",
                                      callee="cart.py::Cart.reserve", binding="local-method")])
        for altered in [
            source.replace("Cart:", "Cart(Base):"),
            "@replace\n" + source,
            source.replace("self.reserve()", "self = other; self.reserve()"),
            source.replace("self, /", "other, self"),
            source.replace("def place", "@staticmethod\n    def place"),
            source.replace("def reserve", "@property\n    def reserve"),
            source + "    def __init__(this): this.reserve = override\n",
            source + "    def __getattribute__(self, name): pass\n",
            source + "Cart.reserve = override\n",
            source + "    def reserve(self): pass\n",
        ]:
            with self.subTest(source=altered):
                result = scan({"cart.py": altered})
                self.assertEqual(result["failures"], [])
                self.assertFalse(result["calls"])
                self.assertTrue(any(s["name"] == "self.reserve" for s in result["unresolved"]))

    def test_module_aliased_to_self_does_not_mark_a_possible_instance_call(self):
        source = """import stock as self
class Cart:
    @staticmethod
    def place(): self.reserve()
    def reserve(self): pass
"""
        calls = scan({"cart.py": source, "stock.py": "def reserve(): pass"})["calls"]
        self.assertEqual(calls, [dict(path="cart.py", line=4, caller="cart.py::Cart.place",
                                      callee="stock.py::reserve")])

    def test_charge_reverse_chain_uses_the_imported_charge_only(self):
        files = {
            "src/pay/core.py": "async def charge():\n    pass\n",
            "src/pay/orders.py": "from .core import charge as debit\n"
                                 "async def submit():\n    return await debit()\n",
            "src/web.py": "import pay.orders as service\ndef post(): return service.submit()",
            "src/other.py": "def charge(): pass",
            "src/report.py": "from pay.core import charge\ndef report(): return charge",
            "other/core.py": "def charge(): pass",
        }
        result = scan(files, "src")
        self.assertEqual(result, scan(dict(reversed(list(files.items()))), "src"))
        self.assertEqual(result["failures"] + result["unresolved"], [])
        self.assertEqual(result["imports"], [
            dict(path="src/pay/orders.py", target="src/pay/core.py", line=1),
            dict(path="src/report.py", target="src/pay/core.py", line=1),
            dict(path="src/web.py", target="src/pay/orders.py", line=1),
        ])
        charge = "src/pay/core.py::charge"
        submit = "src/pay/orders.py::submit"
        post = "src/web.py::post"
        self.assertEqual(result["calls"], [
            dict(caller=submit, callee=charge, path="src/pay/orders.py", line=3),
            dict(caller=post, callee=submit, path="src/web.py", line=2),
        ])
        self.assertIn(dict(id=charge, path="src/pay/core.py", name="charge", start=1,
                           end=2, kind="function"), result["symbols"])
        self.assertEqual(len(result["symbols"]), 6)
        self.assertEqual(result["symbols"], scan(files)["symbols"])
        self.assertEqual([e["caller"] for e in scan(files)["calls"]], [submit])

    def test_module_aliases_siblings_package_initializers_and_local_imports(self):
        files = {
            "pkg/__init__.py": "def root(): pass",
            "pkg/service.py": "def send(): pass",
            "pkg/nested/view.py": "from .. import service as client, root\n"
                                  "def route():\n"
                                  "    import pkg.service\n"
                                  "    client.send()\n"
                                  "    pkg.service.send()\n"
                                  "    root()\n",
            "pkg/run.py": "from . import service\ndef dispatch(): service.send()",
            "main.py": "from pkg import service as api\ndef start(): api.send()",
        }
        result = scan(files)
        self.assertEqual(result["unresolved"], [])
        send = "pkg/service.py::send"
        self.assertEqual([e["callee"] for e in result["calls"]],
                         [send, send, send, "pkg/__init__.py::root", send])
        self.assertEqual(len(result["imports"]), 5)
        for root in ("../src", "/src", "absent"):
            with self.assertRaisesRegex(ValueError, "--python-root"):
                scan(files, root)

    def test_nested_scopes_and_named_class_methods(self):
        result = scan({"a.py": """
def helper(): pass
class Job:
    @staticmethod
    def helper(): pass
    def run(self):
        def inner():
            helper()
            Job.helper()
        inner()
        self.helper()
def start(job):
    Job.run(job)
"""})
        self.assertEqual([(s["name"], s["kind"]) for s in result["symbols"]], [
            ("helper", "function"), ("Job.helper", "method"), ("Job.run", "method"),
            ("Job.run.inner", "function"), ("start", "function"),
        ])
        self.assertEqual([(e["caller"], e["callee"]) for e in result["calls"]], [
            ("a.py::Job.run.inner", "a.py::helper"),
            ("a.py::Job.run.inner", "a.py::Job.helper"),
            ("a.py::Job.run", "a.py::Job.run.inner"),
            ("a.py::start", "a.py::Job.run"),
        ])
        self.assertEqual([u["name"] for u in result["unresolved"]], ["self.helper"])

    def test_recursion_cycles_and_repeated_sites(self):
        result = scan({"b.py": "from a import first\ndef second(): first()",
                       "a.py": "import b\ndef first(): first(); b.second(); b.second()"})
        self.assertEqual(result["unresolved"], [])
        self.assertEqual([(e["caller"], e["callee"], e["line"]) for e in result["calls"]], [
            ("a.py::first", "a.py::first", 2),
            ("a.py::first", "b.py::second", 2),
            ("a.py::first", "b.py::second", 2),
            ("b.py::second", "a.py::first", 2),
        ])

    def test_shared_package_prefix_and_explicit_reassignment(self):
        files = {
            "pkg/a.py": "def send(): pass\ndef audit(): pass",
            "pkg/b.py": "def send(): pass",
            "run.py": "import pkg.a, pkg.b\n"
                      "def submit(): pkg.a.send(); pkg.b.send(); pkg.a.audit()\n"
                      "def replace(): pkg.a.send = other",
        }
        result = scan(files)
        self.assertEqual([e["callee"] for e in result["calls"]], ["pkg/b.py::send", "pkg/a.py::audit"])
        self.assertEqual([e["name"] for e in result["unresolved"]], ["pkg.a.send"])
        files["run.py"] = "import pkg.a, pkg.b\npkg = other\ndef submit(): pkg.a.send(); pkg.b.send()"
        self.assertEqual(scan(files)["calls"], [])

    def test_package_attribute_and_submodule_collision(self):
        result = scan({
            "pkg/__init__.py": "def service(): pass",
            "pkg/service.py": "def send(): pass",
            "entry.py": "from pkg import service\ndef submit(): service.send()",
        })
        self.assertEqual(result["calls"] + result["imports"], [])
        self.assertEqual([u["line"] for u in result["unresolved"]], [1, 2])
        self.assertTrue(all(u["reason"].startswith("ambiguous") for u in result["unresolved"]))

    def test_private_names_and_decorator_replacements_are_not_resolved_by_spelling(self):
        result = scan({"a.py": """
def __charge(): pass
@wrap
def decorated(): pass
class Client:
    def __charge(self): pass
    def send(self): __charge()
def run(obj): Client.__charge(obj); decorated(); __charge()
"""})
        self.assertEqual([e["callee"] for e in result["calls"]], ["a.py::__charge"])
        self.assertEqual([u["name"] for u in result["unresolved"]],
                         ["__charge", "Client.__charge", "decorated"])

    def test_shadowing_never_falls_back_to_a_same_named_import(self):
        bodies = [
            "def run(debit): debit()",
            "def run(): debit(); debit = None",
            "def run(): del debit; debit()",
            "def run():\n    for debit in values: debit()",
            "def run():\n    with lock as debit: debit()",
            "def run():\n    try: pass\n    except Error as debit: debit()",
            "def run(): (debit := other); debit()",
            "def run():\n    if flag: from x import f as debit\n    debit()",
            "def run(): debit(); from x import f as debit",
            "def run(debit):\n    def inner(): debit()",
            "def run(): debit()\ndef switch(): global debit; debit = other",
            "def run():\n    from x import f as debit\n    def switch(): nonlocal debit; debit = other\n    debit()",
            "from x import other as debit\ndef run(): debit()",
            "from x import *\ndef run(): debit()",
            "def run(): return [debit() for debit in things]",
            "def run(): return lambda debit: debit()",
        ]
        if sys.version_info >= (3, 10):
            bodies.append("def run():\n    match value:\n        case {'key': debit}: debit()")
        for body in bodies:
            with self.subTest(body=body):
                result = scan({"x.py": "def f(): pass\ndef other(): pass",
                               "y.py": "from x import f as debit\n" + body})
                self.assertEqual(result["failures"] + result["calls"], [])
                self.assertTrue(any(u.get("caller") and u["name"] == "debit"
                                    for u in result["unresolved"]))

    def test_dynamic_receivers_and_definition_time_calls_are_not_function_edges(self):
        result = scan({"a.py": """
def charge(): pass
charge()
class App:
    charge()
    @decorator(charge())
    def run(self, client=charge()):
        client.charge()
        self.charge()
        getattr(client, 'charge')()
        alias = charge
        alias()
"""})
        self.assertEqual(result["calls"] + result["failures"], [])
        self.assertEqual([u["line"] for u in result["unresolved"]], [3, 5, 6, 6, 7, 8, 9, 10, 10, 12])
        self.assertTrue(all("caller" not in u for u in result["unresolved"][:5]))
        self.assertTrue(all(u.get("caller") == "a.py::App.run" for u in result["unresolved"][5:]))

    def test_memoized_declaration_and_eager_comprehension_keep_shadowing_local(self):
        body = """import functools as ft
@ft.lru_cache(maxsize=8)
def clean(text): return text.strip()
def work(items):
    skip = [clean() for clean in items]
    return [clean(item) for item in items]
"""
        result = scan({"main.py": body})
        self.assertEqual([(s["callee"], s["line"]) for s in result["calls"]], [("main.py::clean", 6)])
        self.assertEqual(result["symbols"][0]["start"], 2)
        self.assertEqual(scan({"main.py": body, "functools.py": "def lru_cache(**kw): pass"})["calls"], [])
        self.assertEqual(scan({"main.py": body + "ft = other"})["calls"], [])

    def test_known_consumers_allow_possible_calls_but_not_late_or_shadowed_targets(self):
        body = """def ready(row): return bool(row)
def check(rows):
    return any(ready(row) for row in rows) and all(ready(row) for row in rows)
"""
        result = scan({"checks.py": body})
        self.assertEqual([(s["line"], s["callee"]) for s in result["calls"]],
                         [(3, "checks.py::ready")] * 2)
        for expression in (
                "(ready(row) for row in rows)",
                "collect(ready(row) for row in rows)",
                "any(ready() for ready in rows)",
                "any(ready(row) for row in rows if (ready := row))",
                "any((ready(row) for row in rows) for other in rows)",
                "any((lambda: ready(row))() for row in rows)",
        ):
            with self.subTest(expression=expression):
                sample = body.split("    return any")[0] + "    return " + expression
                missed = scan({"checks.py": sample})
                self.assertEqual(missed["calls"] + missed["failures"], [])
                self.assertIn("ready", {item["name"] for item in missed["unresolved"]})
        for tail in ("any = other", "    any = other", "from external import any", "from external import *"):
            with self.subTest(tail=tail):
                scan_result = scan({"checks.py": body + tail})
                self.assertFalse(scan_result["failures"])
                self.assertTrue(any(s["reason"] == "shadowed generator consumer"
                                    for s in scan_result["unresolved"]))

    def test_branch_local_helpers_stop_at_the_end_of_their_own_arm(self):
        source = """def run(flag, items):
    if flag:
        before = eligible(items)
        def eligible(item): return bool(item)
        hits = [item for item in items if eligible(item)]
    else:
        hits = eligible(items)
    return eligible(hits)
"""
        result = scan({"report.py": source})
        self.assertEqual(result["calls"], [dict(path="report.py", line=5, caller="report.py::run",
                                                  callee="report.py::run.eligible")])
        self.assertEqual([s["line"] for s in result["unresolved"] if s["name"] == "eligible"], [3, 7, 8])
        for changed in (source.replace("        def eligible", "        @wrap\n        def eligible"),
                        source.replace("        hits = eligible", "        def eligible(x): return x\n        hits = eligible"),
                        source.replace("        hits = [", "        eligible = alternate\n        hits = [")):
            with self.subTest(changed=changed):
                report = scan({"report.py": changed})
                self.assertFalse(report["calls"] + report["failures"])

    def test_imported_class_member_replacement_is_ambiguous(self):
        files = {"service.py":"class Service:\n    @staticmethod\n    def run(): pass\n"
                  "def replacement(): pass\nService.run = replacement",
                 "main.py":"from service import Service as S\nimport service\n"
                  "def caller(): S.run(); service.Service.run()"}
        result = scan(files)
        self.assertFalse(result["calls"])
        self.assertEqual([s["reason"] for s in result["unresolved"]], ["ambiguous attribute assignment"] * 2)

    def test_duplicate_definitions_and_ambiguous_modules(self):
        result = scan({
            "lib.py": "def f(): pass",
            "lib/__init__.py": "def f(): pass",
            "main.py": "import lib\ndef first(): lib.f()\ndef first(): pass\ndef last(): first(); lib.f()",
        })
        self.assertEqual(result["calls"] + result["imports"] + result["failures"], [])
        self.assertEqual([s["id"] for s in result["symbols"]],
                         ["lib.py::f", "lib/__init__.py::f", "main.py::last"])
        self.assertEqual([e["line"] for e in result["unresolved"]], [1, 2, 2, 3, 4, 4])
        self.assertTrue(all(e["reason"].startswith("ambiguous") for e in result["unresolved"]))

    def test_failures_missing_and_unsupported_are_separate(self):
        result = scan({
            "broken.py": "def bad(\n",
            "app.py": "import broken\nfrom . import other\nfrom external import send\n"
                      "def good(): pass\ndef run(arg): broken.bad(); send(); arg(); good()",
            "unrelated.py": "raise RuntimeError('do not run')\ndef send(): pass",
            "ignored.js": "function send() {}",
        })
        self.assertEqual(len(result["failures"]), 1)
        self.assertEqual(result["failures"][0]["path"], "broken.py")
        self.assertIn("syntax error", result["failures"][0]["reason"])
        self.assertEqual([c["callee"] for c in result["calls"]], ["app.py::good"])
        self.assertEqual([(u["name"], u["reason"].split()[0]) for u in result["unresolved"]], [
            (".other", "missing"), ("external.send", "missing"), ("broken.bad", "unsupported"),
            ("send", "missing"), ("arg", "unsupported"), ("RuntimeError", "unsupported"),
        ])


if __name__ == "__main__":
    unittest.main()
