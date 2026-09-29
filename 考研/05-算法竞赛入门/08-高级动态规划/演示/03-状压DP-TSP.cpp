// 演示 3:状压 DP——旅行商问题(TSP),打印 DP 表推进
// 编译:g++ -std=c++17 -O2 03-状压DP-TSP.cpp -o demo && ./demo
#include <iostream>
#include <vector>
#include <climits>
using namespace std;

int main() {
    /* 4 个城市,对称距离矩阵 */
    vector<vector<int>> d = {
        {0, 2, 9, 10},
        {1, 0, 6, 4},
        {15, 7, 0, 8},
        {6, 3, 12, 0},
    };
    int n = 4, FULL = (1 << n) - 1;
    /* dp[S][j]:已访问集合 S(含 0 和 j),当前站在 j 的最小代价 */
    vector<vector<int>> dp(1 << n, vector<int>(n, INT_MAX));
    dp[1][0] = 0;
    for (int S = 1; S <= FULL; S++)
        for (int j = 0; j < n; j++) {
            if (!(S >> j & 1) || dp[S][j] == INT_MAX) continue;
            for (int k = 0; k < n; k++) {
                if (S >> k & 1) continue;
                int nS = S | (1 << k);
                dp[nS][k] = min(dp[nS][k], dp[S][j] + d[j][k]);
            }
        }
    cout << "最终状态 FULL 中的取值(回到城市 0):\n";
    int ans = INT_MAX;
    for (int j = 1; j < n; j++) {
        int v = dp[FULL][j] + d[j][0];
        if (v < ans) ans = v;
        cout << "  终点为 " << j << ":dp[FULL][" << j << "] = " << dp[FULL][j]
             << ",回到 0 后 = " << v << "\n";
    }
    cout << "最短回路长度 = " << ans << "\n";
    cout << "\n复杂度:状态 O(2^n · n) × 转移 O(n) = O(2^n · n^2);\n"
            "n=4 时共 " << (1 << n) * n << " 个状态——状压 DP 把\"子集枚举\"变成位运算下标。\n";
    return 0;
}
