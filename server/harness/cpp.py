"""Builds the C++ program (main.cpp) that runs a candidate's code on a problem's examples.

The program logic is harness/cpp_runner.cpp (read its header). The file is:

    #include <bits/stdc++.h> ... using namespace std;
    <the prelude: HarnessError, the node classes the spec uses (#define HX_LIST_NODE ...), MountainArray, guess()>
    #line 1 "solution.cpp"
    <their code, as it is>
    #line 1 "harness.cpp"
    <the data as raw strings>
    <cpp_runner.cpp>
    <hx_run_example, generated per problem: it names their class and methods, which C++ can only do in code>

C++ can't look a name up at run time, so the entry point must be LeetCode's: `class Solution` with the method's
exact name, `class Codec` (or Solution) for a codec, the design class by its name. A missing one is a compile error
naming their file, which is what LeetCode does too. stub() writes exactly those shapes (Phase 5 shows them).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from harness.code_text import without_comments
from harness.python import DEFAULT_SENTINEL
from harness.spec import functions_of, split_type

RUNNER = (Path(__file__).resolve().parent / "cpp_runner.cpp").read_text(encoding="utf-8")

HEADER = """#include <bits/stdc++.h>
#include <cxxabi.h>
using namespace std;

namespace hx {
// A problem the harness reports in its own words (a cycle, too many calls, ...).
struct HarnessError : std::runtime_error {
    using std::runtime_error::runtime_error;
};
// Guess Number's state, set per example (hx::set_guess).
inline long long guess_pick = 0, guess_n = 0, guess_calls = 0, guess_limit = 0;
}  // namespace hx

