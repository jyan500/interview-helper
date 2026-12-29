/* The Java harness RUNNER: the program logic that calls a candidate's code on a problem's examples. harness/java.py
 * builds Main.java (Judge0 compiles that file name) as
 *
 *     import java.util.*; ... <their line 1>     LeetCode's imports, on THEIR line 1, so every line number is theirs
 *     <their lines 2..n>
 *     <the node classes the spec uses: ListNode, TreeNode, Node, MountainArray, GuessGame; unless they wrote one>
 *     <this file, with the data placeholders filled in>
 *
 * It's the same harness as python_runner.py (read that file's docstring first), driven by REFLECTION, because their
 * code is only known at run time:
 *   - the entry point: a Solution method by the spec's name; else a method of that name in any class they wrote;
 *     else Solution's only method (as the Python harness, a renamed method still runs)
 *   - each argument is converted to the declared Java type of their parameter, so int[] and List<Integer>,
 *     char[][] and List<List<Character>>, ... all work
 *   - the node classes are read and written through reflection too: the program only has the ones the spec uses
 *     (and a Node class is a graph node in one problem, a random-pointer node in another)
 *
 * An error's line is the innermost stack frame in Main.java at or before their last line. Output: the same sentinel
 * records as python_runner.py. Java 8 syntax, so a local JDK 8 can test it too (Judge0 runs JDK 17).
 */
public class Main {
    static final String SPEC = "__SPEC__";
    static final String INPUTS = "__INPUTS__";
    static final String SENTINEL = "__SENTINEL__";
    // the class names their code declares (a text scan), and how many lines it has
    static final String CANDIDATE_CLASSES = "__CANDIDATE_CLASSES__";
    static final int CANDIDATE_LINES = Integer.parseInt("__CANDIDATE_LINES__");

    // A returned list or tree bigger than this is treated as a cycle (or a runaway), not walked forever.
    static final int MAX_NODES = 100000;

    /** A problem the harness reports in its own words (a missing method, a returned set, a cycle, too many calls). */
    static class HarnessError extends RuntimeException {
        HarnessError(String message) {
            super(message);
        }
    }

    /** A class problem's call that threw: which call, and the original error. */
    static class CallError extends RuntimeException {
        final int call;
        final Throwable error;

        CallError(int call, Throwable error) {
            super(String.valueOf(error));
            this.call = call;
            this.error = error;
        }
    }

    // --- JSON: the spec and inputs in, the records out ------------------------------------------------------------

    /** Parses JSON into null, Boolean, Long, Double, String, List<Object> and Map<String, Object>. */
    static class JsonReader {
        private final String text;
        private int at = 0;

        JsonReader(String text) {
            this.text = text;
        }

        static Object parse(String text) {
            JsonReader reader = new JsonReader(text);
            Object value = reader.value();
            return value;
        }

        private void skipSpace() {
            while (at < text.length() && Character.isWhitespace(text.charAt(at))) {
                at++;
            }
        }

        private Object value() {
            skipSpace();
            char c = text.charAt(at);
            if (c == '{') {
                Map<String, Object> map = new LinkedHashMap<String, Object>();
                at++;
                skipSpace();
                if (text.charAt(at) == '}') {
                    at++;
                    return map;
                }
                while (true) {
                    skipSpace();
                    String key = string();
                    skipSpace();
                    at++;   // :
                    map.put(key, value());
                    skipSpace();
                    if (text.charAt(at++) == '}') {
                        return map;
                    }
                }
            }
            if (c == '[') {
                List<Object> list = new ArrayList<Object>();
                at++;
                skipSpace();
                if (text.charAt(at) == ']') {
                    at++;
                    return list;
                }
                while (true) {
                    list.add(value());
                    skipSpace();
                    if (text.charAt(at++) == ']') {
                        return list;
                    }
                }
            }
            if (c == '"') {
                return string();
            }
            if (text.startsWith("true", at)) {
                at += 4;
                return Boolean.TRUE;
            }
            if (text.startsWith("false", at)) {
                at += 5;
                return Boolean.FALSE;
            }
            if (text.startsWith("null", at)) {
                at += 4;
                return null;
            }
            int start = at;
            while (at < text.length() && "+-0123456789.eE".indexOf(text.charAt(at)) >= 0) {
                at++;
            }
            String number = text.substring(start, at);
            if (number.contains(".") || number.contains("e") || number.contains("E")) {
                return Double.parseDouble(number);
            }
            return Long.parseLong(number);
        }

