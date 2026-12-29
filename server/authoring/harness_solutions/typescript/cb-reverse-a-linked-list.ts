/**
 * Definition for singly-linked list.
 * class ListNode {
 *     val: number
 *     next: ListNode | null
 *     constructor(val?: number, next?: ListNode | null) { ... }
 * }
 */
function reverseList(head: ListNode | null): ListNode | null {
    let previous: ListNode | null = null;
    let node: ListNode | null = head;
    while (node !== null) {
        const next: ListNode | null = node.next;
        node.next = previous;
        previous = node;
        node = next;
    }
    return previous;
}
