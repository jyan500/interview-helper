// The C++ harness RUNNER: the program logic that calls a candidate's code on a problem's examples. harness/cpp.py
// builds main.cpp as
//
//     #include <bits/stdc++.h>, using namespace std;    LeetCode's environment
//     <the node classes the spec uses, LeetCode's definitions; MountainArray; guess()>
//     #line 1 "solution.cpp"
//     <their code>                                       so a compile error names THEIR line: solution.cpp:3:5
//     #line 1 "harness.cpp"
//     <this file>
//     <hx_run_example: the generated part, which names their class and methods (&Solution::twoSum, ...)>
//
// It's the same harness as python_runner.py (read that file's docstring first). C++ has no reflection, so:
//   - the entry point must be LeetCode's: class Solution with the method's exact name (a missing one is a compile
//     error), class Codec (or Solution) for a codec, the design class by its name
//   - each argument's C++ type is read off THEIR method's signature by a template (Signature below), and the example
//     value is converted to it (From<T>): vector<int>& or vector<long long>, string or vector<char>, all work
//   - a crash (a segfault) ends the program: the {"started"} record before each example tells the judge which one
//
// Output: the same sentinel records as python_runner.py. A C++ error has no line (only compile errors do).

namespace hx {

// --- JSON values ----------------------------------------------------------------------------------------------------

struct Value {
    enum Kind { Null, Bool, Number, String, Array, Object };
    Kind kind = Null;
    bool boolean = false;
    double number = 0;
    long long integer = 0;
    std::string str;
    std::vector<Value> items;
    std::vector<std::string> keys;   // an object's keys, in order; its values are in items

    bool is_null() const { return kind == Null; }
    size_t size() const { return items.size(); }
    const Value& operator[](size_t i) const { return items.at(i); }
    const Value& operator[](const std::string& key) const {
        static const Value missing;
        for (size_t i = 0; i < keys.size(); i++) {
            if (keys[i] == key) {
                return items[i];
            }
        }
        return missing;
    }
};

struct Reader {
    const std::string& text;
    size_t at = 0;

    void space() {
        while (at < text.size() && isspace(static_cast<unsigned char>(text[at]))) {
            at++;
        }
    }

    std::string string() {
        std::string out;
        at++;   // opening quote
        while (text[at] != '"') {
            char c = text[at++];
            if (c != '\\') {
                out += c;
                continue;
            }
            char escaped = text[at++];
            if (escaped == 'n') out += '\n';
            else if (escaped == 't') out += '\t';
            else if (escaped == 'r') out += '\r';
            else if (escaped == 'b') out += '\b';
            else if (escaped == 'f') out += '\f';
            else if (escaped == 'u') {
                // \uXXXX (and a surrogate pair) -> UTF-8
                unsigned code = std::stoul(text.substr(at, 4), nullptr, 16);
                at += 4;
                if (code >= 0xD800 && code < 0xDC00 && text.compare(at, 2, "\\u") == 0) {
                    unsigned low = std::stoul(text.substr(at + 2, 4), nullptr, 16);
                    at += 6;
                    code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00);
                }
                if (code < 0x80) {
                    out += static_cast<char>(code);
                } else if (code < 0x800) {
                    out += static_cast<char>(0xC0 | (code >> 6));
                    out += static_cast<char>(0x80 | (code & 0x3F));
                } else if (code < 0x10000) {
                    out += static_cast<char>(0xE0 | (code >> 12));
                    out += static_cast<char>(0x80 | ((code >> 6) & 0x3F));
                    out += static_cast<char>(0x80 | (code & 0x3F));
                } else {
                    out += static_cast<char>(0xF0 | (code >> 18));
                    out += static_cast<char>(0x80 | ((code >> 12) & 0x3F));
                    out += static_cast<char>(0x80 | ((code >> 6) & 0x3F));
                    out += static_cast<char>(0x80 | (code & 0x3F));
                }
            } else out += escaped;
        }
        at++;   // closing quote
        return out;
    }

