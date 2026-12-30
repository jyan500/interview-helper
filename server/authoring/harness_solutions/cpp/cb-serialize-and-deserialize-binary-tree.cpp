class Codec {
public:
    string serialize(TreeNode* root) {
        if (!root) return "#";
        return to_string(root->val) + "," + serialize(root->left) + "," + serialize(root->right);
    }

    TreeNode* deserialize(string data) {
        stringstream in(data);
        return read(in);
    }

private:
    TreeNode* read(stringstream& in) {
        string part;
        getline(in, part, ',');
        if (part == "#") return nullptr;
        TreeNode* node = new TreeNode(stoi(part));
        node->left = read(in);
        node->right = read(in);
        return node;
    }
};