        private String string() {
            StringBuilder out = new StringBuilder();
            at++;   // opening quote
            while (true) {
                char c = text.charAt(at++);
                if (c == '"') {
                    return out.toString();
                }
                if (c != '\\') {
                    out.append(c);
                    continue;
                }
                char escaped = text.charAt(at++);
                switch (escaped) {
                    case 'n': out.append('\n'); break;
                    case 't': out.append('\t'); break;
                    case 'r': out.append('\r'); break;
                    case 'b': out.append('\b'); break;
                    case 'f': out.append('\f'); break;
                    case 'u':
                        out.append((char) Integer.parseInt(text.substring(at, at + 4), 16));
                        at += 4;
                        break;
                    default: out.append(escaped);
                }
            }
        }
    }

    static String quote(String text) {
        StringBuilder out = new StringBuilder("\"");
        for (int i = 0; i < text.length(); i++) {
            char c = text.charAt(i);
            if (c == '"' || c == '\\') {
                out.append('\\').append(c);
            } else if (c < 0x20 || c > 0x7e) {
                out.append(String.format("\\u%04x", (int) c));
            } else {
                out.append(c);
            }
        }
        return out.append('"').toString();
    }

    /** A plain value (null, Boolean, Number, String, List, Map; the JSON reader's types) as JSON. */
    static String toJson(Object value) {
        if (value == null) {
            return "null";
        }
        if (value instanceof String) {
            return quote((String) value);
        }
        if (value instanceof Double) {
            double number = (Double) value;
            if (Double.isNaN(number)) {
                return "NaN";
            }
            if (Double.isInfinite(number)) {
                return number > 0 ? "Infinity" : "-Infinity";
            }
            return Double.toString(number);
        }
        if (value instanceof List) {
            StringBuilder out = new StringBuilder("[");
            List<?> list = (List<?>) value;
            for (int i = 0; i < list.size(); i++) {
                out.append(i == 0 ? "" : ", ").append(toJson(list.get(i)));
            }
            return out.append(']').toString();
        }
        if (value instanceof Map) {
            StringBuilder out = new StringBuilder("{");
            boolean first = true;
            for (Map.Entry<?, ?> entry : ((Map<?, ?>) value).entrySet()) {
                out.append(first ? "" : ", ").append(quote(String.valueOf(entry.getKey()))).append(": ")
                    .append(toJson(entry.getValue()));
                first = false;
            }
            return out.append('}').toString();
        }
        return String.valueOf(value);   // Boolean, Long, Integer
    }

    // --- small helpers ----------------------------------------------------------------------------------------------

    @SuppressWarnings("unchecked")
    static Map<String, Object> map(Object value) {
        return (Map<String, Object>) value;
    }

    @SuppressWarnings("unchecked")
    static List<Object> list(Object value) {
        return (List<Object>) value;
    }

    static String str(Map<String, Object> map, String key) {
        Object value = map.get(key);
        return value == null ? null : (String) value;
    }

    /** The class named `name` in their program (or ours), or null. */
    static Class<?> classNamed(String name) {
        try {
            return Class.forName(name);
        } catch (Throwable error) {
            return null;
        }
    }

    static java.lang.reflect.Field field(Object node, String name) {
        Class<?> cls = node.getClass();
        while (cls != null) {
            try {
                java.lang.reflect.Field found = cls.getDeclaredField(name);
                found.setAccessible(true);
                return found;
            } catch (NoSuchFieldException error) {
                cls = cls.getSuperclass();
            }
        }
        throw new HarnessError(node.getClass().getSimpleName() + " has no field " + name);
    }

    static Object get(Object node, String name) {
        try {
            return field(node, name).get(node);
        } catch (IllegalAccessException error) {
            throw new HarnessError(error.toString());
        }
    }

    static void set(Object node, String name, Object value) {
        try {
            field(node, name).set(node, value);
        } catch (IllegalAccessException error) {
            throw new HarnessError(error.toString());
        }
    }

    /** A new node of `cls` holding `val`: the no-argument constructor, then the field (works for any of LeetCode's
     *  node classes, theirs or ours). */
    static Object newNode(Class<?> cls, Object val) {
        try {
            java.lang.reflect.Constructor<?> constructor = cls.getDeclaredConstructor();
            constructor.setAccessible(true);
            Object node = constructor.newInstance();
            set(node, "val", val);
            return node;
        } catch (NoSuchMethodException error) {
            // e.g. a Node with only Node(int val): try the one-argument constructors
            for (java.lang.reflect.Constructor<?> constructor : cls.getDeclaredConstructors()) {
                if (constructor.getParameterTypes().length == 1) {
                    try {
                        constructor.setAccessible(true);
                        return constructor.newInstance(val);
                    } catch (Exception ignored) {
                        // the next one
                    }
                }
            }
            throw new HarnessError("can't create a " + cls.getSimpleName() + " (no usable constructor)");
        } catch (ReflectiveOperationException error) {
            throw new HarnessError("can't create a " + cls.getSimpleName() + ": " + error);
        }
    }