    Value value() {
        space();
        Value v;
        char c = text[at];
        if (c == '{' || c == '[') {
            v.kind = c == '{' ? Value::Object : Value::Array;
            char close = c == '{' ? '}' : ']';
            at++;
            space();
            if (text[at] == close) {
                at++;
                return v;
            }
            while (true) {
                space();
                if (v.kind == Value::Object) {
                    v.keys.push_back(string());
                    space();
                    at++;   // :
                }
                v.items.push_back(value());
                space();
                if (text[at++] == close) {
                    return v;
                }
            }
        }
        if (c == '"') {
            v.kind = Value::String;
            v.str = string();
            return v;
        }
        if (text.compare(at, 4, "true") == 0 || text.compare(at, 5, "false") == 0) {
            v.kind = Value::Bool;
            v.boolean = text[at] == 't';
            at += v.boolean ? 4 : 5;
            return v;
        }
        if (text.compare(at, 4, "null") == 0) {
            at += 4;
            return v;
        }
        size_t start = at;
        while (at < text.size() && strchr("+-0123456789.eE", text[at]) != nullptr) {
            at++;
        }
        std::string number = text.substr(start, at - start);
        v.kind = Value::Number;
        v.number = std::stod(number);
        v.integer = number.find_first_of(".eE") == std::string::npos ? std::stoll(number)
                                                                       : static_cast<long long>(v.number);
        return v;
    }
};

inline Value parse(const std::string& text) {
    Reader reader{text};
    return reader.value();
}

inline std::string quote(const std::string& text) {
    std::string out = "\"";
    for (char c : text) {
        unsigned char u = static_cast<unsigned char>(c);
        if (c == '"' || c == '\\') {
            out += '\\';
            out += c;
        } else if (u < 0x20) {
            char buffer[8];
            snprintf(buffer, sizeof buffer, "\\u%04x", u);
            out += buffer;
        } else {
            out += c;   // UTF-8 bytes go through as they are
        }
    }
    return out + "\"";
}

// --- example values -> their C++ types (From<T>::get) ------------------------------------------------------------------

template <class T>
struct always_false : std::false_type {};

template <class T, class = void>
struct From {
    static T get(const Value&) {
        static_assert(always_false<T>::value, "the harness can't pass an example value as this parameter type");
        return T();
    }
};

template <class T>
struct From<T, std::enable_if_t<std::is_integral_v<T> && !std::is_same_v<T, bool> && !std::is_same_v<T, char>>> {
    static T get(const Value& v) { return static_cast<T>(v.integer); }
};
template <class T>
struct From<T, std::enable_if_t<std::is_floating_point_v<T>>> {
    static T get(const Value& v) { return static_cast<T>(v.number); }
};
template <>
struct From<bool> {
    static bool get(const Value& v) { return v.boolean; }
};
template <>
struct From<char> {
    static char get(const Value& v) { return v.str.empty() ? '\0' : v.str[0]; }
};
template <>
struct From<std::string> {
    static std::string get(const Value& v) { return v.str; }
};
template <class T>
struct From<std::vector<T>> {
    static std::vector<T> get(const Value& v) {
        std::vector<T> out;
        for (const Value& item : v.items) {
            out.push_back(From<T>::get(item));
        }
        return out;
    }
};

// --- their returned values -> JSON (to_json) -------------------------------------------------------------------------

// (HarnessError and the guess state are in the prelude: MountainArray and guess() use them.)

// A returned list or tree bigger than this is treated as a cycle (or a runaway), not walked forever.
constexpr size_t MAX_NODES = 100000;

inline std::string to_json(bool value) { return value ? "true" : "false"; }
inline std::string to_json(char value) { return quote(std::string(1, value)); }
inline std::string to_json(const std::string& value) { return quote(value); }
inline std::string to_json(const char* value) { return quote(value); }
inline std::string to_json(double value) {
    if (std::isnan(value)) return "NaN";
    if (std::isinf(value)) return value > 0 ? "Infinity" : "-Infinity";
    char buffer[40];
    snprintf(buffer, sizeof buffer, "%.17g", value);
    return buffer;
}
inline std::string to_json(float value) { return to_json(static_cast<double>(value)); }
template <class T>
std::enable_if_t<std::is_integral_v<T> && !std::is_same_v<T, bool> && !std::is_same_v<T, char>, std::string>
to_json(T value) {
    return std::to_string(value);
}

