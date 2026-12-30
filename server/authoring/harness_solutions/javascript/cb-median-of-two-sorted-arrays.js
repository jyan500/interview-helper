var findMedianSortedArrays = function(nums1, nums2) {
    if (nums1.length > nums2.length) return findMedianSortedArrays(nums2, nums1);
    const m = nums1.length;
    const n = nums2.length;
    let low = 0;
    let high = m;
    while (low <= high) {
        const i = Math.floor((low + high) / 2);
        const j = Math.floor((m + n + 1) / 2) - i;
        const leftA = i === 0 ? -Infinity : nums1[i - 1];
        const rightA = i === m ? Infinity : nums1[i];
        const leftB = j === 0 ? -Infinity : nums2[j - 1];
        const rightB = j === n ? Infinity : nums2[j];
        if (leftA <= rightB && leftB <= rightA) {
            if ((m + n) % 2 === 1) return Math.max(leftA, leftB);
            return (Math.max(leftA, leftB) + Math.min(rightA, rightB)) / 2;
        }
        if (leftA > rightB) high = i - 1;
        else low = i + 1;
    }
    return 0;
};
