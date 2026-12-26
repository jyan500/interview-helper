"""The typed HARNESS SPEC of a bank problem: what the candidate's code is called with, and how its answer is read.

WHY TYPES. A problem's `signature` is prose ("head node of a linked list") and its examples are keyword JSON. That's
enough for a person, but running a candidate's code in Java or C++ needs real types (`int[]`, `ListNode`), and in any
language a linked list or tree in an example has to become real nodes first. The spec says how, once, in a form every
language's harness generator (harness/python.py, ...) reads.

A spec lives in each authoring/problems/<slug>.json under "harness". Three kinds:

    {"kind": "function", "name": "countWays", "params": [{"name": "n", "type": "int"}], "returns": "int"}

    {"kind": "class", "name": "LRUCache", "constructor": [{"name": "capacity", "type": "int"}],
     "methods": [{"name": "get", "params": [{"name": "key", "type": "int"}], "returns": "int"},
                 {"name": "put", "params": [...], "returns": "void"}]}
        the example input is {"operations": [...], "arguments": [...]}, and the result lists every call's return
        value, null for the constructor and for void methods

    {"kind": "codec", "encode": {<function>}, "decode": {<function>}}
        the answer is decode(encode(input)): serialize/deserialize, encode/decode

A param is {"name", "type"} plus optional:
    "from"         the example key it's built from, when it differs from the name (clone-graph's node <- adjacency)
    "cycle_from"   ListNode only: the example key giving the index the tail links back to (-1: none)

A function may also have:
    "guess_from"   the example key holding the hidden number; the harness provides guess(num) -> -1 / 1 / 0
    "in_place"     the param it edits in place, with "returns": "int": the answer is [k, that param's first k values]

Calls are POSITIONAL, in "params" order. Candidates rename params (interview 263 wrote `digit` for `digits`), so a
keyword call would break correct code.

THE TYPES (value_problem below checks an example value against one):
    int, long, double, bool, string, char       a scalar (char: a one-character string)
    <scalar>[] and <scalar>[][]                  a list, a list of lists
    ListNode, ListNode[]                         a singly linked list, written as its values head to tail
    TreeNode                                     a binary tree in level order, null for a missing child
    RandomNode                                   a list with random links: [value, random index or null] pairs
    GraphNode                                    an undirected graph as an adjacency list; node i + 1's neighbors
                                                 at position i, the given node is node 1
    MountainArray                                a list read only through get(index) and length()
    QuadNode                                     a quad tree: 0, 1, or a list of four quad trees (TL, TR, BL, BR)
    void                                         no return value (class methods)
"""
from __future__ import annotations

SCALARS = {"int", "long", "double", "bool", "string", "char"}
NODE_TYPES = {"ListNode", "ListNode[]", "TreeNode", "RandomNode", "GraphNode", "MountainArray", "QuadNode"}
INT_MIN, INT_MAX = -2**31, 2**31 - 1
LONG_MIN, LONG_MAX = -2**63, 2**63 - 1


def split_type(type_name: str) -> tuple[str, int]:
    """A list type's element scalar and depth.

        "int[][]" -> ("int", 2);  "string" -> ("string", 0)
    """
    depth = 0
    while type_name.endswith("[]"):
        type_name = type_name[:-2]
        depth += 1
    return type_name, depth


def is_known_type(type_name: str) -> bool:
    if type_name in NODE_TYPES or type_name == "void":
        return True
    scalar, depth = split_type(type_name)
    return scalar in SCALARS and depth <= 2


def _scalar_problem(value, scalar: str) -> str:
    """Why `value` isn't a `scalar`, or ""."""
    if scalar in ("int", "long"):
        # bool is an int subclass in Python, so it's excluded explicitly
        if not isinstance(value, int) or isinstance(value, bool):
            return f"{value!r} is not an integer"
        low, high = (INT_MIN, INT_MAX) if scalar == "int" else (LONG_MIN, LONG_MAX)
        if not low <= value <= high:
            return f"{value} doesn't fit in {scalar}" + (" (use long)" if scalar == "int" else "")
        return ""
    if scalar == "double":
        is_number = isinstance(value, (int, float)) and not isinstance(value, bool)
        return "" if is_number else f"{value!r} is not a number"
    if scalar == "bool":
        return "" if isinstance(value, bool) else f"{value!r} is not a boolean"
    if scalar == "string":
        return "" if isinstance(value, str) else f"{value!r} is not a string"
    if scalar == "char":
        return "" if isinstance(value, str) and len(value) == 1 else f"{value!r} is not one character"
    return f"unknown scalar {scalar}"