#ifdef HX_LIST_NODE
inline std::vector<ListNode*> walk_list(ListNode* head) {
    std::vector<ListNode*> nodes;
    for (ListNode* node = head; node != nullptr; node = node->next) {
        nodes.push_back(node);
        if (nodes.size() > MAX_NODES) throw HarnessError("the returned list doesn't end (does it have a cycle?)");
    }
    return nodes;
}
inline std::string to_json(ListNode* head) {
    std::string out = "[";
    for (ListNode* node : walk_list(head)) {
        out += (out.size() > 1 ? ", " : "") + to_json(node->val);
    }
    return out + "]";
}
#endif

#ifdef HX_TREE_NODE
// Level order, null for a missing child, no trailing nulls.
inline std::string to_json(TreeNode* root) {
    std::vector<std::string> values;
    std::deque<TreeNode*> queue{root};
    while (!queue.empty()) {
        TreeNode* node = queue.front();
        queue.pop_front();
        if (node == nullptr) {
            values.push_back("null");
            continue;
        }
        values.push_back(to_json(node->val));
        if (values.size() > MAX_NODES) throw HarnessError("the returned tree is too large (does it have a cycle?)");
        queue.push_back(node->left);
        queue.push_back(node->right);
    }
    while (!values.empty() && values.back() == "null") values.pop_back();
    std::string out = "[";
    for (size_t i = 0; i < values.size(); i++) out += (i ? ", " : "") + values[i];
    return out + "]";
}
#endif

#ifdef HX_GRAPH_NODE
// Every node reachable from `start`.
inline std::vector<Node*> reachable(Node* start) {
    std::vector<Node*> nodes;
    if (start == nullptr) return nodes;
    std::set<Node*> seen{start};
    nodes.push_back(start);
    for (size_t head = 0; head < nodes.size(); head++) {
        for (Node* neighbor : nodes[head]->neighbors) {
            if (seen.insert(neighbor).second) nodes.push_back(neighbor);
        }
    }
    return nodes;
}
// An adjacency list by value: node v's neighbors at position v - 1.
inline std::string to_json(Node* start) {
    std::vector<Node*> nodes = reachable(start);
    std::sort(nodes.begin(), nodes.end(), [](Node* a, Node* b) { return a->val < b->val; });
    std::string out = "[";
    for (size_t i = 0; i < nodes.size(); i++) {
        out += i ? ", [" : "[";
        for (size_t j = 0; j < nodes[i]->neighbors.size(); j++) {
            out += (j ? ", " : "") + to_json(nodes[i]->neighbors[j]->val);
        }
        out += "]";
    }
    return out + "]";
}
#endif

#ifdef HX_RANDOM_NODE
inline std::vector<Node*> reachable(Node* head) {
    std::vector<Node*> nodes;
    for (Node* node = head; node != nullptr; node = node->next) {
        nodes.push_back(node);
        if (nodes.size() > MAX_NODES) throw HarnessError("the returned list doesn't end (does it have a cycle?)");
    }
    return nodes;
}
// [value, random index or null] pairs, head to tail.
inline std::string to_json(Node* head) {
    std::vector<Node*> nodes = reachable(head);
    std::map<Node*, size_t> index;
    for (size_t i = 0; i < nodes.size(); i++) index[nodes[i]] = i;
    std::string out = "[";
    for (size_t i = 0; i < nodes.size(); i++) {
        std::string random = nodes[i]->random == nullptr ? "null" : std::to_string(index.at(nodes[i]->random));
        out += (i ? ", [" : "[") + to_json(nodes[i]->val) + ", " + random + "]";
    }
    return out + "]";
}
#endif

#ifdef HX_QUAD_NODE
// 0, 1, or a list of four quad trees (TL, TR, BL, BR).
inline std::string to_json(Node* node) {
    if (node == nullptr) return "null";
    if (node->isLeaf) return node->val ? "1" : "0";
    return "[" + to_json(node->topLeft) + ", " + to_json(node->topRight) + ", " + to_json(node->bottomLeft) + ", " +
           to_json(node->bottomRight) + "]";
}
#endif

