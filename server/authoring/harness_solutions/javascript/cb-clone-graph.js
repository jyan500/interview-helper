/**
 * // Definition for a _Node.
 * function _Node(val, neighbors) {
 *    this.val = val === undefined ? 0 : val;
 *    this.neighbors = neighbors === undefined ? [] : neighbors;
 * };
 */
var cloneGraph = function(node) {
    if (!node) return null;
    const copies = new Map();
    const copy = (original) => {
        if (copies.has(original)) return copies.get(original);
        const made = new _Node(original.val);
        copies.set(original, made);
        made.neighbors = original.neighbors.map(copy);
        return made;
    };
    return copy(node);
};
