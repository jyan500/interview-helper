// LeetCode's built-in heaps, v4 style: enqueue(element, priority), and dequeue() gives {priority, element}.
var kClosestPoints = function(points, k) {
    const heap = new MaxPriorityQueue();
    for (const [x, y] of points) {
        heap.enqueue([x, y], x * x + y * y);
        if (heap.size() > k) {
            heap.dequeue();
        }
    }
    return heap.toArray().map((entry) => entry.element);
};