    static Class<?> nodeClass(String specType) {
        String name = specType.equals("ListNode") || specType.equals("ListNode[]") ? "ListNode"
            : specType.equals("TreeNode") ? "TreeNode" : specType.equals("MountainArray") ? "MountainArray" : "Node";
        Class<?> cls = classNamed(name);
        if (cls == null) {
            throw new HarnessError("no class " + name);
        }
        return cls;
    }

    static boolean isNodeType(String specType) {
        return specType.equals("ListNode") || specType.equals("ListNode[]") || specType.equals("TreeNode")
            || specType.equals("RandomNode") || specType.equals("GraphNode") || specType.equals("QuadNode")
            || specType.equals("MountainArray");
    }

    // --- example format -> real objects -----------------------------------------------------------------------------

    static Object buildList(List<Object> values, Class<?> cls) {
        Object head = null;
        for (int i = values.size() - 1; i >= 0; i--) {
            Object node = newNode(cls, ((Number) values.get(i)).intValue());
            set(node, "next", head);
            head = node;
        }
        return head;
    }

    /** Level order with null for a missing child: the children of the present nodes, in order. */
    static Object buildTree(List<Object> values, Class<?> cls) {
        if (values.isEmpty() || values.get(0) == null) {
            return null;
        }
        Object root = newNode(cls, ((Number) values.get(0)).intValue());
        ArrayDeque<Object> queue = new ArrayDeque<Object>();
        queue.add(root);
        int i = 1;
        while (!queue.isEmpty() && i < values.size()) {
            Object node = queue.poll();
            for (String side : new String[] {"left", "right"}) {
                if (i < values.size() && values.get(i) != null) {
                    Object child = newNode(cls, ((Number) values.get(i)).intValue());
                    set(node, side, child);
                    queue.add(child);
                }
                i++;
            }
        }
        return root;
    }

    /** One node-typed argument, from its example value. `javaType` is their parameter's declared type (an array or
     *  a List of lists, for ListNode[]). */
    static Object buildNode(String specType, Object value, java.lang.reflect.Type javaType, Map<String, Object> example,
                            Map<String, Object> param) {
        Class<?> cls = nodeClass(specType);
        if (specType.equals("ListNode")) {
            Object head = buildList(list(value), cls);
            String cycleKey = str(param, "cycle_from");
            if (cycleKey != null && head != null && ((Number) example.get(cycleKey)).intValue() >= 0) {
                // 1. link the tail back to the node at that index
                List<Object> nodes = new ArrayList<Object>();
                for (Object node = head; node != null; node = get(node, "next")) {
                    nodes.add(node);
                }
                set(nodes.get(nodes.size() - 1), "next", nodes.get(((Number) example.get(cycleKey)).intValue()));
            }
            return head;
        }
        if (specType.equals("ListNode[]")) {
            List<Object> heads = new ArrayList<Object>();
            for (Object values : list(value)) {
                heads.add(buildList(list(values), cls));
            }
            if (javaType instanceof Class && ((Class<?>) javaType).isArray()) {
                Object array = java.lang.reflect.Array.newInstance(cls, heads.size());
                for (int i = 0; i < heads.size(); i++) {
                    java.lang.reflect.Array.set(array, i, heads.get(i));
                }
                return array;
            }
            return heads;
        }
        if (specType.equals("TreeNode")) {
            return buildTree(list(value), cls);
        }
        if (specType.equals("RandomNode")) {
            List<Object> pairs = list(value);
            List<Object> nodes = new ArrayList<Object>();
            for (Object pair : pairs) {
                nodes.add(newNode(cls, ((Number) list(pair).get(0)).intValue()));
            }
            for (int i = 0; i < nodes.size(); i++) {
                Object randomIndex = list(pairs.get(i)).get(1);
                set(nodes.get(i), "next", i + 1 < nodes.size() ? nodes.get(i + 1) : null);
                set(nodes.get(i), "random", randomIndex == null ? null : nodes.get(((Number) randomIndex).intValue()));
            }
            return nodes.isEmpty() ? null : nodes.get(0);
        }
        if (specType.equals("GraphNode")) {
            List<Object> adjacency = list(value);
            if (adjacency.isEmpty()) {
                return null;
            }
            List<Object> nodes = new ArrayList<Object>();
            for (int i = 0; i < adjacency.size(); i++) {
                nodes.add(newNode(cls, i + 1));
            }
            for (int i = 0; i < adjacency.size(); i++) {
                List<Object> neighbors = new ArrayList<Object>();
                for (Object j : list(adjacency.get(i))) {
                    neighbors.add(nodes.get(((Number) j).intValue() - 1));
                }
                set(nodes.get(i), "neighbors", neighbors);
            }
            return nodes.get(0);
        }
        if (specType.equals("MountainArray")) {
            List<Object> values = list(value);
            int[] array = new int[values.size()];
            for (int i = 0; i < array.length; i++) {
                array[i] = ((Number) values.get(i)).intValue();
            }
            try {
                java.lang.reflect.Constructor<?> constructor = cls.getDeclaredConstructor(int[].class);
                constructor.setAccessible(true);
                return constructor.newInstance((Object) array);
            } catch (ReflectiveOperationException error) {
                throw new HarnessError("can't create a MountainArray: " + error);
            }
        }
        throw new HarnessError("unknown node type " + specType);
    }

