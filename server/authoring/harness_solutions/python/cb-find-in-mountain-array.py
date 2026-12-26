class Solution:
    def findInMountainArray(self, target: int, mountain_arr) -> int:
        n = mountain_arr.length()
        low, high = 0, n - 1
        while low < high:
            middle = (low + high) // 2
            if mountain_arr.get(middle) < mountain_arr.get(middle + 1):
                low = middle + 1
            else:
                high = middle
        peak = low

        def search(low, high, ascending):
            while low <= high:
                middle = (low + high) // 2
                value = mountain_arr.get(middle)
                if value == target:
                    return middle
                if (value < target) == ascending:
                    low = middle + 1
                else:
                    high = middle - 1
            return -1

        found = search(0, peak, True)
        return found if found != -1 else search(peak + 1, n - 1, False)