template <class T>
std::string to_json(const std::vector<T>& values) {
    std::string out = "[";
    for (size_t i = 0; i < values.size(); i++) {
        out += (i ? ", " : "") + to_json(static_cast<T>(values[i]));
    }
    return out + "]";
}

// --- node arguments ---------------------------------------------------------------------------------------------------

#ifdef HX_LIST_NODE
template <>
struct From<ListNode*> {
    static ListNode* get(const Value& v) {
        ListNode* head = nullptr;
        for (size_t i = v.size(); i-- > 0;) head = new ListNode(static_cast<int>(v[i].integer), head);
        return head;
    }
};
#endif

#ifdef HX_TREE_NODE
// Level order with null for a missing child: the children of the present nodes, in order.
template <>
struct From<TreeNode*> {
    static TreeNode* get(const Value& v) {
        if (v.size() == 0 || v[0].is_null()) return nullptr;
        TreeNode* root = new TreeNode(static_cast<int>(v[0].integer));
        std::deque<TreeNode*> queue{root};
        size_t i = 1;
        while (!queue.empty() && i < v.size()) {
            TreeNode* node = queue.front();
            queue.pop_front();
            for (TreeNode** side : {&node->left, &node->right}) {
                if (i < v.size() && !v[i].is_null()) {
                    *side = new TreeNode(static_cast<int>(v[i].integer));
                    queue.push_back(*side);
                }
                i++;
            }
        }
        return root;
    }
};
#endif

#ifdef HX_GRAPH_NODE
// An adjacency list; the given node is node 1.
template <>
struct From<Node*> {
    static Node* get(const Value& v) {
        if (v.size() == 0) return nullptr;
        std::vector<Node*> nodes;
        for (size_t i = 0; i < v.size(); i++) nodes.push_back(new Node(static_cast<int>(i + 1)));
        for (size_t i = 0; i < v.size(); i++) {
            for (const Value& j : v[i].items) nodes[i]->neighbors.push_back(nodes[j.integer - 1]);
        }
        return nodes[0];
    }
};
#endif

#ifdef HX_RANDOM_NODE
template <>
struct From<Node*> {
    static Node* get(const Value& v) {
        std::vector<Node*> nodes;
        for (const Value& pair : v.items) nodes.push_back(new Node(static_cast<int>(pair[0].integer)));
        for (size_t i = 0; i < nodes.size(); i++) {
            nodes[i]->next = i + 1 < nodes.size() ? nodes[i + 1] : nullptr;
            nodes[i]->random = v[i][1].is_null() ? nullptr : nodes[v[i][1].integer];
        }
        return nodes.empty() ? nullptr : nodes[0];
    }
};
#endif

#ifdef HX_MOUNTAIN_ARRAY
template <>
struct From<MountainArray> {
    static MountainArray get(const Value& v) { return MountainArray(From<std::vector<int>>::get(v)); }
};
#endif

// Linked List Cycle: link the tail back to the node at `position` (-1: no cycle). Nothing for other types.
template <class T>
void link_cycle(T&, long long) {}
#ifdef HX_LIST_NODE
inline void link_cycle(ListNode*& head, long long position) {
    if (head == nullptr || position < 0) return;
    std::vector<ListNode*> nodes;
    for (ListNode* node = head; node != nullptr; node = node->next) nodes.push_back(node);
    nodes.back()->next = nodes.at(position);
}
#endif

// For the deep-copy check: every node object reachable from a value (nothing, for other types).
template <class T>
void collect_nodes(const T&, std::set<const void*>&) {}
#if defined(HX_GRAPH_NODE) || defined(HX_RANDOM_NODE)
inline void collect_nodes(Node* const& start, std::set<const void*>& out) {
    for (Node* node : reachable(start)) out.insert(node);
}
#endif

// --- calling their code -----------------------------------------------------------------------------------------------

