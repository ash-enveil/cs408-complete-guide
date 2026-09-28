// 演示 3:字符串哈希——O(1) 判断任意子串相等/回文
// 编译:g++ -std=c++17 -O2 03-字符串哈希.cpp -o demo && ./demo
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main() {
    string s = "abcdeedcbaXYZ";
    int n = s.size();
    const unsigned long long B = 131, MOD = (1ULL << 61) - 1;

    /* h[i] = s[0..i-1] 的哈希;pw[i] = B^i */
    vector<unsigned long long> h(n + 1, 0), pw(n + 1, 1);
    for (int i = 0; i < n; i++) {
        h[i + 1] = (h[i] * B + s[i]) % MOD;
        pw[i + 1] = pw[i] * B % MOD;
    }
    /* 子串 s[l..r](0 起,闭区间)的哈希:前缀相减再除掉低位权值 */
    auto get = [&](int l, int r) {
        return (h[r + 1] + MOD - h[l] * pw[r - l + 1] % MOD) % MOD;
    };
    auto isPal = [&](int l, int r) {    // 回文 ⇔ 正向哈希 == 反向哈希
        return get(l, r) == get(n - 1 - r, n - 1 - l);
    };

    cout << "原串:" << s << "(长度 " << n << ")\n\n";
    cout << "预处理 O(n) 后,任意子串判断均 O(1):\n";
    cout << "  [0,8] \"abcdeedcb\" 是否回文:" << (isPal(0, 8) ? "是" : "否") << "\n";
    cout << "  [0,9] \"abcdeedcba\" 是否回文:" << (isPal(0, 9) ? "是" : "否") << "\n";
    cout << "  [5,9] \"edcba\" 是否回文:" << (isPal(5, 9) ? "是" : "否") << "\n";
    cout << "  [2,6] \"cdeed\" 是否回文:" << (isPal(2, 6) ? "是" : "否") << "\n";
    cout << "  子串 [0,3] 与 [8,11] 是否相同:"
         << (get(0, 3) == get(8, 11) ? "是" : "否") << "(\"abcd\" vs \"cbaX\")\n";
    cout << "\n注意:哈希存在极小概率冲突,竞赛中常用双哈希/大质数降低风险;\n"
            "被卡哈希时退回 KMP/Manacher 等确定性算法。\n";
    return 0;
}
