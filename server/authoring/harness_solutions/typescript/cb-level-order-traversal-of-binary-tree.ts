type Level = number[];

function levelOrder(root: TreeNode | null): Level[] {
    const levels: Level[] = [];
    let level: TreeNode[] = root ? [root] : [];
    while (level.length > 0) {
        levels.push(level.map((node: TreeNode) => node.val));
        level = level.flatMap((node: TreeNode) => [node.left, node.right].filter((child): child is TreeNode => child !== null));
    }
    return levels;
}
