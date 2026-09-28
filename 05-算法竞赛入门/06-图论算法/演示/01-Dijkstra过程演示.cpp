// 演示 1:Dijkstra——打印每一轮的 dist 表,看"贪心定型"如何推进
// 编译:g++ -std=c++17 -O2 01-Dijkstra过程演示.cpp -o demo && ./demo
#include <iostream>
#include <vector>
using namespace std;

int main() {
    int n = 5;                                    // 顶点 1..5
    long long INF = 1e18;
    vector<vector<long long>> w(n + 1, vector<long long>(n + 1, INF));
    for (int i = 1; i <= n; i++) w[i][i] = 0;
    /* 有向边 */
    auto edge = [&](int u, int v, long long c) { w[u][v] = c; };
    edge(1, 2, 4); edge(1, 3, 1); edge(3, 2, 2);
    edge(2, 5, 4); edge(3, 4, 5); edge(4, 5, 3); edge(2, 4, -2 + 10); // (2,4)=8

    int s = 1;
    vector<long long> dist(n + 1, INF);
    vector<bool> done(n + 1, false);
    dist[s] = 0;
    cout << "起点 1,每轮选出未定型中 dist 最小的顶点:\n";
    cout << "轮次  选定  dist[1..5]\n";
    for (int round = 1; round <= n; round++) {
        int u = 0;
        for (int v = 1; v <= n; v++)
            if (!done[v] && (u == 0 || dist[v] < dist[u])) u = v;
        if (u == 0 || dist[u] >= INF) break;
        done[u] = true;
        cout << "  " << round << "    " << u << "    ";
        for (int v = 1; v <= n; v++)
            cout << (dist[v] >= INF ? "INF" : to_string(dist[v])) << " ";
        cout << "\n";
        for (int v = 1; v <= n; v++)
            if (!done[v] && w[u][v] < INF)
                dist[v] = min(dist[v], dist[u] + w[u][v]);   // 松弛
    }
    cout << "最终 1 到各点最短距离:";
    for (int v = 1; v <= n; v++)
        cout << v << ":" << (dist[v] >= INF ? "不可达" : to_string(dist[v])) << " ";
    cout << "\n(注意 2 号在轮次 2 定型为 3——先经 3 中转更短,体现贪心;\n";
    cout << " 邻接矩阵版 O(n^2),n=5 的演示规模刚好;堆优化版 O(m log n))\n";
    return 0;
}
