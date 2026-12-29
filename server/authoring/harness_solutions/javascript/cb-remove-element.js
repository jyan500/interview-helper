var removeValue = function(nums, val) {
    let k = 0;
    for (const num of nums) {
        if (num !== val) {
            nums[k] = num;
            k += 1;
        }
    }
    return k;
};
