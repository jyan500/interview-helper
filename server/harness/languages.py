"""One door to every language's harness: build the program for a language, or its starter code.

    build("java", spec, example_inputs, candidate_code) -> Main.java's text, for code_runner.run_program("java", ...)
    stub("cpp", spec) -> the starter code the editor shows for C++

Every harness prints the same records (harness/python_runner.py's docstring), so parse_output and judge.judge read
any language's output.
"""
from __future__ import annotations

from harness import cpp, java, javascript
from harness import python as python_harness
from harness.python import DEFAULT_SENTINEL, parse_output
from harness.spec import split_type

# The editor's language slugs (client/src/constants.ts CODE_LANGUAGES), the same keys as code_runner.LANGUAGE_IDS.
LANGUAGES = ("python", "javascript", "typescript", "java", "cpp")

__all__ = ["LANGUAGES", "build", "stub", "parse_output"]


def build(language: str, spec: dict, example_inputs: list[dict], candidate_code: str,
          sentinel: str = DEFAULT_SENTINEL) -> str:
    """The whole program that runs `candidate_code` on the examples, in `language`."""
    if language == "python":
        return python_harness.build(spec, example_inputs, candidate_code, sentinel)
    if language in ("javascript", "typescript"):
        return javascript.build(spec, example_inputs, candidate_code, sentinel, typescript=language == "typescript")
    if language == "java":
        return java.build(spec, example_inputs, candidate_code, sentinel)
    if language == "cpp":
        return cpp.build(spec, example_inputs, candidate_code, sentinel)
    raise ValueError(f"no harness for {language!r}")


def stub(language: str, spec: dict, runnable: bool = False) -> str:
    """The starter code for a problem in `language` (Python: a plain function or class, LeetCode's shape).
    runnable=True fills each body with a default return value (the compile sweep's stubs)."""
    if language == "python":
        return _python_stub(spec, runnable)
    if language in ("javascript", "typescript"):
        return javascript.stub(spec, typescript=language == "typescript", runnable=runnable)
    if language == "java":
        return java.stub(spec, runnable=runnable)
    if language == "cpp":
        return cpp.stub(spec, runnable=runnable)
    raise ValueError(f"no harness for {language!r}")


def python_type(type_name: str) -> str:
    """A spec type as LeetCode's Python annotation (typing names, which the harness provides without an import).

        python_type("int[][]") -> "List[List[int]]";  python_type("TreeNode") -> "Optional[TreeNode]"
    """
    if type_name in ("ListNode", "TreeNode"):
        return f"Optional[{type_name}]"
    if type_name == "ListNode[]":
        return "List[Optional[ListNode]]"
    if type_name in ("GraphNode", "RandomNode"):
        return "Optional['Node']"
    if type_name == "QuadNode":
        return "'Node'"
    if type_name == "MountainArray":
        return "'MountainArray'"
    if type_name == "void":
        return "None"
    scalar, depth = split_type(type_name)
    annotation = {"int": "int", "long": "int", "double": "float", "bool": "bool", "string": "str", "char": "str"}[scalar]
    for _ in range(depth):
        annotation = f"List[{annotation}]"
    return annotation


def python_default(type_name: str) -> str:
    """What a runnable Python stub returns: the type's empty value, as javascript.default_value does.

        python_default("int[]") -> "[]";  python_default("string") -> '""';  python_default("TreeNode") -> "None"
    """
    if type_name.endswith("[]"):
        return "[]"
    scalar, _ = split_type(type_name)
    return {"int": "0", "long": "0", "double": "0.0", "bool": "False", "string": '""', "char": '"a"'}.get(scalar, "None")


def _python_stub(spec: dict, runnable: bool) -> str:
    """LeetCode's Python shape: class Solution with the method (or the design class / Codec), with type hints.

        _python_stub({"kind": "function", "name": "countWays", "params": [{"name": "n", "type": "int"}],
                      "returns": "int"}, False)
        -> 'class Solution:\\n    def countWays(self, n: int) -> int:\\n        pass\\n'
    """
    def method(function: dict, indent: str = "    ") -> str:
        params = "".join(f", {param['name']}: {python_type(param['type'])}" for param in function["params"])
        returns = "" if function["name"] == "__init__" else f" -> {python_type(function['returns'])}"
        if runnable and function["returns"] != "void":
            body = f"{indent}    return {python_default(function['returns'])}\n"
        else:
            body = f"{indent}    pass\n"
        return f"{indent}def {function['name']}(self{params}){returns}:\n{body}"

    if spec["kind"] == "function":
        return f"class Solution:\n{method(spec)}"
    if spec["kind"] == "codec":
        return f"class Codec:\n{method(spec['encode'])}\n{method(spec['decode'])}"
    constructor = {"name": "__init__", "params": spec["constructor"], "returns": "void"}
    return f"class {spec['name']}:\n" + "\n".join(method(function) for function in [constructor, *spec["methods"]])
