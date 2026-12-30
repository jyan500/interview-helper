"""Text helpers for reading a candidate's code before it runs (Java, C++, JavaScript and TypeScript are all C-style)."""
from __future__ import annotations

import re


def without_comments(code: str) -> str:
    """C-style code without its // and /* */ comments. LeetCode's templates hold the node classes' definitions in a
    comment, which mustn't count as their code defining them.

        without_comments("/* class ListNode {} */ int x; // y") -> " int x; "
    """
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.DOTALL)
    return re.sub(r"//[^\n]*", "", code)