    static String typeName(java.lang.reflect.Type type) {
        return type instanceof Class ? ((Class<?>) type).getSimpleName() : type.toString();
    }

    /** A plain example value (number, string, list, ...) as the Java type of their parameter. */
    static Object convert(Object value, java.lang.reflect.Type type) {
        if (type instanceof java.lang.reflect.WildcardType) {
            return convert(value, ((java.lang.reflect.WildcardType) type).getUpperBounds()[0]);
        }
        if (type instanceof java.lang.reflect.ParameterizedType) {
            java.lang.reflect.ParameterizedType generic = (java.lang.reflect.ParameterizedType) type;
            Class<?> raw = (Class<?>) generic.getRawType();
            java.lang.reflect.Type element = generic.getActualTypeArguments()[0];
            if (raw.isAssignableFrom(ArrayList.class) || raw == LinkedList.class) {
                List<Object> items = raw == LinkedList.class ? new LinkedList<Object>() : new ArrayList<Object>();
                for (Object item : list(value)) {
                    items.add(convert(item, element));
                }
                return items;
            }
            throw new HarnessError("can't pass a list as " + typeName(type));
        }
        Class<?> cls = (Class<?>) type;
        if (value == null) {
            if (cls.isPrimitive()) {
                throw new HarnessError("can't pass null as " + cls.getSimpleName());
            }
            return null;
        }
        if (cls == int.class || cls == Integer.class) {
            return ((Number) value).intValue();
        }
        if (cls == long.class || cls == Long.class) {
            return ((Number) value).longValue();
        }
        if (cls == double.class || cls == Double.class) {
            return ((Number) value).doubleValue();
        }
        if (cls == float.class || cls == Float.class) {
            return ((Number) value).floatValue();
        }
        if (cls == short.class || cls == Short.class) {
            return ((Number) value).shortValue();
        }
        if (cls == boolean.class || cls == Boolean.class) {
            return value;
        }
        if (cls == char.class || cls == Character.class) {
            return ((String) value).charAt(0);
        }
        if (cls == String.class) {
            return value;
        }
        if (cls.isArray()) {
            List<Object> items = list(value);
            Object array = java.lang.reflect.Array.newInstance(cls.getComponentType(), items.size());
            for (int i = 0; i < items.size(); i++) {
                java.lang.reflect.Array.set(array, i, convert(items.get(i), cls.getComponentType()));
            }
            return array;
        }
        if (cls.isAssignableFrom(ArrayList.class)) {
            return new ArrayList<Object>(list(value));   // a raw List / Object: the plain values
        }
        throw new HarnessError("can't pass a value as " + cls.getSimpleName());
    }

    /** One argument of their method: the example value, as the declared type. */
    static Object argument(Map<String, Object> param, Object value, java.lang.reflect.Type javaType,
                           Map<String, Object> example) {
        String specType = str(param, "type");
        if (isNodeType(specType)) {
            return buildNode(specType, value, javaType, example, param);
        }
        return convert(value, javaType);
    }

    // --- real objects -> example format -----------------------------------------------------------------------------

    static List<Object> walkList(Object head) {
        List<Object> nodes = new ArrayList<Object>();
        for (Object node = head; node != null; node = get(node, "next")) {
            nodes.add(node);
            if (nodes.size() > MAX_NODES) {
                throw new HarnessError("the returned list doesn't end (does it have a cycle?)");
            }
        }
        return nodes;
    }

    static List<Object> listValues(Object head) {
        List<Object> values = new ArrayList<Object>();
        for (Object node : walkList(head)) {
            values.add(plain(get(node, "val")));
        }
        return values;
    }

    /** Level order, null for a missing child, no trailing nulls. */
    static List<Object> dumpTree(Object root) {
        List<Object> values = new ArrayList<Object>();
        LinkedList<Object> queue = new LinkedList<Object>();
        queue.add(root);
        while (!queue.isEmpty()) {
            Object node = queue.poll();
            if (node == null) {
                values.add(null);
                continue;
            }
            values.add(plain(get(node, "val")));
            if (values.size() > MAX_NODES) {
                throw new HarnessError("the returned tree is too large (does it have a cycle?)");
            }
            queue.add(get(node, "left"));
            queue.add(get(node, "right"));
        }
        while (!values.isEmpty() && values.get(values.size() - 1) == null) {
            values.remove(values.size() - 1);
        }
        return values;
    }

