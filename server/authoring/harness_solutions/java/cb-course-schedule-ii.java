class Solution {
    public int[] findOrder(int n, int[][] prerequisites) {
        List<List<Integer>> after = new ArrayList<>();
        for (int i = 0; i < n; i++) after.add(new ArrayList<>());
        int[] waiting = new int[n];
        for (int[] pair : prerequisites) {
            after.get(pair[1]).add(pair[0]);
            waiting[pair[0]]++;
        }
        Deque<Integer> ready = new ArrayDeque<>();
        for (int i = 0; i < n; i++) if (waiting[i] == 0) ready.push(i);
        int[] order = new int[n];
        int count = 0;
        while (!ready.isEmpty()) {
            int course = ready.pop();
            order[count++] = course;
            for (int next : after.get(course)) {
                if (--waiting[next] == 0) ready.push(next);
            }
        }
        return count == n ? order : new int[0];
    }
}
