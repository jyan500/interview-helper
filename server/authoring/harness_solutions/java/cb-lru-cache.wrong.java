// Interview 263's bug: the most recent key is kept at the FRONT and eviction takes the BACK, but a new key is added
// at the back, so it's the next one evicted. Must fail example 1 at call 8, get(1).
class LRUCache {
    private final int capacity;
    private final Map<Integer, Integer> values = new HashMap<>();
    private final LinkedList<Integer> order = new LinkedList<>();   // the most recently used first

    public LRUCache(int capacity) {
        this.capacity = capacity;
    }

    public int get(int key) {
        if (!values.containsKey(key)) return -1;
        order.remove(Integer.valueOf(key));
        order.addFirst(key);
        return values.get(key);
    }

    public void put(int key, int value) {
        if (values.containsKey(key)) {
            order.remove(Integer.valueOf(key));
            order.addFirst(key);
        } else {
            if (order.size() == capacity) values.remove(order.removeLast());
            order.addLast(key);   // the bug: should be addFirst
        }
        values.put(key, value);
    }
}
