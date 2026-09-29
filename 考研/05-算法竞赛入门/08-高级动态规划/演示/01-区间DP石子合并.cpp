// 演示 1:区间 DP——石子合并,打印分割点 k 的选择过程
// 编译:g++ -std=c++17 -O2 01-区间DP石子合并.cpp -o demo && ./demo
#include <iostream>
#include <vector>
#include <climits>
using namespace std;

int main() {
    vector<int> a = {4, 3, 3, 4};           // 每堆石子数
    int n = a.size();
    vector<long long> pre(n + 1, 0);        // 前缀和:区间和 O(1) 取
    for (int i = 0; i < n; i++) pre[i + 1] = pre[i] + a[i];

    /* f[i][j] = 合并区间 [i,j] 的最小代价;枚举最后一步的分割点 k */
    vector<vector<long long>> f(n, vector<long long>(n, 0));
    for (int len = 2; len <= n; len++) {              // 区间长度从 2 到 n
        for (int i = 0; i + len - 1 < n; i++) {
            int j = i + len - 1;
            f[i][j] = LLONG_MAX;
            long long cost = pre[j + 1] - pre[i];     // 本层合并代价 = 区间总和
            for (int k = i; k < j; k++)
                f[i][j] = min(f[i][j], f[i][k] + f[k + 1][j] + cost);
            cout << "f[" << i << "][" << j << "] = " << f[i][j]
                 << "(区间和 " << cost << ")\n";
        }
    }
    cout << "\n最小总代价 = " << f[0][n - 1] << "\n";
    cout << "状态数 O(n^2) × 决策 O(n) = O(n^3);前缀和把\"区间和\"降到 O(1)。\n";
    return 0;
}
