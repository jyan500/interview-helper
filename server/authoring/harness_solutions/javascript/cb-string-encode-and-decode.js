// A class with both methods, the other codec shape.
class Solution {
    encode(strs) {
        return strs.map((s) => `${s.length}#${s}`).join("");
    }

    decode(s) {
        const out = [];
        let at = 0;
        while (at < s.length) {
            const hash = s.indexOf("#", at);
            const length = Number(s.slice(at, hash));
            out.push(s.slice(hash + 1, hash + 1 + length));
            at = hash + 1 + length;
        }
        return out;
    }
}
