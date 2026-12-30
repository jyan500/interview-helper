var findInMountainArray = function(target, mountainArr) {
    const n = mountainArr.length();
    // 1. the peak
    let low = 0;
    let high = n - 1;
    while (low < high) {
        const middle = Math.floor((low + high) / 2);
        if (mountainArr.get(middle) < mountainArr.get(middle + 1)) low = middle + 1;
        else high = middle;
    }
    const peak = low;
    // 2. the rising side, then the falling side
    const search = (from, to, rising) => {
        while (from <= to) {
            const middle = Math.floor((from + to) / 2);
            const value = mountainArr.get(middle);
            if (value === target) return middle;
            if ((value < target) === rising) from = middle + 1;
            else to = middle - 1;
        }
        return -1;
    };
    const left = search(0, peak, true);
    return left !== -1 ? left : search(peak + 1, n - 1, false);
};
