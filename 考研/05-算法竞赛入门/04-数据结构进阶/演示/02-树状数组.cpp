// 演示 2:树状数组 —— 单点加 + 区间和,与暴力对照验证
// 编译:g++ -std=c++17 -O2 02-树状数组.cpp -o demo && ./demo
#include <iostream>
#include <vector>
#include <cstring>
using namespace std;

struct BIT {
    int n;
    vector<long long> t;
    BIT(int n) : n(n), t(n + 1, 0) {}
    int lowbit(int x) { return x & (-x); }
    void add(int i, long long v) {           // 单点加
        for (; i <= n; i += lowbit(i)) t[i] += v;
    }
    long long ask(int i) {                   // 前缀和 [1..i]
        long long s = 0;
        for (; i > 0; i -= lowbit(i)) s += t[i];
        return s;
    }
    long long range(int l, int r) { return ask(r) - ask(l - 1); }
};

int main() {
    vector<int> a = {0, 5, 2, 7, 1, 9, 4};   // 下标从 1 开始,a[0] 不用
    int n = (int)a.size() - 1;
    BIT bit(n);
    cout << "建树状数组(逐个单点加):\n";
    for (int i = 1; i <= n; i++) {
        bit.add(i, a[i]);
        cout << "  add(" << i << "," << a[i] << ")  树内被更新的下标:";
        for (int j = i; j <= n; j += bit.lowbit(j)) cout << j << " ";
        cout << "\n";
    }
    cout << "区间 [2,5] 的和:树状数组 = " << bit.range(2, 5);
    long long brute = 0;
    for (int i = 2; i <= 5; i++) brute += a[i];
    cout << ",暴力 = " << brute << " ✓\n";

    cout << "执行 add(3, 10) 后:\n";
    bit.add(3, 10);
    for (int l = 1; l <= n; l++)
        for (int r = l; r <= n; r++) {
            long long s1 = bit.range(l, r), s2 = 0;
            for (int i = l; i <= r; i++) s2 += a[i] + (i == 3 ? 10 : 0);
            if (s1 != s2) { cout << "验证失败 [" << l << "," << r << "]\n"; return 1; }
        }
    cout << "  全部 " << n * (n + 1) / 2 << " 个区间的区间和与暴力一致 ✓\n";
    cout << "区间 [2,6] 的和 = " << bit.range(2, 6) << "\n";
    return 0;
}
