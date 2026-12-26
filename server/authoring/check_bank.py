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
and one typed description:
    harness       how a CANDIDATE's code is called and read (harness/spec.py): the entry point's name, typed params and
                  return type, or a class's constructor and methods. The app runs candidates' code through it.

The checks, per problem:
    1. find_unsafe (evals/run_code.py) on every piece of code
    2. solve and brute agree on the examples and on RANDOM_CASES random inputs
    3. the blind reader's solution (authoring/blind/<slug>.json, written by a subagent that saw only the statement
       and the example inputs) agrees too, and it guessed no rule
    4. explanations: no hedging or rambling (evals/checks.py), and every number they cite appears in the input or
       the result (a warning, since a position or count can be fine)
    5. the harness: its spec fits the examples, HARNESS_SAMPLES random inputs and the results, and a candidate-style
       solution run THROUGH the generated Python harness passes every example. That solution is, in order: a
       hand-written one in harness_solutions/python/<slug>.py (the shapes a reference can't stand in for: a graph,
       a random-pointer list, a hidden guess, in-place results, ...), the reference class (class problems), solve
       itself under the entry point's name (plain values), or solve wrapped in converters written independently of
       the harness's own (linked lists and trees), so a converter wrong in both directions can't pass by agreeing
       with itself.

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

import inspect

from evals.checks import find_rambling
from evals.run_code import find_unsafe
from harness import python as python_harness
from harness.judge import judge, normalize
from harness.spec import spec_problems
from simulation import render_constraints, render_examples, render_statement

HERE = Path(__file__).resolve().parent
PROBLEMS = HERE / "problems"
BLIND = HERE / "blind"
HARNESS_SOLUTIONS = HERE / "harness_solutions" / "python"
RANDOM_CASES = 300
TIMEOUT_SECONDS = 120
HARNESS_TIMEOUT_SECONDS = 60
# random inputs the harness spec is checked against (types only, no run), besides the examples
HARNESS_SAMPLES = 50
EXAMPLE_COUNT = 2
# draw_tree / draw_grid, available to every problem's diagram function
DRAWING_HELPERS = (HERE / "drawing.py").read_text(encoding="utf-8")
# How two results are compared: "exact", "unordered" (a list in any order), "unordered_nested" (a list of lists,
# both levels in any order, e.g. groups of anagrams), or "validate" (several correct answers: each solution's answer
# must pass the problem's own validate function).
COMPARE_MODES = {"exact", "unordered", "unordered_nested", "validate"}
REQUIRED_KEYS = {"slug", "title", "level", "category", "source_name", "text", "signature", "constraints",
                 "examples", "solve", "brute", "random_input", "compare", "harness"}

# The child process: runs every solution on the examples and the random inputs, and reports results and the first
# disagreement. Inputs are deep-copied per call, since a solution may change its arguments in place. Its normalize is
# harness/judge.py's, pasted in below, so the bank and the app compare answers with one definition.
_CHILD = """
import copy, json, random, sys
job = json.load(sys.stdin)

def load(code, name):
    namespace = {"__name__": "authoring"}
    exec(code, namespace)
    return namespace[name]

#NORMALIZE#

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
report["samples"] = [copy.deepcopy(arguments) for _, arguments in cases[len(job["examples"]):][:job["samples"]]]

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
""".replace("#NORMALIZE#", inspect.getsource(normalize))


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
                      "samples": HARNESS_SAMPLES,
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


# Converters between the examples' format and real ListNode/TreeNode objects, written separately from the harness's
# (harness/python_runner.py) on purpose: a wrapped reference solution goes through BOTH, so a converter that's wrong in
# a way that undoes itself can't pass. ListNode/TreeNode are the harness's classes, already in the namespace.
_WRAPPER_CONVERTERS = '''
def _w_values(head):
    values = []
    while head is not None:
        values.append(head.val)
        head = head.next
    return values

def _w_chain(values):
    dummy = tail = ListNode(0)
    for value in values:
        tail.next = ListNode(value)
        tail = tail.next
    return dummy.next

def _w_level_order(root):
    values, level = [], [root]
    while any(node is not None for node in level):
        next_level = []
        for node in level:
            values.append(None if node is None else node.val)
            if node is not None:
                next_level += [node.left, node.right]
        level = next_level
    while values and values[-1] is None:
        values.pop()
    return values

def _w_tree(values):
    if not values or values[0] is None:
        return None
    nodes = [None if value is None else TreeNode(value) for value in values]
    parents = [node for node in nodes if node is not None]
    children = iter(nodes[1:])
    for parent in parents:
        parent.left = next(children, None)
        parent.right = next(children, None)
    return nodes[0]

def _w_to_example(type_name, value):
    if type_name == "ListNode":
        return _w_values(value)
    if type_name == "ListNode[]":
        return [_w_values(head) for head in value]
    if type_name == "TreeNode":
        return _w_level_order(value)
    return value

def _w_from_example(type_name, value):
    if type_name == "ListNode":
        return _w_chain(value)
    if type_name == "TreeNode":
        return _w_tree(value)
    return value
'''
# Only these node types can be wrapped; the rest need a hand-written solution.
_WRAPPABLE = {"ListNode", "ListNode[]", "TreeNode"}
_PLAIN_ONLY_KEYS = ("guess_from", "in_place")


