function serialize(root: TreeNode | null): string {
    if (root === null) return "[]";
    const values: Array<number | null> = [];
    const queue: Array<TreeNode | null> = [root];
    for (let at = 0; at < queue.length; at++) {
        const node = queue[at];
        values.push(node ? node.val : null);
        if (node) queue.push(node.left, node.right);
    }
    return JSON.stringify(values);
}

function deserialize(data: string): TreeNode | null {
    const values: Array<number | null> = JSON.parse(data);
    if (values.length === 0 || values[0] === null) return null;
    const root = new TreeNode(values[0]);
    const queue: TreeNode[] = [root];
    let at = 1;
    for (let head = 0; head < queue.length && at < values.length; head++) {
        const node = queue[head];
        const left = values[at++];
        if (left !== null && left !== undefined) {
            node.left = new TreeNode(left);
            queue.push(node.left);
        }
        const right = values[at++];
        if (right !== null && right !== undefined) {
            node.right = new TreeNode(right);
            queue.push(node.right);
        }
    }
    return root;
}
