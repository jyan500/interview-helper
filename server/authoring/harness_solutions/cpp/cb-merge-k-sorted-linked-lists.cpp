class Solution {
public:
    ListNode* mergeKLists(vector<ListNode*>& lists) {
        auto larger = [](ListNode* a, ListNode* b) { return a->val > b->val; };
        priority_queue<ListNode*, vector<ListNode*>, decltype(larger)> heap(larger);
        for (ListNode* head : lists) if (head) heap.push(head);
        ListNode dummy;
        ListNode* tail = &dummy;
        while (!heap.empty()) {
            ListNode* smallest = heap.top();
            heap.pop();
            tail->next = smallest;
            tail = smallest;
            if (smallest->next) heap.push(smallest->next);
        }
        return dummy.next;
    }
};
