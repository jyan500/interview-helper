"""Runs the judge's Python solution to a coding question on one example input, so an example's result is
COMPUTED instead of taken from another model's word.

The code is model-written, so it runs restricted: a static check first (allowlisted imports, no file /
eval / private-attribute access), then a separate isolated process with an empty working directory, a
timeout, and an environment that holds none of our API keys. This limits accidents. It is NOT a real
sandbox, so only run code from our own judge through it.

Free checks (no LLM calls), from server/:
    .venv/Scripts/python.exe -m evals.run_code
"""
from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
import tempfile

TIMEOUT_SECONDS = 5
ALLOWED_IMPORTS = {"math", "heapq", "collections", "itertools", "functools", "bisect", "re", "string", "typing"}
BANNED_NAMES = {"open", "eval", "exec", "compile", "input", "breakpoint", "globals", "locals", "vars",
                "getattr", "setattr", "delattr", "sys", "os", "modules", "builtins"}

# The child process: reads {code, arguments} from stdin, prints solve(**arguments) as JSON.
_CHILD = """
import json, sys
job = json.load(sys.stdin)
namespace = {"__name__": "solution"}
exec(job["code"], namespace)
result = namespace["solve"](**job["arguments"])
sys.stdout.write("\\n" + json.dumps({"result": result}))
"""


def find_unsafe(code: str) -> str:
    """Why this code may not run, or "" when it's fine.

        "import os"        -> "import of os"
        "open('x').read()" -> "use of open"
    """
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return f"syntax error: {exc}"
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name not in ALLOWED_IMPORTS:
                    return f"import of {alias.name}"
        elif isinstance(node, ast.ImportFrom):
            if node.module not in ALLOWED_IMPORTS:
                return f"import of {node.module}"
            for alias in node.names:
                if alias.name in BANNED_NAMES or alias.name.startswith("_"):
                    return f"import of {alias.name}"
        elif isinstance(node, ast.Name):
            if node.id in BANNED_NAMES or node.id.startswith("__"):
                return f"use of {node.id}"
        elif isinstance(node, ast.Attribute):
            # a private attribute is fine on self (a helper class), and nowhere else
            on_self = isinstance(node.value, ast.Name) and node.value.id == "self"
            is_private = node.attr.startswith("__") or (node.attr.startswith("_") and not on_self)
            if node.attr in BANNED_NAMES or is_private:
                return f"use of .{node.attr}"
    return ""


def run_solution(code: str, example_input: str) -> dict:
    """Run `solve(**example_input)`. Returns {"result": value} or {"error": why}.

        run_solution("def solve(nums): return max(nums)", '{"nums": [3, 9]}') -> {"result": 9}
    """
    # 1. refuse anything outside the allowlist
    unsafe = find_unsafe(code)
    if unsafe:
        return {"error": f"refused: {unsafe}"}

    # 2. only what Windows needs to start a process; the API keys in our own environment stay out
    environment = {}
    if "SYSTEMROOT" in os.environ:
        environment["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
    job = json.dumps({"code": code, "arguments": json.loads(example_input)})

    # 3. the BASE interpreter, not the venv's: on Windows the venv one is a launcher that starts a
    #    second process, and a timeout would only be sure to stop the launcher
    interpreter = getattr(sys, "_base_executable", sys.executable)
    with tempfile.TemporaryDirectory() as empty_dir:
        try:
            done = subprocess.run([interpreter, "-I", "-c", _CHILD], input=job, capture_output=True,
                                  text=True, cwd=empty_dir, env=environment, timeout=TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired:
            return {"error": f"timed out after {TIMEOUT_SECONDS}s"}
    if done.returncode != 0:
        error_lines = done.stderr.strip().splitlines()
        return {"error": error_lines[-1] if error_lines else f"exit code {done.returncode}"}
    # the last line is ours; anything the solution printed comes before it
    return json.loads(done.stdout.splitlines()[-1])


if __name__ == "__main__":
    os.environ["OPENAI_API_KEY"] = "canary"
    two_sum = ("def solve(nums, target):\n    seen = {}\n    for i, n in enumerate(nums):\n"
               "        if target - n in seen:\n            return [seen[target - n], i]\n        seen[n] = i")
    pair_input = '{"nums": [2, 7, 11], "target": 9}'
    assert run_solution(two_sum, pair_input) == {"result": [0, 1]}
    assert run_solution("def solve(nums, target): return 0", pair_input) == {"result": 0}
    assert run_solution("def solve(x):\n    print('noise')\n    return x", '{"x": true}') == {"result": True}
    assert "timed out" in run_solution("def solve(x):\n    while True: pass", '{"x": 1}')["error"]
    assert "ZeroDivisionError" in run_solution("def solve(x): return x / 0", '{"x": 1}')["error"]
    for refused in ("import os", "from os import environ", "open('x')", "().__class__", "import re\nre.enum.sys",
                    "eval('1')", "__import__('os')", "from typing import sys", "def solve(:"):
        assert "refused" in run_solution(refused, "{}")["error"], refused
    helper_class = ("from collections import deque\nclass Node:\n    def __init__(self, v):\n        self._v = v\n"
                    "def solve(x): return Node(x)._v if False else len(deque([x]))")
    assert "refused" in run_solution(helper_class, '{"x": 1}')["error"]
    assert run_solution(helper_class.replace("Node(x)._v if False else ", ""), '{"x": 1}') == {"result": 1}

    # the child's environment: asked directly, since find_unsafe would refuse a solution that looks
    child_env = subprocess.run([sys._base_executable, "-I", "-c", "import os; print(sorted(os.environ))"],
                               capture_output=True, text=True, env={"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")})
    assert "OPENAI_API_KEY" not in child_env.stdout
    print("ok; child environment:", child_env.stdout.strip())
