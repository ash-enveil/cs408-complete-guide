// 演示 3:拓扑排序——入度削减 + 队列,打印每步入度表
// 编译:g++ -std=c++17 -O2 03-拓扑排序.cpp -o demo && ./demo
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

int main() {
    int n = 6;
    vector<vector<int>> g(n + 1);
    vector<int> indeg(n + 1, 0);
    auto edge = [&](int u, int v) { g[u].push_back(v); indeg[v]++; };
    edge(1, 2); edge(1, 4); edge(2, 6); edge(4, 3);
    edge(6, 3); edge(3, 5); edge(6, 5);

    queue<int> q;   // 也可用栈:结果不唯一
    for (int i = 1; i <= n; i++)
        if (indeg[i] == 0) q.push(i);

    cout << "初始入度:";
    for (int i = 1; i <= n; i++) cout << i << ":" << indeg[i] << " ";
    cout << "\n\n每步弹出队头、削减后继入度:\n";
    vector<int> order;
    while (!q.empty()) {
        int u = q.front(); q.pop();
        order.push_back(u);
        cout << "  弹出 " << u << " → 序列 { ";
        for (int x : order) cout << x << " ";
        cout << "},后继入度更新:";
        for (int v : g[u]) {
            indeg[v]--;
            cout << v << ":" << indeg[v] << " ";
            if (indeg[v] == 0) q.push(v);
        }
        cout << "\n";
    }
    if ((int)order.size() < n)
        cout << "弹出顶点数 < n,图中有环,无拓扑序列!\n";
    else {
        cout << "\n一个合法拓扑序列:";
        for (int x : order) cout << x << " ";
        cout << "\n(弹出时若同时有多个入度 0 的顶点,序列不唯一)\n";
    }
    return 0;
}
