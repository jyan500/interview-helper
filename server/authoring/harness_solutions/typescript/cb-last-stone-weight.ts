// LeetCode's built-in heaps from TypeScript: a key function (v6).
function lastStoneWeight(stones: number[]): number {
    const heap = new MaxPriorityQueue<number>((stone: number) => stone);
    stones.forEach((stone) => heap.enqueue(stone));
    while (heap.size() > 1) {
        const first = heap.dequeue();
        const second = heap.dequeue();
        if (first !== second) {
            heap.enqueue(first - second);
        }
    }
    return heap.isEmpty() ? 0 : heap.front();
}
