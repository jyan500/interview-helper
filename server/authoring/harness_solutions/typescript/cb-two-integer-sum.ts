interface Seen {
    [value: number]: number;
}

function pairWithSum(nums: number[], target: number): number[] {
    const seen: Seen = {};
    for (let i = 0; i < nums.length; i++) {
        const wanted: number = target - nums[i];
        if (seen[wanted] !== undefined) {
            return [seen[wanted], i];
        }
        seen[nums[i]] = i;
    }
    return [];
}
