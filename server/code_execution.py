"""Runs a candidate's code on the question's examples, and says what happened in words the interviewer and the
grader can use.

WHY. Interview 263 (LRU cache): the interviewer closed the question as correct and the grader scored Code correctness
5/5, while the code failed Example 1 at its 8th call. Both models read near-textbook code as the code its author
meant. A real run is a fact, so they get the run instead of being asked to trace it by hand.

THE PIECES, all in this repo:
    tools.questions.load_code_harness   the question's harness spec, compare mode and examples (from the DB)
    harness.languages.build             the program: their code plus a harness calling it on each example
    code_runner.run_program             one paid Judge0 submission
    harness.judge.judge                 each example's answer against the expected one

run_candidate_code returns the `code_run` dict stored on the turn (turns.code_run):

    {"language": "python", "status": "fail", "summary": "<the text the models read>",
     "examples": [<judge's per-example verdicts>], "load_error": None, "compile_error": None, "program_error": None,
     "seconds": 0.03}

status: "pass" (every example), "fail" (an answer was wrong), "error" (a crash, a time limit, code that didn't
load), "compile_error", or "not_run" (no harness for the language, or the sandbox gave no answer). A not_run run
has an empty summary: the models then read the code as they did before runs existed.

The summary is for the MODELS only. The candidate never sees it (no Run button, by decision): the interviewer uses
it to probe, the grader to score. Text from the program (an error message) is shortened, and the prompts that carry
it label it as program output, never instructions.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re

from code_runner import CodeRunnerError, run_program
from harness.judge import judge
from harness.languages import LANGUAGES, build, parse_output

log = logging.getLogger("uvicorn.error")

# Longest a value (an answer, an expected result) or a message gets in the summary. Enough to see what went wrong
# in an example-sized answer; a runaway answer or error text can't flood the prompt.
VALUE_MAX_CHARS = 160
MESSAGE_MAX_CHARS = 300
# How many compiler errors the summary keeps (the first is usually the one that matters).
COMPILE_ERRORS_KEPT = 3


def _short(text: str, limit: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


def _value(value) -> str:
    """An answer or expected value as compact JSON, shortened: [0, 1], null, "abc"."""
    return _short(json.dumps(value, separators=(", ", ": ")), VALUE_MAX_CHARS)


# A compiler error line, per language: (file and line pattern, how far the program's line is from the candidate's).
# TypeScript's program starts with the `// @ts-nocheck` line, so its line N is the candidate's N - 1; Java and C++
# keep the candidate's own line numbers (harness/java.py, harness/cpp.py).
_COMPILE_LINE = {
    "typescript": (re.compile(r"script\.ts\((\d+),\d+\): error (?:TS\d+: )?(.*)"), 1),
    "java": (re.compile(r"Main\.java:(\d+): error: (.*)"), 0),
    "cpp": (re.compile(r"solution\.cpp:(\d+):\d+: error: (.*)"), 0),
}


def compile_errors(language: str, output: str) -> str:
    """The compiler's output cut to the first few errors, each as "line N: message" in the candidate's numbering.
    Errors outside their code (in the harness, e.g. a signature the harness can't call) keep just the message.

        compile_errors("java", "Main.java:5: error: cannot find symbol\\n  ...")  ->  "line 5: cannot find symbol"
        compile_errors("typescript", "script.ts(3,9): error TS1005: ';' expected.")  ->  "line 2: ';' expected"
    """
    pattern, offset = _COMPILE_LINE.get(language, (None, 0))
    errors = []
    if pattern is not None:
        for line in output.splitlines():
            match = pattern.search(line)
            if match:
                errors.append(f"line {int(match.group(1)) - offset}: {_short(match.group(2), MESSAGE_MAX_CHARS)}")
            elif " error: " in line or ": error " in line:
                errors.append(_short(line.split("error", 1)[1].lstrip(": "), MESSAGE_MAX_CHARS))
            if len(errors) == COMPILE_ERRORS_KEPT:
                break
    if not errors:
        return _short(output, MESSAGE_MAX_CHARS)
    return "; ".join(error.rstrip(".") for error in errors)


# Judge0 runs a compiled program through a shell script, so a crash's last stderr line is the shell's report.
_SHELL_REPORT = re.compile(r"^run\.sh: line \d+:\s+\d+\s+(.*?)(?:\s+\(core dumped\))?\s+\S+$")


def program_error_text(error: str) -> str:
    """The sandbox's message for a program that died, without Judge0's shell wrapper around it.

        program_error_text("run.sh: line 1:     3 Segmentation fault      (core dumped) ./a.out")
        -> "Segmentation fault"
    """
    match = _SHELL_REPORT.match(error.strip())
    return match.group(1).strip() if match else error


def _call_text(example_input: dict, call: int) -> str:
    """A class problem's call as written: "get(1)", "LRUCache(2)"."""
    operations, arguments = example_input.get("operations", []), example_input.get("arguments", [])
    if call < 1 or call > len(operations):
        return f"call {call}"
    args = ", ".join(_value(arg) for arg in arguments[call - 1]) if call - 1 < len(arguments) else ""
    return f"{operations[call - 1]}({args})"


def _example_line(verdict: dict, example_input: dict, kind: str) -> str:
    """One example's result as the models read it.

        {"example": 0, "status": "fail", "got": [None, 1], "expected": [None, -1], "call": 2}  (a class problem)
        -> "Example 1: FAIL at call 2, get(1): returned 1, expected -1."
    """
    number = verdict["example"] + 1
    status = verdict["status"]
    if status == "pass":
        return f"Example {number}: PASS."
    if status == "not_run":
        return f"Example {number}: NOT RUN (the program stopped before it)."
    if status == "error":
        where = f" at call {verdict['call']}, {_call_text(example_input, verdict['call'])}" if verdict.get("call") else ""
        line = f" (line {verdict['line']})" if verdict.get("line") else ""
        return f"Example {number}: ERROR{where}{line}: {_short(verdict['error'], MESSAGE_MAX_CHARS)}."
    # a wrong answer
    if verdict.get("why"):   # validate mode: the problem's own check says why
        return f"Example {number}: FAIL: {_short(verdict['why'], MESSAGE_MAX_CHARS)} (returned {_value(verdict['got'])})."
    if kind == "class" and verdict.get("call") and isinstance(verdict.get("got"), list):
        index = verdict["call"] - 1
        got = _value(verdict["got"][index]) if index < len(verdict["got"]) else "nothing"
        wanted = _value(verdict["expected"][index]) if index < len(verdict["expected"]) else "nothing"
        return (f"Example {number}: FAIL at call {verdict['call']}, {_call_text(example_input, verdict['call'])}: "
                f"returned {got}, expected {wanted}.")
    return f"Example {number}: FAIL: returned {_value(verdict['got'])}, expected {_value(verdict['expected'])}."


def summarize(code_run: dict, example_inputs: list[dict], kind: str) -> str:
    """The run in a few lines, for the interviewer's prompt and the grader's. "" for a run that didn't happen.

        -> "Their python code was run on the problem's 2 examples: 1 passed, 1 failed.
            Example 1: FAIL at call 8, get(1): returned 1, expected -1.
            Example 2: PASS."
    """
    language, status = code_run["language"], code_run["status"]
    if status == "not_run":
        return ""
    if status == "compile_error":
        return f"Their {language} code was run on the problem's examples, but it didn't compile: {code_run['compile_error']}"
    if code_run.get("load_error"):
        load_error = code_run["load_error"]
        line = f" (line {load_error['line']})" if load_error.get("line") else ""
        return (f"Their {language} code was run on the problem's examples, but it couldn't start{line}: "
                f"{_short(load_error['error'], MESSAGE_MAX_CHARS)}. No example ran.")
    if code_run.get("program_error"):
        return (f"Their {language} code was run on the problem's examples, but the program stopped before any "
                f"example finished: {_short(code_run['program_error'], MESSAGE_MAX_CHARS)}.")
    examples = code_run["examples"]
    counts = {}
    for verdict in examples:
        counts[verdict["status"]] = counts.get(verdict["status"], 0) + 1
    words = {"pass": "passed", "fail": "failed", "error": "crashed or timed out", "not_run": "didn't run"}
    tally = ", ".join(f"{counts[key]} {word}" for key, word in words.items() if counts.get(key))
    lines = [f"Their {language} code was run on the problem's {len(examples)} examples: {tally}."]
    lines += [_example_line(verdict, example_inputs[verdict["example"]], kind) for verdict in examples]
    return "\n".join(lines)


def _not_run(language: str, reason: str) -> dict:
    return {"language": language, "status": "not_run", "reason": reason, "summary": "", "examples": [],
            "load_error": None, "compile_error": None, "program_error": None, "seconds": None}


async def run_candidate_code(language: str | None, code: str, harness: dict) -> dict:
    """Run `code` on the question's examples (`harness` is tools.questions.load_code_harness's dict) and judge each
    answer. One paid Judge0 submission, except when the language has no harness (not_run, nothing sent).

    Never raises for the candidate's code or the sandbox: any failure becomes a status ("error", "compile_error",
    "not_run"), so the turn always goes on.
    """
    language = language or ""
    if language not in LANGUAGES:
        return _not_run(language, f"no harness for the language {language!r}")
    spec = harness["spec"]
    inputs = [example["input"] for example in harness["examples"]]
    expected = [example["expected"] for example in harness["examples"]]

    # 1. build and run the program
    try:
        outcome = await run_program(language, build(language, spec, inputs, code))
    except CodeRunnerError as exc:
        log.warning("code run not done: %s", exc)
        return _not_run(language, "the sandbox didn't answer")
    if outcome.outcome == "internal_error":
        return _not_run(language, "the sandbox failed")

    run = {"language": language, "status": "", "summary": "", "examples": [], "load_error": None,
           "compile_error": None, "program_error": None, "seconds": outcome.seconds}
    if outcome.outcome == "compile_error":
        run["status"] = "compile_error"
        run["compile_error"] = compile_errors(language, outcome.error)
    else:
        # 2. judge each example. In a thread: validate mode runs our validate() in a subprocess, which blocks.
        program_error = program_error_text(outcome.error)
        try:
            verdict = await asyncio.to_thread(
                judge, spec["kind"], harness["compare"], inputs, expected, parse_output(outcome.stdout),
                harness["validate_code"] or "", program_error,
            )
        except RuntimeError as exc:   # our validate() itself failed: not the candidate's fault
            log.warning("code run not judged: %s", exc)
            return _not_run(language, "the answers couldn't be checked")
        run["status"] = verdict["status"]
        run["examples"] = verdict["examples"]
        run["load_error"] = verdict["load_error"]
        # the program died before any example started (no record at all): keep the sandbox's reason
        if (outcome.outcome != "accepted" and not verdict["load_error"]
                and all(example["status"] == "not_run" for example in verdict["examples"])):
            run["status"] = "error"
            run["program_error"] = program_error or outcome.outcome.replace("_", " ")

    run["summary"] = summarize(run, inputs, spec["kind"])
    return run


if __name__ == "__main__":
    # Free checks of the summary text (no sandbox call). From server/:
    #     .venv/Scripts/python.exe -m code_execution
    lru_input = {"operations": ["LRUCache", "put", "get"], "arguments": [[2], [1, 1], [1]]}
    failing = {"language": "python", "status": "fail", "load_error": None, "compile_error": None,
               "examples": [{"example": 0, "status": "fail", "got": [None, None, 2], "expected": [None, None, 1],
                             "call": 3},
                            {"example": 1, "status": "pass"}]}
    text = summarize(failing, [lru_input, lru_input], "class")
    assert text == ("Their python code was run on the problem's 2 examples: 1 passed, 1 failed.\n"
                    "Example 1: FAIL at call 3, get(1): returned 2, expected 1.\n"
                    "Example 2: PASS."), text
    crashed = {"language": "cpp", "status": "error", "load_error": None, "compile_error": None,
               "examples": [{"example": 0, "status": "error", "error": "time limit exceeded", "line": None},
                            {"example": 1, "status": "not_run"}]}
    assert "Example 1: ERROR: time limit exceeded." in summarize(crashed, [{}, {}], "function")
    assert "Example 2: NOT RUN" in summarize(crashed, [{}, {}], "function")
    assert summarize(_not_run("ruby", "x"), [], "function") == ""
    assert compile_errors("typescript", "script.ts(3,9): error TS1005: ';' expected.") == "line 2: ';' expected"
    died = {"language": "java", "status": "error", "load_error": None, "compile_error": None,
            "program_error": "time limit exceeded", "examples": [{"example": 0, "status": "not_run"}]}
    assert "stopped before any example finished: time limit exceeded" in summarize(died, [{}], "function")
    assert compile_errors("java", "Main.java:5: error: cannot find symbol\n  symbol: x") == "line 5: cannot find symbol"
    assert program_error_text("run.sh: line 1: 3 Segmentation fault (core dumped) ./a.out") == "Segmentation fault"
    assert program_error_text("run.sh: line 1:     3 Aborted                 (core dumped) ./a.out") == "Aborted"
    assert program_error_text("time limit exceeded") == "time limit exceeded"
    assert compile_errors("cpp", "solution.cpp:4:12: error: expected ';' before '}' token") == \
        "line 4: expected ';' before '}' token"
    print("code_execution checks ok")
