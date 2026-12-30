"""Runs one program in a real sandbox: Judge0 CE, the hosted SaaS API (through RapidAPI).

WHY A HOSTED SANDBOX. A candidate's code is untrusted input on a deployed server. evals/run_code.py's
restricted subprocess is fine for our own judge's code but says itself it is NOT a sandbox. Judge0 compiles
and runs the code in its own isolated boxes with CPU, wall-clock and memory limits, in every language the
editor offers.

WHY NOT THE MODEL. Interview 263 (LRU cache) showed the interviewer and grader "trace" near-textbook code
as the code its author meant, not the code they wrote, even with thinking on. A real run is a fact.

This module only runs a program and reports what happened. Building the program (the candidate's code plus
a harness that calls it on the examples) and judging its output live elsewhere.

THE API, as checked live on 2026-12-23 (GET /languages, /statuses, /config_info):
    * auth: X-RapidAPI-Key, plus X-RapidAPI-Host = the URL's host name
    * wait=true is DISABLED on this deployment, so a run is POST /submissions -> a token, then polling
      GET /submissions/{token} until the status leaves "In Queue" / "Processing"
    * defaults 5s CPU / 10s wall / 256 MB, which fits example-sized inputs
    * source and output go base64-encoded, so any byte the candidate types survives the round trip

COST: every run is a paid submission ($0.0017 on the current plan). Callers must be wallet-gated routes
(require_user + an ownership check), and there's at most one run per code-bearing turn.

Config, from server/.env (read at call time, like the OpenAI key in routers/common.py, so the app still
boots without it):
    CODE_RUNNER_URL   https://judge0-ce.p.rapidapi.com
    CODE_RUNNER_KEY   the RapidAPI key

Smoke test, 5 paid submissions (one hello-world per language), from server/:
    .venv/Scripts/python.exe -m code_runner
"""
from __future__ import annotations

import asyncio
import base64
import os
import time
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx

# The editor's language slug (client/src/constants.ts CODE_LANGUAGES) -> the Judge0 language id. The newest
# version of each on the live /languages list. Java note: Judge0 compiles the source as Main.java, so the
# harness's entry class must be `public class Main`.
LANGUAGE_IDS = {
    "python": 113,       # Python 3.14.0 (matches the server's own 3.14)
    "javascript": 102,   # Node.js 22.08.0
    # TypeScript 5.0.3. Not 101 ("TypeScript 5.6.2"): its environment doesn't activate, and it compiles with the
    # system's tsc 3.7.4 (checked with --version on 2026-12-28).
    "typescript": 94,
    "java": 91,          # JDK 17.0.6
    "cpp": 105,          # GCC 14.1.0
}

# Judge0's compile command takes these in place of its %s (it's "tsc %s script.ts", "g++ %s main.cpp").
#   typescript: es2022, so Map/Set iterate (the default ES5 target silently breaks `for (... of map)`); its lib
#               only, without the DOM's, whose global `Node` clashes with LeetCode's Node class; and a source map,
#               so the harness can name the candidate's TypeScript line for a runtime error
#   cpp:        C++20 and -O2, as LeetCode compiles
COMPILER_OPTIONS = {
    "typescript": "--target es2022 --lib es2022 --sourceMap",
    "cpp": "-std=gnu++20 -O2",
}

# Judge0 status id -> our outcome. 1/2 (In Queue / Processing) mean "keep polling". 4 (Wrong Answer) only
# happens when expected_output is sent, which we never do: the server compares results itself.
_STATUS_OUTCOMES = {
    3: "accepted",
    5: "time_limit",
    6: "compile_error",
    7: "runtime_error", 8: "runtime_error", 9: "runtime_error",
    10: "runtime_error", 11: "runtime_error", 12: "runtime_error",
    13: "internal_error", 14: "internal_error",
}
_PENDING = {1, 2}
# The error text for a run Judge0 stopped at its time limit (stderr has nothing useful then). judge() puts it on the
# example that was running, so the interviewer can say which one timed out.
TIME_LIMIT_ERROR = "time limit exceeded"

POLL_SECONDS = 0.5
# Covers queueing plus the 10s wall limit plus compiling (Java/C++), with room to spare.
DEADLINE_SECONDS = 30
_FIELDS = "status,stdout,stderr,compile_output,time,memory"


class CodeRunnerError(Exception):
    """The sandbox couldn't give an answer (not configured, HTTP failure, never finished). Not the
    candidate's fault: a caller reports the code as "not run" rather than as broken."""


@dataclass
class RunOutcome:
    """What happened to one program.

    outcome         "accepted" (ran and exited 0), "compile_error", "runtime_error", "time_limit" or
                    "internal_error" (Judge0's own failure)
    stdout          everything the program printed
    error           the useful line: the compiler's message for a compile error, the last stderr line for a
                    runtime error, "time limit exceeded" for a time limit, else ""
    seconds         CPU time Judge0 reports, or None
    """
    outcome: str
    stdout: str
    error: str
    seconds: float | None


def _decode(value: str | None) -> str:
    if not value:
        return ""
    return base64.b64decode(value).decode("utf-8", errors="replace")


def _last_line(text: str) -> str:
    lines = text.strip().splitlines()
    return lines[-1] if lines else ""


