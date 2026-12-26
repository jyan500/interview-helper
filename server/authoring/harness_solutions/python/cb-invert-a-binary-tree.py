def mirrorTree(root):
    if root is None:
        return None
    root.left, root.right = mirrorTree(root.right), mirrorTree(root.left)
    return root
