/**
 * Forward declaration of guess API.
 * @param {number} num   your guess
 * @return 	            -1 if num is higher than the picked number
 *			             1 if num is lower than the picked number
 *                       otherwise return 0
 * var guess = function(num) {}
 */
var guessNumber = function(n) {
    let low = 1;
    let high = n;
    while (low <= high) {
        const middle = Math.floor((low + high) / 2);
        const answer = guess(middle);
        if (answer === 0) return middle;
        if (answer < 0) high = middle - 1;
        else low = middle + 1;
    }
    return -1;
};