    /** Every node reachable from a GraphNode or RandomNode value, for the deep-copy check and the graph dump. */
    static List<Object> reachableNodes(String specType, Object start) {
        if (specType.equals("RandomNode")) {
            return walkList(start);
        }
        List<Object> nodes = new ArrayList<Object>();
        if (start == null) {
            return nodes;
        }
        Set<Object> seen = Collections.newSetFromMap(new IdentityHashMap<Object, Boolean>());
        seen.add(start);
        nodes.add(start);
        for (int head = 0; head < nodes.size(); head++) {
            for (Object neighbor : (Collection<?>) get(nodes.get(head), "neighbors")) {
                if (seen.add(neighbor)) {
                    nodes.add(neighbor);
                }
            }
        }
        return nodes;
    }

    static Object dumpQuad(Object node) {
        if ((Boolean) get(node, "isLeaf")) {
            return ((Boolean) get(node, "val")) ? 1L : 0L;
        }
        List<Object> quarters = new ArrayList<Object>();
        for (String side : new String[] {"topLeft", "topRight", "bottomLeft", "bottomRight"}) {
            quarters.add(dumpQuad(get(node, side)));
        }
        return quarters;
    }

    /** A returned Java value as a plain one (the JSON writer's types): arrays and lists become lists, a char a
     *  string; a set or map is the wrong shape for an answer. */
    static Object plain(Object value) {
        if (value == null || value instanceof Boolean || value instanceof String) {
            return value;
        }
        if (value instanceof Character) {
            return String.valueOf(value);
        }
        if (value instanceof Integer || value instanceof Long || value instanceof Short || value instanceof Byte) {
            return ((Number) value).longValue();
        }
        if (value instanceof Double || value instanceof Float) {
            return ((Number) value).doubleValue();
        }
        if (value.getClass().isArray()) {
            List<Object> items = new ArrayList<Object>();
            for (int i = 0; i < java.lang.reflect.Array.getLength(value); i++) {
                items.add(plain(java.lang.reflect.Array.get(value, i)));
            }
            return items;
        }
        if (value instanceof Set) {
            throw new HarnessError("returned a set; the answer must be a list");
        }
        if (value instanceof Map) {
            throw new HarnessError("returned a map; the answer must be a list or a value");
        }
        if (value instanceof Iterable) {
            List<Object> items = new ArrayList<Object>();
            for (Object item : (Iterable<?>) value) {
                items.add(plain(item));
            }
            return items;
        }
        throw new HarnessError("returned a " + value.getClass().getSimpleName() + "; the answer must be a list or a value");
    }

    /** One returned value, in the examples' format. */
    static Object dump(String specType, Object value) {
        if (specType.equals("void")) {
            return null;
        }
        if (specType.equals("ListNode")) {
            return listValues(value);
        }
        if (specType.equals("ListNode[]")) {
            List<Object> lists = new ArrayList<Object>();
            for (Object head : (List<?>) plainContainer(value)) {
                lists.add(listValues(head));
            }
            return lists;
        }
        if (specType.equals("TreeNode")) {
            return dumpTree(value);
        }
        if (specType.equals("RandomNode")) {
            List<Object> nodes = walkList(value);
            Map<Object, Integer> index = new IdentityHashMap<Object, Integer>();
            for (int i = 0; i < nodes.size(); i++) {
                index.put(nodes.get(i), i);
            }
            List<Object> pairs = new ArrayList<Object>();
            for (Object node : nodes) {
                Object random = get(node, "random");
                pairs.add(Arrays.asList(plain(get(node, "val")), random == null ? null : (long) index.get(random)));
            }
            return pairs;
        }
        if (specType.equals("GraphNode")) {
            List<Object> nodes = reachableNodes("GraphNode", value);
            Collections.sort(nodes, new Comparator<Object>() {
                public int compare(Object a, Object b) {
                    return Long.compare(((Number) get(a, "val")).longValue(), ((Number) get(b, "val")).longValue());
                }
            });
            List<Object> adjacency = new ArrayList<Object>();
            for (Object node : nodes) {
                List<Object> neighbors = new ArrayList<Object>();
                for (Object neighbor : (Collection<?>) get(node, "neighbors")) {
                    neighbors.add(plain(get(neighbor, "val")));
                }
                adjacency.add(neighbors);
            }
            return adjacency;
        }
        if (specType.equals("QuadNode")) {
            return value == null ? null : dumpQuad(value);
        }
        return plain(value);
    }

