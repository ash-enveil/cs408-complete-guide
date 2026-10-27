// 演示 2:Kruskal 最小生成树——边排序 + 并查集,打印每条边的取舍
// 编译:g++ -std=c++17 -O2 02-Kruskal最小生成树.cpp -o demo && ./demo
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

struct Edge { int u, v, w; };
vector<int> fa;
int find(int x) { return fa[x] == x ? x : fa[x] = find(fa[x]); }

int main() {
    int n = 6;
    vector<Edge> es = {
        {1, 2, 6}, {1, 3, 1}, {1, 4, 5}, {2, 3, 5},
        {2, 5, 3}, {3, 4, 5}, {3, 5, 6}, {3, 6, 4}, {4, 6, 2}, {5, 6, 6},
    };
    sort(es.begin(), es.end(), [](const Edge &a, const Edge &b) { return a.w < b.w; });
    fa.resize(n + 1);
    for (int i = 1; i <= n; i++) fa[i] = i;

    cout << "边按权排序后逐条尝试(权小的先选):\n";
    int cnt = 0, total = 0;
    for (auto &e : es) {
        int ru = find(e.u), rv = find(e.v);
        bool ok = ru != rv;
        cout << "  边(" << e.u << "-" << e.v << ")权 " << e.w << ":";
        if (ok) {
            fa[ru] = rv;
            total += e.w;
            cnt++;
            cout << " 采纳(连通 " << e.u << " 与 " << e.v << " 所在分量)\n";
        } else {
            cout << " 拒绝(" << e.u << " 与 " << e.v << " 已连通,会成环)\n";
        }
        if (cnt == n - 1) break;
    }
    cout << "共选 " << cnt << " 条边,总权值 = " << total << "\n";
    return 0;
}
