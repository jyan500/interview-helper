"""Checks the hand-written coding bank (authoring/problems/*.json) without any LLM call, and writes what a reviewer reads.

Each problem file holds the statement, two example INPUTS and their explanations, and three pieces of Python:
    solve         the optimal solution; it computes every example's result (no result is ever typed in)
    brute         an obviously correct, slow solution
    random_input  def random_input(rng): returns one small valid input as a dict of arguments
    validate      only with "compare": "validate", for a problem with several correct answers:
                  def validate(answer, **arguments) -> str, "" when answer is correct for the input, else why not.
                  Every solution's answer (solve, brute, the blind reader's) must pass it, instead of matching solve.
    check_input   optional: def check_input(**arguments) -> str, "" when the input keeps the problem's constraints,
                  else why not. Run on the examples and the random inputs, so a hand-written example can't break the
                  rules its own statement sets (a 3 by 3 grid "holding 0 to 8 once" once had a 9 in it).
    diagram       optional: def diagram(**arguments) -> str, an ASCII picture of an example, drawn from its input by
                  code (drawing.py's helpers are available) so it can't disagree with it. Drawn for the examples
                  listed in "diagram_examples" (0-based) and shown under each one's explanation.

The checks, per problem:
    1. find_unsafe (evals/run_code.py) on every piece of code
    2. solve and brute agree on the examples and on RANDOM_CASES random inputs
    3. the blind reader's solution (authoring/blind/<slug>.json, written by a subagent that saw only the statement
       and the example inputs) agrees too, and it guessed no rule
    4. explanations: no hedging or rambling (evals/checks.py), and every number they cite appears in the input or
       the result (a warning, since a position or count can be fine)

Writes authoring/coding_bank_review.md (failures first) and authoring/coding_bank.json (the checked problems with
computed results and the rendered text, which phase 2 seeds). From server/:
    .venv/Scripts/python.exe -m authoring.check_bank                 # every problem
    .venv/Scripts/python.exe -m authoring.check_bank cb-two-integer-sum
    .venv/Scripts/python.exe -m authoring.check_bank --blind-packet cb-a cb-b   # what the blind reader gets
    .venv/Scripts/python.exe -m authoring.check_bank --self-test      # catches a planted bug
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from evals.checks import find_rambling
from evals.run_code import find_unsafe
from simulation import render_constraints, render_examples, render_statement

HERE = Path(__file__).resolve().parent
PROBLEMS = HERE / "problems"
BLIND = HERE / "blind"
RANDOM_CASES = 300
TIMEOUT_SECONDS = 120
EXAMPLE_COUNT = 2
# draw_tree / draw_grid, available to every problem's diagram function
DRAWING_HELPERS = (HERE / "drawing.py").read_text(encoding="utf-8")
# How two results are compared: "exact", "unordered" (a list in any order), "unordered_nested" (a list of lists,
# both levels in any order, e.g. groups of anagrams), or "validate" (several correct answers: each solution's answer
# must pass the problem's own validate function).
COMPARE_MODES = {"exact", "unordered", "unordered_nested", "validate"}
REQUIRED_KEYS = {"slug", "title", "level", "category", "source_name", "text", "signature", "constraints",
                 "examples", "solve", "brute", "random_input", "compare"}

# The child process: runs every solution on the examples and the random inputs, and reports results and the first
# disagreement. Inputs are deep-copied per call, since a solution may change its arguments in place.
_CHILD = """
import copy, json, random, sys
job = json.load(sys.stdin)

def load(code, name):
    namespace = {"__name__": "authoring"}
    exec(code, namespace)
    return namespace[name]

def normalize(value, mode):
    if mode == "unordered":
        return sorted(value, key=lambda item: json.dumps(item, sort_keys=True))
    if mode == "unordered_nested":
        inner = [sorted(group, key=lambda item: json.dumps(item, sort_keys=True)) for group in value]
        return sorted(inner, key=lambda item: json.dumps(item, sort_keys=True))
    return value

