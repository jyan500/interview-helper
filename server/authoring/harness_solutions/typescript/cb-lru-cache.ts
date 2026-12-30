class LRUCache {
    private readonly capacity: number;
    private values: Map<number, number> = new Map();

    constructor(capacity: number) {
        this.capacity = capacity;
    }

    get(key: number): number {
        if (!this.values.has(key)) return -1;
        const value = this.values.get(key)!;
        this.values.delete(key);
        this.values.set(key, value);
        return value;
    }

    put(key: number, value: number): void {
        this.values.delete(key);
        this.values.set(key, value);
        if (this.values.size > this.capacity) {
            for (const [oldest] of this.values) {
                this.values.delete(oldest);
                break;
            }
        }
    }
}
