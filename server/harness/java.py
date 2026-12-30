"""Builds the Java program (Main.java) that runs a candidate's code on a problem's examples.

The program logic is harness/java_runner.java (read its header). The file is:

    import java.util.*; import java.util.function.*; ... <their line 1>
    <their lines 2..n>
    <the node classes the spec uses, LeetCode's definitions, unless their code defines that class>
    <java_runner.java, its "__SPEC__" ... placeholders filled with Java string literals>

Their code is pasted in as it is, with three line-preserving changes: a `package` line is blanked, a top-level
`public class` loses `public` (only Main may be public in Main.java), and LeetCode's imports go in front of line 1.
So a compile error's or a crash's line number is the line they see in the editor.

stub() writes the starter code (Phase 5); with runnable=True its bodies return a default value, for the compile sweep.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from harness.code_text import without_comments
from harness.python import DEFAULT_SENTINEL
from harness.spec import functions_of, split_type

RUNNER = (Path(__file__).resolve().parent / "java_runner.java").read_text(encoding="utf-8")

# LeetCode's Java solutions can use these without importing them.
IMPORTS = "import java.util.*; import java.util.function.*; import java.util.stream.*; import java.math.*; "

# LeetCode's node classes, by the spec type that needs them (the class name, its definition).
NODE_CLASSES = {
    "ListNode": ("ListNode", """class ListNode {
    int val;
    ListNode next;
    ListNode() {}
    ListNode(int val) { this.val = val; }
    ListNode(int val, ListNode next) { this.val = val; this.next = next; }
}"""),
    "TreeNode": ("TreeNode", """class TreeNode {
    int val;
    TreeNode left;
    TreeNode right;
    TreeNode() {}
    TreeNode(int val) { this.val = val; }
    TreeNode(int val, TreeNode left, TreeNode right) { this.val = val; this.left = left; this.right = right; }
}"""),
    "GraphNode": ("Node", """class Node {
    public int val;
    public List<Node> neighbors;
    public Node() { val = 0; neighbors = new ArrayList<Node>(); }
    public Node(int _val) { val = _val; neighbors = new ArrayList<Node>(); }
    public Node(int _val, ArrayList<Node> _neighbors) { val = _val; neighbors = _neighbors; }
}"""),
    "RandomNode": ("Node", """class Node {
    int val;
    Node next;
    Node random;
    public Node(int val) { this.val = val; this.next = null; this.random = null; }
}"""),
    "QuadNode": ("Node", """class Node {
    public boolean val;
    public boolean isLeaf;
    public Node topLeft;
    public Node topRight;
    public Node bottomLeft;
    public Node bottomRight;
    public Node() { this.val = false; this.isLeaf = false; }
    public Node(boolean val, boolean isLeaf) { this.val = val; this.isLeaf = isLeaf; }
    public Node(boolean val, boolean isLeaf, Node topLeft, Node topRight, Node bottomLeft, Node bottomRight) {
        this.val = val; this.isLeaf = isLeaf; this.topLeft = topLeft; this.topRight = topRight;
        this.bottomLeft = bottomLeft; this.bottomRight = bottomRight;
    }
}"""),
    "MountainArray": ("MountainArray", """class MountainArray {
    private final int[] values;
    private int gets = 0;
    MountainArray(int[] values) { this.values = values; }
    public int get(int index) {
        if (++gets > 100) throw new Main.HarnessError("more than 100 calls to get");
        return values[index];
    }
    public int length() { return values.length; }
}"""),
}
NODE_CLASSES["ListNode[]"] = NODE_CLASSES["ListNode"]

# Guess Number's API: LeetCode's Solution extends GuessGame and calls guess(num). The runner sets the statics per
# example; more than bitLength(n) + 1 calls (what binary search needs) is an error, as in every harness.
GUESS_GAME = """class GuessGame {
    static long pick, n, calls, limit;
    public int guess(int num) {
        if (++calls > limit) throw new Main.HarnessError("more than " + limit + " calls to guess for n = " + n + ": not O(log n)");
        return pick < num ? -1 : (pick > num ? 1 : 0);
    }
}"""


def java_literal(text: str) -> str:
    """A Java string literal holding `text`. Non-ASCII goes in as \\u escapes of its UTF-16 units, and newlines as
    \\n (a \\u000a would end the line before the compiler reads the string).

        java_literal('say "hi"\\n') -> '"say \\\\"hi\\\\"\\\\n"'
    """
    out = ['"']
    for char in text:
        code = ord(char)
        if code > 0xFFFF:
            # two UTF-16 units (a surrogate pair), as a Java string holds it
            code -= 0x10000
            out.append(f"\\u{0xD800 + (code >> 10):04x}\\u{0xDC00 + (code & 0x3FF):04x}")
        elif char in ('"', "\\"):
            out.append("\\" + char)
        elif char == "\n":
            out.append("\\n")
        elif char == "\r":
            out.append("\\r")
        elif char == "\t":
            out.append("\\t")
        elif code < 0x20 or code > 0x7E:
            out.append(f"\\u{code:04x}")
        else:
            out.append(char)
    out.append('"')
    return "".join(out)


def defines(code: str, name: str) -> bool:
    """Their code declares a type named `name` (outside a comment).

        defines("class ListNode {", "ListNode") -> True;  defines("/* public class ListNode { */", "ListNode") -> False
    """
    pattern = rf"\b(?:class|interface|enum|record)\s+{re.escape(name)}\b"
    return re.search(pattern, without_comments(code)) is not None


def declared_classes(code: str) -> list[str]:
    """Every type name their code declares (a text scan, so nested ones too; the runner skips any it can't load)."""
    names = []
    for name in re.findall(r"\b(?:class|interface|enum|record)\s+([A-Za-z_$][\w$]*)", without_comments(code)):
        if name not in names:
            names.append(name)
    return names


def prepare(candidate_code: str) -> str:
    """Their code, ready to paste at the top of Main.java, with every line where it was.

        prepare("package x;\\npublic class Solution {}") -> 'import java.util.*; ... \\nclass Solution {}'
    """
    code = re.sub(r"(?m)^[ \t]*package\s+[\w.]+\s*;", "", candidate_code)
    code = re.sub(r"(?m)^public\s+((?:(?:final|abstract|static)\s+)*(?:class|interface|enum|record)\s)", r"\1", code)
    return IMPORTS + code


def build(spec: dict, example_inputs: list[dict], candidate_code: str, sentinel: str = DEFAULT_SENTINEL) -> str:
    """The whole Main.java, ready for code_runner.run_program("java", ...) or a local javac.

        build({"kind": "function", "name": "countWays", ...}, [{"n": 2}], "class Solution { ... }")
        -> 'import java.util.*; ... class Solution { ... }\\n\\npublic class Main { ... }\\n'
    """
    # 1. the node classes the spec uses (one Node at most: a problem uses one kind)
    classes = []
    for function in functions_of(spec):
        for type_name in [param["type"] for param in function["params"]] + [function["returns"]]:
            if type_name in NODE_CLASSES:
                name, definition = NODE_CLASSES[type_name]
                if definition not in classes and not defines(candidate_code, name):
                    classes.append(definition)
    if spec.get("guess_from") and not defines(candidate_code, "GuessGame"):
        classes.append(GUESS_GAME)

    # 2. the runner, with the data filled in
    runner = (RUNNER
              .replace('"__SPEC__"', java_literal(json.dumps(spec)))
              .replace('"__INPUTS__"', java_literal(json.dumps(example_inputs)))
              .replace('"__SENTINEL__"', java_literal(sentinel))
              .replace('"__CANDIDATE_CLASSES__"', java_literal(",".join(declared_classes(candidate_code))))
              .replace('"__CANDIDATE_LINES__"', f'"{len(candidate_code.splitlines()) or 1}"'))
    return prepare(candidate_code) + "\n\n" + "\n\n".join(classes) + "\n\n" + runner


# --- starter code -------------------------------------------------------------------------------------------------

def java_type(type_name: str) -> str:
    """A spec type as LeetCode's Java type: arrays for params, as LeetCode's own signatures mostly use.

        java_type("int[][]") -> "int[][]";  java_type("string[]") -> "String[]";  java_type("GraphNode") -> "Node"
    """
    if type_name in ("GraphNode", "RandomNode", "QuadNode"):
        return "Node"
    if type_name in ("ListNode", "TreeNode", "MountainArray", "void", "ListNode[]"):
        return type_name
    if type_name == "string[][]":
        return "List<List<String>>"   # LeetCode's own type for pairs of names (accounts, equations, tickets)
    scalar, depth = split_type(type_name)
    base = {"int": "int", "long": "long", "double": "double", "bool": "boolean", "string": "String",
            "char": "char"}[scalar]
    return base + "[]" * depth


def java_return_type(type_name: str) -> str:
    """A spec return type as LeetCode's Java return type: lists of strings and nested lists come back as List
    (List<String>, List<List<Integer>>), plain number arrays as arrays.

        java_return_type("int[][]") -> "List<List<Integer>>";  java_return_type("int[]") -> "int[]"
    """
    scalar, depth = split_type(type_name)
    if depth == 0 or type_name == "ListNode[]":
        return java_type(type_name)
    boxed = {"int": "Integer", "long": "Long", "double": "Double", "bool": "Boolean", "string": "String",
             "char": "Character"}[scalar]
    if depth == 1 and scalar in ("int", "long", "double", "bool", "char"):
        return java_type(type_name)
    if depth == 2 and scalar == "char":
        return "char[][]"
    return "List<" * depth + boxed + ">" * depth


def default_value(java_return: str) -> str:
    """What a runnable stub returns for a Java return type."""
    defaults = {"int": "0", "long": "0", "double": "0.0", "boolean": "false", "char": "'a'", "String": '""',
                "void": ""}
    if java_return in defaults:
        return defaults[java_return]
    if java_return.startswith("List<"):
        return "new ArrayList<>()"
    if java_return.endswith("[]"):
        return f"new {java_return[:-2]}[0]" if not java_return.endswith("[][]") else f"new {java_return[:-4]}[0][]"
    return "null"


def _params(function: dict) -> str:
    return ", ".join(f"{java_type(param['type'])} {param['name']}" for param in function["params"])


def _method(function: dict, runnable: bool, indent: str) -> str:
    returns = java_return_type(function["returns"])
    value = default_value(returns)
    body = f"{indent}    return {value};\n" if runnable and returns != "void" else f"{indent}    \n"
    return f"{indent}public {returns} {function['name']}({_params(function)}) {{\n{body}{indent}}}\n"


def stub(spec: dict, runnable: bool = False) -> str:
    """The starter code for a problem, LeetCode's shape: class Solution (extends GuessGame for Guess Number), class
    Codec, or the design class.

        stub({"kind": "function", "name": "countWays", "params": [{"name": "n", "type": "int"}], "returns": "int"})
        -> 'class Solution {\\n    public int countWays(int n) {\\n        \\n    }\\n}\\n'
    """
    if spec["kind"] == "function":
        extends = " extends GuessGame" if spec.get("guess_from") else ""
        return f"class Solution{extends} {{\n{_method(spec, runnable, '    ')}}}\n"
    if spec["kind"] == "codec":
        return (f"class Codec {{\n{_method(spec['encode'], runnable, '    ')}\n"
                f"{_method(spec['decode'], runnable, '    ')}}}\n")
    constructor = ", ".join(f"{java_type(param['type'])} {param['name']}" for param in spec["constructor"])
    parts = [f"class {spec['name']} {{\n    public {spec['name']}({constructor}) {{\n        \n    }}\n"]
    for method in spec["methods"]:
        parts.append("\n" + _method(method, runnable, "    "))
    return "".join(parts) + "}\n"
