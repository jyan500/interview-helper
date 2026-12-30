/**
 * // This is MountainArray's API interface.
 * // You should not implement it, or speculate about its implementation
 * interface MountainArray {
 *     public int get(int index) {}
 *     public int length() {}
 * }
 */
class Solution {
    public int findInMountainArray(int target, MountainArray mountainArr) {
        int n = mountainArr.length();
        int low = 0, high = n - 1;
        while (low < high) {
            int middle = (low + high) / 2;
            if (mountainArr.get(middle) < mountainArr.get(middle + 1)) low = middle + 1;
            else high = middle;
        }
        int peak = low;
        int left = search(mountainArr, target, 0, peak, true);
        return left != -1 ? left : search(mountainArr, target, peak + 1, n - 1, false);
    }

    private int search(MountainArray mountainArr, int target, int from, int to, boolean rising) {
        while (from <= to) {
            int middle = (from + to) / 2;
            int value = mountainArr.get(middle);
            if (value == target) return middle;
            if ((value < target) == rising) from = middle + 1;
            else to = middle - 1;
        }
        return -1;
    }
}