    /** An array or a collection of nodes, as a list (the nodes themselves unchanged). */
    static List<Object> plainContainer(Object value) {
        List<Object> items = new ArrayList<Object>();
        if (value.getClass().isArray()) {
            for (int i = 0; i < java.lang.reflect.Array.getLength(value); i++) {
                items.add(java.lang.reflect.Array.get(value, i));
            }
        } else {
            items.addAll((Collection<?>) value);
        }
        return items;
    }

    // --- finding their code -----------------------------------------------------------------------------------------

    static List<Class<?>> candidateClasses() {
        List<Class<?>> classes = new ArrayList<Class<?>>();
        for (String name : CANDIDATE_CLASSES.split(",")) {
            Class<?> cls = name.isEmpty() ? null : classNamed(name);
            if (cls != null && !classes.contains(cls)) {
                classes.add(cls);
            }
        }
        return classes;
    }

    /** Their own methods: declared in the class, not private, not compiler-made. */
    static List<java.lang.reflect.Method> ownMethods(Class<?> cls) {
        List<java.lang.reflect.Method> methods = new ArrayList<java.lang.reflect.Method>();
        for (java.lang.reflect.Method method : cls.getDeclaredMethods()) {
            if (!method.isSynthetic() && !method.isBridge()
                && !java.lang.reflect.Modifier.isPrivate(method.getModifiers())) {
                methods.add(method);
            }
        }
        return methods;
    }

    static java.lang.reflect.Method methodNamed(Class<?> cls, String name, int params) {
        java.lang.reflect.Method found = null;
        for (java.lang.reflect.Method method : cls.getDeclaredMethods()) {
            if (method.getName().equals(name) && !method.isSynthetic() && !method.isBridge()) {
                if (method.getParameterTypes().length == params || found == null) {
                    found = method;
                }
            }
        }
        if (found != null) {
            found.setAccessible(true);
        }
        return found;
    }

    /** The class and method to call: Solution's method by that name, any class's method by that name, or Solution's
     *  only method. */
    static java.lang.reflect.Method findMethod(String name, int params) {
        Class<?> solution = classNamed("Solution");
        if (solution != null) {
            java.lang.reflect.Method method = methodNamed(solution, name, params);
            if (method != null) {
                return method;
            }
        }
        for (Class<?> cls : candidateClasses()) {
            java.lang.reflect.Method method = methodNamed(cls, name, params);
            if (method != null) {
                return method;
            }
        }
        if (solution != null && ownMethods(solution).size() == 1) {
            java.lang.reflect.Method method = ownMethods(solution).get(0);
            method.setAccessible(true);
            return method;
        }
        throw new HarnessError("no method named " + name + " in class Solution");
    }

    /** A new instance of `cls` (its no-argument constructor), or null for a static method's class. */
    static Object instance(Class<?> cls) throws Throwable {
        try {
            java.lang.reflect.Constructor<?> constructor = cls.getDeclaredConstructor();
            constructor.setAccessible(true);
            return constructor.newInstance();
        } catch (java.lang.reflect.InvocationTargetException error) {
            throw error.getCause();
        } catch (ReflectiveOperationException error) {
            throw new HarnessError("can't create a " + cls.getSimpleName() + ": " + error);
        }
    }

    static Object invoke(java.lang.reflect.Method method, Object target, Object[] args) throws Throwable {
        if (method.getParameterTypes().length != args.length) {
            throw new HarnessError(method.getName() + " takes " + method.getParameterTypes().length
                + " arguments; the problem passes " + args.length);
        }
        try {
            return method.invoke(target, args);
        } catch (java.lang.reflect.InvocationTargetException error) {
            throw error.getCause();
        }
    }

    // --- running ----------------------------------------------------------------------------------------------------

    /** [message, their line or null] for an error. */
    static Object[] describe(Throwable error) {
        while ((error instanceof java.lang.reflect.InvocationTargetException
            || error instanceof ExceptionInInitializerError) && error.getCause() != null) {
            error = error.getCause();
        }
        String message = error.getClass().getSimpleName()
            + (error.getMessage() != null ? ": " + error.getMessage() : "");
        Long line = null;
        for (StackTraceElement frame : error.getStackTrace()) {
            if ("Main.java".equals(frame.getFileName()) && frame.getLineNumber() >= 1
                && frame.getLineNumber() <= CANDIDATE_LINES) {
                line = (long) frame.getLineNumber();
                break;
            }
        }
        return new Object[] {message, line};
    }

    static void setGuess(long pick, long n) {
        Class<?> game = classNamed("GuessGame");
        if (game == null) {
            return;
        }
        try {
            long limit = Long.toBinaryString(Math.max(n, 1)).length() + 1;
            game.getDeclaredField("pick").setLong(null, pick);
            game.getDeclaredField("n").setLong(null, n);
            game.getDeclaredField("calls").setLong(null, 0);
            game.getDeclaredField("limit").setLong(null, limit);
        } catch (ReflectiveOperationException error) {
            throw new HarnessError("can't set up guess: " + error);
        }
    }

