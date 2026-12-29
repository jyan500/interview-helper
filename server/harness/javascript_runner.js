/* The JavaScript and TypeScript harness RUNNER: the program logic that calls a candidate's code on a problem's
 * examples. harness/javascript.py copies this file's text into the program it builds, as
 *
 *     const __harness = <this file: one function expression, called>;
 *     __harness.main(SPEC, INPUTS, SENTINEL, options);
 *
 * so everything here is local to one function: a candidate naming something `dump` or `main` can't collide with it.
 * It's the same harness as python_runner.py (read that file's docstring first); only the loading differs:
 *
 *   JavaScript  the code arrives as a string and runs in its own vm context under the filename "<candidate>": a
 *               syntax error becomes {"load_error"} with its line, and an error's line is read off the stack.
 *   TypeScript  tsc has to compile the code, so it's pasted into the program itself (line 2, under the
 *               `// @ts-nocheck` that makes type errors not count: LeetCode-style code runs even with loose types).
 *               Its names are read with a direct eval at the program's top level (options.lookup), and an error's
 *               line is mapped back from script.js to the candidate's TypeScript through tsc's source map.
 *
 * The node classes (ListNode, TreeNode, _Node / Node, MountainArray) and guess() are given to the candidate under
 * the names LeetCode uses. A candidate that defines its own ListNode or TreeNode gets theirs used. So are
 * PriorityQueue, MinPriorityQueue and MaxPriorityQueue, LeetCode's built-in heaps (see makePriorityQueue).
 *
 * Output: the same sentinel records as python_runner.py ({"started"}, {"example", "result"}, {"example", "error",
 * "line", "call"?}, {"load_error", "line"}). Written plain JavaScript (no types) so the TypeScript program compiles it
 * as it is.
 */
