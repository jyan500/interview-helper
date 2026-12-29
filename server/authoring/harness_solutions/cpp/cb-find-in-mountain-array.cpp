/**
 * // This is the MountainArray's API interface.
 * // You should not implement it, or speculate about its implementation
 * class MountainArray {
 *   public:
 *     int get(int index);
 *     int length();
 * };
 */
class Solution {
    int search(MountainArray& mountainArr, int target, int from, int to, bool rising) {
        while (from <= to) {
            int middle = (from + to) / 2;
            int value = mountainArr.get(middle);
            if (value == target) return middle;
            if ((value < target) == rising) from = middle + 1;
            else to = middle - 1;
        }
        return -1;
    }

public:
    int findInMountainArray(int target, MountainArray& mountainArr) {
        int n = mountainArr.length();
        int low = 0, high = n - 1;
        while (low < high) {
            int middle = (low + high) / 2;
            if (mountainArr.get(middle) < mountainArr.get(middle + 1)) low = middle + 1;
            else high = middle;
        }
        int left = search(mountainArr, target, 0, low, true);
        return left != -1 ? left : search(mountainArr, target, low + 1, n - 1, false);
    }
};