    static Object runFunction(Map<String, Object> spec, Map<String, Object> example) throws Throwable {
        List<Object> params = list(spec.get("params"));
        java.lang.reflect.Method method = findMethod(str(spec, "name"), params.size());
        java.lang.reflect.Type[] javaTypes = method.getGenericParameterTypes();
        if (javaTypes.length != params.size()) {
            throw new HarnessError(method.getName() + " takes " + javaTypes.length + " arguments; the problem passes "
                + params.size());
        }
        Object[] args = new Object[params.size()];
        for (int i = 0; i < args.length; i++) {
            Map<String, Object> param = map(params.get(i));
            String key = str(param, "from") != null ? str(param, "from") : str(param, "name");
            args[i] = argument(param, example.get(key), javaTypes[i], example);
        }
        if (str(spec, "guess_from") != null) {
            setGuess(((Number) example.get(str(spec, "guess_from"))).longValue(),
                ((Number) example.get(str(map(params.get(0)), "name"))).longValue());
        }
        // a deep copy (Clone Graph, Copy List with Random Pointer) must never hand back an original node
        String returns = str(spec, "returns");
        boolean deepCopy = returns.equals("GraphNode") || returns.equals("RandomNode");
        Set<Object> originals = Collections.newSetFromMap(new IdentityHashMap<Object, Boolean>());
        if (deepCopy) {
            for (int i = 0; i < args.length; i++) {
                if (str(map(params.get(i)), "type").equals(returns)) {
                    originals.addAll(reachableNodes(returns, args[i]));
                }
            }
        }
        Object target = java.lang.reflect.Modifier.isStatic(method.getModifiers()) ? null
            : instance(method.getDeclaringClass());
        Object returned = invoke(method, target, args);
        if (deepCopy) {
            for (Object node : reachableNodes(returns, returned)) {
                if (originals.contains(node)) {
                    throw new HarnessError("the copy reuses nodes of the original; it must be all new nodes");
                }
            }
        }
        if (str(spec, "in_place") != null) {
            // LeetCode style: return k, and the param's first k values are the answer
            int position = 0;
            for (int i = 0; i < params.size(); i++) {
                if (str(map(params.get(i)), "name").equals(str(spec, "in_place"))) {
                    position = i;
                }
            }
            if (!(returned instanceof Integer) && !(returned instanceof Long)) {
                throw new HarnessError("should return k, an integer, not " + returned);
            }
            int k = ((Number) returned).intValue();
            List<Object> values = list(plain(args[position]));
            return Arrays.asList((Object) (long) k, new ArrayList<Object>(values.subList(0, Math.max(0,
                Math.min(k, values.size())))));
        }
        return dump(returns, returned);
    }

    /** Their class by the spec's name, or the only class they wrote. */
    static Class<?> findClass(String name) {
        Class<?> cls = classNamed(name);
        if (cls != null) {
            return cls;
        }
        List<Class<?>> classes = candidateClasses();
        if (classes.size() == 1) {
            return classes.get(0);
        }
        throw new HarnessError("no class named " + name);
    }

    static Object runClass(Map<String, Object> spec, Map<String, Object> example) {
        Class<?> cls = findClass(str(spec, "name"));
        Map<String, Map<String, Object>> methods = new HashMap<String, Map<String, Object>>();
        for (Object method : list(spec.get("methods"))) {
            methods.put(str(map(method), "name"), map(method));
        }
        List<Object> operations = list(example.get("operations"));
        List<Object> arguments = list(example.get("arguments"));
        List<Object> results = new ArrayList<Object>();
        Object instance = null;
        for (int i = 0; i < operations.size(); i++) {
            int call = i + 1;
            String name = (String) operations.get(i);
            List<Object> values = list(arguments.get(i));
            try {
                if (call == 1) {
                    List<Object> params = list(spec.get("constructor"));
                    java.lang.reflect.Constructor<?> constructor = null;
                    for (java.lang.reflect.Constructor<?> option : cls.getDeclaredConstructors()) {
                        if (option.getParameterTypes().length == params.size()) {
                            constructor = option;
                        }
                    }
                    if (constructor == null) {
                        throw new HarnessError(cls.getSimpleName() + " has no constructor taking " + params.size()
                            + " arguments");
                    }
                    constructor.setAccessible(true);
                    java.lang.reflect.Type[] javaTypes = constructor.getGenericParameterTypes();
                    Object[] args = new Object[params.size()];
                    for (int j = 0; j < args.length; j++) {
                        args[j] = argument(map(params.get(j)), values.get(j), javaTypes[j], example);
                    }
                    try {
                        instance = constructor.newInstance(args);
                    } catch (java.lang.reflect.InvocationTargetException error) {
                        throw error.getCause();
                    }
                    results.add(null);
                } else {
                    Map<String, Object> signature = methods.get(name);
                    List<Object> params = list(signature.get("params"));
                    java.lang.reflect.Method method = methodNamed(cls, name, params.size());
                    if (method == null) {
                        throw new HarnessError(cls.getSimpleName() + " has no method " + name);
                    }
                    java.lang.reflect.Type[] javaTypes = method.getGenericParameterTypes();
                    Object[] args = new Object[Math.min(params.size(), javaTypes.length)];
                    for (int j = 0; j < args.length; j++) {
                        args[j] = argument(map(params.get(j)), values.get(j), javaTypes[j], example);
                    }
                    if (args.length != params.size()) {
                        throw new HarnessError(name + " takes " + javaTypes.length + " arguments; the problem passes "
                            + params.size());
                    }
                    results.add(dump(str(signature, "returns"), invoke(method, instance, args)));
                }
            } catch (Throwable error) {
                throw new CallError(call, error);
            }
        }
        return results;
    }

