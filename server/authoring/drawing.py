"""Drawing helpers for problem diagrams. check_bank.py runs this file's source in the restricted child process before
a problem's `diagram` function, so a diagram can call draw_tree / draw_grid. Plain code, no imports, so find_unsafe
accepts it.

    draw_tree([3, 9, 20, None, None, 15, 7]) ->
          3___
         /    \\
        9     20
             /  \\
            15   7
"""


def build_tree(values):
    """A level-order list (None = missing child, children listed only for present nodes) as nested [value, left,
    right] lists, or None for an empty tree."""
    if not values or values[0] is None:
        return None
    root = [values[0], None, None]
    present = [root]
    slot = 1
    k = 0
    while k < len(present) and slot < len(values):
        parent = present[k]
        for side in (1, 2):
            if slot < len(values) and values[slot] is not None:
                child = [values[slot], None, None]
                parent[side] = child
                present.append(child)
            slot += 1
        k += 1
    return root


def _box(node):
    """The drawing of one subtree: (lines, width, start and end column of its root's label)."""
    if node is None:
        return [], 0, 0, 0
    label = str(node[0])
    left_lines, left_width, left_start, left_end = _box(node[1])
    right_lines, right_width, right_start, right_end = _box(node[2])
    top, edges = [], []
    gap_width = len(label)

    # 1. the left child: underscores from above it to the label, and a "/" over it
    if left_width > 0:
        left_root = (left_start + left_end) // 2 + 1
        top.append(" " * (left_root + 1) + "_" * (left_width - left_root))
        edges.append(" " * left_root + "/" + " " * (left_width - left_root))
        root_start = left_width + 1
        gap_width += 1
    else:
        root_start = 0

    # 2. the label itself
    top.append(label)
    edges.append(" " * len(label))

    # 3. the right child, mirrored
    if right_width > 0:
        right_root = (right_start + right_end) // 2
        top.append("_" * right_root + " " * (right_width - right_root + 1))
        edges.append(" " * right_root + "\\" + " " * (right_width - right_root))
        gap_width += 1

    # 4. the two subtrees side by side under it
    lines = ["".join(top), "".join(edges)]
    gap = " " * gap_width
    for i in range(max(len(left_lines), len(right_lines))):
        left_line = left_lines[i] if i < len(left_lines) else " " * left_width
        right_line = right_lines[i] if i < len(right_lines) else " " * right_width
        lines.append(left_line + gap + right_line)
    return lines, len(lines[0]), root_start, root_start + len(label) - 1


def draw_tree(values):
    """A level-order tree list as ASCII art, or "(empty tree)"."""
    lines = _box(build_tree(values))[0]
    if not lines:
        return "(empty tree)"
    # a leaf's edge row is blank; drop blank rows and trailing spaces
    return "\n".join(line.rstrip() for line in lines if line.strip())


def draw_grid(rows):
    """A matrix as aligned columns: [[1, 10], [100, 2]] -> '  1  10\\n100   2'"""
    width = max(len(str(value)) for row in rows for value in row)
    return "\n".join(" ".join(str(value).rjust(width) for value in row) for row in rows)
