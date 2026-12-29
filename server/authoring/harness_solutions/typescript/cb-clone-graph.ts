/**
 * Definition for _Node.
 * class _Node {
 *     val: number
 *     neighbors: _Node[]
 * }
 */
function cloneGraph(node: _Node | null): _Node | null {
    if (node === null) return null;
    const copies = new Map<_Node, _Node>();
    const copy = (original: _Node): _Node => {
        const known = copies.get(original);
        if (known) return known;
        const made = new _Node(original.val);
        copies.set(original, made);
        made.neighbors = original.neighbors.map(copy);
        return made;
    };
    return copy(node);
}
