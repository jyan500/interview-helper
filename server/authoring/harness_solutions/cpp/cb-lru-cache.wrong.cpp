// Interview 263's bug: the most recent key is kept at the FRONT and eviction takes the BACK, but a new key is added
// at the back, so it's the next one evicted. Must fail example 1 at call 8, get(1).
class LRUCache {
    int capacity;
    list<int> order;   // the most recently used first
    unordered_map<int, int> values;

public:
    LRUCache(int capacity) : capacity(capacity) {}

    int get(int key) {
        if (!values.count(key)) return -1;
        order.remove(key);
        order.push_front(key);
        return values[key];
    }

    void put(int key, int value) {
        if (values.count(key)) {
            order.remove(key);
            order.push_front(key);
        } else {
            if ((int) order.size() == capacity) {
                values.erase(order.back());
                order.pop_back();
            }
            order.push_back(key);   // the bug: should be push_front
        }
        values[key] = value;
    }
};
