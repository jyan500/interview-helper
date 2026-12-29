// NeetCode's shape: encode and decode on Solution, with List<String>.
class Solution {
    public String encode(List<String> strs) {
        StringBuilder out = new StringBuilder();
        for (String s : strs) out.append(s.length()).append('#').append(s);
        return out.toString();
    }

    public List<String> decode(String s) {
        List<String> out = new ArrayList<>();
        int at = 0;
        while (at < s.length()) {
            int hash = s.indexOf('#', at);
            int length = Integer.parseInt(s.substring(at, hash));
            out.add(s.substring(hash + 1, hash + 1 + length));
            at = hash + 1 + length;
        }
        return out;
    }
}
