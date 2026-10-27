// 演示 3:前缀和与差分 —— 区间修改 + 单点查询的经典组合
// 编译:g++ -std=c++17 -O2 03-前缀和与差分.cpp -o demo && ./demo
#include <iostream>
#include <vector>
using namespace std;

int main() {
    vector<int> a = {3, 1, 4, 1, 5, 9, 2, 6};
    int n = a.size();

    /* 前缀和:O(1) 回答区间和 */
    vector<long long> pre(n + 1, 0);
    for (int i = 0; i < n; i++) pre[i + 1] = pre[i] + a[i];
    cout << "前缀和数组:";
    for (int i = 1; i <= n; i++) cout << pre[i] << " ";
    cout << "\n区间 [3,6] 的和 = " << pre[6] - pre[2] << "\n";

    /* 差分:O(1) 完成区间加 */
    vector<long long> d(n + 1, 0);
    for (int i = 0; i < n; i++) d[i] = a[i] - (i ? a[i - 1] : 0);
    auto add = [&](int l, int r, int v) {   // 区间 [l,r] 每个数加 v
        d[l] += v; d[r + 1] -= v;
    };
    add(2, 5, 3);    // 下标 2..5 各 +3
    add(0, 3, 10);   // 下标 0..3 各 +10
    cout << "执行 [2,5]+3 与 [0,3]+10 后:\n";
    long long cur = 0;
    for (int i = 0; i < n; i++) {
        cur += d[i];
        cout << "a[" << i << "] = " << cur << "\n";
    }
    return 0;
}
