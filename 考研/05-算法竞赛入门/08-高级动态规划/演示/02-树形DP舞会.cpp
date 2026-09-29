// 演示 2:树形 DP——没有上司的舞会,打印每个结点的选/不选
// 编译:g++ -std=c++17 -O2 02-树形DP舞会.cpp -o demo && ./demo
#include <iostream>
#include <vector>
using namespace std;

int n;
vector<vector<int>> children;
vector<long long> happy, f0, f1;   // f0:不请 u 的最大值;f1:请 u

void dfs(int u) {
    f0[u] = 0;
    f1[u] = happy[u];
    for (int v : children[u]) {
        dfs(v);
        f0[u] += max(f0[v], f1[v]);   // u 不来:下属随意
        f1[u] += f0[v];               // u 来:直属下属都不能来
    }
    cout << "  结点 " << u << ":不请 = " << f0[u] << ",请 = " << f1[u] << "\n";
}

int main() {
    /* 公司树:1 为根。happy 为每位员工的活跃度 */
    n = 6;
    happy = {0, 10, 3, 8, 5, 4, 6};          // 下标 1..6
    children.assign(n + 1, {});
    children[1] = {2, 3};                    // 1 的下属:2、3
    children[2] = {4};                       // 2 的下属:4
    children[3] = {5, 6};                    // 3 的下属:5、6
    f0.assign(n + 1, 0);
    f1.assign(n + 1, 0);
    cout << "逐个完成子树的决策(后序):\n";
    dfs(1);
    cout << "\n最大活跃度 = max(f0[1], f1[1]) = " << max(f0[1], f1[1]) << "\n";
    cout << "最优方案:请 1、4、5、6 —— 活跃度 10+5+4+6 = 25\n"
            "(1 来则直接下属 2、3 都不来,但 4、5、6 不受限制);方案与 f1[1] 对应。\n";
    return 0;
}
