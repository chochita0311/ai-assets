"""Synthetic in-memory tests for the static Rust and JavaScript subset."""

import unittest

from module_calls import scan


class ModuleCalls(unittest.TestCase):
    def collect(self, files):
        result = scan(files)
        self.assertEqual(result["failures"], [])
        self.assertEqual(result, scan(dict(reversed(list(files.items())))))
        ids = [row["id"] for row in result["symbols"]]
        self.assertEqual(len(ids), len(set(ids)))
        for row in result["calls"]:
            self.assertIn(row["caller"], ids)
            self.assertIn(row["callee"], ids)
            self.assertTrue(row["caller"].startswith(row["path"] + "::"))
        return result

    def edges(self, result):
        return [(row["caller"], row["callee"], row["line"]) for row in result["calls"]]

    def test_regex_statement_after_a_closed_block_does_not_call_literal_text(self):
        result = self.collect({"app.js": "function target() {}\nfunction caller() {\n"
                               " if (false) {}\n /target()/;\n const ratio = {} / 2;\n target();\n}"})
        self.assertEqual(self.edges(result), [("app.js::caller", "app.js::target", 6)])

    def test_rust_raw_keyword_binds_through_its_module_and_never_to_a_decoy(self):
        result = self.collect({
            "src/lib.rs": """mod r#type;
mod other { pub fn r#match() {} }
fn caller() { crate::r#type::r#match(); }
fn choose(x: u8) { match x { _ => caller() } }
fn raw() { r#match!(caller()); }
""",
            "src/type.rs": "pub fn r#match() {}",
        })
        self.assertEqual(self.edges(result), [("src/lib.rs::caller", "src/type.rs::match", 3),
                                             ("src/lib.rs::choose", "src/lib.rs::caller", 4)])
        self.assertEqual([p["name"] for p in result["unresolved"]], ["match!"])

    def test_rust_relative_modules_grouped_aliases_and_repeated_calls(self):
        result = self.collect({
            "src/lib.rs": "mod engine; mod ui;",
            "src/engine/mod.rs": "pub fn serve() {} pub fn load() {}",
            "src/ui.rs": """use super::engine::{serve as act, load};
use crate::engine as api;
fn helper() {}
pub async fn entry() {
    act(); load();
    self::helper(); helper();
    api::serve();
    super::engine::serve();
}""",
            "unrelated.rs": "fn serve() {} fn helper() {}",
        })
        self.assertEqual(result["unresolved"], [])
        caller = "src/ui.rs::entry"
        self.assertEqual(self.edges(result), [
            (caller, "src/engine/mod.rs::serve", 5), (caller, "src/engine/mod.rs::load", 5),
            (caller, "src/ui.rs::helper", 6), (caller, "src/ui.rs::helper", 6),
            (caller, "src/engine/mod.rs::serve", 7), (caller, "src/engine/mod.rs::serve", 8),
        ])
        self.assertEqual(result["symbols"][-3], dict(id=caller, path="src/ui.rs", name="entry",
                                                    kind="function", start=4, end=9))
        self.assertIn(dict(path="src/ui.rs", target="src/engine/mod.rs", line=1), result["imports"])
        self.assertIn(dict(path="src/lib.rs", target="src/ui.rs", line=1), result["imports"])

    def test_rust_nested_modules_methods_and_sibling_isolation(self):
        result = self.collect({
            "lib.rs": """fn leaf() {}
mod tools {
    pub fn work() { super::leaf(); }
    fn other() { leaf(); }
}
impl Service {
    fn start(&self) { tools::work(); self.work(); }
}""",
            "extra.rs": "fn work() {}",
        })
        self.assertEqual(self.edges(result), [
            ("lib.rs::tools::work", "lib.rs::leaf", 3),
            ("lib.rs::Service::start", "lib.rs::tools::work", 7),
        ])
        self.assertEqual(result["symbols"][-1]["kind"], "method")
        self.assertEqual({row["name"] for row in result["unresolved"]}, {"work", "leaf"})

    def test_rust_literals_comments_attributes_macros_and_closures_are_opaque(self):
        result = self.collect({"lib.rs": """fn send() {}
/* outer /* inner */ fn bogus() { send(); } */
macro_rules! build { () => { fn bogus() { send(); } } }
#[annotation(send())]
fn run<'a>(value: &'a str) {
    let text = r###"send() "## fn bogus() {}"###;
    let bytes = br#"send()"#;
    let chars = (')', '{', b'}');
    // send();
    build!(send());
    let callback = |send| send();
    send();
}"""})
        self.assertEqual(self.edges(result), [("lib.rs::run", "lib.rs::send", 12)])
        self.assertEqual([s["name"] for s in result["symbols"]], ["send", "run"])
        self.assertEqual(result["unresolved"], [
            dict(path="lib.rs", line=10, name="build!", reason="unsupported macro", caller="lib.rs::run")
        ])

    def test_rust_shadowing_no_implicit_cross_file_calls_and_ambiguous_layout(self):
        result = self.collect({
            "lib.rs": """mod jobs;
fn work() {}
fn a(work: fn()) { work(); }
fn b() { let work = unknown; work(); }
fn c() { for work in stream { work(); } work(); }
fn d() { jobs::remote(); remote(); }
""",
            "jobs.rs": "pub fn remote() {}",
            "jobs/mod.rs": "pub fn remote() {}",
        })
        self.assertEqual(self.edges(result), [("lib.rs::c", "lib.rs::work", 5)])
        self.assertTrue(any(r["reason"].startswith("ambiguous") for r in result["unresolved"]))
        self.assertEqual(result["imports"], [])

    def test_rust_initializer_and_pattern_scopes(self):
        result = self.collect({"app.rs": """fn run() {}
fn caller(value: Option<fn()>) {
    if let Some(run) = value { run(); }
    match value { Some(run) => run(), None => run() }
    run();
    let run = run();
    run();
}"""})
        self.assertEqual([row["line"] for row in result["calls"]], [4, 5, 6])
        self.assertEqual([row["line"] for row in result["unresolved"]], [3, 4, 7])

    def test_rust_relative_paths_cannot_escape_a_selected_crate(self):
        result = self.collect({
            "one/src/lib.rs": "mod service; fn entry(){service::start();}",
            "one/src/service.rs": "fn start() { super::super::other::work(); }",
            "one/other.rs": "fn work() {}",
            "two/src/service.rs": "fn start() {}",
        })
        self.assertEqual(self.edges(result), [("one/src/lib.rs::entry", "one/src/service.rs::start", 1)])

    def test_rust_generic_bounds_and_negation_are_not_calls_or_macros(self):
        result = self.collect({"lib.rs": """fn ready() -> bool { true }
fn check<F: Fn()>(ready: F) { ready(); }
fn entry() { if !(ready()) { return; } }
"""})
        self.assertEqual(self.edges(result), [("lib.rs::entry", "lib.rs::ready", 3)])
        self.assertEqual([row["name"] for row in result["unresolved"]], ["ready"])

    def test_rust_custom_path_cannot_select_same_named_file(self):
        result = self.collect({
            "lib.rs": """#[path = "selected.rs"]
pub(crate) mod service;
fn run() { service::send(); self::service::send(); }
""",
            "service.rs": "pub fn send() {}",
            "selected.rs": "pub fn send() {}",
        })
        self.assertEqual(result["calls"] + result["imports"], [])
        self.assertEqual(result["unresolved"][0]["reason"], "unsupported module path attribute")

    def test_javascript_esm_bindings_arrow_expressions_and_namespace(self):
        result = self.collect({
            "lib/utils.mjs": """export default function first() {}
const helper = () => first()
export {helper as other}
function privateFn() {}""",
            "app/run.js": """import lead, { other as go, privateFn } from "../lib/utils.mjs"
import * as api from "../lib/utils.mjs"
export const run = async value =>
    lead(go(value));
function next() { api.other(); privateFn(); }
""",
        })
        self.assertEqual(self.edges(result), [
            ("app/run.js::run", "lib/utils.mjs::first", 4),
            ("app/run.js::run", "lib/utils.mjs::helper", 4),
            ("app/run.js::next", "lib/utils.mjs::helper", 5),
            ("lib/utils.mjs::helper", "lib/utils.mjs::first", 2),
        ])
        self.assertEqual(result["symbols"][0], dict(id="app/run.js::run", path="app/run.js",
                                                    name="run", start=3, end=4, kind="function"))
        self.assertEqual([row["name"] for row in result["unresolved"]], ["privateFn"])
        self.assertEqual(result["imports"], [
            dict(path="app/run.js", target="lib/utils.mjs", line=n) for n in (1, 2)])

    def test_javascript_lexical_shadowing_and_hoisting(self):
        result = self.collect({"app.js": """function fn() {}
function outer() {
    fn();
    { fn(); const fn = fallback; fn(); }
    try {} catch (fn) { fn(); }
    for (const fn of values) { fn(); }
    for (let fn of values) fn();
    fn();
    function nested() { fn(); function fn() {} }
    nested();
}
function arg(fn) { fn(); }
function destructured({source: fn}) { fn(); }
function hidden() { fn(); if (flag) { var fn = other; } }
function outside() { fn(); }
"""})
        self.assertEqual(self.edges(result), [
            ("app.js::outer", "app.js::fn", 3),
            ("app.js::outer", "app.js::fn", 8),
            ("app.js::outer.nested", "app.js::outer.nested.fn", 9),
            ("app.js::outer", "app.js::outer.nested", 10),
            ("app.js::outside", "app.js::fn", 15),
        ])
        self.assertEqual([row["line"] for row in result["unresolved"]], [4, 4, 5, 6, 7, 12, 13, 14])

    def test_javascript_import_and_method_names_do_not_leak(self):
        result = self.collect({
            "a.js": "export function work() {}",
            "b.js": """import {work as task} from './a.js';
function shadow(task) { task(); }
function local() { const task = () => {}; task(); }
class Widget { work() { task(); this.work(); } }
function other() { work(); }
""",
            "c.js": "function entry(){ work(); task(); }",
        })
        self.assertEqual(self.edges(result), [
            ("b.js::local", "b.js::local.task", 3), ("b.js::Widget.work", "a.js::work", 4)])
        self.assertEqual(next(row["kind"] for row in result["symbols"] if row["name"] == "Widget.work"),
                         "method")

    def test_javascript_opaque_text_and_indirect_calls(self):
        result = self.collect({"app.js": """function ping() {}
function run() {
  const obj = {function: "ping()", run() { ping(); }};
  const template = `ping() ${`ping() ${"ping()"}`}`;
  const pattern = /ping()[(]/g;
  const value = 'function bogus() { ping(); }';
  // ping();
  /* ping(); */
  consume((ping) => ping(), function(ping) { ping(); });
  obj.ping(); obj?.ping(); obj["ping"](); ping?.(); (ping)(); new ping();
  ping();
}
ping();
"""})
        self.assertEqual(self.edges(result), [("app.js::run", "app.js::ping", 11)])
        self.assertEqual([s["name"] for s in result["symbols"]], ["ping", "run"])
        self.assertEqual([row["line"] for row in result["unresolved"]], [9] + [10] * 6)

    def test_js_later_bindings_reassigned_exports_and_control_header_regexp(self):
        result = self.collect({
            "app.mjs": """import {fire} from './util.mjs';
function run() {
    fire();
    if (ready) /fire()/.test(value);
    deferred();
    const deferred = () => {};
    deferred();
}
function write() { [deferred] = items; deferred(); }
const deferred = () => {};
""",
            "util.mjs": "export function fire() {} function reset() { fire = replacement; }",
        })
        self.assertEqual(self.edges(result), [("app.mjs::run", "app.mjs::run.deferred", 7)])
        self.assertEqual([row["line"] for row in result["unresolved"]], [3, 4, 5, 9])

    def test_var_initializers_capture_block_bindings(self):
        result = self.collect({"app.js": """function run() {}
function entry() {
    if (ready) { const run = other; var callback = () => run(); }
    callback();
}"""})
        self.assertEqual(self.edges(result), [("app.js::entry", "app.js::entry.callback", 4)])

    def test_unsupported_reexports_and_immediate_invocations_do_not_create_targets(self):
        result = self.collect({
            "a.js": "export function run() {}",
            "b.js": "import {run} from './a.js'; export {run};",
            "c.js": """import {run} from './b.js';
const factory = function() { return other; }();
function start() { run(); factory(); }""",
        })
        self.assertEqual(result["calls"], [])

    def test_commonjs_named_alias_and_shadowed_require(self):
        result = self.collect({
            "util.cjs": "function compute() {} module.exports = {process: compute};",
            "entry.cjs": """const {process: execute} = require('./util.cjs');
function run() { execute(); }
function other(require) { const api = require('./util.cjs'); api.process(); }
""",
        })
        self.assertEqual(self.edges(result), [("entry.cjs::run", "util.cjs::compute", 2)])
        self.assertEqual(result["imports"], [dict(path="entry.cjs", target="util.cjs", line=1)])

    def test_commonjs_shadowed_export_object_and_destructuring_defaults(self):
        result = self.collect({
            "helpers.cjs": "const exports = {}; function send() {} exports.send = send;",
            "app.cjs": """const {send} = require("./helpers.cjs");
function run() { send(); }
function other() {}
function nested() { const {other = replacement} = require("./helpers.cjs"); other(); }
""",
        })
        self.assertEqual(result["calls"], [])

    def test_javascript_multiline_literals_and_named_callback_scope(self):
        result = self.collect({"app.js": """const title = () => `first
second`;
function run() {
    consume(async function nested() { title(); });
    nested();
    with (obj) { title(); }
}"""})
        self.assertEqual(result["calls"], [])
        self.assertEqual([(s["name"], s["start"], s["end"]) for s in result["symbols"]],
                         [("title", 1, 2), ("run", 3, 7)])

    def test_duplicate_definitions_are_omitted_and_calls_are_ambiguous(self):
        for path, keyword in (("app.js", "function"), ("lib.rs", "fn")):
            with self.subTest(path=path):
                result = self.collect({path: f"""{keyword} f() {{ g(); }}
{keyword} f() {{}}
{keyword} g() {{ f(); }}"""})
                self.assertEqual(result["calls"], [])
                self.assertEqual([s["name"] for s in result["symbols"]], ["g"])
                self.assertEqual([r["line"] for r in result["unresolved"]], [1, 2, 3])
                self.assertTrue(all(r["reason"].startswith("ambiguous") for r in result["unresolved"]))

    def test_ambiguous_module_missing_target_and_reassignment(self):
        result = self.collect({
            "item.js": "export function test() {}",
            "item.mjs": "export function test() {}",
            "app.js": """import {test} from "./item";
import {remote} from "dependency";
function f() {}
function g() { test(); remote(); f = replacement; f(); }
""",
        })
        self.assertEqual(result["calls"], [])
        self.assertEqual(result["imports"], [])
        self.assertEqual(result["unresolved"][0]["reason"], "ambiguous module")

    def test_failed_files_do_not_contribute_partial_symbols(self):
        result = scan({
            "ok.js": "function ok() { ok(); }",
            "bad.js": "function bogus() {} function broken( {",
            "bad.rs": 'fn hidden() {} /* missing end',
            "ignored.ts": "function ignored() { ignored() }",
        })
        self.assertEqual([row["path"] for row in result["failures"]], ["bad.js", "bad.rs"])
        self.assertEqual([row["name"] for row in result["symbols"]], ["ok"])
        self.assertEqual(self.edges(result), [("ok.js::ok", "ok.js::ok", 1)])

    def test_parse_failure_does_not_choose_another_extension_or_module(self):
        result = scan({
            "lib.rs": "mod service; fn main() { service::run(); }",
            "service.rs": "pub fn run(",
            "service/mod.rs": "pub fn run() {}",
            "service.js": "export function run() {}",
            "service.mjs": "export function run(",
            "app.js": "import {run} from './service'; function start() { run(); }",
        })
        self.assertEqual(result["calls"] + result["imports"], [])
        self.assertEqual(len(result["failures"]), 2)
        self.assertEqual(sum(row["reason"] == "ambiguous module" for row in result["unresolved"]), 2)


if __name__ == "__main__":
    unittest.main()
