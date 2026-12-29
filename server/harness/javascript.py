"""Builds the JavaScript and TypeScript programs that run a candidate's code on a problem's examples.

The program logic is harness/javascript_runner.js (read its header). This module wraps it:

    JavaScript (script.js):
        const __harness = <javascript_runner.js>;
        __harness.main(<spec>, <inputs>, <sentinel>, {mode: "js", candidate: "<their code, as a string>"});

    TypeScript (script.ts, compiled by tsc first):
        // @ts-nocheck
        <their code, as it is>                      line 2 on, so a tsc error's line is theirs + 1
        const __harness = <javascript_runner.js>;
        const ListNode = __harness.ListNode;         the node names their code uses, unless they define their own
        const MinPriorityQueue = __harness.MinPriorityQueue;     LeetCode's heaps too (and PriorityQueue, Max...)
        __harness.main(..., {mode: "ts", candidate: "...", lookup: function (name) { return eval(name); }, ...});

Data goes in as JSON, which is a JavaScript literal, so no text of theirs can end a string early and become code (in
the TypeScript program their code is code on purpose: tsc has to compile it).

stub() writes the starter code the editor shows (Phase 5), and with runnable=True a version whose bodies return a
default value, which the compile sweep (authoring/check_harnesses.py) runs for every problem.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from harness.code_text import without_comments
from harness.python import DEFAULT_SENTINEL
from harness.spec import functions_of, split_type

RUNNER = (Path(__file__).resolve().parent / "javascript_runner.js").read_text(encoding="utf-8")

# spec node type -> the names the candidate's code uses for it (javascript_runner.js NODE_CLASSES), and the
# __harness property holding our class
NODE_NAMES = {
    "ListNode": (["ListNode"], "ListNode"), "ListNode[]": (["ListNode"], "ListNode"),
    "TreeNode": (["TreeNode"], "TreeNode"), "RandomNode": (["Node", "_Node"], "RandomNode"),
    "GraphNode": (["Node", "_Node"], "GraphNode"), "QuadNode": (["Node", "_Node"], "QuadNode"),
    "MountainArray": (["MountainArray"], "MountainArray"),
}
QUEUE_NAMES = ["PriorityQueue", "MinPriorityQueue", "MaxPriorityQueue"]


def defines(code: str, name: str) -> bool:
    """The candidate declares `name` as a value at the top level (an interface or type alias doesn't count: it can
    share a name with a value).

        defines("class ListNode {\\n}", "ListNode") -> True;  defines("interface ListNode {}", "ListNode") -> False
    """
    pattern = rf"^\s*(?:export\s+)?(?:declare\s+)?(?:abstract\s+)?(?:class|function|const|let|var)\s+{re.escape(name)}\b"
    return re.search(pattern, without_comments(code), re.MULTILINE) is not None


def _top_level_names(spec: dict, code: str) -> list[str]:
    """The TypeScript program's alias lines: our node classes, heaps (and guess) under the names their code uses."""
    lines = []
    wanted = {}
    for function in functions_of(spec):
        for type_name in [param["type"] for param in function["params"]] + [function["returns"]]:
            if type_name in NODE_NAMES:
                names, ours = NODE_NAMES[type_name]
                for name in names:
                    wanted[name] = ours
    for name, ours in wanted.items():
        if not defines(code, name):
            lines.append(f"const {name} = __harness.{ours};")
    # LeetCode's built-in heaps, on every problem (javascript_runner.js makePriorityQueue)
    for name in QUEUE_NAMES:
        if not defines(code, name):
            lines.append(f"const {name} = __harness.{name};")
    if spec.get("guess_from") and not defines(code, "guess"):
        lines.append("function guess(num) { return __harness.guess(num); }")
    return lines


def build(spec: dict, example_inputs: list[dict], candidate_code: str, sentinel: str = DEFAULT_SENTINEL,
          typescript: bool = False) -> str:
    """The whole program (script.js, or script.ts for tsc), ready for code_runner.run_program.

        build({"kind": "function", "name": "countWays", ...}, [{"n": 2}], "var countWays = (n) => n;")
        -> 'const __harness = (function () {...})();\\n__harness.main({...}, [{"n": 2}], "@@harness@@", ...);\\n'
    """
    data = f"{json.dumps(spec)}, {json.dumps(example_inputs)}, {json.dumps(sentinel)}"
    if not typescript:
        options = f'{{mode: "js", candidate: {json.dumps(candidate_code)}}}'
        return f"const __harness = {RUNNER};\n__harness.main({data}, {options});\n"
    options = (f'{{mode: "ts", candidate: {json.dumps(candidate_code)}, file: __filename, '
               f"lookup: function (name) {{ return eval(name); }}}}")
    aliases = "\n".join(_top_level_names(spec, candidate_code))
    return (f"// @ts-nocheck\n{candidate_code}\n;\nconst __harness = {RUNNER};\n{aliases}\n"
            f"__harness.main({data}, {options});\n")


