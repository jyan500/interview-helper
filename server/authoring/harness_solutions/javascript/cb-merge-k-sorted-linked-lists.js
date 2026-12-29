// Builds new nodes with `new ListNode(...)`, the class the harness provides.
var mergeKLists = function(lists) {
    const values = [];
    for (let node of lists) {
        while (node) {
            values.push(node.val);
            node = node.next;
        }
    }
    values.sort((a, b) => a - b);
    const dummy = new ListNode(0);
    let tail = dummy;
    for (const value of values) {
        tail.next = new ListNode(value);
        tail = tail.next;
    }
    return dummy.next;
};
