var calcEquation = function(equations, values, queries) {
    const graph = new Map();
    const link = (a, b, value) => {
        if (!graph.has(a)) graph.set(a, []);
        graph.get(a).push([b, value]);
    };
    equations.forEach(([a, b], i) => {
        link(a, b, values[i]);
        link(b, a, 1 / values[i]);
    });
    const solve = (from, to) => {
        if (!graph.has(from) || !graph.has(to)) return -1;
        const seen = new Set([from]);
        const stack = [[from, 1]];
        while (stack.length) {
            const [node, product] = stack.pop();
            if (node === to) return product;
            for (const [next, value] of graph.get(node)) {
                if (!seen.has(next)) {
                    seen.add(next);
                    stack.push([next, product * value]);
                }
            }
        }
        return -1;
    };
    return queries.map(([c, d]) => solve(c, d));
};