// Reads a method's return type and its argument types (by value, so vector<int>& is stored as a vector<int>).
template <class F>
struct Signature;
template <class R, class C, class... A>
struct Signature<R (C::*)(A...)> {
    using Return = R;
    using Args = std::tuple<std::decay_t<A>...>;
};
template <class R, class C, class... A>
struct Signature<R (C::*)(A...) const> : Signature<R (C::*)(A...)> {};
template <class R, class C, class... A>
struct Signature<R (C::*)(A...) noexcept> : Signature<R (C::*)(A...)> {};
template <class R, class C, class... A>
struct Signature<R (C::*)(A...) const noexcept> : Signature<R (C::*)(A...)> {};
template <class R, class... A>
struct Signature<R (*)(A...)> {
    using Return = R;
    using Args = std::tuple<std::decay_t<A>...>;
};
template <class R, class... A>
struct Signature<R (*)(A...) noexcept> : Signature<R (*)(A...)> {};

template <class Tuple, size_t... I>
Tuple build_args(const std::vector<const Value*>& values, std::index_sequence<I...>) {
    return Tuple{From<std::tuple_element_t<I, Tuple>>::get(*values[I])...};
}

template <class Tuple>
Tuple build_args(const std::vector<const Value*>& values, const std::string& name) {
    if (values.size() != std::tuple_size_v<Tuple>) {
        throw HarnessError(name + " takes " + std::to_string(std::tuple_size_v<Tuple>) +
                           " arguments; the problem passes " + std::to_string(values.size()));
    }
    return build_args<Tuple>(values, std::make_index_sequence<std::tuple_size_v<Tuple>>{});
}

template <class Tuple, class F, size_t... I>
void each(Tuple& tuple, F&& f, std::index_sequence<I...>) {
    (f(std::get<I>(tuple), I), ...);
}
template <class Tuple, class F>
void each(Tuple& tuple, F&& f) {
    each(tuple, f, std::make_index_sequence<std::tuple_size_v<Tuple>>{});
}

// Calls f (a member function on `object`, or a static one) with the stored arguments, as lvalues.
template <class F, class Object, class Tuple>
decltype(auto) call(F f, Object& object, Tuple& args) {
    if constexpr (std::is_member_function_pointer_v<F>) {
        return std::apply([&](auto&... a) -> decltype(auto) { return (object.*f)(a...); }, args);
    } else {
        return std::apply([&](auto&... a) -> decltype(auto) { return f(a...); }, args);
    }
}

template <class T>
struct is_vector : std::false_type {};
template <class T>
struct is_vector<std::vector<T>> : std::true_type {};

// The guess() API's state, per example (the prelude's guess() reads it).
inline void set_guess(long long pick, long long n) {
    guess_pick = pick;
    guess_n = n;
    guess_calls = 0;
    guess_limit = 1;
    for (long long rest = n; rest > 0; rest >>= 1) guess_limit++;
}

// A function problem's answer for one example.
template <class F, class Object>
std::string run_function(Object& object, F f, const Value& spec, const Value& example) {
    using Args = typename Signature<F>::Args;
    using R = typename Signature<F>::Return;
    const Value& params = spec["params"];

    // 1. their arguments, from the example (a cycle linked in, Guess Number's pick set)
    std::vector<const Value*> values;
    for (const Value& param : params.items) {
        const Value& from = param["from"];
        values.push_back(&example[from.is_null() ? param["name"].str : from.str]);
    }
    Args args = build_args<Args>(values, spec["name"].str);
    each(args, [&](auto& arg, size_t i) {
        const Value& cycle_key = params[i]["cycle_from"];
        if (!cycle_key.is_null()) link_cycle(arg, example[cycle_key.str].integer);
    });
    if (!spec["guess_from"].is_null()) {
        set_guess(example[spec["guess_from"].str].integer, example[params[0]["name"].str].integer);
    }

    // 2. a deep copy (Clone Graph, Copy List with Random Pointer) must never hand back an original node
    const std::string& returns = spec["returns"].str;
    bool deep_copy = returns == "GraphNode" || returns == "RandomNode";
    std::set<const void*> originals;
    if (deep_copy) {
        each(args, [&](auto& arg, size_t) { collect_nodes(arg, originals); });
    }

    // 3. the call, and its answer in the examples' format
    if constexpr (std::is_void_v<R>) {
        call(f, object, args);
        return "null";
    } else {
        std::decay_t<R> returned = call(f, object, args);
        if (deep_copy) {
            std::set<const void*> copies;
            collect_nodes(returned, copies);
            for (const void* node : copies) {
                if (originals.count(node)) {
                    throw HarnessError("the copy reuses nodes of the original; it must be all new nodes");
                }
            }
        }
        if (!spec["in_place"].is_null()) {
            // LeetCode style: return k, and the param's first k values are the answer
            std::string answer;
            if constexpr (std::is_integral_v<std::decay_t<R>> && !std::is_same_v<std::decay_t<R>, bool>) {
                long long k = returned;
                each(args, [&](auto& arg, size_t i) {
                    using Arg = std::decay_t<decltype(arg)>;
                    if constexpr (is_vector<Arg>::value) {
                        if (params[i]["name"].str == spec["in_place"].str) {
                            Arg first(arg.begin(), arg.begin() + std::max(0LL, std::min<long long>(k, arg.size())));
                            answer = "[" + std::to_string(k) + ", " + to_json(first) + "]";
                        }
                    }
                });
            } else {
                throw HarnessError("should return k, an integer");
            }
            return answer;
        }
        return to_json(returned);
    }
}

