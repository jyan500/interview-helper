// LeetCode's ES5 shape: a constructor function and prototype methods.
var KthLargest = function(k, nums) {
    this.k = k;
    this.values = nums.slice().sort((a, b) => b - a);
};

KthLargest.prototype.add = function(val) {
    let at = 0;
    while (at < this.values.length && this.values[at] > val) at++;
    this.values.splice(at, 0, val);
    return this.values[this.k - 1];
};
