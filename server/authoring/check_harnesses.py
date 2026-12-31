"""Checks the JavaScript, TypeScript, Java and C++ harnesses (harness/<language>.py) without any LLM call.

check_bank.py proves the spec and the PYTHON harness on every problem (the reference solution runs through it). The
other languages have no reference solution, so two checks stand in:

    1. SOLUTIONS (the default): hand-written solutions in harness_solutions/<language>/<slug>.<ext>, one per kind
       of problem (plain values, a string list, a char grid, a validate problem, linked lists, trees, a graph, a
       random-pointer list, a quad tree, Guess Number, Mountain Array, in place, both codecs, classes, doubles), run
       through the language's harness: each must PASS every example. A <slug>.wrong.<ext> must FAIL, at the example
       and call WRONG_EXPECTED names (the LRU cache bug from interview 263, in every language).
       TypeScript also runs each JavaScript solution that has no TypeScript one (plain JavaScript is TypeScript).
    2. SWEEP (--sweep): every problem's runnable stub (stub(spec, runnable=True): LeetCode's signature, a body that
       returns a default) must compile and give every example a result. That proves the harness and the starter code
       for all 240 specs, though not the answers.

Python runs here too (`--languages python`): its stubs are the editor's typed starter code, and its solutions are the
hand-written stand-ins check_bank also uses, both run through the Python harness.

Where a program runs: on this machine when the toolchain is here (this Python; node; tsc from client/node_modules;
javac and java), else in Judge0. C++ always runs in Judge0 (no local compiler), and --sandbox sends every language there. A
Judge0 run is a paid submission ($0.0017): the count is printed before any is sent, and a C++ sweep runs one stub
per distinct SHAPE (the spec without its names), not all 240. From server/:

    .venv/Scripts/python.exe -m authoring.check_harnesses                            # solutions, python js ts java
    .venv/Scripts/python.exe -m authoring.check_harnesses --languages cpp            # solutions in C++ (paid)
    .venv/Scripts/python.exe -m authoring.check_harnesses --sweep                    # stubs, python js ts java, all 240
    .venv/Scripts/python.exe -m authoring.check_harnesses --sweep --languages cpp    # stubs, C++, one per shape (paid)
    .venv/Scripts/python.exe -m authoring.check_harnesses --sweep cb-lru-cache --languages java   # slugs go first
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv

import code_runner
from authoring.check_bank import PROBLEMS, load_problems, run_problem
from harness.judge import judge
from harness.languages import build, parse_output, stub

HERE = Path(__file__).resolve().parent
SOLUTIONS = HERE / "harness_solutions"
TSC = HERE.parent.parent / "client" / "node_modules" / "typescript" / "bin" / "tsc"
EXTENSIONS = {"python": "py", "javascript": "js", "typescript": "ts", "java": "java", "cpp": "cpp"}
LOCAL_LANGUAGES = ["python", "javascript", "typescript", "java"]
LOCAL_TIMEOUT_SECONDS = 60
# Judge0 runs at a time
SANDBOX_CONCURRENCY = 5

# <slug>.wrong.<ext> -> where it must fail: interview 263's LRU bug (a new key goes to the back, where eviction
# happens) fails example 1 at call 8, get(1).
WRONG_EXPECTED = {"cb-lru-cache": {"example": 0, "call": 8}}


# --- running one program ----------------------------------------------------------------------------------------

def run_locally(language: str, source: str) -> tuple[str, str, str]:
    """(outcome, stdout, error) for a program run on this machine: our own test code only (stubs and hand-written
    solutions), never a candidate's. outcome is code_runner's: accepted, compile_error, runtime_error, time_limit."""
    with tempfile.TemporaryDirectory() as folder:
        def step(command: list[str]) -> subprocess.CompletedProcess:
            return subprocess.run(command, cwd=folder, capture_output=True, text=True, encoding="utf-8",
                                  timeout=LOCAL_TIMEOUT_SECONDS)
        try:
            if language == "python":
                Path(folder, "script.py").write_text(source, encoding="utf-8")
                done = step([sys.executable, "-I", "script.py"])
            elif language == "javascript":
                Path(folder, "script.js").write_text(source, encoding="utf-8")
                done = step(["node", "script.js"])
            elif language == "typescript":
                Path(folder, "script.ts").write_text(source, encoding="utf-8")
                options = code_runner.COMPILER_OPTIONS["typescript"].split()
                compiled = step(["node", str(TSC), *options, "script.ts"])
                if compiled.returncode:
                    return "compile_error", "", (compiled.stdout + compiled.stderr).strip()
                done = step(["node", "script.js"])
            else:
                Path(folder, "Main.java").write_text(source, encoding="utf-8")
                compiled = step(["javac", "-encoding", "UTF-8", "-nowarn", "Main.java"])
                if compiled.returncode:
                    return "compile_error", "", compiled.stderr.strip()
                done = step(["java", "-Xss64m", "Main"])
        except subprocess.TimeoutExpired:
            return "time_limit", "", f"timed out after {LOCAL_TIMEOUT_SECONDS}s"
    error_lines = done.stderr.strip().splitlines()
    outcome = "accepted" if done.returncode == 0 else "runtime_error"
    return outcome, done.stdout, error_lines[-1] if error_lines and outcome != "accepted" else ""


async def run_all(jobs: list[tuple[str, str]], sandbox: bool) -> list[tuple[str, str, str]]:
    """Runs (language, source) jobs: locally in threads, or in Judge0 a few at a time. Results in order."""
    local = [i for i, (language, _) in enumerate(jobs) if language in LOCAL_LANGUAGES and not sandbox]
    remote = [i for i in range(len(jobs)) if i not in set(local)]
    results: list = [None] * len(jobs)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for i, result in zip(local, pool.map(lambda i: run_locally(*jobs[i]), local)):
            results[i] = result
    limit = asyncio.Semaphore(SANDBOX_CONCURRENCY)

    async def remote_run(i: int) -> None:
        async with limit:
            try:
                outcome = await code_runner.run_program(*jobs[i])
                results[i] = (outcome.outcome, outcome.stdout, outcome.error)
            except code_runner.CodeRunnerError as error:
                results[i] = ("internal_error", "", str(error))
    await asyncio.gather(*(remote_run(i) for i in remote))
    return results


def paid_count(jobs: list[tuple[str, str]], sandbox: bool) -> int:
    return sum(1 for language, _ in jobs if sandbox or language not in LOCAL_LANGUAGES)


# --- check 1: hand-written solutions ----------------------------------------------------------------------------

def solution_files(language: str) -> list[tuple[str, Path, bool]]:
    """(slug, file, is_wrong) for a language: its own folder, plus, for TypeScript, the JavaScript ones it lacks."""
    folders = [SOLUTIONS / language]
    if language == "typescript":
        folders.append(SOLUTIONS / "javascript")
    files, seen = [], set()
    for folder in folders:
        for path in sorted(folder.glob("cb-*.*")):
            slug, _, rest = path.name.partition(".")
            key = (slug, rest.startswith("wrong."))
            if key not in seen:
                seen.add(key)
                files.append((slug, path, key[1]))
    return files


def check_solutions(languages: list[str], sandbox: bool) -> int:
    """Check 1. Returns the number of failures."""
    cases = [(language, slug, path, wrong) for language in languages for slug, path, wrong in solution_files(language)]
    problems = {slug: json.loads((PROBLEMS / f"{slug}.json").read_text(encoding="utf-8"))
                for _, slug, _, _ in cases}
    jobs = []
    for language, slug, path, _ in cases:
        problem = problems[slug]
        inputs = [example["input"] for example in problem["examples"]]
        jobs.append((language, build(language, problem["harness"], inputs, path.read_text(encoding="utf-8"))))
    paid = paid_count(jobs, sandbox)
    print(f"{len(jobs)} solution runs, {paid} of them in Judge0 (${paid * 0.0017:.3f})", flush=True)

    # 1. the expected results: the reference solution's, computed now (so they can't be stale)
    expected = {}
    for slug, problem in problems.items():
        report = run_problem(problem, {})
        if "error" in report:
            raise SystemExit(f"{slug}: the reference solution didn't run: {report['error']}")
        expected[slug] = report["results"]

    # 2. run everything, then judge each
    results = asyncio.run(run_all(jobs, sandbox))
    failures = 0
    for (language, slug, path, wrong), (outcome, stdout, error) in zip(cases, results):
        problem = problems[slug]
        inputs = [example["input"] for example in problem["examples"]]
        verdict = judge(problem["harness"]["kind"], problem["compare"], inputs, expected[slug],
                        parse_output(stdout), problem.get("validate", ""), program_error=error)
        label = f"{language:10} {path.parent.name}/{path.name}"
        if outcome == "compile_error":
            ok, why = False, f"compile error: {error[:600]}"
        elif wrong:
            first = next((e for e in verdict["examples"] if e["status"] != "pass"), None)
            want = WRONG_EXPECTED.get(slug, {})
            ok = first is not None and first["status"] == "fail" and all(first.get(k) == v for k, v in want.items())
            why = f"expected a fail at {want}, got {json.dumps(first)}"
        else:
            ok = verdict["status"] == "pass"
            why = json.dumps(verdict["load_error"] or [e for e in verdict["examples"] if e["status"] != "pass"])
        failures += not ok
        print(f"{'ok' if ok else 'FAIL':4} {label}" + ("" if ok else f"\n     - {outcome}: {why}"))
    return failures


# --- check 2: the stub sweep ------------------------------------------------------------------------------------

def shape(spec: dict) -> str:
    """A spec without its names: two problems with the same shape build the same harness code but for names.

        shape({"kind": "function", "name": "f", "params": [{"name": "n", "type": "int"}], "returns": "int"})
        -> '{"kind": "function", "params": [{"type": "int"}], "returns": "int"}'
    """
    def strip(value):
        if isinstance(value, dict):
            return {key: strip(item) for key, item in value.items() if key not in ("name",)}
        if isinstance(value, list):
            return [strip(item) for item in value]
        return value
    return json.dumps(strip(spec), sort_keys=True)


def check_sweep(languages: list[str], slugs: list[str], sandbox: bool) -> int:
    """Check 2. Returns the number of failures."""
    problems = load_problems(slugs)
    cases = []
    for language in languages:
        seen = set()
        for problem in problems:
            # a paid run per distinct shape; a free one per problem
            key = shape(problem["harness"])
            if (sandbox or language not in LOCAL_LANGUAGES) and key in seen:
                continue
            seen.add(key)
            cases.append((language, problem))
    jobs = [(language, build(language, problem["harness"], [e["input"] for e in problem["examples"]],
                             stub(language, problem["harness"], runnable=True)))
            for language, problem in cases]
    paid = paid_count(jobs, sandbox)
    print(f"{len(jobs)} stub runs, {paid} of them in Judge0 (${paid * 0.0017:.3f})", flush=True)
    results = asyncio.run(run_all(jobs, sandbox))
    failures = 0
    for (language, problem), (outcome, stdout, error) in zip(cases, results):
        records = parse_output(stdout)
        answered = {record["example"] for record in records if "result" in record}
        problems_seen = [record for record in records if "error" in record or "load_error" in record]
        ok = outcome == "accepted" and not problems_seen and answered == set(range(len(problem["examples"])))
        if not ok:
            failures += 1
            detail = error[:800] if outcome != "accepted" else json.dumps(problems_seen)[:800]
            print(f"FAIL {language:10} {problem['slug']}: {outcome}: {detail}")
    print(f"{len(jobs) - failures} of {len(jobs)} stub runs ok")
    return failures


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--sweep", action="store_true", help="run every problem's runnable stub instead")
    parser.add_argument("--languages", nargs="+", default=LOCAL_LANGUAGES, choices=list(EXTENSIONS))
    parser.add_argument("--sandbox", action="store_true", help="run every language in Judge0 (paid)")
    parser.add_argument("slugs", nargs="*", help="sweep only these problems")
    args = parser.parse_args()
    load_dotenv(HERE.parent / ".env")
    failures = (check_sweep(args.languages, args.slugs, args.sandbox) if args.sweep
                else check_solutions(args.languages, args.sandbox))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    main()
