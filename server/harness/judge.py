"""Judges a harness run: the candidate's answers per example against the expected results.

Plain code, no LLM: the expected results were computed by each problem's reference solution when the bank was
checked (authoring/check_bank.py), so this is comparison, not judgement.

Compare modes, per problem (the same as check_bank's):
    exact              equal, numbers compared with a small tolerance (a double answer printed by Java vs Python)
    unordered          a list in any order
    unordered_nested   a list of lists, both levels in any order (groups of anagrams)
    validate           several correct answers: the problem's own validate(answer, **arguments) decides. That's our
                       authored code, run in a separate process with a timeout, since the answer it reads is the
                       candidate's.

A class problem's answer is the list of every call's return value, so a mismatch names the first call that differs:
the interviewer can then say "call 8, get(1)" instead of "the output is wrong".
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import tempfile

VALIDATE_TIMEOUT_SECONDS = 10
TOLERANCE = 1e-5


def normalize(value, mode):
    """The canonical form for an order-free compare mode; unchanged for "exact".

        normalize([[2, 1], [3]], "unordered_nested") -> [[1, 2], [3]]
    """
    if mode == "unordered":
        return sorted(value, key=lambda item: json.dumps(item, sort_keys=True))
    if mode == "unordered_nested":
        inner = [sorted(group, key=lambda item: json.dumps(item, sort_keys=True)) for group in value]
        return sorted(inner, key=lambda item: json.dumps(item, sort_keys=True))
    return value


def same(got, expected) -> bool:
    """Equal, with numbers within TOLERANCE and a bool never equal to a number (True is not 1 here).

        same([0.33333333, 2], [1/3, 2]) -> True;  same(True, 1) -> False
    """
    if isinstance(got, bool) or isinstance(expected, bool):
        return isinstance(got, bool) and isinstance(expected, bool) and got == expected
    if isinstance(got, (int, float)) and isinstance(expected, (int, float)):
        if isinstance(got, float) or isinstance(expected, float):
            return math.isclose(got, expected, rel_tol=TOLERANCE, abs_tol=TOLERANCE)
        return got == expected
    if isinstance(got, list) and isinstance(expected, list):
        return len(got) == len(expected) and all(same(a, b) for a, b in zip(got, expected))
    return got == expected


def _matches(got, wanted, compare: str) -> bool:
    """`got` equals `wanted` under the compare mode. An answer of the wrong shape for an order-free mode (not a list,
    or a list of non-lists for unordered_nested) is simply wrong, not a crash."""
    try:
        return same(normalize(got, compare), normalize(wanted, compare))
    except TypeError:
        return False


def first_differing_call(got, expected) -> int | None:
    """A class problem's first call (1-based) whose return value differs, or None when they all match.

        first_differing_call([None, None, 1, 3], [None, None, 1, -1]) -> 4
    """
    if not isinstance(got, list):
        return 1
    for i, (a, b) in enumerate(zip(got, expected)):
        if not same(a, b):
            return i + 1
    if len(got) != len(expected):
        return min(len(got), len(expected)) + 1
    return None


# The validate child: reads {code, cases}, prints the reason (or "") for each [answer, arguments] case.
_VALIDATE_CHILD = """
import copy, json, sys
job = json.load(sys.stdin)
namespace = {"__name__": "validate"}
exec(job["code"], namespace)
validate = namespace["validate"]
reasons = []
for answer, arguments in job["cases"]:
    try:
        reasons.append(validate(copy.deepcopy(answer), **copy.deepcopy(arguments)) or "")
    except Exception as error:
        reasons.append("not a valid answer (%s: %s)" % (type(error).__name__, error))
