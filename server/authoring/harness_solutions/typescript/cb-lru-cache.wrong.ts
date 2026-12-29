// Interview 263's bug, typed: a new key goes to the back, where eviction happens. Must fail at call 8, get(1).
class LRUCache {
    private values = new Map<number, number>();
    private order: number[] = [];   // the most recently used first

    constructor(private capacity: number) {}

    get(key: number): number {
        if (!this.values.has(key)) return -1;
        this.order.splice(this.order.indexOf(key), 1);
        this.order.unshift(key);
        return this.values.get(key) as number;
    }

    put(key: number, value: number): void {
        if (this.values.has(key)) {
            this.order.splice(this.order.indexOf(key), 1);
            this.order.unshift(key);
        } else {
            if (this.order.length === this.capacity) {
                this.values.delete(this.order.pop() as number);
            }
            this.order.push(key);   // the bug: should be unshift
        }
        this.values.set(key, value);
    }
}