def _config() -> tuple[str, dict]:
    """(base URL, auth headers) from server/.env, or CodeRunnerError when either is missing."""
    url = os.environ.get("CODE_RUNNER_URL", "").rstrip("/")
    key = os.environ.get("CODE_RUNNER_KEY", "")
    if not url or not key:
        raise CodeRunnerError("CODE_RUNNER_URL / CODE_RUNNER_KEY are not set in server/.env")
    return url, {"X-RapidAPI-Key": key, "X-RapidAPI-Host": urlparse(url).netloc}


def _to_outcome(result: dict) -> RunOutcome:
    """A finished Judge0 submission (base64 fields) -> RunOutcome.

        {"status": {"id": 11}, "stdout": None, "stderr": "...ZeroDivisionError: division by zero\\n",
         "compile_output": None, "time": "0.02"}
        -> RunOutcome("runtime_error", "", "ZeroDivisionError: division by zero", 0.02)
    """
    outcome = _STATUS_OUTCOMES.get(result["status"]["id"], "internal_error")
    stdout = _decode(result.get("stdout"))
    error = ""
    if outcome == "compile_error":
        error = _decode(result.get("compile_output")).strip()
    elif outcome == "runtime_error":
        error = _last_line(_decode(result.get("stderr")))
    elif outcome == "time_limit":
        error = TIME_LIMIT_ERROR
    seconds = float(result["time"]) if result.get("time") else None
    return RunOutcome(outcome, stdout, error, seconds)


async def run_program(language: str, source: str) -> RunOutcome:
    """Compile and run `source` in `language` (an editor slug) in Judge0. One paid submission.

        await run_program("python", "print(6 * 7)") -> RunOutcome("accepted", "42\\n", "", 0.01)

    Raises CodeRunnerError when the language isn't supported or the sandbox gives no answer.
    """
    if language not in LANGUAGE_IDS:
        raise CodeRunnerError(f"no sandbox language for {language!r}")
    url, headers = _config()
    body = {"language_id": LANGUAGE_IDS[language],
            "source_code": base64.b64encode(source.encode("utf-8")).decode("ascii")}
    if language in COMPILER_OPTIONS:
        body["compiler_options"] = COMPILER_OPTIONS[language]

    async with httpx.AsyncClient(base_url=url, headers=headers, timeout=15) as client:
        try:
            # 1. submit: wait=true is off on this deployment, so this returns a token right away
            created = await client.post("/submissions", params={"base64_encoded": "true", "wait": "false"},
                                        json=body)
            created.raise_for_status()
            token = created.json()["token"]

            # 2. poll until Judge0 is done with it
            deadline = time.monotonic() + DEADLINE_SECONDS
            while True:
                await asyncio.sleep(POLL_SECONDS)
                polled = await client.get(f"/submissions/{token}",
                                          params={"base64_encoded": "true", "fields": _FIELDS})
                polled.raise_for_status()
                result = polled.json()
                if result["status"]["id"] not in _PENDING:
                    break
                if time.monotonic() > deadline:
                    raise CodeRunnerError(f"submission {token} didn't finish within {DEADLINE_SECONDS}s")
        except httpx.HTTPError as exc:
            raise CodeRunnerError(f"sandbox request failed: {exc}") from exc

    # 3. a finished submission -> our outcome
    return _to_outcome(result)


if __name__ == "__main__":
    from pathlib import Path

    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent / ".env")

    # Free checks first: the decoding, no network.
    def _b64(text: str) -> str:
        return base64.b64encode(text.encode()).decode()

    assert _to_outcome({"status": {"id": 3}, "stdout": _b64("42\n"), "time": "0.01"}) == \
        RunOutcome("accepted", "42\n", "", 0.01)
    assert _to_outcome({"status": {"id": 11}, "stderr": _b64("Traceback\nZeroDivisionError: x\n")}).error == \
        "ZeroDivisionError: x"
    assert _to_outcome({"status": {"id": 6}, "compile_output": _b64("main.cpp:1: error\n")}) == \
        RunOutcome("compile_error", "", "main.cpp:1: error", None)
    assert _to_outcome({"status": {"id": 5}}) == RunOutcome("time_limit", "", "time limit exceeded", None)
    assert _to_outcome({"status": {"id": 99}}).outcome == "internal_error"

    # Then the paid part: one hello-world per language (5 submissions).
    hello = {
        "python": "print('hello from python')",
        "javascript": "console.log('hello from javascript');",
        "typescript": "const who: string = 'typescript';\nconsole.log(`hello from ${who}`);",
        "java": "public class Main {\n    public static void main(String[] args) {\n"
                "        System.out.println(\"hello from java\");\n    }\n}",
        "cpp": "#include <iostream>\nint main() {\n    std::cout << \"hello from cpp\" << std::endl;\n}",
    }

    async def _smoke():
        for language, source in hello.items():
            started = time.perf_counter()
            run = await run_program(language, source)
            print(f"{language:<11} {run.outcome:<14} {time.perf_counter() - started:5.1f}s  "
                  f"{run.stdout.strip()!r} {run.error!r}")
            assert run.outcome == "accepted" and run.stdout.strip() == f"hello from {language}", run

    asyncio.run(_smoke())
    print("all five languages ran")
