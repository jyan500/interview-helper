def buildTree(preorder, inorder):
    position = {value: i for i, value in enumerate(inorder)}
    next_root = iter(preorder)

    def build(low, high):
        if low > high:
            return None
        value = next(next_root)
        node = TreeNode(value)
        node.left = build(low, position[value] - 1)
        node.right = build(position[value] + 1, high)
        return node
    return build(0, len(inorder) - 1)