def _list_problem(value, element_check) -> str:
    if not isinstance(value, list):
        return f"{value!r} is not a list"
    for item in value:
        why = element_check(item)
        if why:
            return why
    return ""


def _quad_problem(value) -> str:
    if value in (0, 1) and not isinstance(value, bool):
        return ""
    if isinstance(value, list) and len(value) == 4:
        return _list_problem(value, _quad_problem)
    return f"{value!r} is not a quad tree (0, 1, or a list of four)"


def value_problem(value, type_name: str) -> str:
    """Why an example value doesn't fit `type_name`, or "" when it does. Node types are checked in their
    EXAMPLE format (a linked list as its values, ...).

        value_problem([1, 2], "int[]") -> "";  value_problem(3000000000, "int") -> "3000000000 doesn't fit in int (use long)"
        value_problem([3, None, 4], "TreeNode") -> ""
    """
    def int_or_null(item):
        return "" if item is None else _scalar_problem(item, "int")

    if type_name == "void":
        return "" if value is None else f"{value!r} returned where nothing should be"
    if type_name in ("ListNode", "MountainArray"):
        return _list_problem(value, lambda item: _scalar_problem(item, "int"))
    if type_name == "ListNode[]":
        return _list_problem(value, lambda item: value_problem(item, "ListNode"))
    if type_name == "TreeNode":
        return _list_problem(value, int_or_null)
    if type_name == "RandomNode":
        def pair_problem(item):
            if not isinstance(item, list) or len(item) != 2:
                return f"{item!r} is not a [value, random index] pair"
            return _scalar_problem(item[0], "int") or int_or_null(item[1])
        return _list_problem(value, pair_problem)
    if type_name == "GraphNode":
        return _list_problem(value, lambda item: value_problem(item, "int[]"))
    if type_name == "QuadNode":
        return _quad_problem(value)
    scalar, depth = split_type(type_name)
    if depth == 0:
        return _scalar_problem(value, scalar)
    return _list_problem(value, lambda item: value_problem(item, f"{scalar}{'[]' * (depth - 1)}"))


def functions_of(spec: dict) -> list[dict]:
    """The spec's callable signatures: the function, the class's constructor and methods, or the codec's two."""
    if spec["kind"] == "function":
        return [spec]
    if spec["kind"] == "codec":
        return [spec["encode"], spec["decode"]]
    return [{"name": spec["name"], "params": spec["constructor"], "returns": "void"}, *spec["methods"]]


def spec_problems(spec: dict, example_inputs: list[dict], results: list) -> list[str]:
    """Everything wrong with a spec, checked against real example inputs and their computed results. [] when it
    fits. `example_inputs` may include random inputs too; `results` lines up with the first len(results) inputs.
    """
    problems = []
    kind = spec.get("kind")
    if kind not in ("function", "class", "codec"):
        return [f"unknown kind {kind!r}"]

    # 1. every type is one we know
    for function in functions_of(spec):
        for param in function["params"]:
            if not is_known_type(param["type"]):
                problems.append(f"{function['name']}: unknown type {param['type']!r} for {param['name']}")
        if not is_known_type(function["returns"]):
            problems.append(f"{function['name']}: unknown return type {function['returns']!r}")
    if problems:
        return problems

    # 2. the values fit the types, per kind
    for i, example_input in enumerate(example_inputs):
        result = results[i] if i < len(results) else None
        label = f"input {i + 1}"
        if kind == "function":
            problems += _function_problems(spec, example_input, result, i < len(results), label)
        elif kind == "codec":
            problems += _codec_problems(spec, example_input, result, i < len(results), label)
        else:
            problems += _class_problems(spec, example_input, result, i < len(results), label)
        if problems:
            break
    return problems


def _function_problems(spec: dict, example_input: dict, result, has_result: bool, label: str) -> list[str]:
    problems = []
    used = set()
    for param in spec["params"]:
        key = param.get("from", param["name"])
        used.add(key)
        if key not in example_input:
            problems.append(f"{label}: no example key {key!r} for param {param['name']}")
            continue
        why = value_problem(example_input[key], param["type"])
        if why:
            problems.append(f"{label}: {param['name']}: {why}")
        cycle_key = param.get("cycle_from")
        if cycle_key:
            used.add(cycle_key)
            if param["type"] != "ListNode" or _scalar_problem(example_input.get(cycle_key), "int"):
                problems.append(f"{label}: cycle_from {cycle_key!r} needs a ListNode and an integer index")
    for key in ("guess_from",):
        if spec.get(key):
            used.add(spec[key])
            if _scalar_problem(example_input.get(spec[key]), "int"):
                problems.append(f"{label}: {key} {spec[key]!r} is not an integer key")
    # in the example but not used: the function would silently never see it
    unused = set(example_input) - used
    if unused:
        problems.append(f"{label}: example keys no param uses: {sorted(unused)}")
    if has_result:
        if spec.get("in_place"):
            if spec["returns"] != "int" or not isinstance(result, list) or len(result) != 2:
                problems.append(f"{label}: in_place needs returns int and a [k, values] result")
        else:
            why = value_problem(result, spec["returns"])
            if why:
                problems.append(f"{label}: result: {why}")
    return problems


