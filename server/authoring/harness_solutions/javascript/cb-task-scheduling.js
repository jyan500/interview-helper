// LeetCode's built-in heaps: PriorityQueue with a comparator (largest count first).
var leastTime = function(tasks, n) {
    const counts = {};
    for (const task of tasks) {
        counts[task] = (counts[task] || 0) + 1;
    }
    const heap = new PriorityQueue((a, b) => b - a);
    Object.values(counts).forEach((count) => heap.enqueue(count));
    const cooling = [];   // [count, time it can run again]
    let time = 0;
    while (!heap.isEmpty() || cooling.length > 0) {
        time += 1;
        if (!heap.isEmpty()) {
            const count = heap.dequeue() - 1;
            if (count > 0) {
                cooling.push([count, time + n]);
            }
        }
        if (cooling.length > 0 && cooling[0][1] === time) {
            heap.enqueue(cooling.shift()[0]);
        }
    }
    return time;
};