def reference_candidate(problem: dict) -> tuple[str, str] | None:
    """(how it was made, Python code) for the candidate-style solution check 5 runs through the harness, or None
    when the problem needs a hand-written one that isn't there yet."""
    spec = problem["harness"]
    hand_written = HARNESS_SOLUTIONS / f"{problem['slug']}.py"
    if hand_written.exists():
        return "hand-written", hand_written.read_text(encoding="utf-8")
    if spec["kind"] in ("class", "codec"):
        # the reference defines the class, or the codec's two functions, under the spec's names
        return "reference", problem["solve"]
    types = [param["type"] for param in spec["params"]] + [spec["returns"]]
    special = any(spec.get(key) for key in _PLAIN_ONLY_KEYS) or any(
        param.get("from") or param.get("cycle_from") for param in spec["params"])
    if special or any(t not in _WRAPPABLE and not t[0].islower() for t in types):
        return None
    if all(t[0].islower() for t in types):
        return "reference", f"{problem['solve']}\n\n{spec['name']} = solve\n"
    # 1. real nodes in -> the examples' format -> solve -> real nodes out, through the independent converters
    param_types = [param["type"] for param in spec["params"]]
    wrapper = (f"\n\ndef {spec['name']}(*args):\n"
               f"    converted = [_w_to_example(t, a) for t, a in zip({param_types!r}, args)]\n"
               f"    return _w_from_example({spec['returns']!r}, solve(*converted))\n")
    return "wrapped reference", problem["solve"] + "\n" + _WRAPPER_CONVERTERS + wrapper


def run_harness_locally(source: str) -> str:
    """Run a generated harness program in a restricted local process (our own code only: the reference or a
    hand-written solution) and return its stdout. Raises RuntimeError on a timeout or a crash outside the
    harness."""
    environment = {}
    if "SYSTEMROOT" in os.environ:
        environment["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
    interpreter = getattr(sys, "_base_executable", sys.executable)
    with tempfile.TemporaryDirectory() as empty_dir:
        try:
            done = subprocess.run([interpreter, "-I", "-c", source], capture_output=True, text=True, cwd=empty_dir,
                                  env=environment, timeout=HARNESS_TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired as error:
            raise RuntimeError(f"timed out after {HARNESS_TIMEOUT_SECONDS}s") from error
    if done.returncode != 0:
        error_lines = done.stderr.strip().splitlines()
        raise RuntimeError(error_lines[-1] if error_lines else f"exit code {done.returncode}")
    return done.stdout


def check_harness(problem: dict, results: list, samples: list, candidate: str | None = None) -> list[str]:
    """Check 5: the spec fits, and a candidate-style solution passes through the Python harness. Returns failures.
    `candidate` overrides reference_candidate (the self-test plants a wrong one)."""
    spec = problem["harness"]
    inputs = [example["input"] for example in problem["examples"]]

    # 1. the spec's types fit the examples, the random samples and the computed results
    problems = spec_problems(spec, inputs + samples, results)
    if problems:
        return [f"harness spec: {problem}" for problem in problems[:3]]

    # 2. a candidate-style solution, through the generated harness
    if candidate is None:
        made = reference_candidate(problem)
        if made is None:
            return [f"harness: needs a hand-written solution in harness_solutions/python/{problem['slug']}.py"]
        how, candidate = made
    else:
        how = "given"
    unsafe = find_unsafe(candidate)
    if unsafe:
        return [f"harness ({how} solution) refused: {unsafe}"]
    try:
        stdout = run_harness_locally(python_harness.build(spec, inputs, candidate))
    except RuntimeError as error:
        return [f"harness ({how} solution) didn't run: {error}"]
    verdict = judge(spec["kind"], problem["compare"], inputs, results, python_harness.parse_output(stdout),
                    problem.get("validate", ""))
    if verdict["status"] == "pass":
        return []
    if verdict["load_error"]:
        return [f"harness ({how} solution) didn't load: {verdict['load_error']}"]
    failures = []
    for example in verdict["examples"]:
        if example["status"] != "pass":
            details = {key: value for key, value in example.items() if key not in ("example", "status")}
            failures.append(f"harness ({how} solution) example {example['example'] + 1} {example['status']}: "
                            f"{json.dumps(details)}")
    return failures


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

    # 5. the harness a candidate's code runs through
    failures += check_harness(problem, report["results"], report["samples"])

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
        "harness": {"kind": "function", "name": "pairSum", "returns": "int[]",
                    "params": [{"name": "nums", "type": "int[]"}, {"name": "target", "type": "int"}]},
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

    # the harness: a wrong candidate fails, a crash names its line, a spec that doesn't fit is caught, and a
    # shape a reference can't stand in for asks for a hand-written solution
    results = outcome["results"]
    wrong = "def pairSum(numbers, goal):\n    return [0, len(numbers) - 1]\n"   # renamed params: called by position
    wrong_failures = check_harness(good, results, [], candidate=wrong)
    assert any("example 1 fail" in f for f in wrong_failures), wrong_failures
    crash = "class Solution:\n    def pairSum(self, nums, target):\n        return nums[99]\n"
    crash_failures = check_harness(good, results, [], candidate=crash)
    assert any("IndexError" in f and '"line": 3' in f for f in crash_failures), crash_failures
    right = "class Solution:\n    def pairSum(self, nums, target):\n        return [0, 1]\n"
    assert check_harness(good, results, [], candidate=right) == []
    mistyped = dict(good, harness=dict(good["harness"], params=[{"name": "nums", "type": "int[]"},
                                                                {"name": "target", "type": "string"}]))
    assert any("harness spec" in f for f in check_harness(mistyped, results, [])), "spec mismatch not caught"
    # a param built from a differently named example key (like clone-graph's node <- adjacency)
    renamed = dict(good, slug="cb-self-test-renamed", harness=dict(good["harness"], params=[
        {"name": "values", "type": "int[]", "from": "nums"}, {"name": "target", "type": "int"}]))
    assert any("hand-written" in f for f in check_harness(renamed, results, []))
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