# --- starter code -------------------------------------------------------------------------------------------------

def ts_type(type_name: str) -> str:
    """A spec type as TypeScript.

        ts_type("int[][]") -> "number[][]";  ts_type("TreeNode") -> "TreeNode | null"
    """
    if type_name in ("ListNode", "TreeNode"):
        return f"{type_name} | null"
    if type_name == "ListNode[]":
        return "Array<ListNode | null>"
    if type_name in ("GraphNode", "RandomNode", "QuadNode"):
        return "_Node | null"
    if type_name in ("MountainArray", "void"):
        return type_name
    scalar, depth = split_type(type_name)
    base = {"int": "number", "long": "number", "double": "number", "bool": "boolean", "string": "string",
            "char": "string"}[scalar]
    return base + "[]" * depth


def _js_doc_type(type_name: str) -> str:
    """A spec type for a JSDoc comment, LeetCode's style: {number[]}, {ListNode}, {_Node}."""
    if type_name in ("GraphNode", "RandomNode", "QuadNode"):
        return "_Node"
    if type_name == "ListNode[]":
        return "ListNode[]"
    if type_name in ("ListNode", "TreeNode", "MountainArray", "void"):
        return type_name
    return ts_type(type_name)


def default_value(type_name: str) -> str:
    """What a runnable stub returns: the empty value of the type."""
    if type_name == "void":
        return ""
    if type_name.endswith("[]"):
        return "[]"
    scalar, _ = split_type(type_name)
    defaults = {"int": "0", "long": "0", "double": "0", "bool": "false", "string": '""', "char": '"a"'}
    return defaults.get(scalar, "null")


def _body(function: dict, runnable: bool, indent: str) -> str:
    if not runnable or function["returns"] == "void":
        return f"{indent}\n"
    return f"{indent}return {default_value(function['returns'])};\n"


def _ts_params(function: dict) -> str:
    return ", ".join(f"{param['name']}: {ts_type(param['type'])}" for param in function["params"])


def _js_params(function: dict) -> str:
    return ", ".join(param["name"] for param in function["params"])


def _js_doc(function: dict, indent: str = "") -> str:
    lines = [f"{indent}/**"]
    lines += [f"{indent} * @param {{{_js_doc_type(param['type'])}}} {param['name']}" for param in function["params"]]
    lines.append(f"{indent} * @return {{{_js_doc_type(function['returns'])}}}")
    lines.append(f"{indent} */")
    return "\n".join(lines) + "\n"


def stub(spec: dict, typescript: bool = False, runnable: bool = False) -> str:
    """The starter code for a problem, LeetCode's shape: `var name = function(...)` in JavaScript, a typed
    `function` in TypeScript, a class for a class problem.

        stub({"kind": "function", "name": "countWays", "params": [{"name": "n", "type": "int"}], "returns": "int"},
             typescript=True)
        -> 'function countWays(n: number): number {\\n    \\n};\\n'
    """
    def function_text(function: dict) -> str:
        if typescript:
            return (f"function {function['name']}({_ts_params(function)}): {ts_type(function['returns'])} {{\n"
                    f"{_body(function, runnable, '    ')}}};\n")
        return (f"{_js_doc(function)}var {function['name']} = function({_js_params(function)}) {{\n"
                f"{_body(function, runnable, '    ')}}};\n")

    if spec["kind"] == "function":
        return function_text(spec)
    if spec["kind"] == "codec":
        return function_text(spec["encode"]) + "\n" + function_text(spec["decode"])
    # a class: constructor, then each method
    constructor = {"params": spec["constructor"]}
    lines = [f"class {spec['name']} {{"]
    if typescript:
        lines.append(f"    constructor({_ts_params(constructor)}) {{\n        \n    }}")
    else:
        lines.append(f"    constructor({_js_params(constructor)}) {{\n        \n    }}")
    for method in spec["methods"]:
        lines.append("")
        if typescript:
            lines.append(f"    {method['name']}({_ts_params(method)}): {ts_type(method['returns'])} {{")
        else:
            lines.append(_js_doc(method, "    ").rstrip("\n"))
            lines.append(f"    {method['name']}({_js_params(method)}) {{")
        lines.append(_body(method, runnable, "        ").rstrip("\n"))
        lines.append("    }")
    lines.append("}")
    return "\n".join(lines) + "\n"
