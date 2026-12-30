// A const member function: the harness reads its signature all the same.
class Solution {
public:
    bool hasLoop(ListNode* head) const {
        ListNode* slow = head;
        ListNode* fast = head;
        while (fast && fast->next) {
            slow = slow->next;
            fast = fast->next->next;
            if (slow == fast) return true;
        }
        return false;
    }
};