// One method call of a class problem: the arguments from its example values, the answer as JSON.
template <class F, class Object>
std::string call_method(Object& object, F f, const Value& values, const std::string& name, const std::string& returns) {
    using Args = typename Signature<F>::Args;
    using R = typename Signature<F>::Return;
    std::vector<const Value*> pointers;
    for (const Value& value : values.items) pointers.push_back(&value);
    Args args = build_args<Args>(pointers, name);
    if constexpr (std::is_void_v<R>) {
        call(f, object, args);
        return "null";
    } else {
        std::decay_t<R> returned = call(f, object, args);
        return returns == "void" ? "null" : to_json(returned);
    }
}

// A codec's answer: decode(encode(input)).
template <class Object, class Encode, class Decode>
std::string run_codec(Object& object, Encode encode, Decode decode, const Value& spec, const Value& example) {
    using EncodeArgs = typename Signature<Encode>::Args;
    using DecodeArgs = typename Signature<Decode>::Args;
    const Value& param = spec["encode"]["params"][0];
    EncodeArgs input = build_args<EncodeArgs>({&example[param["name"].str]}, spec["encode"]["name"].str);
    auto encoded = call(encode, object, input);
    DecodeArgs decode_args{encoded};
    return to_json(call(decode, object, decode_args));
}

// A class problem's current call (1-based), so an error can name it; 0 outside a class problem.
inline size_t current_call = 0;

inline std::string error_name(const std::exception& error) {
    int status = 0;
    char* name = abi::__cxa_demangle(typeid(error).name(), nullptr, nullptr, &status);
    std::string out = status == 0 && name != nullptr ? name : typeid(error).name();
    free(name);
    if (out == "hx::HarnessError") return "HarnessError";
    return out;
}

inline void emit(const std::string& sentinel, const std::string& record) {
    std::string line = "\n" + sentinel + record + "\n";
    fwrite(line.data(), 1, line.size(), stdout);
    fflush(stdout);
}

}  // namespace hx

// The generated part: one example's answer as JSON (it names their class and methods).
std::string hx_run_example(const hx::Value& spec, const hx::Value& example);

int main() {
    const hx::Value spec = hx::parse(HX_SPEC);
    const hx::Value inputs = hx::parse(HX_INPUTS);
    const std::string sentinel = HX_SENTINEL;

    // each example on its own, so one error doesn't hide the others (a crash ends the program: see the header)
    for (size_t i = 0; i < inputs.size(); i++) {
        hx::emit(sentinel, "{\"started\": " + std::to_string(i) + "}");
        hx::current_call = 0;
        std::string head = "{\"example\": " + std::to_string(i);
        std::string error;
        try {
            std::string result = hx_run_example(spec, inputs[i]);
            hx::emit(sentinel, head + ", \"result\": " + result + "}");
            continue;
        } catch (const std::exception& caught) {
            error = hx::error_name(caught) + ": " + caught.what();
        } catch (...) {
            error = "an exception that isn't a std::exception";
        }
        std::string call = hx::current_call ? ", \"call\": " + std::to_string(hx::current_call) : "";
        hx::emit(sentinel, head + ", \"error\": " + hx::quote(error) + ", \"line\": null" + call + "}");
    }
    return 0;
}
