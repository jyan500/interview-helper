def copyRandomList(head):
    copies = {None: None}
    node = head
    while node is not None:
        copies[node] = Node(node.val)
        node = node.next
    node = head
    while node is not None:
        copies[node].next = copies[node.next]
        copies[node].random = copies[node.random]
        node = node.next
    return copies[head]