// Declared here so a codec can be either: the harness picks whichever of the two their code defines.
class Solution;
class Codec;
"""

# LeetCode's node classes, by the spec type that needs them: (the class name, the macro the runner's code for that
# type is under, the definition).
NODE_CLASSES = {
    "ListNode": ("ListNode", "HX_LIST_NODE", """struct ListNode {
    int val;
    ListNode *next;
    ListNode() : val(0), next(nullptr) {}
    ListNode(int x) : val(x), next(nullptr) {}
    ListNode(int x, ListNode *next) : val(x), next(next) {}
};"""),
    "TreeNode": ("TreeNode", "HX_TREE_NODE", """struct TreeNode {
    int val;
    TreeNode *left;
    TreeNode *right;
    TreeNode() : val(0), left(nullptr), right(nullptr) {}
    TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}
    TreeNode(int x, TreeNode *left, TreeNode *right) : val(x), left(left), right(right) {}
};"""),
    "GraphNode": ("Node", "HX_GRAPH_NODE", """class Node {
public:
    int val;
    vector<Node*> neighbors;
    Node() { val = 0; neighbors = vector<Node*>(); }
    Node(int _val) { val = _val; neighbors = vector<Node*>(); }
    Node(int _val, vector<Node*> _neighbors) { val = _val; neighbors = _neighbors; }
};"""),
    "RandomNode": ("Node", "HX_RANDOM_NODE", """class Node {
public:
    int val;
    Node* next;
    Node* random;
    Node(int _val) { val = _val; next = NULL; random = NULL; }
};"""),
    "QuadNode": ("Node", "HX_QUAD_NODE", """class Node {
public:
    bool val;
    bool isLeaf;
    Node* topLeft;
    Node* topRight;
    Node* bottomLeft;
    Node* bottomRight;
    Node() { val = false; isLeaf = false; topLeft = NULL; topRight = NULL; bottomLeft = NULL; bottomRight = NULL; }
    Node(bool _val, bool _isLeaf) {
        val = _val; isLeaf = _isLeaf; topLeft = NULL; topRight = NULL; bottomLeft = NULL; bottomRight = NULL;
    }
    Node(bool _val, bool _isLeaf, Node* _topLeft, Node* _topRight, Node* _bottomLeft, Node* _bottomRight) {
        val = _val; isLeaf = _isLeaf; topLeft = _topLeft; topRight = _topRight;
        bottomLeft = _bottomLeft; bottomRight = _bottomRight;
    }
};"""),
    "MountainArray": ("MountainArray", "HX_MOUNTAIN_ARRAY", """class MountainArray {
public:
    MountainArray(vector<int> values) : values_(std::move(values)) {}
    int get(int index) {
        if (++gets_ > 100) throw hx::HarnessError("more than 100 calls to get");
        return values_.at(index);
    }
    int length() { return (int) values_.size(); }
private:
    vector<int> values_;
    int gets_ = 0;
};"""),
}
NODE_CLASSES["ListNode[]"] = NODE_CLASSES["ListNode"]

# Guess Number's API, as LeetCode declares it. More than bitLength(n) + 1 calls is an error, as in every harness.
GUESS = """int guess(int num) {
    if (++hx::guess_calls > hx::guess_limit) {
        throw hx::HarnessError("more than " + to_string(hx::guess_limit) + " calls to guess for n = " +
                               to_string(hx::guess_n) + ": not O(log n)");
    }
    return hx::guess_pick < num ? -1 : (hx::guess_pick > num ? 1 : 0);
}"""


def defines(code: str, name: str) -> bool:
    """Their code defines a class or struct named `name`, outside a comment (LeetCode's template has the node
    classes in one) and with a body (a declaration doesn't count).

        defines("struct ListNode {\\n", "ListNode") -> True;  defines("class Solution;", "Solution") -> False
    """
    pattern = rf"\b(?:class|struct)\s+{re.escape(name)}\b[^;{{]*\{{"
    return re.search(pattern, without_comments(code)) is not None


def raw_string(text: str) -> str:
    """A C++ raw string literal holding `text` (our JSON: it never contains the delimiter)."""
    assert ')HXRAW"' not in text
    return f'R"HXRAW({text})HXRAW"'


def cpp_type(type_name: str) -> str:
    """A spec type as LeetCode's C++ type (by value).

        cpp_type("int[][]") -> "vector<vector<int>>";  cpp_type("TreeNode") -> "TreeNode*"
    """
    if type_name in ("ListNode", "TreeNode"):
        return f"{type_name}*"
    if type_name == "ListNode[]":
        return "vector<ListNode*>"
    if type_name in ("GraphNode", "RandomNode", "QuadNode"):
        return "Node*"
    if type_name in ("MountainArray", "void"):
        return type_name
    scalar, depth = split_type(type_name)
    base = {"int": "int", "long": "long long", "double": "double", "bool": "bool", "string": "string",
            "char": "char"}[scalar]
    for _ in range(depth):
        base = f"vector<{base}>"
    return base


def _generated(spec: dict) -> str:
    """hx_run_example for this problem: the code that names their class and methods."""
    if spec["kind"] == "function":
        return f"""std::string hx_run_example(const hx::Value& spec, const hx::Value& example) {{
    Solution solution;
    return hx::run_function(solution, &Solution::{spec['name']}, spec, example);
}}
"""
    if spec["kind"] == "codec":
        encode, decode = spec["encode"]["name"], spec["decode"]["name"]
        return f"""template <class T, class = void>
struct hx_has_codec : std::false_type {{}};
template <class T>
struct hx_has_codec<T, std::void_t<decltype(&T::{encode}), decltype(&T::{decode})>> : std::true_type {{}};
using HxCodec = std::conditional_t<hx_has_codec<Codec>::value, Codec, Solution>;

std::string hx_run_example(const hx::Value& spec, const hx::Value& example) {{
    HxCodec codec;
    return hx::run_codec(codec, &HxCodec::{encode}, &HxCodec::{decode}, spec, example);
}}
"""
    # a class problem: the constructor's arguments by the spec's types, then one branch per method
    name = spec["name"]
    constructor_args = "\n".join(
        f"            auto a{i} = hx::From<{cpp_type(param['type'])}>::get(values[{i}]);"
        for i, param in enumerate(spec["constructor"]))
    passed = ", ".join(f"a{i}" for i in range(len(spec["constructor"])))
    branches = "".join(
        f"""        }} else if (name == {json.dumps(method['name'])}) {{
            result = hx::call_method(*object, &{name}::{method['name']}, values, {json.dumps(method['name'])}, {json.dumps(method['returns'])});
""" for method in spec["methods"])
    return f"""std::string hx_run_example(const hx::Value& spec, const hx::Value& example) {{
    const hx::Value& operations = example["operations"];
    const hx::Value& arguments = example["arguments"];
    std::unique_ptr<{name}> object;
    std::string out = "[";
    for (size_t i = 0; i < operations.size(); i++) {{
        hx::current_call = i + 1;
        const std::string& name = operations[i].str;
        const hx::Value& values = arguments[i];
        std::string result;
        if (i == 0) {{
{constructor_args}
            object.reset(new {name}({passed}));
            result = "null";
{branches}        }} else {{
            throw hx::HarnessError("{name} has no method " + name);
        }}
        out += (i ? ", " : "") + result;
    }}
    hx::current_call = 0;
    return out + "]";
}}
"""


def build(spec: dict, example_inputs: list[dict], candidate_code: str, sentinel: str = DEFAULT_SENTINEL) -> str:
    """The whole main.cpp, ready for code_runner.run_program("cpp", ...).

        build({"kind": "function", "name": "countWays", ...}, [{"n": 2}], "class Solution { ... };")
        -> '#include <bits/stdc++.h>\\n...#line 1 "solution.cpp"\\nclass Solution { ... };\\n#line 1 "harness.cpp"...'
    """
    # 1. the prelude: the node classes the spec uses (theirs, if they wrote one), and guess()
    macros, classes = [], []
    for function in functions_of(spec):
        for type_name in [param["type"] for param in function["params"]] + [function["returns"]]:
            if type_name in NODE_CLASSES:
                class_name, macro, definition = NODE_CLASSES[type_name]
                if f"#define {macro}" not in macros:
                    macros.append(f"#define {macro}")
                    if not defines(candidate_code, class_name):
                        classes.append(definition)
    if spec.get("guess_from"):
        classes.append(GUESS)
    prelude = HEADER + "\n".join(macros) + "\n\n" + "\n\n".join(classes) + "\n"

    # 2. their code at line 1 of "solution.cpp", then the harness
    data = (f"static const std::string HX_SPEC = {raw_string(json.dumps(spec))};\n"
            f"static const std::string HX_INPUTS = {raw_string(json.dumps(example_inputs))};\n"
            f"static const std::string HX_SENTINEL = {raw_string(sentinel)};\n")
    return (f'{prelude}\n#line 1 "solution.cpp"\n{candidate_code}\n#line 1 "harness.cpp"\n{data}\n{RUNNER}\n'
            f"{_generated(spec)}")


# --- starter code -------------------------------------------------------------------------------------------------

def _param(param: dict) -> str:
    """A parameter, LeetCode's way: containers and MountainArray by reference, the rest by value."""
    type_text = cpp_type(param["type"])
    by_reference = type_text.startswith("vector<") or type_text == "MountainArray"
    return f"{type_text}{'&' if by_reference else ''} {param['name']}"


def _method(function: dict, runnable: bool) -> str:
    params = ", ".join(_param(param) for param in function["params"])
    body = "        return {};\n" if runnable and function["returns"] != "void" else "        \n"
    return f"    {cpp_type(function['returns'])} {function['name']}({params}) {{\n{body}    }}\n"


def stub(spec: dict, runnable: bool = False) -> str:
    """The starter code for a problem, LeetCode's shape.

        stub({"kind": "function", "name": "countWays", "params": [{"name": "n", "type": "int"}], "returns": "int"})
        -> 'class Solution {\\npublic:\\n    int countWays(int n) {\\n        \\n    }\\n};\\n'
    """
    if spec["kind"] == "function":
        return f"class Solution {{\npublic:\n{_method(spec, runnable)}}};\n"
    if spec["kind"] == "codec":
        return f"class Codec {{\npublic:\n{_method(spec['encode'], runnable)}\n{_method(spec['decode'], runnable)}}};\n"
    constructor = ", ".join(_param(param) for param in spec["constructor"])
    parts = [f"class {spec['name']} {{\npublic:\n    {spec['name']}({constructor}) {{\n        \n    }}\n"]
    for method in spec["methods"]:
        parts.append("\n" + _method(method, runnable))
    return "".join(parts) + "};\n"
