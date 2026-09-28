// 演示:P1048 采药(01 背包)—— "五段式题解"的完整可运行版本
// 题意:T 时间,M 株药草,每株耗时 t[i]、价值 v[i],求最大价值。
// 编译:g++ -std=c++17 -O2 01-采药-01背包.cpp -o demo && ./demo
// 输入:
//   70 3
//   71 100
//   69 1
//   1 2
// 输出:3
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

int main() {
    int T, M;
    if (!(cin >> T >> M)) return 0;
    vector<int> t(M + 1), v(M + 1);
    for (int i = 1; i <= M; i++) cin >> t[i] >> v[i];

    /* 一维 01 背包:f[j] = 容量 j 的最大价值;倒序枚举容量保证每株只选一次 */
    vector<int> f(T + 1, 0);
    for (int i = 1; i <= M; i++)
        for (int j = T; j >= t[i]; j--)
            f[j] = max(f[j], f[j - t[i]] + v[i]);

    cout << f[T] << "\n";

    /* 进阶输出:打印DP表左上角,帮助理解"倒序"的必要性 */
    cout << "\n(教学打印)逐株处理后的 f 数组前 8 项:\n";
    vector<int> g(T + 1, 0);
    for (int i = 1; i <= M; i++) {
        for (int j = T; j >= t[i]; j--) g[j] = max(g[j], g[j - t[i]] + v[i]);
        cout << "加入第 " << i << " 株后:";
        for (int j = 0; j <= 7; j++) cout << g[j] << " ";
        cout << "\n";
    }
    return 0;
}
