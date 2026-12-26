from collections import deque


class Solution:
    def levelOrder(self, root):
        if root is None:
            return []
        levels, queue = [], deque([root])
        while queue:
            levels.append([node.val for node in queue])
            for _ in range(len(queue)):
                node = queue.popleft()
                for child in (node.left, node.right):
                    if child is not None:
                        queue.append(child)
        return levels