(function () {
    "use strict";

    // A returned list or tree bigger than this is treated as a cycle (or a runaway), not walked forever.
    const MAX_NODES = 100000;
    // Find in Mountain Array's limit on get calls (its statement's, and LeetCode's).
    const MAX_MOUNTAIN_GETS = 100;

    class HarnessError extends Error {
        constructor(message) {
            super(message);
            this.name = "HarnessError";
        }
    }

    // A class problem's call that threw: which call, and the original error.
    class CallError extends Error {
        constructor(call, error) {
            super(String(error));
            this.call = call;
            this.error = error;
        }
    }

    class ListNode {
        constructor(val, next) {
            this.val = val === undefined ? 0 : val;
            this.next = next === undefined ? null : next;
        }
    }

    class TreeNode {
        constructor(val, left, right) {
            this.val = val === undefined ? 0 : val;
            this.left = left === undefined ? null : left;
            this.right = right === undefined ? null : right;
        }
    }

    // LeetCode's _Node for Copy List with Random Pointer.
    class RandomNode {
        constructor(val, next, random) {
            this.val = val === undefined ? 0 : val;
            this.next = next === undefined ? null : next;
            this.random = random === undefined ? null : random;
        }
    }

    // LeetCode's _Node for Clone Graph.
    class GraphNode {
        constructor(val, neighbors) {
            this.val = val === undefined ? 0 : val;
            this.neighbors = neighbors === undefined ? [] : neighbors;
        }
    }

    // LeetCode's _Node for Construct Quad Tree. Our statement's format (0, 1, or an array of four) is accepted too.
    class QuadNode {
        constructor(val, isLeaf, topLeft, topRight, bottomLeft, bottomRight) {
            this.val = val === undefined ? false : val;
            this.isLeaf = isLeaf === undefined ? false : isLeaf;
            this.topLeft = topLeft === undefined ? null : topLeft;
            this.topRight = topRight === undefined ? null : topRight;
            this.bottomLeft = bottomLeft === undefined ? null : bottomLeft;
            this.bottomRight = bottomRight === undefined ? null : bottomRight;
        }
    }

    // Read only through get and length, at most MAX_MOUNTAIN_GETS calls to get.
    class MountainArray {
        constructor(values) {
            this._values = values;
            this._gets = 0;
        }

        get(index) {
            this._gets += 1;
            if (this._gets > MAX_MOUNTAIN_GETS) {
                throw new HarnessError(`more than ${MAX_MOUNTAIN_GETS} calls to get`);
            }
            return this._values[index];
        }

        length() {
            return this._values.length;
        }
    }

    /* LeetCode's JavaScript has @datastructures-js/priority-queue loaded as globals (PriorityQueue,
     * MinPriorityQueue, MaxPriorityQueue), so candidates use it without defining it. This is a small stand-in for
     * it, taking both of its API styles, since code written for either runs on LeetCode:
     *   v6     new MinPriorityQueue(x => x.cost), new PriorityQueue((a, b) => a - b); enqueue(x); dequeue() -> x
     *   v4/v5  new MinPriorityQueue({ priority: x => x.cost }) or enqueue(x, priority); dequeue() -> {priority, element}
     * Results come back as {priority, element} only when the queue has priorities (the v4/v5 style); otherwise as
     * the element. */
    function makePriorityQueue(direction) {
        // direction: 1 smallest first, -1 largest first, 0 by the given comparator (and smallest first without one)
        const order = direction === 0 ? 1 : direction;
        function natural(a, b) {
            return a < b ? -order : a > b ? order : 0;
        }

        return class {
            constructor(options, values) {
                // 1. the ordering: a comparator, a key function, or a v4/v5 options object
                this._key = null;
                this._compare = natural;
                this._wrap = false;
                if (typeof options === "function") {
                    if (direction === 0) {
                        this._compare = options;
                    } else {
                        this._key = options;
                    }
                } else if (options !== null && typeof options === "object") {
                    if (typeof options.compare === "function") {
                        this._compare = options.compare;
                    }
                    if (typeof options.priority === "function") {
                        this._key = options.priority;
                        this._wrap = true;
                    }
                }
                // 2. the heap holds entries {element, priority}; priority is set in the v4/v5 style only
                this._heap = [];
                if (Array.isArray(values)) {
                    values.forEach((value) => this.enqueue(value));
                }
            }

            static fromArray(values, options) {
                return new this(options, values);
            }

            _before(a, b) {
                if (a.priority !== undefined && b.priority !== undefined) {
                    return natural(a.priority, b.priority) < 0;
                }
                if (this._key !== null) {
                    return natural(this._key(a.element), this._key(b.element)) < 0;
                }
                return this._compare(a.element, b.element) < 0;
            }

            _out(entry) {
                if (entry === undefined) {
                    return null;
                }
                if (!this._wrap) {
                    return entry.element;
                }
                const priority = entry.priority !== undefined ? entry.priority
                    : this._key !== null ? this._key(entry.element) : entry.element;
                return { priority: priority, element: entry.element };
            }

            enqueue(element, priority) {
                const entry = { element: element, priority: undefined };
                if (priority !== undefined) {
                    entry.priority = priority;
                    this._wrap = true;
                } else if (this._wrap && this._key !== null) {
                    entry.priority = this._key(element);
                }
                // sift up
                const heap = this._heap;
                heap.push(entry);
                let i = heap.length - 1;
                while (i > 0) {
                    const parent = (i - 1) >> 1;
                    if (!this._before(heap[i], heap[parent])) {
                        break;
                    }
                    [heap[i], heap[parent]] = [heap[parent], heap[i]];
                    i = parent;
                }
                return this;
            }

            push(element, priority) {
                return this.enqueue(element, priority);
            }

            dequeue() {
                const heap = this._heap;
                if (heap.length === 0) {
                    return null;
                }
                const top = heap[0];
                const last = heap.pop();
                if (heap.length > 0) {
                    // sift down
                    heap[0] = last;
                    let i = 0;
                    for (;;) {
                        const left = 2 * i + 1;
                        const right = left + 1;
                        let best = i;
                        if (left < heap.length && this._before(heap[left], heap[best])) {
                            best = left;
                        }
                        if (right < heap.length && this._before(heap[right], heap[best])) {
                            best = right;
                        }
                        if (best === i) {
                            break;
                        }
                        [heap[i], heap[best]] = [heap[best], heap[i]];
                        i = best;
                    }
                }
                return this._out(top);
            }

            pop() {
                return this.dequeue();
            }

            front() {
                return this._out(this._heap[0]);
            }

            back() {
                let last;
                for (const entry of this._heap) {
                    if (last === undefined || this._before(last, entry)) {
                        last = entry;
                    }
                }
                return this._out(last);
            }

            size() {
                return this._heap.length;
            }

            isEmpty() {
                return this._heap.length === 0;
            }

            clear() {
                this._heap = [];
            }

            _sorted() {
                return this._heap.slice().sort((a, b) => (this._before(a, b) ? -1 : this._before(b, a) ? 1 : 0));
            }

            toArray() {
                return this._sorted().map((entry) => this._out(entry));
            }

            contains(test) {
                return this._heap.some((entry) => test(entry.element));
            }

            // removes the elements test accepts; returns them
            remove(test) {
                const kept = this._heap.filter((entry) => !test(entry.element));
                const removed = this._heap.filter((entry) => test(entry.element)).map((entry) => this._out(entry));
                this._heap = [];
                for (const entry of kept) {
                    this.enqueue(entry.element, entry.priority);
                }
                return removed;
            }

            *[Symbol.iterator]() {
                while (!this.isEmpty()) {
                    yield this.dequeue();
                }
            }
        };
    }

    const PriorityQueue = makePriorityQueue(0);
    const MinPriorityQueue = makePriorityQueue(1);
    const MaxPriorityQueue = makePriorityQueue(-1);
    const QUEUE_CLASSES = {
        PriorityQueue: PriorityQueue, MinPriorityQueue: MinPriorityQueue, MaxPriorityQueue: MaxPriorityQueue,
    };

    // spec type -> [the names the candidate's code uses, our class]
    const NODE_CLASSES = {
        "ListNode": [["ListNode"], ListNode], "ListNode[]": [["ListNode"], ListNode],
        "TreeNode": [["TreeNode"], TreeNode], "RandomNode": [["Node", "_Node"], RandomNode],
        "GraphNode": [["Node", "_Node"], GraphNode], "QuadNode": [["Node", "_Node"], QuadNode],
        "MountainArray": [["MountainArray"], MountainArray],
    };
    // names that are never the entry point, even when the candidate defines them
    const NODE_NAMES = ["ListNode", "TreeNode", "Node", "_Node", "MountainArray", "guess"].concat(
        Object.keys(QUEUE_CLASSES));

    // guess(num) for Guess Number: the current example's, set by runFunction.
    let currentGuess = null;

    function guess(num) {
        if (currentGuess === null) {
            throw new HarnessError("guess isn't available in this problem");
        }
        return currentGuess(num);
    }

    // guess(num) -> -1 / 1 / 0. More than bitLength(n) + 1 calls (what binary search needs) is an error.
    function makeGuess(pick, n) {
        let calls = 0;
        const limit = n > 0 ? n.toString(2).length + 1 : 1;
        return function (num) {
            calls += 1;
            if (calls > limit) {
                throw new HarnessError(`more than ${limit} calls to guess for n = ${n}: not O(log n)`);
            }
            return pick < num ? -1 : (pick > num ? 1 : 0);
        };
    }

    // --- spec ---------------------------------------------------------------------------------------------------

    function functionsOf(spec) {
        if (spec.kind === "function") {
            return [spec];
        }
        if (spec.kind === "codec") {
            return [spec.encode, spec.decode];
        }
        return [{ params: spec["constructor"], returns: "void" }].concat(spec.methods);
    }

    // The names given to the candidate's code: {name: value}, for the node types the spec uses (and guess).
    function candidateGlobals(spec) {
        const globals = Object.assign({}, QUEUE_CLASSES);
        for (const fn of functionsOf(spec)) {
            const types = fn.params.map((param) => param.type).concat([fn.returns]);
            for (const type of types) {
                if (NODE_CLASSES[type]) {
                    for (const name of NODE_CLASSES[type][0]) {
                        globals[name] = NODE_CLASSES[type][1];
                    }
                }
            }
        }
        if (spec.guess_from) {
            globals.guess = guess;
        }
        return globals;
    }

    // --- example format -> real objects ------------------------------------------------------------------------

    function buildList(values, cls) {
        let head = null;
        for (let i = values.length - 1; i >= 0; i--) {
            const node = new cls(values[i]);
            node.next = head;
            head = node;
        }
        return head;
    }

    // Level order with null for a missing child: the children of the present nodes, in order.
    function buildTree(values, cls) {
        if (values.length === 0 || values[0] === null) {
            return null;
        }
        const root = new cls(values[0]);
        const queue = [root];
        let head = 0;
        let i = 1;
        while (head < queue.length && i < values.length) {
            const node = queue[head++];
            for (const side of ["left", "right"]) {
                if (i < values.length && values[i] !== null) {
                    const child = new cls(values[i]);
                    node[side] = child;
                    queue.push(child);
                }
                i += 1;
            }
        }
        return root;
    }

    // One argument, from its example value. `classes` holds the ListNode / TreeNode the candidate sees.
    function build(type, value, example, param, classes) {
        if (type === "ListNode") {
            const head = buildList(value, classes.ListNode);
            const cycleKey = param.cycle_from;
            if (cycleKey && example[cycleKey] >= 0 && head !== null) {
                // 1. link the tail back to the node at that index
                const nodes = [];
                for (let node = head; node !== null; node = node.next) {
                    nodes.push(node);
                }
                nodes[nodes.length - 1].next = nodes[example[cycleKey]];
            }
            return head;
        }
        if (type === "ListNode[]") {
            return value.map((values) => buildList(values, classes.ListNode));
        }
        if (type === "TreeNode") {
            return buildTree(value, classes.TreeNode);
        }
        if (type === "RandomNode") {
            const nodes = value.map((pair) => new RandomNode(pair[0]));
            value.forEach((pair, i) => {
                nodes[i].next = i + 1 < nodes.length ? nodes[i + 1] : null;
                nodes[i].random = pair[1] === null ? null : nodes[pair[1]];
            });
            return nodes.length ? nodes[0] : null;
        }
        if (type === "GraphNode") {
            if (value.length === 0) {
                return null;
            }
            const nodes = value.map((_, i) => new GraphNode(i + 1));
            value.forEach((neighbors, i) => {
                nodes[i].neighbors = neighbors.map((j) => nodes[j - 1]);
            });
            return nodes[0];
        }
        if (type === "MountainArray") {
            return new MountainArray(value);
        }
        // a fresh copy, so an example's values can't leak between runs
        return JSON.parse(JSON.stringify(value));
    }

    // --- real objects -> example format ------------------------------------------------------------------------

    function walkList(head) {
        const nodes = [];
        for (let node = head; node !== null && node !== undefined; node = node.next) {
            nodes.push(node);
            if (nodes.length > MAX_NODES) {
                throw new HarnessError("the returned list doesn't end (does it have a cycle?)");
            }
        }
        return nodes;
    }

    // Level order, null for a missing child, no trailing nulls.
    function dumpTree(root) {
        const values = [];
        const queue = [root === undefined ? null : root];
        let head = 0;
        while (head < queue.length) {
            const node = queue[head++];
            if (node === null || node === undefined) {
                values.push(null);
                continue;
            }
            values.push(node.val);
            if (values.length > MAX_NODES) {
                throw new HarnessError("the returned tree is too large (does it have a cycle?)");
            }
            queue.push(node.left === undefined ? null : node.left);
            queue.push(node.right === undefined ? null : node.right);
        }
        while (values.length && values[values.length - 1] === null) {
            values.pop();
        }
        return values;
    }

    // Every node reachable from a GraphNode or RandomNode value.
    function reachableNodes(type, start) {
        if (type === "RandomNode") {
            return walkList(start);
        }
        if (start === null || start === undefined) {
            return [];
        }
        const seen = new Set([start]);
        const queue = [start];
        let head = 0;
        while (head < queue.length) {
            for (const neighbor of queue[head++].neighbors) {
                if (!seen.has(neighbor)) {
                    seen.add(neighbor);
                    queue.push(neighbor);
                }
            }
        }
        return queue;
    }

    // Every node reachable from `start`, as an adjacency list by value: node v's neighbors at position v - 1.
    function dumpGraph(start) {
        const nodes = reachableNodes("GraphNode", start).slice();
        nodes.sort((a, b) => a.val - b.val);
        return nodes.map((node) => Array.from(node.neighbors, (neighbor) => neighbor.val));
    }

    function dumpQuad(node) {
        if (node === null || node === undefined) {
            return null;
        }
        if (typeof node === "number") {
            return node;
        }
        if (Array.isArray(node)) {
            return node.map(dumpQuad);
        }
        if (node.isLeaf) {
            return node.val ? 1 : 0;
        }
        return [dumpQuad(node.topLeft), dumpQuad(node.topRight), dumpQuad(node.bottomLeft),
            dumpQuad(node.bottomRight)];
    }

    // A returned value as JSON: a typed array becomes an array; a Set, Map or plain object is the wrong shape.
    function plain(value) {
        if (value === undefined) {
            return null;
        }
        if (Array.isArray(value)) {
            return value.map(plain);
        }
        if (ArrayBuffer.isView(value)) {
            return Array.from(value, plain);
        }
        const tag = Object.prototype.toString.call(value);
        if (tag === "[object Set]") {
            throw new HarnessError("returned a Set; the answer must be an array");
        }
        if (tag === "[object Map]") {
            throw new HarnessError("returned a Map; the answer must be an array or a value");
        }
        if (typeof value === "bigint") {
            return Number(value);
        }
        if (value !== null && typeof value === "object" && tag !== "[object String]"
            && tag !== "[object Number]" && tag !== "[object Boolean]") {
            throw new HarnessError("returned an object; the answer must be an array or a value");
        }
        return value === null ? null : value.valueOf();
    }

    // One returned value, in the examples' format.
    function dump(type, value) {
        if (type === "void") {
            return null;
        }
        if (type === "ListNode") {
            return walkList(value).map((node) => node.val);
        }
        if (type === "ListNode[]") {
            return value.map((head) => walkList(head).map((node) => node.val));
        }
        if (type === "TreeNode") {
            return dumpTree(value);
        }
        if (type === "RandomNode") {
            const nodes = walkList(value);
            const index = new Map(nodes.map((node, i) => [node, i]));
            return nodes.map((node) => [node.val,
                node.random === null || node.random === undefined ? null : index.get(node.random)]);
        }
        if (type === "GraphNode") {
            return dumpGraph(value);
        }
        if (type === "QuadNode") {
            return dumpQuad(value);
        }
        return plain(value);
    }

    // --- finding the candidate's code --------------------------------------------------------------------------

    function isClass(value) {
        return typeof value === "function" && /^class[\s{]/.test(Function.prototype.toString.call(value));
    }

    // The names the candidate declares at the top level (column 0), in order. A text scan: class, let and const
    // don't become properties of a global object, so there's nothing to list them from.
    function declaredNames(code) {
        const pattern = /^(?:export\s+)?(?:(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)|(?:const|let|var|class)\s+([A-Za-z_$][\w$]*))/gm;
        const names = [];
        let match;
        while ((match = pattern.exec(code)) !== null) {
            const name = match[1] || match[2];
            if (!names.includes(name) && !NODE_NAMES.includes(name)) {
                names.push(name);
            }
        }
        return names;
    }

    function methodNames(cls) {
        return Object.getOwnPropertyNames(cls.prototype).filter((key) => {
            const descriptor = Object.getOwnPropertyDescriptor(cls.prototype, key);
            return key !== "constructor" && !key.startsWith("_") && typeof descriptor.value === "function";
        });
    }

    // A factory for the entry point: a top-level function, a Solution method (a fresh Solution per example), or,
    // failing both, the ONLY function or Solution method the candidate wrote.
    function findFunction(loaded, name) {
        const value = loaded.lookup(name);
        if (typeof value === "function" && !isClass(value)) {
            return () => value;
        }
        const solution = loaded.lookup("Solution");
        if (typeof solution === "function") {
            const methods = methodNames(solution);
            const method = typeof solution.prototype[name] === "function" ? name
                : (methods.length === 1 ? methods[0] : null);
            if (method !== null) {
                return () => {
                    const instance = new solution();
                    return instance[method].bind(instance);
                };
            }
        }
        const functions = loaded.names.map(loaded.lookup)
            .filter((item) => typeof item === "function" && !isClass(item));
        if (functions.length === 1) {
            return () => functions[0];
        }
        throw new HarnessError(`no function named ${name} (or a Solution method)`);
    }

    function findClass(loaded, name) {
        const value = loaded.lookup(name);
        if (typeof value === "function") {
            return value;
        }
        const classes = loaded.names.map(loaded.lookup).filter(isClass);
        if (classes.length === 1) {
            return classes[0];
        }
        throw new HarnessError(`no class named ${name}`);
    }

    // A factory for [encode, decode]: two top-level functions, or a class that has both (Codec, Solution, ...).
    function findCodec(loaded, encodeName, decodeName) {
        const encode = loaded.lookup(encodeName);
        const decode = loaded.lookup(decodeName);
        if (typeof encode === "function" && typeof decode === "function" && !isClass(encode)) {
            return () => [encode, decode];
        }
        const candidates = ["Codec", "Solution"].concat(loaded.names).map(loaded.lookup);
        for (const cls of candidates) {
            if (typeof cls === "function" && cls.prototype
                && typeof cls.prototype[encodeName] === "function" && typeof cls.prototype[decodeName] === "function") {
                return () => {
                    const instance = new cls();
                    return [instance[encodeName].bind(instance), instance[decodeName].bind(instance)];
                };
            }
        }
        throw new HarnessError(`no ${encodeName} and ${decodeName} functions (or a class with both)`);
    }

    // --- loading -------------------------------------------------------------------------------------------------

    // A syntax error's line. Node keeps it out of error.stack for code that doesn't compile, so a child
    // `node --check` on a copy of the code reports it ("<file>:3"). Only runs when their code doesn't compile.
    function syntaxErrorLine(code) {
        try {
            const fs = require("fs");
            const os = require("os");
            const path = require("path");
            const file = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "harness-")), "candidate.js");
            fs.writeFileSync(file, code);
            const checked = require("child_process").spawnSync(process.execPath, ["--check", file],
                { encoding: "utf8", timeout: 5000 });
            const match = /candidate\.js:(\d+)/.exec(checked.stderr || "");
            return match ? Number(match[1]) : null;
        } catch (error) {
            return null;
        }
    }

    // JavaScript: the code runs in its own vm context, with the node classes as its globals.
    function loadInVm(code, spec) {
        const vm = require("vm");
        const sandbox = Object.assign({ console: console }, candidateGlobals(spec));
        const context = vm.createContext(sandbox);
        let script;
        try {
            script = new vm.Script(code, { filename: "<candidate>" });
        } catch (error) {
            if (error !== null && typeof error === "object") {
                error.candidateLine = syntaxErrorLine(code);
            }
            throw error;
        }
        script.runInContext(context);
        const evaluate = new vm.Script("(name) => { try { return eval(name); } catch (error) { return undefined; } }",
            { filename: "<harness>" }).runInContext(context);
        return {
            names: declaredNames(code),
            lookup: (name) => (/^[A-Za-z_$][\w$]*$/.test(name) ? evaluate(name) : undefined),
            lineOf: (error) => {
                const match = /<candidate>:(\d+)/.exec(String(error && error.stack));
                return match ? Number(match[1]) : null;
            },
        };
    }

    // TypeScript: the code is already in the program, from line 2; its names come through options.lookup.
    function loadEmbedded(options) {
        const lineCount = options.candidate.split("\n").length;
        let sourceMap = null;
        try {
            const fs = require("fs");
            const { SourceMap } = require("module");
            sourceMap = new SourceMap(JSON.parse(fs.readFileSync(options.file + ".map", "utf8")));
        } catch (error) {
            sourceMap = null;   // no map (a local run without one): errors just have no line
        }
        const fileName = require("path").basename(options.file).replace(/[.]/g, "[.]");
        return {
            names: declaredNames(options.candidate),
            lookup: (name) => {
                if (!/^[A-Za-z_$][\w$]*$/.test(name)) {
                    return undefined;
                }
                try {
                    return options.lookup(name);
                } catch (error) {
                    return undefined;
                }
            },
            lineOf: (error) => {
                if (sourceMap === null) {
                    return null;
                }
                // 1. the innermost stack frame in script.js that maps back into the candidate's lines
                const frame = new RegExp(fileName + ":(\\d+):(\\d+)", "g");
                const stack = String(error && error.stack);
                let match;
                while ((match = frame.exec(stack)) !== null) {
                    const entry = sourceMap.findEntry(Number(match[1]) - 1, Number(match[2]) - 1);
                    const line = entry && entry.originalLine !== undefined ? entry.originalLine + 1 : null;
                    if (line !== null && line >= 2 && line <= lineCount + 1) {
                        return line - 1;
                    }
                }
                return null;
            },
        };
    }

    // --- running -------------------------------------------------------------------------------------------------

    // [message, candidate line or null] for a thrown value.
    function describe(error, loaded) {
        let message;
        if (error !== null && typeof error === "object" && "message" in error) {
            message = `${error.name || "Error"}: ${error.message}`;
        } else {
            message = `Uncaught ${typeof error === "string" ? JSON.stringify(error) : String(error)}`;
        }
        if (error !== null && typeof error === "object" && typeof error.candidateLine === "number") {
            return [message, error.candidateLine];
        }
        return [message, loaded ? loaded.lineOf(error) : null];
    }

    function runFunction(spec, entry, example, classes) {
        const args = spec.params.map((param) =>
            build(param.type, example[param.from || param.name], example, param, classes));
        currentGuess = spec.guess_from ? makeGuess(example[spec.guess_from], example[spec.params[0].name]) : null;
        // a deep copy (Clone Graph, Copy List with Random Pointer) must never hand back an original node
        const copyType = spec.returns === "GraphNode" || spec.returns === "RandomNode" ? spec.returns : null;
        const originals = new Set();
        if (copyType) {
            spec.params.forEach((param, i) => {
                if (param.type === copyType) {
                    reachableNodes(copyType, args[i]).forEach((node) => originals.add(node));
                }
            });
        }
        const returned = entry()(...args);
        if (copyType && reachableNodes(copyType, returned).some((node) => originals.has(node))) {
            throw new HarnessError("the copy reuses nodes of the original; it must be all new nodes");
        }
        if (spec.in_place) {
            // LeetCode style: return k, and the param's first k values are the answer
            const position = spec.params.map((param) => param.name).indexOf(spec.in_place);
            if (!Number.isInteger(returned)) {
                throw new HarnessError(`should return k, an integer, not ${JSON.stringify(returned)}`);
            }
            return [returned, plain(args[position].slice(0, returned))];
        }
        return dump(spec.returns, returned);
    }

    function runClass(spec, cls, example, classes) {
        const methods = {};
        for (const method of spec.methods) {
            methods[method.name] = method;
        }
        const results = [];
        let instance = null;
        for (let i = 0; i < example.operations.length; i++) {
            const call = i + 1;
            const name = example.operations[i];
            const signature = call === 1 ? { params: spec["constructor"], returns: "void" } : methods[name];
            const args = signature.params.map((param, j) =>
                build(param.type, example.arguments[i][j], example, param, classes));
            try {
                if (call === 1) {
                    instance = new cls(...args);
                    results.push(null);
                } else {
                    if (typeof instance[name] !== "function") {
                        throw new HarnessError(`${spec.name} has no method ${name}`);
                    }
                    results.push(dump(signature.returns, instance[name](...args)));
                }
            } catch (error) {
                throw new CallError(call, error);
            }
        }
        return results;
    }

    function runCodec(spec, codec, example, classes) {
        const param = spec.encode.params[0];
        const pair = codec();
        const encoded = pair[0](build(param.type, example[param.name], example, param, classes));
        if (spec.encode.returns === "string" && typeof encoded !== "string") {
            throw new HarnessError(`${spec.encode.name} should return a string, not ${typeof encoded}`);
        }
        return dump(spec.decode.returns, pair[1](encoded));
    }

    /* options: {mode: "js", candidate: code} or {mode: "ts", candidate: code, lookup: name -> value, file:
     * __filename}. */
    function main(spec, inputs, sentinel, options) {
        function emit(record) {
            process.stdout.write("\n" + sentinel + JSON.stringify(record) + "\n");
        }

        // 1. load their code, then find the entry point
        let loaded = null;
        let entry;
        try {
            loaded = options.mode === "js" ? loadInVm(options.candidate, spec) : loadEmbedded(options);
            if (spec.kind === "function") {
                entry = findFunction(loaded, spec.name);
            } else if (spec.kind === "class") {
                entry = findClass(loaded, spec.name);
            } else {
                entry = findCodec(loaded, spec.encode.name, spec.decode.name);
            }
        } catch (error) {
            const [message, line] = describe(error, loaded);
            emit({ load_error: message, line: line });
            return;
        }

        // 2. the node classes their code sees: theirs if they wrote their own ListNode / TreeNode
        const classes = { ListNode: ListNode, TreeNode: TreeNode };
        for (const name of ["ListNode", "TreeNode"]) {
            const theirs = loaded.lookup(name);
            if (typeof theirs === "function") {
                classes[name] = theirs;
            }
        }

        // 3. each example on its own, so one crash doesn't hide the others
        inputs.forEach((example, i) => {
            emit({ started: i });
            let record = { example: i };
            try {
                if (spec.kind === "function") {
                    record.result = runFunction(spec, entry, example, classes);
                } else if (spec.kind === "class") {
                    record.result = runClass(spec, entry, example, classes);
                } else {
                    record.result = runCodec(spec, entry, example, classes);
                }
                JSON.stringify(record);   // a value JSON can't write fails here, inside the try
            } catch (error) {
                const call = error instanceof CallError ? error.call : null;
                const [message, line] = describe(call ? error.error : error, loaded);
                record = { example: i, error: message, line: line };
                if (call) {
                    record.call = call;
                }
            }
            emit(record);
        });
    }

    return {
        main: main, guess: guess, ListNode: ListNode, TreeNode: TreeNode, RandomNode: RandomNode,
        GraphNode: GraphNode, QuadNode: QuadNode, MountainArray: MountainArray,
        PriorityQueue: PriorityQueue, MinPriorityQueue: MinPriorityQueue, MaxPriorityQueue: MaxPriorityQueue,
    };
})()
