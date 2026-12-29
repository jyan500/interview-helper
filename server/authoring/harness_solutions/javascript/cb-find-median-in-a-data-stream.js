// LeetCode's built-in heaps, v6 style: a key-less MinPriorityQueue / MaxPriorityQueue, dequeue() gives the element.
class MedianFinder {
    constructor() {
        this.low = new MaxPriorityQueue();
        this.high = new MinPriorityQueue();
    }

    addNum(num) {
        this.low.enqueue(num);
        this.high.enqueue(this.low.dequeue());
        if (this.high.size() > this.low.size()) {
            this.low.enqueue(this.high.dequeue());
        }
    }

    findMedian() {
        if (this.low.size() > this.high.size()) {
            return this.low.front();
        }
        return (this.low.front() + this.high.front()) / 2;
    }
}
