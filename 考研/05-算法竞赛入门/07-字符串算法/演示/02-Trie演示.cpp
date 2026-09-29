// 演示 2:Trie 字典树——插入、精确查询、前缀计数
// 编译:g++ -std=c++17 -O2 02-Trie演示.cpp -o demo && ./demo
#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Trie {
    struct Node {
        int cnt = 0;                    // 以该结点结尾的单词数
        int child[26] = {0};            // 0 表示无孩子(结点从 1 开始编号)
    };
    vector<Node> t{Node()};             // t[0] 为根
    void insert(const string &s) {
        int p = 0;
        for (char c : s) {
            int k = c - 'a';
            if (!t[p].child[k]) { t[p].child[k] = t.size(); t.push_back(Node()); }
            p = t[p].child[k];
        }
        t[p].cnt++;
    }
    int count(const string &s) {        // 精确查询
        int p = 0;
        for (char c : s) {
            p = t[p].child[c - 'a'];
            if (!p) return 0;
        }
        return t[p].cnt;
    }
};

int main() {
    Trie trie;
    vector<string> words = {"apple", "app", "apply", "app", "ape", "banana"};
    cout << "依次插入:";
    for (auto &w : words) { cout << w << " "; trie.insert(w); }
    cout << "\n(插入 app 两次,用于演示计数)\n\n";
    for (string q : {"app", "apple", "appl", "banana", "cat"})
        cout << "精确查询 " << q << " → " << trie.count(q) << " 次\n";
    cout << "\n说明:查询 \"appl\" 得 0,因为没有任何单词以它结尾——\n"
            "但所有单词共享前缀结点,这正是 Trie \"按前缀组织\"的意义;统计前缀出现次数\n"
            "只需把 cnt 改为\"经过计数\",查询时返回路径末结点的经过数即可(见章节正文模板)。\n";
    return 0;
}
