// LeetCode's built-in heaps, v5 style: a priority option, and dequeue() gives {priority, element}.
var lastStoneWeight = function(stones) {
    const heap = new MaxPriorityQueue({ priority: (stone) => stone });
    stones.forEach((stone) => heap.enqueue(stone));
    while (heap.size() > 1) {
        const first = heap.dequeue().element;
        const second = heap.dequeue().element;
        if (first !== second) {
            heap.enqueue(first - second);
        }
    }
    return heap.isEmpty() ? 0 : heap.front().element;
};
