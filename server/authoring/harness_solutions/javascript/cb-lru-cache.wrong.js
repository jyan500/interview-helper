// Interview 263's bug: the most recent key is kept at the FRONT and eviction takes the BACK, but a new key is added
// at the back, so it's the next one evicted. Must fail example 1 at call 8, get(1).
class LRUCache {
    constructor(capacity) {
        this.capacity = capacity;
        this.values = new Map();
        this.order = [];   // the most recently used first
    }

    get(key) {
        if (!this.values.has(key)) return -1;
        this.order.splice(this.order.indexOf(key), 1);
        this.order.unshift(key);
        return this.values.get(key);
    }

    put(key, value) {
        if (this.values.has(key)) {
            this.order.splice(this.order.indexOf(key), 1);
            this.order.unshift(key);
        } else {
            if (this.order.length === this.capacity) {
                this.values.delete(this.order.pop());
            }
            this.order.push(key);   // the bug: should be unshift
        }
        this.values.set(key, value);
    }
}