    static Object runCodec(Map<String, Object> spec, Map<String, Object> example) throws Throwable {
        Map<String, Object> encodeSpec = map(spec.get("encode"));
        Map<String, Object> decodeSpec = map(spec.get("decode"));
        String encodeName = str(encodeSpec, "name");
        String decodeName = str(decodeSpec, "name");
        // 1. the class with both: Codec, Solution, or any class they wrote
        List<Class<?>> options = new ArrayList<Class<?>>();
        for (String name : new String[] {"Codec", "Solution"}) {
            if (classNamed(name) != null) {
                options.add(classNamed(name));
            }
        }
        options.addAll(candidateClasses());
        for (Class<?> cls : options) {
            java.lang.reflect.Method encode = methodNamed(cls, encodeName, 1);
            java.lang.reflect.Method decode = methodNamed(cls, decodeName, 1);
            if (encode == null || decode == null) {
                continue;
            }
            Object target = instance(cls);
            Map<String, Object> param = map(list(encodeSpec.get("params")).get(0));
            Object input = argument(param, example.get(str(param, "name")), encode.getGenericParameterTypes()[0],
                example);
            Object encoded = invoke(encode, target, new Object[] {input});
            if (str(encodeSpec, "returns").equals("string") && !(encoded instanceof String)) {
                throw new HarnessError(encodeName + " should return a String");
            }
            return dump(str(decodeSpec, "returns"), invoke(decode, target, new Object[] {encoded}));
        }
        throw new HarnessError("no class with " + encodeName + " and " + decodeName);
    }

    static void emit(String json) {
        System.out.print("\n" + SENTINEL + json + "\n");
        System.out.flush();
    }

    static void runAll() {
        Map<String, Object> spec = map(JsonReader.parse(SPEC));
        List<Object> inputs = list(JsonReader.parse(INPUTS));
        String kind = str(spec, "kind");

        // 1. their code compiled (or this program wouldn't run); check the entry point is there
        try {
            if (kind.equals("function")) {
                findMethod(str(spec, "name"), list(spec.get("params")).size());
            } else if (kind.equals("class")) {
                findClass(str(spec, "name"));
            }
        } catch (Throwable error) {
            Object[] described = describe(error);
            Map<String, Object> record = new LinkedHashMap<String, Object>();
            record.put("load_error", described[0]);
            record.put("line", described[1]);
            emit(toJson(record));
            return;
        }

        // 2. each example on its own, so one crash doesn't hide the others
        for (int i = 0; i < inputs.size(); i++) {
            emit("{\"started\": " + i + "}");
            Map<String, Object> example = map(inputs.get(i));
            Map<String, Object> record = new LinkedHashMap<String, Object>();
            record.put("example", (long) i);
            try {
                if (kind.equals("function")) {
                    record.put("result", runFunction(spec, example));
                } else if (kind.equals("class")) {
                    record.put("result", runClass(spec, example));
                } else {
                    record.put("result", runCodec(spec, example));
                }
            } catch (Throwable error) {
                int call = error instanceof CallError ? ((CallError) error).call : 0;
                Object[] described = describe(call > 0 ? ((CallError) error).error : error);
                record.remove("result");
                record.put("error", described[0]);
                record.put("line", described[1]);
                if (call > 0) {
                    record.put("call", (long) call);
                }
            }
            emit(toJson(record));
        }
    }

    public static void main(String[] args) throws InterruptedException {
        // a thread with a big stack, so a deep recursion in their code doesn't overflow where LeetCode's wouldn't
        Thread worker = new Thread(null, new Runnable() {
            public void run() {
                runAll();
            }
        }, "harness", 1L << 26);
        worker.start();
        worker.join();
    }
}
