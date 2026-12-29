"""Builds the Python program that runs a candidate's code on a problem's examples.

The program is harness/python_runner.py's text plus a header holding the data, ended by a call to its main():

    SPEC = json.loads('{"kind": "function", ...}')
    INPUTS = json.loads('[{"n": 2}, {"n": 3}]')
    CANDIDATE = 'def countWays(n):\\n    ...'
    <python_runner.py>
    main(SPEC, INPUTS, CANDIDATE, SENTINEL)

Everything is embedded with repr(), so no candidate text can end a string early and become code. parse_output reads
the program's stdout back into one record per example (see python_runner.py for the record format).
"""
from __future__ import annotations

import json
from pathlib import Path

RUNNER = (Path(__file__).resolve().parent / "python_runner.py").read_text(encoding="utf-8")

# Marks the harness's own output lines. Fixed for now; Phase 7 makes it random per run, so printed text can't
# pose as a result.
DEFAULT_SENTINEL = "@@harness@@"


def build(spec: dict, example_inputs: list[dict], candidate_code: str, sentinel: str = DEFAULT_SENTINEL) -> str:
    """The whole program, ready for code_runner.run_program("python", ...) or a local interpreter.

        build({"kind": "function", "name": "countWays", ...}, [{"n": 2}], "def countWays(n): return n")
        -> 'import json\\nSPEC = json.loads(...)\\n...\\nmain(SPEC, INPUTS, CANDIDATE, SENTINEL)\\n'
    """
    header = (
        "import json\n"
        f"SPEC = json.loads({json.dumps(spec)!r})\n"
        f"INPUTS = json.loads({json.dumps(example_inputs)!r})\n"
        f"CANDIDATE = {candidate_code!r}\n"
        f"SENTINEL = {sentinel!r}\n"
    )
    return f"{header}\n{RUNNER}\n\nmain(SPEC, INPUTS, CANDIDATE, SENTINEL)\n"


def parse_output(stdout: str, sentinel: str = DEFAULT_SENTINEL) -> list[dict]:
    """The harness's records from a run's stdout, in order; the candidate's own prints are skipped.

        parse_output('hi\\n@@harness@@{"example": 0, "result": 2}\\n') -> [{"example": 0, "result": 2}]
    """
    records = []
    for line in stdout.splitlines():
        if line.startswith(sentinel):
            records.append(json.loads(line[len(sentinel):]))
    return records


if __name__ == "__main__":
    # Free checks of the runner's rules, run in a local interpreter (our own test code only). From server/:
    #     .venv/Scripts/python.exe -m harness.python
    import subprocess
    import sys

    def run(spec, inputs, code):
        done = subprocess.run([sys.executable, "-I", "-c", build(spec, inputs, code)], capture_output=True,
                              text=True, timeout=30)
        return [record for record in parse_output(done.stdout) if "started" not in record]

    def errors(records):
        return [record.get("error") or record.get("load_error") for record in records]

    # 1. a deep copy that hands back an original node
    graph = {"kind": "function", "name": "cloneGraph", "returns": "GraphNode",
             "params": [{"name": "node", "type": "GraphNode", "from": "adjacency"}]}
    assert "reuses nodes" in errors(run(graph, [{"adjacency": [[2], [1]]}], "def cloneGraph(node):\n    return node"))[0]
    random_list = {"kind": "function", "name": "copyRandomList", "returns": "RandomNode",
                   "params": [{"name": "head", "type": "RandomNode"}]}
    half_copy = ("def copyRandomList(head):\n    copy = Node(head.val)\n    copy.next = head.next\n    return copy")
    assert "reuses nodes" in errors(run(random_list, [{"head": [[1, None], [2, 0]]}], half_copy))[0]

    # 2. the problems' call limits
    guess_spec = {"kind": "function", "name": "guessNumber", "returns": "int", "guess_from": "pick",
                  "params": [{"name": "n", "type": "int"}]}
    linear = "def guessNumber(n):\n    for k in range(1, n + 1):\n        if guess(k) == 0:\n            return k"
    assert "not O(log n)" in errors(run(guess_spec, [{"n": 1000, "pick": 900}], linear))[0]
    assert run(guess_spec, [{"n": 3, "pick": 2}], linear) == [{"example": 0, "result": 2}]   # within the limit
    mountain = {"kind": "function", "name": "findInMountainArray", "returns": "int",
                "params": [{"name": "target", "type": "int"}, {"name": "mountain", "type": "MountainArray"}]}
    scan = ("def findInMountainArray(target, m):\n    for i in range(m.length()):\n"
            "        if m.get(i) == target:\n            return i\n    return -1")
    peak = list(range(150)) + [0]
    assert "more than 100 calls" in errors(run(mountain, [{"target": 140, "mountain": peak}], scan))[0]

    # 3. returned values that aren't answers: a cycle, a set
    list_spec = {"kind": "function", "name": "reverseList", "returns": "ListNode",
                 "params": [{"name": "head", "type": "ListNode"}]}
    loop = "def reverseList(head):\n    head.next = head\n    return head"
    assert "doesn't end" in errors(run(list_spec, [{"head": [1, 2]}], loop))[0]
    set_spec = {"kind": "function", "name": "f", "returns": "int[]", "params": [{"name": "nums", "type": "int[]"}]}
    assert "returned a set" in errors(run(set_spec, [{"nums": [1]}], "def f(nums):\n    return set(nums)"))[0]

    # 4. the candidate's prints don't count, a cyclic input list is built, and exit() is an error, not a stop
    noisy = "def f(nums):\n    print('@@ not a result')\n    return nums"
    assert run(set_spec, [{"nums": [1, 2]}], noisy) == [{"example": 0, "result": [1, 2]}]
    cycle_spec = {"kind": "function", "name": "hasLoop", "returns": "bool",
                  "params": [{"name": "head", "type": "ListNode", "cycle_from": "pos"}]}
    floyd = ("def hasLoop(head):\n    slow = fast = head\n    while fast and fast.next:\n"
             "        slow, fast = slow.next, fast.next.next\n        if slow is fast:\n            return True\n"
             "    return False")
    assert [r["result"] for r in run(cycle_spec, [{"head": [3, 2, 0], "pos": 1}, {"head": [1], "pos": -1}], floyd)] \
        == [True, False]
    assert "SystemExit" in errors(run(set_spec, [{"nums": [1]}], "import sys\nsys.exit(0)"))[0]
    print("python harness checks ok")
