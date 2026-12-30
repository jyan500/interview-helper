// LeetCode's JavaScript shape: two top-level functions.
var serialize = function(root) {
    const parts = [];
    const walk = (node) => {
        if (!node) {
            parts.push("#");
            return;
        }
        parts.push(String(node.val));
        walk(node.left);
        walk(node.right);
    };
    walk(root);
    return parts.join(",");
};

var deserialize = function(data) {
    const parts = data.split(",");
    let at = 0;
    const read = () => {
        const part = parts[at++];
        if (part === "#") return null;
        const node = new TreeNode(Number(part));
        node.left = read();
        node.right = read();
        return node;
    };
    return read();
};
