"""The Python harness's RUNNER: the program that calls a candidate's code on a problem's examples.

harness/python.py doesn't import this module; it copies this file's text into the program it builds, after a header
holding the spec, the example inputs and the candidate's code, and ends it with a call to main(). So this file is the
whole program logic, kept as a real module so it can be read, linted and tested like any other code.

HOW IT RUNS THE CANDIDATE'S CODE. The code arrives as a string and is exec'd in its own namespace, compiled under the
filename "<candidate>". That gives three things a pasted-together script wouldn't:
    * a syntax error is reported ({"load_error": ...}), not a crashed program
    * an error's line number is the candidate's own line, read off the "<candidate>" frames
    * our helpers live here, so a candidate defining `dump` or `json` can't break the harness

The node classes (ListNode, TreeNode, Node, MountainArray) are put in the candidate's namespace first, with the
LeetCode field names candidates expect. If the candidate defines its own ListNode/TreeNode, theirs is used. So are the
names LeetCode's Python has without an import (List, Optional, deque, Counter, heappush, ...; see leetcode_names).

OUTPUT. One line per example, each starting with the sentinel so the candidate's own prints never count:
    <sentinel>{"started": 0}                                              (before each example; see judge.py)
    <sentinel>{"example": 0, "result": [0, 1]}
    <sentinel>{"example": 1, "error": "IndexError: list index out of range", "line": 7}
    <sentinel>{"example": 2, "error": "...", "line": 12, "call": 8}      (a class problem: which call failed)
or, when nothing can run, a single <sentinel>{"load_error": "SyntaxError: ...", "line": 3}.
The results are in the examples' format (a linked list as its values, ...), ready to compare with the expected ones.
"""
import json
import sys
import traceback
from collections import deque

# A returned list or tree bigger than this is treated as a cycle (or a runaway), not walked forever.
MAX_NODES = 100_000
# Find in Mountain Array's limit on get calls (its statement's, and LeetCode's).
MAX_MOUNTAIN_GETS = 100


class HarnessError(Exception):
    """A problem the harness reports in its own words (a missing function, a returned set, a cycle, a broken
    rule of the problem like too many calls)."""


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class RandomNode:
    """LeetCode's Node for Copy List with Random Pointer; the candidate sees it as `Node`."""
    def __init__(self, x=0, next=None, random=None):
        self.val = x
        self.next = next
        self.random = random


