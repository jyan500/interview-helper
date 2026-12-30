public class Codec {
    public String serialize(TreeNode root) {
        StringBuilder out = new StringBuilder();
        write(root, out);
        return out.toString();
    }

    private void write(TreeNode node, StringBuilder out) {
        if (node == null) {
            out.append("#,");
            return;
        }
        out.append(node.val).append(',');
        write(node.left, out);
        write(node.right, out);
    }

    public TreeNode deserialize(String data) {
        Deque<String> parts = new ArrayDeque<>(Arrays.asList(data.split(",")));
        return read(parts);
    }

    private TreeNode read(Deque<String> parts) {
        String part = parts.poll();
        if (part == null || part.equals("#")) return null;
        TreeNode node = new TreeNode(Integer.parseInt(part));
        node.left = read(parts);
        node.right = read(parts);
        return node;
    }
}
