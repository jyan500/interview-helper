class Solution {
public:
    vector<int> findOrder(int n, vector<vector<int>>& prerequisites) {
        vector<vector<int>> after(n);
        vector<int> waiting(n, 0);
        for (auto& pair : prerequisites) {
            after[pair[1]].push_back(pair[0]);
            waiting[pair[0]]++;
        }
        vector<int> ready, order;
        for (int i = 0; i < n; i++) if (waiting[i] == 0) ready.push_back(i);
        while (!ready.empty()) {
            int course = ready.back();
            ready.pop_back();
            order.push_back(course);
            for (int next : after[course]) {
                if (--waiting[next] == 0) ready.push_back(next);
            }
        }
        if ((int) order.size() != n) return {};
        return order;
    }
};