def call(function, arguments):
    return function(**copy.deepcopy(arguments))

solve = load(job["solve"], "solve")
draw = load(job["helpers"] + "\\n" + job["diagram"], "diagram") if job["diagram"] else None
others = {name: load(code, "solve") for name, code in job["others"].items()}
mode = job["compare"]
validate = load(job["validate"], "validate") if mode == "validate" else None
check_input = load(job["check_input"], "check_input") if job["check_input"] else None
report = {"results": [], "mismatch": None, "bad_input": None, "cases": 0, "diagrams": []}

# 1. the examples: solve's result is THE result
cases = [("example %d" % (i + 1), arguments) for i, arguments in enumerate(job["examples"])]
for i, (label, arguments) in enumerate(cases):
    report["results"].append(call(solve, arguments))
    report["diagrams"].append(call(draw, arguments) if draw and i in job["diagram_examples"] else None)

# 2. random inputs
make_input = load(job["random_input"], "random_input")
rng = random.Random(job["seed"])
cases += [("random input", make_input(rng)) for _ in range(job["random_cases"])]

for label, arguments in cases:
    if check_input:
        why = check_input(**copy.deepcopy(arguments))
        if why:
            report["bad_input"] = {"case": label, "input": arguments, "why": why}
            break
    if validate:
        # several correct answers: each solution's own answer must be one of them
        for name, function in [("solve", solve), *others.items()]:
            answer = call(function, arguments)
            why = validate(copy.deepcopy(answer), **copy.deepcopy(arguments))
            if why:
                report["mismatch"] = {"case": label, "input": arguments, "solve": "(any correct answer)",
                                      "other": name, "got": answer, "why": why}
                break
    else:
        expected = normalize(call(solve, arguments), mode)
        for name, other in others.items():
            got = normalize(call(other, arguments), mode)
            if got != expected:
                report["mismatch"] = {"case": label, "input": arguments, "solve": expected, "other": name, "got": got}
                break
    report["cases"] += 1
    if report["mismatch"]:
        break
