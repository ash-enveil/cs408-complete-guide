// 演示 1:KMP——打印 next 数组求法与匹配过程
// 编译:g++ -std=c++17 -O2 01-KMP演示.cpp -o demo && ./demo
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main() {
    string p = "ABABC";                 // 模式串
    string s = "ABABABCABAB";           // 文本串
    int m = p.size();

    /* next[i]:p[0..i-1] 的最长相等前后缀长度 */
    vector<int> nxt(m + 1, 0);
    nxt[0] = -1;                        // 约定 next[0] = -1
    for (int i = 1, j = -1; i < m; i++) {
        while (j >= 0 && p[i] != p[j]) j = nxt[j];
        nxt[i + 1] = ++j;
    }
    cout << "模式串 " << p << " 的 next 数组:\n  下标:";
    for (int i = 0; i <= m; i++) cout << i << " ";
    cout << "\n  值:  ";
    for (int i = 0; i <= m; i++) cout << nxt[i] << " ";
    cout << "\n";

    /* 匹配:失配时 j = next[j],文本指针 i 不回退 */
    cout << "\n匹配过程:\n";
    for (int i = 0, j = 0; i < (int)s.size(); i++) {
        while (j >= 0 && s[i] != p[j]) {
            cout << "  i=" << i << " 失配('" << s[i] << "'≠'" << p[j]
                 << "'),j 回退到 next[" << j << "]=" << nxt[j] << "\n";
            j = nxt[j];
        }
        j++;
        if (j == m) {
            cout << "  在文本下标 " << i - m + 1 << " 处命中!\n";
            j = nxt[j];                 // 可继续找下一次出现
        }
    }
    return 0;
}
