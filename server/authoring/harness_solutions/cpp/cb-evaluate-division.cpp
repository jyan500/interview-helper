class Solution {
    unordered_map<string, vector<pair<string, double>>> graph;

    double solve(const string& from, const string& to, unordered_set<string>& seen) {
        if (from == to) return 1.0;
        seen.insert(from);
        for (auto& [next, value] : graph[from]) {
            if (seen.count(next)) continue;
            double rest = solve(next, to, seen);
            if (rest != -1.0) return value * rest;
        }
        return -1.0;
    }

public:
    vector<double> calcEquation(vector<vector<string>>& equations, vector<double>& values,
                                vector<vector<string>>& queries) {
        for (size_t i = 0; i < equations.size(); i++) {
            graph[equations[i][0]].push_back({equations[i][1], values[i]});
            graph[equations[i][1]].push_back({equations[i][0], 1 / values[i]});
        }
        vector<double> answers;
        for (auto& query : queries) {
            unordered_set<string> seen;
            bool known = graph.count(query[0]) && graph.count(query[1]);
            answers.push_back(known ? solve(query[0], query[1], seen) : -1.0);
        }
        return answers;
    }
};
