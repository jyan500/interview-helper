var findOrder = function(n, prerequisites) {
    const after = Array.from({ length: n }, () => []);
    const waiting = new Array(n).fill(0);
    for (const [course, before] of prerequisites) {
        after[before].push(course);
        waiting[course] += 1;
    }
    const order = [];
    const ready = [];
    for (let i = 0; i < n; i++) {
        if (waiting[i] === 0) {
            ready.push(i);
        }
    }
    while (ready.length) {
        const course = ready.pop();
        order.push(course);
        for (const next of after[course]) {
            waiting[next] -= 1;
            if (waiting[next] === 0) {
                ready.push(next);
            }
        }
    }
    return order.length === n ? order : [];
};
