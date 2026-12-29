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


def _python_stub(spec: dict, runnable: bool) -> str:
    """LeetCode's Python shape: class Solution with the method (or the design class / Codec)."""
    def method(function: dict, indent: str = "    ") -> str:
        params = "".join(f", {param['name']}" for param in function["params"])
        body = f"{indent}    return None\n" if runnable and function["returns"] != "void" else f"{indent}    pass\n"
        return f"{indent}def {function['name']}(self{params}):\n{body}"

    if spec["kind"] == "function":
        return f"class Solution:\n{method(spec)}"
    if spec["kind"] == "codec":
        return f"class Codec:\n{method(spec['encode'])}\n{method(spec['decode'])}"
    constructor = {"name": "__init__", "params": spec["constructor"], "returns": "void"}
    return f"class {spec['name']}:\n" + "\n".join(method(function) for function in [constructor, *spec["methods"]])