class GraphNode:
    """LeetCode's Node for Clone Graph; the candidate sees it as `Node`."""
    def __init__(self, val=0, neighbors=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []


class QuadNode:
    """LeetCode's Node for Construct Quad Tree; the candidate sees it as `Node`. Our statement's format (0, 1, or a
    list of four) is accepted too."""
    def __init__(self, val=False, isLeaf=False, topLeft=None, topRight=None, bottomLeft=None, bottomRight=None):
        self.val = val
        self.isLeaf = isLeaf
        self.topLeft = topLeft
        self.topRight = topRight
        self.bottomLeft = bottomLeft
        self.bottomRight = bottomRight


class MountainArray:
    """Read only through get and length. The statement allows at most MAX_MOUNTAIN_GETS calls to get, as LeetCode
    does, and the reference solution checks the same limit."""
    def __init__(self, values):
        self._values = values
        self._gets = 0

    def get(self, index):
        self._gets += 1
        if self._gets > MAX_MOUNTAIN_GETS:
            raise HarnessError(f"more than {MAX_MOUNTAIN_GETS} calls to get")
        return self._values[index]

    def length(self):
        return len(self._values)


# spec type -> (the name the candidate's code uses, our class)
NODE_CLASSES = {
    "ListNode": ("ListNode", ListNode), "ListNode[]": ("ListNode", ListNode), "TreeNode": ("TreeNode", TreeNode),
    "RandomNode": ("Node", RandomNode), "GraphNode": ("Node", GraphNode), "QuadNode": ("Node", QuadNode),
    "MountainArray": ("MountainArray", MountainArray),
}


class CallError(Exception):
    """A class problem's call that raised: which call, and the original error."""
    def __init__(self, call, error):
        super().__init__(str(error))
        self.call = call
        self.error = error


# --- example format -> real objects ----------------------------------------------------------------------------

def build_list(values, cls):
    head = None
    for value in reversed(values):
        head = cls(value, head)
    return head


def build_tree(values, cls):
    """Level order with None for a missing child: the children of the present nodes, in order."""
    if not values or values[0] is None:
        return None
    root = cls(values[0])
    queue, i = deque([root]), 1
    while queue and i < len(values):
        node = queue.popleft()
        for side in ("left", "right"):
            if i < len(values) and values[i] is not None:
                child = cls(values[i])
                setattr(node, side, child)
                queue.append(child)
            i += 1
    return root


def build(type_name, value, ns, example, param):
    """One argument, from its example value."""
    if type_name in NODE_CLASSES:
        name, ours = NODE_CLASSES[type_name]
        cls = ns.get(name, ours) if name in ("ListNode", "TreeNode") else ours
    if type_name == "ListNode":
        head = build_list(value, cls)
        cycle_key = param.get("cycle_from")
        if cycle_key and example[cycle_key] >= 0 and head is not None:
            # 1. link the tail back to the node at that index
            nodes, node = [], head
            while node is not None:
                nodes.append(node)
                node = node.next
            nodes[-1].next = nodes[example[cycle_key]]
        return head
    if type_name == "ListNode[]":
        return [build_list(values, cls) for values in value]
    if type_name == "TreeNode":
        return build_tree(value, cls)
    if type_name == "RandomNode":
        nodes = [cls(pair[0]) for pair in value]
        for i, (_, random_index) in enumerate(value):
            nodes[i].next = nodes[i + 1] if i + 1 < len(nodes) else None
            nodes[i].random = nodes[random_index] if random_index is not None else None
        return nodes[0] if nodes else None
    if type_name == "GraphNode":
        if not value:
            return None
        nodes = {i + 1: cls(i + 1) for i in range(len(value))}
        for i, neighbors in enumerate(value):
            nodes[i + 1].neighbors = [nodes[j] for j in neighbors]
        return nodes[1]
    if type_name == "MountainArray":
        return cls(value)
    return value


# --- real objects -> example format ----------------------------------------------------------------------------

def walk_list(head):
    nodes, node = [], head
    while node is not None:
        nodes.append(node)
        if len(nodes) > MAX_NODES:
            raise HarnessError("the returned list doesn't end (does it have a cycle?)")
        node = node.next
    return nodes


def dump_tree(root):
    """Level order, None for a missing child, no trailing Nones."""
    values, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            values.append(None)
            continue
        values.append(node.val)
        if len(values) > MAX_NODES:
            raise HarnessError("the returned tree is too large (does it have a cycle?)")
        queue.append(node.left)
        queue.append(node.right)
    while values and values[-1] is None:
        values.pop()
    return values


def dump_graph(start):
    """Every node reachable from `start`, as an adjacency list by value: node v's neighbors at position v - 1."""
    if start is None:
        return []
    seen, queue = {id(start): start}, deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in node.neighbors:
            if id(neighbor) not in seen:
                seen[id(neighbor)] = neighbor
                queue.append(neighbor)
    by_value = sorted(seen.values(), key=lambda node: node.val)
    return [[neighbor.val for neighbor in node.neighbors] for node in by_value]


def dump_quad(node):
    if node is None:
        return None   # a missing node is a wrong answer, not a harness crash (as javascript_runner's dumpQuad)
    if isinstance(node, (int, list)):
        return node if isinstance(node, int) else [dump_quad(quarter) for quarter in node]
    if node.isLeaf:
        return 1 if node.val else 0
    return [dump_quad(node.topLeft), dump_quad(node.topRight), dump_quad(node.bottomLeft), dump_quad(node.bottomRight)]


def plain(value):
    """A returned value as JSON: tuples become lists; a set or dict is the wrong shape for a list answer."""
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    if isinstance(value, (set, frozenset)):
        raise HarnessError("returned a set; the answer must be a list")
    if isinstance(value, dict):
        raise HarnessError("returned a dict; the answer must be a list or a value")
    return value


def dump(type_name, value):
    """One returned value, in the examples' format."""
    if type_name == "void":
        return None
    if type_name == "ListNode":
        return [node.val for node in walk_list(value)]
    if type_name == "ListNode[]":
        return [[node.val for node in walk_list(head)] for head in value]
    if type_name == "TreeNode":
        return dump_tree(value)
    if type_name == "RandomNode":
        nodes = walk_list(value)
        index = {id(node): i for i, node in enumerate(nodes)}
        return [[node.val, index[id(node.random)] if node.random is not None else None] for node in nodes]
    if type_name == "GraphNode":
        return dump_graph(value)
    if type_name == "QuadNode":
        return dump_quad(value)
    if type_name == "double" and isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    return plain(value)


# --- finding the candidate's code ------------------------------------------------------------------------------

def defined_functions(ns):
    return [value for value in ns.values()
            if callable(value) and not isinstance(value, type)
            and getattr(getattr(value, "__code__", None), "co_filename", "") == "<candidate>"]


def find_function(ns, before, name):
    """A factory for the entry point: a top-level function, a Solution method (a fresh Solution per example, as
    LeetCode does), or, failing both, the ONLY function or Solution method the candidate wrote."""
    value = ns.get(name)
    if callable(value) and not isinstance(value, type):
        return lambda: value
    solution = ns.get("Solution")
    if isinstance(solution, type):
        if hasattr(solution, name):
            return lambda: getattr(solution(), name)
        methods = [key for key, item in vars(solution).items() if callable(item) and not key.startswith("_")]
        if len(methods) == 1:
            return lambda: getattr(solution(), methods[0])
    functions = defined_functions({key: item for key, item in ns.items() if key not in before})
    if len(functions) == 1:
        return lambda: functions[0]
    raise HarnessError(f"no function named {name} (or a Solution method)")


def find_class(ns, before, name):
    value = ns.get(name)
    if isinstance(value, type):
        return value
    classes = [item for key, item in ns.items() if key not in before and isinstance(item, type)]
    if len(classes) == 1:
        return classes[0]
    raise HarnessError(f"no class named {name}")


def find_codec(ns, before, encode_name, decode_name):
    """A factory for (encode, decode): two top-level functions, or a class that has both (Codec, Solution, ...)."""
    encode, decode = ns.get(encode_name), ns.get(decode_name)
    if callable(encode) and callable(decode) and not isinstance(encode, type):
        return lambda: (encode, decode)
    for key, item in ns.items():
        if key in before:
            continue   # ours (node classes, LeetCode's imports), not theirs
        if isinstance(item, type) and hasattr(item, encode_name) and hasattr(item, decode_name):
            def pair(cls=item):
                instance = cls()
                return getattr(instance, encode_name), getattr(instance, decode_name)
            return pair
    raise HarnessError(f"no {encode_name} and {decode_name} functions (or a class with both)")


# --- running -----------------------------------------------------------------------------------------------------

def describe(error):
    """(message, candidate line or None) for an exception: its last line, and the last frame in their code."""
    if isinstance(error, SyntaxError) and error.filename == "<candidate>":
        return f"SyntaxError: {error.msg}", error.lineno
    message = traceback.format_exception_only(type(error), error)[-1].strip()
    line = None
    for frame in traceback.extract_tb(error.__traceback__):
        if frame.filename == "<candidate>":
            line = frame.lineno
    return message, line


def reachable_nodes(type_name, start):
    """Every node object reachable from a GraphNode or RandomNode value, for the deep-copy check."""
    if type_name == "RandomNode":
        return walk_list(start)
    if start is None:
        return []
    seen, queue = {id(start): start}, deque([start])
    while queue:
        for neighbor in queue.popleft().neighbors:
            if id(neighbor) not in seen:
                seen[id(neighbor)] = neighbor
                queue.append(neighbor)
    return list(seen.values())


def make_guess(pick, n):
    """guess(num) for Guess Number: -1 / 1 / 0. The statement asks for O(log n) calls; more than
    n.bit_length() + 1 (what binary search needs, and the reference solution's own limit) is an error."""
    calls = [0]
    limit = n.bit_length() + 1

    def guess(num):
        calls[0] += 1
        if calls[0] > limit:
            raise HarnessError(f"more than {limit} calls to guess for n = {n}: not O(log n)")
        return -1 if pick < num else (1 if pick > num else 0)
    return guess


def run_function(spec, entry, example, ns):
    args = [build(param["type"], example[param.get("from", param["name"])], ns, example, param)
            for param in spec["params"]]
    if spec.get("guess_from"):
        ns["guess"] = make_guess(example[spec["guess_from"]], example[spec["params"][0]["name"]])
    # a deep copy (Clone Graph, Copy List with Random Pointer) must never hand back an original node
    copy_type = spec["returns"] if spec["returns"] in ("GraphNode", "RandomNode") else None
    originals = set()
    if copy_type:
        for param, arg in zip(spec["params"], args):
            if param["type"] == copy_type:
                originals.update(id(node) for node in reachable_nodes(copy_type, arg))
    returned = entry()(*args)
    if copy_type and any(id(node) in originals for node in reachable_nodes(copy_type, returned)):
        raise HarnessError("the copy reuses nodes of the original; it must be all new nodes")
    if spec.get("in_place"):
        # LeetCode style: return k, and the param's first k values are the answer
        position = [param["name"] for param in spec["params"]].index(spec["in_place"])
        if not isinstance(returned, int) or isinstance(returned, bool):
            raise HarnessError(f"should return k, an integer, not {returned!r}")
        return [returned, plain(args[position][:returned])]
    return dump(spec["returns"], returned)


def run_class(spec, cls, example, ns):
    methods = {method["name"]: method for method in spec["methods"]}
    results, instance = [], None
    for call, (name, values) in enumerate(zip(example["operations"], example["arguments"]), start=1):
        signature = {"params": spec["constructor"], "returns": "void"} if call == 1 else methods[name]
        args = [build(param["type"], value, ns, example, param) for value, param in zip(values, signature["params"])]
        try:
            if call == 1:
                instance = cls(*args)
                results.append(None)
            else:
                results.append(dump(signature["returns"], getattr(instance, name)(*args)))
        except Exception as error:
            raise CallError(call, error) from error
    return results


def run_codec(spec, codec, example, ns):
    encode_spec, decode_spec = spec["encode"], spec["decode"]
    param = encode_spec["params"][0]
    encode, decode = codec()
    encoded = encode(build(param["type"], example[param["name"]], ns, example, param))
    if encode_spec["returns"] == "string" and not isinstance(encoded, str):
        raise HarnessError(f"{encode_spec['name']} should return a string, not {type(encoded).__name__}")
    return dump(decode_spec["returns"], decode(encoded))


def leetcode_names():
    """The names LeetCode's Python has without an import, so code written there runs here: the typing names
    (`List[int]`, `Optional[ListNode]`, as its starter code uses), the collections, heapq, bisect, functools and
    itertools names (deque, Counter, heappush, bisect_left, lru_cache, accumulate, ...), and the modules themselves
    (math, heapq, collections, ...). Not `from math import *`: math.pow would shadow the built-in pow(a, b, mod).

        leetcode_names()["deque"] -> collections.deque;  leetcode_names()["inf"] -> math.inf

    They're all in the namespace before the candidate's code runs, so the entry point lookups (the "only class"
    fallback) never mistake one of them for the candidate's own.
    """
    import bisect
    import collections
    import functools
    import heapq
    import itertools
    import math
    import operator
    import random
    import re
    import string
    import typing

    names = {}
    for module in (typing, collections, heapq, bisect, functools, itertools):
        public = getattr(module, "__all__", None) or [key for key in vars(module) if not key.startswith("_")]
        for key in public:
            names[key] = getattr(module, key)
    for module in (bisect, collections, functools, heapq, itertools, math, operator, random, re, string, typing):
        names[module.__name__] = module
    names["inf"] = math.inf
    return names


def main(spec, inputs, candidate, sentinel):
    def emit(record):
        sys.stdout.write("\n" + sentinel + json.dumps(record) + "\n")
        sys.stdout.flush()

    # 1. the candidate's namespace: LeetCode's usual imports, then the node classes the spec uses under their
    #    LeetCode names
    ns = {"__name__": "__main__", **leetcode_names()}
    types = set()
    functions = ([spec] if spec["kind"] == "function" else
                 [spec["encode"], spec["decode"]] if spec["kind"] == "codec" else
                 [{"params": spec["constructor"], "returns": "void"}, *spec["methods"]])
    for function in functions:
        types.update(param["type"] for param in function["params"])
        types.add(function["returns"])
    for type_name in types & set(NODE_CLASSES):
        name, cls = NODE_CLASSES[type_name]
        ns[name] = cls
    before = set(ns) | {"__builtins__"}

    # 2. load their code, then find the entry point
    try:
        exec(compile(candidate, "<candidate>", "exec"), ns)
        if spec["kind"] == "function":
            entry = find_function(ns, before, spec["name"])
        elif spec["kind"] == "class":
            entry = find_class(ns, before, spec["name"])
        else:
            entry = find_codec(ns, before, spec["encode"]["name"], spec["decode"]["name"])
    except BaseException as error:   # SystemExit too: exit() in their code is an error, not a silent stop
        message, line = describe(error)
        emit({"load_error": message, "line": line})
        return

    # 3. each example on its own, so one crash doesn't hide the others
    sys.setrecursionlimit(10_000)
    for i, example in enumerate(inputs):
        emit({"started": i})   # if the program dies in this example, the judge knows which one
        record = {"example": i}
        try:
            if spec["kind"] == "function":
                record["result"] = run_function(spec, entry, example, ns)
            elif spec["kind"] == "class":
                record["result"] = run_class(spec, entry, example, ns)
            else:
                record["result"] = run_codec(spec, entry, example, ns)
            json.dumps(record)   # a value JSON can't write (an object, NaN is fine) fails here, inside the try
        except BaseException as error:
            call = error.call if isinstance(error, CallError) else None
            message, line = describe(error.error if call else error)
            record = {"example": i, "error": message, "line": line}
            if call:
                record["call"] = call
        emit(record)