def _codec_problems(spec: dict, example_input: dict, result, has_result: bool, label: str) -> list[str]:
    encode, decode = spec["encode"], spec["decode"]
    problems = []
    if len(encode["params"]) != 1 or len(decode["params"]) != 1:
        return [f"{label}: a codec's encode and decode take one param each"]
    if encode["returns"] != decode["params"][0]["type"]:
        problems.append("encode's return type must be decode's param type")
    if list(example_input) != [encode["params"][0]["name"]]:
        problems.append(f"{label}: a codec example holds just {encode['params'][0]['name']!r}")
    else:
        why = value_problem(example_input[encode["params"][0]["name"]], encode["params"][0]["type"])
        if why:
            problems.append(f"{label}: {why}")
    if has_result:
        why = value_problem(result, decode["returns"])
        if why:
            problems.append(f"{label}: result: {why}")
    return problems


def _class_problems(spec: dict, example_input: dict, result, has_result: bool, label: str) -> list[str]:
    operations, arguments = example_input.get("operations"), example_input.get("arguments")
    if not isinstance(operations, list) or not isinstance(arguments, list) or len(operations) != len(arguments):
        return [f"{label}: a class example needs operations and arguments of the same length"]
    if not operations or operations[0] != spec["name"]:
        return [f"{label}: the first operation must construct {spec['name']}"]
    methods = {method["name"]: method for method in spec["methods"]}
    problems = []
    for call, (name, args) in enumerate(zip(operations, arguments), start=1):
        signature = {"params": spec["constructor"], "returns": "void"} if call == 1 else methods.get(name)
        if signature is None:
            problems.append(f"{label}: call {call}: no method {name!r} in the spec")
            continue
        if len(args) != len(signature["params"]):
            problems.append(f"{label}: call {call} {name}: {len(args)} arguments, spec has {len(signature['params'])}")
            continue
        for value, param in zip(args, signature["params"]):
            why = value_problem(value, param["type"])
            if why:
                problems.append(f"{label}: call {call} {name}: {param['name']}: {why}")
        if has_result and isinstance(result, list) and len(result) == len(operations):
            why = value_problem(result[call - 1], signature["returns"])
            if why:
                problems.append(f"{label}: call {call} {name} result: {why}")
    if has_result and (not isinstance(result, list) or len(result) != len(operations)):
        problems.append(f"{label}: the result must list one value per operation")
    return problems


if __name__ == "__main__":
    # free checks, no LLM, no sandbox
    assert split_type("int[][]") == ("int", 2) and split_type("string") == ("string", 0)
    assert value_problem([1, 2], "int[]") == ""
    assert "use long" in value_problem(3_000_000_000, "int")
    assert value_problem(True, "int") != "" and value_problem(1, "bool") != ""
    assert value_problem([3, None, 4], "TreeNode") == "" and value_problem([[7, None], [1, 0]], "RandomNode") == ""
    assert value_problem([0, [1, 0, 1, [0, 0, 1, 1]]], "QuadNode") != ""   # the outer list needs four
    assert value_problem([0, 1, 0, [0, 0, 1, 1]], "QuadNode") == ""
    two_sum = {"kind": "function", "name": "pairWithSum", "returns": "int[]",
               "params": [{"name": "nums", "type": "int[]"}, {"name": "target", "type": "int"}]}
    assert spec_problems(two_sum, [{"nums": [2, 7], "target": 9}], [[0, 1]]) == []
    assert "example keys no param uses" in spec_problems(two_sum, [{"nums": [2, 7], "target": 9, "x": 1}], [])[0]
    lru = {"kind": "class", "name": "LRUCache", "constructor": [{"name": "capacity", "type": "int"}],
           "methods": [{"name": "get", "params": [{"name": "key", "type": "int"}], "returns": "int"},
                       {"name": "put", "params": [{"name": "key", "type": "int"}, {"name": "value", "type": "int"}],
                        "returns": "void"}]}
    lru_input = {"operations": ["LRUCache", "put", "get"], "arguments": [[1], [5, 50], [5]]}
    assert spec_problems(lru, [lru_input], [[None, None, 50]]) == []
    assert spec_problems(lru, [lru_input], [[None, 7, 50]])     # put returns nothing
    print("spec checks ok")