sys.stdout.write("\\n" + json.dumps(report))
"""


def run_problem(problem: dict, others: dict[str, str]) -> dict:
    """Run solve against `others` ({name: code}) in one restricted process. Returns the child's report, or
    {"error": why}."""
    pieces = [("solve", problem["solve"]), ("random_input", problem["random_input"]), *others.items()]
    if problem.get("diagram"):
        pieces += [("diagram", problem["diagram"]), ("drawing helpers", DRAWING_HELPERS)]
    for key in ("validate", "check_input"):
        if problem.get(key):
            pieces.append((key, problem[key]))
    for name, code in pieces:
        unsafe = find_unsafe(code)
        if unsafe:
            return {"error": f"{name} refused: {unsafe}"}
    environment = {}
    if "SYSTEMROOT" in os.environ:
        environment["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
    job = json.dumps({"solve": problem["solve"], "others": others, "random_input": problem["random_input"],
                      "examples": [example["input"] for example in problem["examples"]],
                      "compare": problem["compare"], "seed": problem["slug"], "random_cases": RANDOM_CASES,
                      "diagram": problem.get("diagram", ""), "helpers": DRAWING_HELPERS,
                      "validate": problem.get("validate", ""), "check_input": problem.get("check_input", ""), "diagram_examples": problem.get("diagram_examples", [])})
    # the base interpreter, as in evals/run_code.py, so a timeout stops the process that runs the code
    interpreter = getattr(sys, "_base_executable", sys.executable)
    with tempfile.TemporaryDirectory() as empty_dir:
        try:
            done = subprocess.run([interpreter, "-I", "-c", _CHILD], input=job, capture_output=True, text=True,
                                  cwd=empty_dir, env=environment, timeout=TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired:
            return {"error": f"timed out after {TIMEOUT_SECONDS}s"}
    if done.returncode != 0:
        error_lines = done.stderr.strip().splitlines()
        return {"error": error_lines[-1] if error_lines else f"exit code {done.returncode}"}
    return json.loads(done.stdout.splitlines()[-1])


def numbers_in(value) -> set[str]:
    """Every integer written anywhere in a JSON value, as text: {"a": [3, -1], "s": "x2"} -> {"3", "-1", "2"}"""
    return set(re.findall(r"-?\d+", json.dumps(value)))


def unsupported_numbers(explanation: str, example_input: dict, result) -> list[str]:
    """Numbers an explanation cites that appear in neither the input nor the result. Small counts and positions
    can be legitimate, so this only warns."""
    known = numbers_in(example_input) | numbers_in(result)
    cited = re.findall(r"(?<![\w.])-?\d+(?![\w.])", explanation)
    return [number for number in dict.fromkeys(cited) if number not in known]


def check_problem(problem: dict) -> dict:
    """Every check on one problem. Returns {"failures": [...], "warnings": [...], "results": [...], "cases": n}."""
    failures, warnings = [], []

    # 1. the file's shape
    missing = REQUIRED_KEYS - set(problem)
    if missing:
        return {"failures": [f"missing keys: {sorted(missing)}"], "warnings": [], "results": [], "cases": 0}
    if problem["compare"] not in COMPARE_MODES:
        failures.append(f"unknown compare mode {problem['compare']!r}")
    if (problem["compare"] == "validate") != bool(problem.get("validate")):
        failures.append('a validate function goes with "compare": "validate", and only with it')
    if len(problem["examples"]) != EXAMPLE_COUNT:
        failures.append(f"{len(problem['examples'])} examples, not {EXAMPLE_COUNT}")

    # 2. the code: solve against brute, and against the blind reader's solution when there is one
    others = {"brute": problem["brute"]}
    blind_path = BLIND / f"{problem['slug']}.json"
    blind = None
    if blind_path.exists():
        blind = json.loads(blind_path.read_text(encoding="utf-8"))
        others["blind reader"] = blind["code"]
        for rule in blind.get("guessed_rules", []):
            failures.append(f"the blind reader had to guess a rule: {rule}")
    else:
        warnings.append("no blind read yet")
    report = run_problem(problem, others)
    if "error" in report:
        failures.append(f"code didn't run: {report['error']}")
        return {"failures": failures, "warnings": warnings, "results": [], "cases": 0}
    if report["bad_input"]:
        b = report["bad_input"]
        failures.append(f"{b['case']} breaks the problem's constraints ({b['why']}): {json.dumps(b['input'])}")
    if report["mismatch"]:
        m = report["mismatch"]
        if "why" in m:
            failures.append(f"{m['other']} gave an incorrect answer on {m['case']} {json.dumps(m['input'])}: "
                            f"{json.dumps(m['got'])} ({m['why']})")
        else:
            failures.append(f"{m['other']} disagrees with solve on {m['case']} {json.dumps(m['input'])}: "
                            f"solve {json.dumps(m['solve'])}, {m['other']} {json.dumps(m['got'])}")

    # 3. the explanations, against the computed results
    for i, (example, result) in enumerate(zip(problem["examples"], report["results"]), start=1):
        rambling = find_rambling(example["explanation"])
        if rambling:
            failures.append(f"example {i} explanation rambles: {rambling}")
        unsupported = unsupported_numbers(example["explanation"], example["input"], result)
        if unsupported:
            warnings.append(f"example {i} explanation cites numbers not in its input or result: {unsupported}")
    return {"failures": failures, "warnings": warnings, "results": report["results"], "cases": report["cases"],
            "diagrams": report["diagrams"]}


def render_text(problem: dict, results: list, diagrams: list) -> str:
    """The question text exactly as the app stores it (simulation.py's renderers). An example's diagram goes in a code
    block under that example's explanation, so the app shows it in a fixed-width font and speech skips it."""
    examples = []
    for example, result, diagram in zip(problem["examples"], results, diagrams):
        explanation = example["explanation"]
        if diagram:
            explanation += f"\n```\n{diagram.rstrip()}\n```"
        examples.append({"input": json.dumps(example["input"]), "explanation": explanation,
                         "result": json.dumps(result)})
    return (f"{render_statement(problem)}\n\n{render_examples(examples)}"
            f"\n\n{render_constraints(problem['constraints'])}")


def blind_packet(problem: dict) -> str:
    """What the blind reader sees: the statement, signature, constraints and example inputs. No results,
    explanations or solutions."""
    inputs = "\n".join(f"{i}. {json.dumps(example['input'])}" for i, example in enumerate(problem["examples"], 1))
    return (f"## {problem['slug']}\n\n{render_statement(problem)}\n\n{render_constraints(problem['constraints'])}"
            f"\n\nExample inputs (results not given):\n{inputs}\n")


def load_problems(slugs: list[str]) -> list[dict]:
    paths = sorted(PROBLEMS.glob("cb-*.json"))
    if slugs:
        paths = [PROBLEMS / f"{slug}.json" for slug in slugs]
    return [json.loads(path.read_text(encoding="utf-8")) for path in paths]


def main(slugs: list[str]) -> None:
    problems = load_problems(slugs)
    checked = []
    for problem in problems:
        outcome = check_problem(problem)
        checked.append((problem, outcome))
        status = "FAIL" if outcome["failures"] else "ok"
        print(f"{status:4} {problem['slug']}: {outcome['cases']} cases"
              + "".join(f"\n     - {f}" for f in outcome["failures"])
              + "".join(f"\n     ~ {w}" for w in outcome["warnings"]))

    # failures first, then warnings, then clean
    checked.sort(key=lambda pair: (not pair[1]["failures"], not pair[1]["warnings"], pair[0]["slug"]))
    lines = ["# Coding bank review", "",
             f"{len(checked)} problems; {sum(1 for _, o in checked if o['failures'])} failing. Each was run against "
             f"its brute-force solution on its examples and {RANDOM_CASES} random inputs.", ""]
    bank = []
    for problem, outcome in checked:
        lines += [f"## {problem['title']} ({problem['slug']})", "",
                  f"{problem['level']} · {problem['category']} · based on {problem['source_name']} · "
                  f"brief: problems/{problem['slug']}.md", ""]
        lines += [f"- **FAIL:** {failure}" for failure in outcome["failures"]]
        lines += [f"- warning: {warning}" for warning in outcome["warnings"]]
        if outcome["results"]:
            text = render_text(problem, outcome["results"], outcome["diagrams"])
            lines += ["", text]
            if not outcome["failures"]:
                bank.append({"slug": problem["slug"], "title": problem["title"], "level": problem["level"],
                             "category": problem["category"], "text": text, "results": outcome["results"]})
        lines += ["", "---", ""]
    (HERE / "coding_bank_review.md").write_text("\n".join(lines), encoding="utf-8")
    (HERE / "coding_bank.json").write_text(json.dumps(bank, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nwrote coding_bank_review.md and coding_bank.json ({len(bank)} passing)")


def self_test() -> None:
    """The checker must pass a correct problem and catch a planted bug, a guessed rule and a rambling explanation."""
    good = {
        "slug": "cb-self-test", "title": "Pair With Target Sum", "level": "entry", "category": "Arrays & Hashing",
        "source_name": "Two Sum", "text": "Return the indices of two different positions whose values add up to "
        "target.", "signature": "pairSum(nums: list of integers, target: integer) -> list of two integers",
        "constraints": ["Exactly one pair adds up to target."],
        "examples": [{"input": {"nums": [2, 7, 11], "target": 9}, "explanation": "2 + 7 = 9."},
                     {"input": {"nums": [3, 3], "target": 6}, "explanation": "3 + 3 = 6."}],
        "solve": "def solve(nums, target):\n    seen = {}\n    for i, n in enumerate(nums):\n"
                 "        if target - n in seen:\n            return [seen[target - n], i]\n        seen[n] = i",
        "brute": "def solve(nums, target):\n    for i in range(len(nums)):\n        for j in range(i + 1, len(nums)):\n"
                 "            if nums[i] + nums[j] == target:\n                return [i, j]",
        # keeps the statement's promise: draws again until exactly one pair adds up to the target
        "random_input": "def random_input(rng):\n    while True:\n        n = rng.randint(2, 6)\n"
                        "        nums = rng.sample(range(-20, 20), n)\n        i, j = sorted(rng.sample(range(n), 2))\n"
                        "        target = nums[i] + nums[j]\n"
                        "        pairs = [1 for a in range(n) for b in range(a + 1, n) if nums[a] + nums[b] == target]\n"
                        "        if len(pairs) == 1:\n            return {'nums': nums, 'target': target}",
        "compare": "exact",
    }
    outcome = check_problem(good)
    assert outcome["results"] == [[0, 1], [0, 1]], outcome
    assert not outcome["failures"], outcome["failures"]
    bugged = dict(good, solve=good["solve"].replace("seen[n] = i", "seen[n] = i + 1"))
    assert any("disagrees" in f for f in check_problem(bugged)["failures"]), "planted bug not caught"
    rambling = dict(good, examples=[{"input": {"nums": [2, 7, 11], "target": 9},
                                     "explanation": "2 + 11? Wait, no: 2 + 7 = 9."}, good["examples"][1]])
    assert any("rambles" in f for f in check_problem(rambling)["failures"])
    # several correct answers: any pair of positions adding up to target
    any_pair = dict(good, compare="validate", constraints=["At least one pair adds up to target."],
                    validate="def validate(answer, nums, target):\n    i, j = answer\n"
                             "    if not (0 <= i < j < len(nums)):\n        return 'not two increasing positions'\n"
                             "    return '' if nums[i] + nums[j] == target else 'they do not add up to target'",
                    brute=good["brute"].replace("for i in range(len(nums)):", "for i in reversed(range(len(nums))):"))
    assert not check_problem(any_pair)["failures"], check_problem(any_pair)["failures"]
    wrong_pair = dict(any_pair, brute="def solve(nums, target):\n    return [0, 1]")
    assert any("incorrect answer" in f for f in check_problem(wrong_pair)["failures"]), "invalid answer not caught"
    # an example that breaks the statement's own rules
    checked_input = dict(good, check_input="def check_input(nums, target):\n"
                                           "    return '' if all(-50 <= n <= 50 for n in nums) else 'value out of range'")
    assert not check_problem(checked_input)["failures"], check_problem(checked_input)["failures"]
    bad_example = dict(checked_input, examples=[good["examples"][0], {"input": {"nums": [3, 99], "target": 102},
                                                                      "explanation": "3 + 99 = 102."}])
    assert any("breaks the problem's constraints" in f for f in check_problem(bad_example)["failures"])
    unsupported = unsupported_numbers("Values 2 and 8 add up to 9.", {"nums": [2, 7], "target": 9}, [0, 1])
    assert unsupported == ["8"], unsupported
    assert "refused" in run_problem(dict(good, solve="import os\ndef solve(nums, target): return 0"), {})["error"]
    print("self-test ok; correct problem:", outcome["failures"] or "no failures", outcome["warnings"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("slugs", nargs="*", help="problem slugs to check (default: all)")
    parser.add_argument("--blind-packet", action="store_true", help="print what the blind reader gets")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.blind_packet:
        print("\n".join(blind_packet(problem) for problem in load_problems(args.slugs)))
    else:
        main(args.slugs)
