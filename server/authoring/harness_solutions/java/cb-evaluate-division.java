// LeetCode's types: List<List<String>> and double[].
class Solution {
    public double[] calcEquation(List<List<String>> equations, double[] values, List<List<String>> queries) {
        Map<String, Map<String, Double>> graph = new HashMap<>();
        for (int i = 0; i < equations.size(); i++) {
            String a = equations.get(i).get(0), b = equations.get(i).get(1);
            graph.computeIfAbsent(a, key -> new HashMap<>()).put(b, values[i]);
            graph.computeIfAbsent(b, key -> new HashMap<>()).put(a, 1 / values[i]);
        }
        double[] answers = new double[queries.size()];
        for (int i = 0; i < queries.size(); i++) {
            answers[i] = solve(graph, queries.get(i).get(0), queries.get(i).get(1), new HashSet<>());
        }
        return answers;
    }

    private double solve(Map<String, Map<String, Double>> graph, String from, String to, Set<String> seen) {
        if (!graph.containsKey(from) || !graph.containsKey(to)) return -1.0;
        if (from.equals(to)) return 1.0;
        seen.add(from);
        for (Map.Entry<String, Double> edge : graph.get(from).entrySet()) {
            if (seen.contains(edge.getKey())) continue;
            double rest = solve(graph, edge.getKey(), to, seen);
            if (rest != -1.0) return edge.getValue() * rest;
        }
        return -1.0;
    }
}
