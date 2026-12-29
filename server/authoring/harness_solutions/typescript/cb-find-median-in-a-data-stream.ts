// LeetCode's built-in heaps from TypeScript, v6 style with a type argument.
class MedianFinder {
    private low = new MaxPriorityQueue<number>();
    private high = new MinPriorityQueue<number>();

    addNum(num: number): void {
        this.low.enqueue(num);
        this.high.enqueue(this.low.dequeue());
        if (this.high.size() > this.low.size()) {
            this.low.enqueue(this.high.dequeue());
        }
    }

    findMedian(): number {
        if (this.low.size() > this.high.size()) {
            return this.low.front();
        }
        return (this.low.front() + this.high.front()) / 2;
    }
}