sys.stdout.write("\\n" + json.dumps(reasons))
"""


def run_validate(validate_code: str, cases: list[tuple]) -> list[str]:
    """validate(answer, **arguments) for each (answer, arguments) case, in one separate process: "" when the
    answer is correct, else why not. Raises RuntimeError if the process fails or times out."""
    environment = {}
    if "SYSTEMROOT" in os.environ:
        environment["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
    job = json.dumps({"code": validate_code, "cases": [list(case) for case in cases]})
    interpreter = getattr(sys, "_base_executable", sys.executable)
    with tempfile.TemporaryDirectory() as empty_dir:
        try:
            done = subprocess.run([interpreter, "-I", "-c", _VALIDATE_CHILD], input=job, capture_output=True,
                                  text=True, cwd=empty_dir, env=environment, timeout=VALIDATE_TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired as error:
            raise RuntimeError(f"validate timed out after {VALIDATE_TIMEOUT_SECONDS}s") from error
    if done.returncode != 0:
        error_lines = done.stderr.strip().splitlines()
        raise RuntimeError(f"validate failed: {error_lines[-1] if error_lines else done.returncode}")
    return json.loads(done.stdout.splitlines()[-1])


def judge(kind: str, compare: str, example_inputs: list[dict], expected: list, records: list[dict],
          validate_code: str = "", program_error: str = "") -> dict:
    """The verdict on one run. `records` is harness.python.parse_output's list (any language's harness prints the
    same records); `expected` lines up with `example_inputs`.

    Returns {"status": "pass" | "fail" | "error", "load_error": {...} or None, "examples": [...]}, one entry per
    example: {"example": i, "status": "pass" | "fail" | "error" | "not_run", ...} with "got"/"expected" (and
    "call" for a class problem) on a fail, "error"/"line" (and "call") on an error. "not_run" means the program
    stopped before reaching it.

    Every harness prints {"started": i} before example i. So when the program dies inside an example (a C++
    segfault, an infinite loop hitting the time limit), that example is the "error", with `program_error` (the
    sandbox's message, e.g. "time limit") as its text, and only the ones after it are "not_run".

        judge("function", "exact", [{"n": 2}], [2], [{"example": 0, "result": 3}])
        -> {"status": "fail", "load_error": None,
            "examples": [{"example": 0, "status": "fail", "got": 3, "expected": 2}]}
    """
    # 1. nothing ran: their code didn't load, or the entry point wasn't found
    for record in records:
        if "load_error" in record:
            return {"status": "error", "load_error": {"error": record["load_error"], "line": record.get("line")},
                    "examples": [{"example": i, "status": "not_run"} for i in range(len(example_inputs))]}

    # 2. one verdict per example
    by_example = {record["example"]: record for record in records if "example" in record}
    started = {record["started"] for record in records if "started" in record}
    verdicts, to_validate = [], []
    for i, wanted in enumerate(expected):
        record = by_example.get(i)
        if record is None and i in started:
            verdicts.append({"example": i, "status": "error", "line": None,
                             "error": program_error or "the program stopped during this example"})
        elif record is None:
            verdicts.append({"example": i, "status": "not_run"})
        elif "error" in record:
            verdict = {"example": i, "status": "error", "error": record["error"], "line": record.get("line")}
            if record.get("call"):
                verdict["call"] = record["call"]
            verdicts.append(verdict)
        elif compare == "validate":
            verdicts.append({"example": i, "status": "pending", "got": record["result"]})
            to_validate.append(i)
        else:
            got = record["result"]
            if _matches(got, wanted, compare):
                verdicts.append({"example": i, "status": "pass"})
            else:
                verdict = {"example": i, "status": "fail", "got": got, "expected": wanted}
                if kind == "class":
                    verdict["call"] = first_differing_call(got, wanted)
                verdicts.append(verdict)

    # 3. validate mode: the problem's own check decides, all examples in one process
    if to_validate:
        reasons = run_validate(validate_code, [(verdicts[i]["got"], example_inputs[i]) for i in to_validate])
        for i, why in zip(to_validate, reasons):
            if why:
                verdicts[i].update(status="fail", why=why)
            else:
                verdicts[i] = {"example": i, "status": "pass"}

    statuses = {verdict["status"] for verdict in verdicts}
    status = "pass" if statuses == {"pass"} else ("fail" if "fail" in statuses else "error")
    return {"status": status, "load_error": None, "examples": verdicts}
