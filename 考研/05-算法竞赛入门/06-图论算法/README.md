# 06-图论算法

> 算法竞赛入门的"重头戏"章节。图论在 OI/ICPC 中占比约 1/3：最短路、最小生成树、连通性问题、二分图匹配是四大主线。本章承接 408 数据结构图章节的概念基础（邻接矩阵/邻接表、DFS/BFS、Prim/Kruskal/Dijkstra/Floyd、拓扑排序），全面改写为竞赛风格的"链式前向星 + 模板代码"，每个算法给出"思想 → 模板 → 复杂度 → 经典例题 → 易错"五段式讲解。学完后应能独立 AC P3371 / P4779 / P3366 / P3386 / P1113 / P2341 / P1525 等图论模板题。

- [x] 章节主体完成（概念 + 可编译 C++ 代码 + 复杂度分析 + 例题）
- [ ] 习题：`习题-图论专项.md`（目标 200 道）
- [ ] 整理错题

## 目录

1. [图的存储与遍历复习](#一图的存储与遍历复习)
2. [最短路——Dijkstra](#二最短路dijkstra)
3. [最短路——Bellman-Ford 与 SPFA](#三最短路bellman-ford-与-spfa)
4. [最短路——Floyd](#四最短路floyd)
5. [最小生成树——Prim 与 Kruskal](#五最小生成树prim-与-kruskal)
6. [拓扑排序](#六拓扑排序)
7. [有向图强连通分量——Tarjan](#七有向图强连通分量tarjan)
8. [无向图双连通分量（简介）](#八无向图双连通分量简介)
9. [二分图匹配（简介）](#九二分图匹配简介)
10. [欧拉路径与哈密顿路径（简介）](#十欧拉路径与哈密顿路径简介)
11. [各算法大对比表](#十一各算法大对比表)
12. [本章易错点汇总](#十二本章易错点汇总)

---

## 一、图的存储与遍历复习

408 数据结构图章节讲过邻接矩阵与邻接表（指针实现），竞赛中两者都太慢/繁琐。**链式前向星**是 OI/ICPC 事实标准：用四个数组 `head[]`、`to[]`、`nxt[]`、`weight[]` 模拟邻接表，速度与指针邻接表相同，但常数小、内存连续、好写好调。

### 1.1 链式前向星模板

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXN = 1e5 + 10, MAXM = 2e5 + 10;       // 最大顶点数、边数
int head[MAXN], to[MAXM], nxt[MAXM], weight[MAXM], tot = 0;   // head 初值 -1 表"无边"
void addEdge(int u, int v, int w) { to[tot] = v; weight[tot] = w; nxt[tot] = head[u]; head[u] = tot++; }   // 无向图调用两次
```

要点：`head[u]` 存 u 的第一条边的下标，`head[u] == -1` 表示无边（建图前 `memset(head, -1, ...)`）；加边采用头插 O(1)；无向图每条边调用两次 addEdge、边表结点总数 = 2e；数组要按数据范围开，开小 10 倍是经典 RE 原因（见易错点 6）。下标从 0 起（哨兵 -1）；若要支持无向图"反向边 XOR 法"找配对边，可改 `tot=1` 起步、`++tot` 写入，配对边编号 `e ^ 1`。

### 1.2 DFS / BFS 框架

```cpp
bool vis[MAXN];
void dfs(int u, int fa) {                       // fa 为父节点（无向图需跳过避免回头）
    vis[u] = true;
    for (int e = head[u]; ~e; e = nxt[e]) {     // ~e 等价于 e != -1
        int v = to[e];
        if (v == fa || vis[v]) continue;
        dfs(v, u);
    }
}
int dist[MAXN];                                 // 距离数组（无权图最短路）
void bfs(int s) {
    memset(vis, 0, sizeof(vis));
    memset(dist, -1, sizeof(dist));
    queue<int> q; q.push(s);
    vis[s] = true; dist[s] = 0;
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int e = head[u]; ~e; e = nxt[e]) {
            int v = to[e];
            if (!vis[v]) { vis[v] = true; dist[v] = dist[u] + 1; q.push(v); }
        }
    }
}
```

复杂度均为 O(V + E)。从 408 邻接矩阵的 O(n²) 进化到链式前向星的 O(V + E)，是竞赛必须改的写法。

---

## 二、最短路——Dijkstra

### 2.1 思想

贪心。维护 `dist[v] = 当前已知的源点 s 到 v 的最短路径长度`。每轮选未确定且 dist 最小的顶点 u 加入"已确定集 S"，并用 u 的出边松弛邻居：`dist[v] = min(dist[v], dist[u] + w(u,v))`。重复 V−1 轮。

**适用图**：非负权图；有负权边时可能得到错误答案（详见 2.4 节）。

### 2.2 朴素 Dijkstra O(V²)

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXV = 1005;
const long long INF = 0x3f3f3f3f3f3f3f3fLL;     // INF 取 4e18 级，避免两 INF 相加溢出
long long g[MAXV][MAXV], dist[MAXV];
bool done[MAXV];
int n, m, s;
void dijkstraNaive(int s) {
    for (int i = 1; i <= n; i++) { dist[i] = INF; done[i] = false; }
    dist[s] = 0;
    for (int i = 1; i <= n; i++) {
        int u = 0; long long mn = INF;
        for (int j = 1; j <= n; j++)
            if (!done[j] && dist[j] < mn) { mn = dist[j]; u = j; }
        if (u == 0) break;                      // 剩余顶点均不可达
        done[u] = true;
        for (int v = 1; v <= n; v++) if (!done[v] && dist[u] + g[u][v] < dist[v]) dist[v] = dist[u] + g[u][v];
    }
}
```

**复杂度** O(V²)，与边数无关，适合稠密图（V ≤ 1000，E 较大）。

### 2.3 堆优化 Dijkstra O(E log V)

```cpp
typedef pair<long long,int> PLI;                // (距离, 顶点)
int head[MAXN], to[MAXM], nxt[MAXM], weight[MAXM], tot = 0;
long long dist2[MAXN];
void dijkstraHeap(int s) {
    for (int i = 1; i <= n; i++) dist2[i] = INF;
    dist2[s] = 0;
    priority_queue<PLI, vector<PLI>, greater<PLI>> pq;   // greater<> → 小根堆
    pq.push({0, s});
    while (!pq.empty()) {
        PLI t = pq.top(); pq.pop();
        long long d = t.first; int u = t.second;
        if (d != dist2[u]) continue;            // 旧的最优值，跳过
        for (int e = head[u]; ~e; e = nxt[e]) {
            int v = to[e]; long long nd = d + weight[e];
            if (nd < dist2[v]) { dist2[v] = nd; pq.push({nd, v}); }
        }
    }
}
```

**复杂度** O(E log V)，适合稀疏图（V, E ≤ 1e5~1e6）。要点：`priority_queue<PLI, vector<PLI>, greater<PLI>>` 是小根堆（`greater` 别漏写，否则变大根堆 WA）；每次松弛都 push 一份新值，堆中可能有"过期"元素，用 `if (d != dist[u]) continue` 跳过（等价于"该点已确定"）；也可用 `vis[u]` 标记第一次出队即定型。

### 2.4 为什么 Dijkstra 不能处理负权边

Dijkstra 的核心贪心假设是"**一个顶点一旦被加入 S 集，其 dist 就不再被修改**"——这要求"后续不可能通过更远的顶点绕回来更短"，即非负权。若有负权边，已定型的 u 可能被另一条"先走远路再走负权边"的路径超过。反例：1→2 权 2，1→3 权 5，3→2 权 −4。Dijkstra 第 1 轮选 2（dist=2），第 2 轮选 3 后松弛 2：5−4=1 < 2，但 dist[2] 已"定型"无法修正。真正最短路 1→3→2 = 1。

### 2.5 例题 1：P4779 【模板】单源最短路径（标准版）

给定 N 点 M 边带权有向图，源点 s，求 s 到各点最短距离。N ≤ 1e5，M ≤ 5e5，权 ≤ 1e9。

```cpp
#include <bits/stdc++.h>
using namespace std;
typedef pair<long long,int> PLI;
const int MAXN = 1e5 + 10, MAXM = 5e5 + 10;
const long long INF = 0x3f3f3f3f3f3f3f3fLL;
int head[MAXN], to[MAXM], nxt[MAXM], weight[MAXM], tot = 0;
long long dist[MAXN];
int n, m, s;
void addEdge(int u, int v, int w) { to[tot] = v; weight[tot] = w; nxt[tot] = head[u]; head[u] = tot++; }
int main() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    memset(head, -1, sizeof(head));
    cin >> n >> m >> s;
    for (int i = 0, u, v, w; i < m; i++) { cin >> u >> v >> w; addEdge(u, v, w); }
    for (int i = 1; i <= n; i++) dist[i] = INF;
    dist[s] = 0;
    priority_queue<PLI, vector<PLI>, greater<PLI>> pq;
    pq.push({0, s});
    while (!pq.empty()) {
        long long d = pq.top().first; int u = pq.top().second; pq.pop();
        if (d != dist[u]) continue;
        for (int e = head[u]; ~e; e = nxt[e]) {
            int v = to[e]; long long nd = d + weight[e];
            if (nd < dist[v]) { dist[v] = nd; pq.push({nd, v}); }
        }
    }
    for (int i = 1; i <= n; i++) cout << dist[i] << " \n"[i == n];
    return 0;
}
```

**变式**：P3371（弱化版 N ≤ 1e4）朴素 Dijkstra 也能 AC；P1629 邮递员送信 = Dijkstra 正反各跑一次。**易错**：① INF 要开到 4e18 级别（两个 INF 相加不溢出）；② `head[]` 必须 `memset -1` 否则 `nxt[0]` 死循环；③ `greater<>` 别漏写。

---

## 三、最短路——Bellman-Ford 与 SPFA

### 3.1 Bellman-Ford 思想

对每条边做"松弛操作"：`dist[v] = min(dist[v], dist[u] + w(u,v))`。一轮松弛后 dist 至少多确定一条边的最短路径；做 V−1 轮必收敛。若第 V 轮还能松弛，则存在负环。

**适用图**：可含负权边；可判负环。复杂度 **O(V·E)**。

### 3.2 Bellman-Ford 模板

```cpp
#include <bits/stdc++.h>
using namespace std;
const long long INF = 0x3f3f3f3f3f3f3f3fLL;
struct Edge { int u, v; long long w; } edges[MAXM];
long long dist[MAXN];
int n, m, s;
bool bellmanFord(int s) {                          // 返回 false 表示存在从 s 可达的负环
    for (int i = 1; i <= n; i++) dist[i] = INF;
    dist[s] = 0;
    for (int i = 1; i < n; i++) {               // V-1 轮松弛
        bool updated = false;
        for (int j = 1; j <= m; j++) {
            int u = edges[j].u, v = edges[j].v; long long w = edges[j].w;
            if (dist[u] < INF && dist[u] + w < dist[v]) { dist[v] = dist[u] + w; updated = true; }
        }
        if (!updated) break;                    // 本轮无更新则提前结束
    }
    for (int j = 1; j <= m; j++) if (dist[edges[j].u] + edges[j].w < dist[edges[j].v]) return false;   // 第 V 轮还能松弛 → 负环
    return true;
}
```

### 3.3 SPFA（队列优化版）

思想：只有 dist 被更新过的顶点才可能松弛邻居；把这些点入队，循环处理直到队空。

```cpp
int head[MAXN], to[MAXM], nxt[MAXM], weight[MAXM], tot = 0;
long long dist[MAXN];
int cnt[MAXN]; bool inq[MAXN];                    // cnt=入队次数（判负环）
bool spfa(int s) {                              // 返回 false 表示存在负环
    for (int i = 1; i <= n; i++) { dist[i] = INF; cnt[i] = 0; inq[i] = false; }
    dist[s] = 0; inq[s] = true;
    queue<int> q; q.push(s);
    while (!q.empty()) {
        int u = q.front(); q.pop(); inq[u] = false;
        for (int e = head[u]; ~e; e = nxt[e]) {
            int v = to[e];
            if (dist[u] + weight[e] < dist[v]) {
                dist[v] = dist[u] + weight[e];
                if (!inq[v]) {
                    cnt[v]++;
                    if (cnt[v] >= n) return false;   // 入队 ≥ n 次 → 负环
                    q.push(v); inq[v] = true;
                }
            }
        }
    }
    return true;
}
```

**复杂度**：期望 O(k·E)（k 约 2~3），最坏 O(V·E)。**判负环方法**：`cnt[v]` 记录 v 入队次数，达到 n 则说明某顶点在松弛路径上被走了 n 次，存在 n+1 个顶点的路径——必含负环（抽屉原理）。**为什么 SPFA 容易被卡**：可构造"菊花图 + 长链"等数据让每个点入队 O(V) 次，使复杂度退化到 O(V·E) = 1e10 级直接 TLE。P3385 是经典卡 SPFA 题。判负环用 SPFA；纯最短路题目用堆优化 Dijkstra。

### 3.4 例题 2：P3385 【模板】负环

给定带负权有向图，判断是否存在从源点 1 出发可达的负环。N ≤ 2000，M ≤ 3000。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXN = 2005, MAXM = 6005;
const long long INF = 0x3f3f3f3f3f3f3f3fLL;
int head[MAXN], to[MAXM << 1], nxt[MAXM << 1], weight[MAXM << 1], tot = 0;
long long dist[MAXN];
int cnt[MAXN], n, m; bool inq[MAXN], vis[MAXN];
void addEdge(int u, int v, int w) { to[tot] = v; weight[tot] = w; nxt[tot] = head[u]; head[u] = tot++; }
bool spfa() {
    for (int i = 1; i <= n; i++) { dist[i] = INF; cnt[i] = 0; inq[i] = false; vis[i] = false; }
    dist[1] = 0; inq[1] = true;
    queue<int> q; q.push(1);
    while (!q.empty()) {
        int u = q.front(); q.pop(); inq[u] = false;
        for (int e = head[u]; ~e; e = nxt[e]) {
            int v = to[e];
            if (dist[u] + weight[e] < dist[v]) {
                dist[v] = dist[u] + weight[e];
                if (!inq[v]) {
                    cnt[v]++;
                    if (cnt[v] >= n) return true;   // 负环
                    q.push(v); inq[v] = true;
                }
            }
        }
    }
    return false;
}
int main() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    int T; cin >> T;
    while (T--) {
        memset(head, -1, sizeof(head)); tot = 0;
        cin >> n >> m;
        for (int i = 0, u, v, w; i < m; i++) {
            cin >> u >> v >> w; addEdge(u, v, w);
            if (w >= 0) addEdge(v, u, w);          // 非负权才双向
        }
        cout << (spfa() ? "YES" : "NO") << "\n";
    }
    return 0;
}
```

**变式**：差分约束系统（`xi − xj ≤ c` 建边 `j → i` 权 c，跑 SPFA 判负环/最短路）也是 SPFA 的主战场。**易错**：① 判负环用 **入队次数 cnt[v] ≥ n**，不是"松弛次数"；② SPFA 多组数据必须清空 `cnt` 与 `inq`，否则跨组污染；③ INF 加边权可能溢出，需 `dist[u] < INF` 守门。

---

## 四、最短路——Floyd

### 4.1 思想

动态规划。`A^(k)[i][j]` = 允许以顶点 1..k 作为中转点时 i 到 j 的最短路径。递推：

```
A^(k)[i][j] = min( A^(k-1)[i][j], A^(k-1)[i][k] + A^(k-1)[k][j] )
```

三重循环 **k 必须在最外层**（保证 `A^(k)` 只依赖 `A^(k-1)`，原地迭代不破坏语义）。

### 4.2 Floyd 模板

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXV = 105;
const long long INF = 0x3f3f3f3f3f3f3f3fLL;
long long g[MAXV][MAXV];
int n;
void floyd() {
    for (int k = 1; k <= n; k++)                 // 中转点 k 在最外层！
        for (int i = 1; i <= n; i++)
            for (int j = 1; j <= n; j++)
                if (g[i][k] + g[k][j] < g[i][j])
                    g[i][j] = g[i][k] + g[k][j];
}
```

**复杂度** O(n³)，空间 O(n²)（原地迭代）。**适用**：① 顶点数小（n ≤ 200）；② 需要多源（每对顶点间）最短路；③ 含负权边但不允许负权回路。**禁忌**：n > 500 别用 Floyd，O(n³) ≥ 1e8 太慢。

### 4.3 例题 3：B3647 【模板】Floyd

给定 N 点 M 边带权无向图，输出 N×N 的最短距离矩阵。N ≤ 100，M ≤ 5000，权 ≤ 1e5。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXN = 105;
const long long INF = 0x3f3f3f3f3f3f3f3fLL;
long long g[MAXN][MAXN];
int n, m;
int main() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= n; j++)
            g[i][j] = (i == j) ? 0 : INF;
    for (int i = 0, u, v, w; i < m; i++) {
        cin >> u >> v >> w;
        g[u][v] = min(g[u][v], (long long)w);    // 处理重边，取最小
        g[v][u] = min(g[v][u], (long long)w);
    }
    for (int k = 1; k <= n; k++)                 // k 在最外层
        for (int i = 1; i <= n; i++)
            for (int j = 1; j <= n; j++)
                if (g[i][k] + g[k][j] < g[i][j]) g[i][j] = g[i][k] + g[k][j];
    for (int i = 1; i <= n; i++, cout << "\n")
        for (int j = 1; j <= n; j++) cout << g[i][j] << " ";
    return 0;
}
```

**易错**：① **k 循环必须最外层**，写成 i-j-k 顺序答案错（每次松弛用的中转点已经过更新，不是"只允许前 k 个中转"）；② INF 加 INF 会溢出，需 `g[i][k] < INF` 守门，或把 INF 取小一点（如 1e15）；③ 自环 `g[i][i] = 0` 必须初始化。

---

## 五、最小生成树——Prim 与 Kruskal

### 5.1 思想回顾

带权连通无向图找 n−1 条边构成总权最小的生成树。两算法均基于贪心 + MST 割性质：横跨两集合的最短边必在某棵 MST 中。Prim 是"加点法"（每次拉一个树外顶点入树），Kruskal 是"加边法"（每次选最短的不成环边）。

### 5.2 Prim 朴素 O(V²)

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXV = 5005;
const long long INF = 0x3f3f3f3f3f3f3f3fLL;
long long g[MAXV][MAXV], mind[MAXV];             // mind[v]=树内点到 v 的最短边权
bool vis[MAXV];
int n, m;
long long prim() {
    long long sum = 0;
    for (int i = 1; i <= n; i++) { mind[i] = INF; vis[i] = false; }
    mind[1] = 0;
    for (int i = 1; i <= n; i++) {
        int u = 0;
        for (int j = 1; j <= n; j++)
            if (!vis[j] && (u == 0 || mind[j] < mind[u])) u = j;
        if (mind[u] == INF) return -1;           // 图不连通
        vis[u] = true; sum += mind[u];
        for (int v = 1; v <= n; v++) if (!vis[v] && g[u][v] < mind[v]) mind[v] = g[u][v];
    }
    return sum;
}
```

### 5.3 Prim 堆优化 O(E log V)

```cpp
typedef pair<int,int> PII;                       // (边权, 顶点)
int head[MAXN], to[MAXM << 1], nxt[MAXM << 1], weight[MAXM << 1], tot = 0;
int mind2[MAXN]; bool vis2[MAXN];
long long primHeap() {
    long long sum = 0; int cnt = 0;
    for (int i = 1; i <= n; i++) { mind2[i] = INT_MAX; vis2[i] = false; }
    priority_queue<PII, vector<PII>, greater<PII>> pq;
    pq.push({0, 1});
    while (!pq.empty() && cnt < n) {
        int d = pq.top().first, u = pq.top().second; pq.pop();
        if (vis2[u]) continue;
        vis2[u] = true; sum += d; cnt++;
        for (int e = head[u]; ~e; e = nxt[e]) {
            int v = to[e];
            if (!vis2[v] && weight[e] < mind2[v]) { mind2[v] = weight[e]; pq.push({weight[e], v}); }
        }
    }
    return cnt == n ? sum : -1;
}
```

### 5.4 Kruskal O(E log E)

```cpp
const int MAXM = 2e5 + 10, MAXN = 1e5 + 10;
int fa[MAXN];
int find_(int x) { return fa[x] == x ? x : fa[x] = find_(fa[x]); }   // 路径压缩
struct Edge { int u, v, w; } edges[MAXM];
bool cmp(const Edge &a, const Edge &b) { return a.w < b.w; }
long long kruskal() {
    sort(edges + 1, edges + m + 1, cmp);
    for (int i = 1; i <= n; i++) fa[i] = i;       // 并查集初始化
    long long sum = 0; int cnt = 0;
    for (int i = 1; i <= m && cnt < n - 1; i++) {
        int ru = find_(edges[i].u), rv = find_(edges[i].v);
        if (ru != rv) { fa[ru] = rv; sum += edges[i].w; cnt++; }   // 合并前必须先 find 取根
    }
    return cnt == n - 1 ? sum : -1;              // -1 表示图不连通
}
```

**复杂度**：排序 O(E log E)，并查集 O(E α(V))≈O(E)，整体 O(E log E)。Kruskal 不依赖邻接表，仅需"边数组 + 并查集"，写法简洁，是稀疏图首选。

### 5.5 例题 4：P3366 【模板】最小生成树

给定 N 点 M 边带权无向图，求 MST 总权值。N ≤ 5000，M ≤ 2e5，权 ≤ 1e5。图不连通输出 `orz`。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXN = 5005, MAXM = 2e5 + 10;
int fa[MAXN];
int find_(int x) { return fa[x] == x ? x : fa[x] = find_(fa[x]); }
struct Edge { int u, v, w; } edges[MAXM];
bool cmp(const Edge &a, const Edge &b) { return a.w < b.w; }
int n, m;
int main() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    cin >> n >> m;
    for (int i = 1; i <= m; i++) cin >> edges[i].u >> edges[i].v >> edges[i].w;
    sort(edges + 1, edges + m + 1, cmp);
    for (int i = 1; i <= n; i++) fa[i] = i;
    long long sum = 0; int cnt = 0;
    for (int i = 1; i <= m && cnt < n - 1; i++) {
        int ru = find_(edges[i].u), rv = find_(edges[i].v);
        if (ru != rv) { fa[ru] = rv; sum += edges[i].w; cnt++; }
    }
    cout << (cnt == n - 1 ? to_string(sum) : "orz") << "\n";
    return 0;
}
```

**变式**：① P1547 牛棚防晒（最大边最小的生成树 = MST 中最大边）；② 次小生成树 = MST 替换一条边，需 LCA 加边查询最大值。**易错**：① 合并前必须先 `find_()` 取根，直接 `fa[edges[i].u] = edges[i].v` 是错的（合并的是叶子而非根）；② 无向图每条边只加入一次；③ 不连通时输出提示符（按题意），不要直接 return 0。

---

## 六、拓扑排序

### 6.1 思想

对有向无环图（DAG）排成线性序列，使每条边 `<u, v>` 中 u 排在 v 之前。**拓扑序列存在 ⇔ 图无环**。两大算法：Kahn（BFS 入度法）与 DFS 后序逆序法。

### 6.2 Kahn 算法（BFS 入度法）

```cpp
#include <bits/stdc++.h>
using namespace std;
int head[MAXN], to[MAXM], nxt[MAXM], tot = 0;
int indeg[MAXN];                                 // 入度
vector<int> topoSeq;
int n, m;
bool topoKahn() {
    queue<int> q; topoSeq.clear();
    for (int i = 1; i <= n; i++) if (indeg[i] == 0) q.push(i);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        topoSeq.push_back(u);
        for (int e = head[u]; ~e; e = nxt[e])
            if (--indeg[to[e]] == 0) q.push(to[e]);
    }
    return (int)topoSeq.size() == n;             // 长度 < n 则有环
}
```

复杂度 O(V + E)。要点：用**队列**还是**栈**只影响输出顺序，不影响合法性；判环判据 = 拓扑序长度 < n。

### 6.3 DFS 后序逆序法

```cpp
int vis_[MAXN];                                  // 0=未访问 1=栈中 2=完成
vector<int> seq; bool hasCycle = false;
void dfsTopo(int u) {
    vis_[u] = 1;                                 // 入栈
    for (int e = head[u]; ~e; e = nxt[e]) {
        int v = to[e];
        if (vis_[v] == 1) { hasCycle = true; return; }   // 回到栈中节点：环
        if (vis_[v] == 0) dfsTopo(v);
    }
    vis_[u] = 2;
    seq.push_back(u);                            // 后序入栈
}
// 调用：for 每个 vis==0 的顶点 dfsTopo；最后 reverse(seq) 得到拓扑序
```

要点：DFS 中"遇到 vis=1 的节点 = 环"；回溯时把 u push 进 seq，最后逆序 seq 即拓扑序。

### 6.4 例题 5：P1113 杂务

约翰有 N 件杂务，每件有完成时间 T_i；部分杂务必须在另一件完成后才能开始（依赖关系）。求完成所有杂务的最短时间。N ≤ 1e4，依赖数 ≤ 1e5。

**建模**：把杂务建成 DAG，依赖 `<u, v>` 表示 v 必须等 u 完成。`f[v] = max(f[u]) + T_v`，即 DAG 上最长路径。拓扑序递推即可。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXN = 1e4 + 10, MAXM = 1e5 + 10;
int head[MAXN], to[MAXM], nxt[MAXM], tot = 0;
int indeg[MAXN], t[MAXN], f[MAXN];
int n;
void addEdge(int u, int v) { to[tot] = v; nxt[tot] = head[u]; head[u] = tot++; }
int main() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    memset(head, -1, sizeof(head));
    cin >> n;
    for (int i = 1, idx, k; i <= n; i++) {
        cin >> idx >> t[i];
        while (cin >> k, k) { addEdge(k, i); indeg[i]++; }
    }
    queue<int> q;
    for (int i = 1; i <= n; i++) if (indeg[i] == 0) { q.push(i); f[i] = t[i]; }
    int ans = 0;
    while (!q.empty()) {
        int u = q.front(); q.pop(); ans = max(ans, f[u]);
        for (int e = head[u]; ~e; e = nxt[e]) {
            int v = to[e];
            f[v] = max(f[v], f[u] + t[v]);
            if (--indeg[v] == 0) q.push(v);
        }
    }
    cout << ans << "\n";
    return 0;
}
```

**变式**：① AOE 网关键路径 = 拓扑序 DP 求 ve/vl + 关键活动；② 课程依赖 P1670；③ P1137 旅行 = DAG 上最长路径。**易错**：① 多组数据 `indeg` 必须清空；② 用拓扑序递推时务必等所有入边贡献到位再处理该点（Kahn 天然保证这点，DFS 后序逆序递推需用逆拓扑序）。

---

## 七、有向图强连通分量——Tarjan

### 7.1 思想

强连通分量（SCC）：有向图 G 中任意两点互相可达的极大子图。Tarjan 算法用一次 DFS 求出所有 SCC，思想：维护 `dfn[u]`（时间戳）与 `low[u]`（u 通过"树边 + 至多一条非树边"能回到的最早祖先的 dfn）；访问 u 时入栈，遇到未访问子节点递归后用 `low[v]` 更新 `low[u]`，遇到"已在栈中"的节点用 `dfn[v]` 更新 `low[u]`；当 `dfn[u] == low[u]` 时弹栈到 u 为止，构成一个 SCC。

### 7.2 Tarjan 模板

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXN = 1e5 + 10, MAXM = 2e5 + 10;
int head[MAXN], to[MAXM], nxt[MAXM], tot = 0;
int dfn[MAXN], low[MAXN], sccno[MAXN], timer_ = 0, scc_cnt = 0;
bool inStack[MAXN]; stack<int> st;
int n, m;
void tarjan(int u) {
    dfn[u] = low[u] = ++timer_;
    st.push(u); inStack[u] = true;
    for (int e = head[u]; ~e; e = nxt[e]) {
        int v = to[e];
        if (!dfn[v]) { tarjan(v); low[u] = min(low[u], low[v]); }   // 树边
        else if (inStack[v]) low[u] = min(low[u], dfn[v]);          // 横叉/后向边
    }
    if (dfn[u] == low[u]) {                      // u 是 SCC 的根
        scc_cnt++;
        while (true) {
            int v = st.top(); st.pop();
            inStack[v] = false; sccno[v] = scc_cnt;
            if (v == u) break;
        }
    }
}
// 调用：for (int i = 1; i <= n; i++) if (!dfn[i]) tarjan(i);
```

复杂度 O(V + E)。**缩点**：把每个 SCC 视为一个超级点，构建新 DAG——遍历所有边 `<u, v>`，若 `sccno[u] != sccno[v]` 则在新图加边 `sccno[u] → sccno[v]`。缩点后 DAG 上可做拓扑 DP（如最长路、传递闭包）。

### 7.3 例题 6：P2341 [HAOI2006] 受欢迎的牛

每头牛 A 满眼只有牛 B（A→B）；喜欢关系满足传递性：A 喜欢 B、B 喜欢 C 则 A 也喜欢 C。求被所有牛都喜欢的牛的数量。N ≤ 1e4，M ≤ 5e4。

**思路**：缩点后，若有且仅有一个 SCC 出度为 0，则该 SCC 内所有点被其他所有点可达，答案 = 该 SCC 大小；否则答案 = 0。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXN = 1e4 + 10, MAXM = 5e4 + 10;
int head[MAXN], to[MAXM], nxt[MAXM], tot = 0;
int dfn[MAXN], low[MAXN], sccno[MAXN], timer_ = 0, scc_cnt = 0;
bool inStack[MAXN]; stack<int> st;
int siz[MAXN], outdeg[MAXN];
int n, m;
void addEdge(int u, int v) { to[tot] = v; nxt[tot] = head[u]; head[u] = tot++; }
void tarjan(int u) {
    dfn[u] = low[u] = ++timer_; st.push(u); inStack[u] = true;
    for (int e = head[u]; ~e; e = nxt[e]) {
        int v = to[e];
        if (!dfn[v]) { tarjan(v); low[u] = min(low[u], low[v]); }
        else if (inStack[v]) low[u] = min(low[u], dfn[v]);
    }
    if (dfn[u] == low[u]) {
        scc_cnt++;
        while (true) {
            int v = st.top(); st.pop();
            inStack[v] = false; sccno[v] = scc_cnt; siz[scc_cnt]++;
            if (v == u) break;
        }
    }
}
int main() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    memset(head, -1, sizeof(head));
    cin >> n >> m;
    for (int i = 0, u, v; i < m; i++) { cin >> u >> v; addEdge(u, v); }
    for (int i = 1; i <= n; i++) if (!dfn[i]) tarjan(i);
    for (int u = 1; u <= n; u++)
        for (int e = head[u]; ~e; e = nxt[e])
            if (sccno[u] != sccno[to[e]]) outdeg[sccno[u]]++;
    int zeros = 0, ans = 0;
    for (int i = 1; i <= scc_cnt; i++) if (outdeg[i] == 0) { zeros++; ans = siz[i]; }
    cout << (zeros == 1 ? ans : 0) << "\n";
    return 0;
}
```

**变式**：P2002 消息扩散 = 找入度为 0 的 SCC 个数；P2860 [USACO] Redundant Paths = 把 DAG 缩点后求"加几条边变双连通"。**易错**：① 多次调用 Tarjan 时 timer / scc_cnt 不要重置（除非多组数据）；② 横叉边只能用栈中节点的 dfn 更新 low，否则把已弹出的 SCC 拉回来导致答案错误。

---

## 八、无向图双连通分量（简介）

无向图双连通分量（BCC）分两类：**点双连通分量**（无割点）与**边双连通分量**（无桥）。Tarjan 同样能求割点、桥、BCC。

### 8.1 割点与桥判定

- **割点**：删去后图不连通的顶点。非根节点 u 是割点 ⇔ 存在子节点 v 满足 `low[v] >= dfn[u]`；根节点是割点 ⇔ 在 DFS 树中有 ≥ 2 个子节点。
- **桥**：删去后图不连通的边。边 `(u, v)` 是桥 ⇔ `low[v] > dfn[u]`（v 无法绕回 u 或更早）。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXN = 1e5 + 10, MAXM = 4e5 + 10;
int head[MAXN], to[MAXM], nxt[MAXM], tot = 1;    // 从 1 起，0 作哨兵；成对边 XOR 配对
void addEdge(int u, int v) { ++tot; to[tot] = v; nxt[tot] = head[u]; head[u] = tot; }
int dfn[MAXN], low[MAXN], timer_ = 0;
bool isCut[MAXN];
void tarjan(int u, int faEdge) {                  // faEdge 为入边编号（XOR 法找反向边）
    dfn[u] = low[u] = ++timer_;
    int child = 0; bool cut = false;
    for (int e = head[u]; e; e = nxt[e]) {
        int v = to[e];
        if ((e ^ 1) == faEdge) continue;          // 跳过反向边（重边也安全）
        if (!dfn[v]) {
            child++;
            tarjan(v, e);
            low[u] = min(low[u], low[v]);
            if (faEdge != 0 && low[v] >= dfn[u]) cut = true;   // 非根割点
            if (low[v] > dfn[u]) cout << u << "-" << v << " 是桥\n";
        } else low[u] = min(low[u], dfn[v]);
    }
    if (faEdge == 0 && child >= 2) cut = true;     // 根节点割点特判
    isCut[u] = cut;
}
// 调用：for (int i = 1; i <= n; i++) if (!dfn[i]) tarjan(i, 0);
```

要点：① 无向图边成对存（addEdge 两次），用 `e ^ 1` 找配对边编号，跳过入边；② `tot` 起步为 1（成对边 XOR 在 2/3、4/5、…）；③ 多组数据需清 `dfn`、`low`、`isCut`、`timer_`。**边双连通分量** = 删去所有桥后的连通块；**点双连通分量**需另维护栈存边。详细内容超出入门范围，竞赛可参考 OI Wiki。

---

## 九、二分图匹配（简介）

### 9.1 二分图判定（染色法）

二分图 ⇔ 不含奇环 ⇔ 可二染色（相邻点不同色）。BFS 染色：若遇到已染色且与邻居同色 → 不是二分图。

```cpp
#include <bits/stdc++.h>
using namespace std;
int head[MAXN], to[MAXM << 1], nxt[MAXM << 1], tot = 0;
int color[MAXN], n, m;                            // 0 未染，1 / 2 染色
void addEdge(int u, int v) { to[tot] = v; nxt[tot] = head[u]; head[u] = tot++; }
bool isBipartite() {
    for (int s = 1; s <= n; s++) {
        if (color[s]) continue;
        queue<int> q; q.push(s); color[s] = 1;
        while (!q.empty()) {
            int u = q.front(); q.pop();
            for (int e = head[u]; ~e; e = nxt[e]) {
                int v = to[e];
                if (!color[v]) { color[v] = 3 - color[u]; q.push(v); }
                else if (color[v] == color[u]) return false;
            }
        }
    }
    return true;
}
```

### 9.2 匈牙利算法（最大匹配）

思想：增广路——交替使用"匹配边 / 非匹配边"的路径，翻转后匹配数 +1。DFS 找增广路，每个左部点尝试匹配一次。

```cpp
int match_[MAXN];                                // 右部点 i 当前匹配的左部点（0 表示未匹配）
bool used[MAXN];
bool hungary(int u) {                           // 为左部点 u 找增广路
    for (int e = head[u]; ~e; e = nxt[e]) {
        int v = to[e];
        if (used[v]) continue;
        used[v] = true;
        if (!match_[v] || hungary(match_[v])) {   // v 未匹配 或 v 的匹配点能改嫁
            match_[v] = u; return true;
        }
    }
    return false;
}
int maxMatch(int nLeft) {
    int ans = 0;
    for (int i = 1; i <= nLeft; i++) {
        memset(used, 0, sizeof(used));           // 每次增广前重置 used
        if (hungary(i)) ans++;
    }
    return ans;
}
```

复杂度 O(V·E)。要点：① `used[]` 忇为本次增广服务，每轮重置；② `match_[]` 跨轮持续；③ 默认左部点编号 1..nLeft，右部点编号 nLeft+1..nLeft+m。

### 9.3 例题 7：P3386 【模板】二分图最大匹配

给定二分图，左部 n 个点、右部 m 个点、e 条边，求最大匹配数。N, M ≤ 500，E ≤ 5e4。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXN = 505, MAXM = 5e4 + 10;
int head[MAXN], to[MAXM], nxt[MAXM], tot = 0;
int match_[MAXN]; bool used[MAXN];
int n, m, e;
void addEdge(int u, int v) { to[tot] = v; nxt[tot] = head[u]; head[u] = tot++; }
bool hungary(int u) {
    for (int e = head[u]; ~e; e = nxt[e]) {
        int v = to[e];
        if (used[v]) continue;
        used[v] = true;
        if (!match_[v] || hungary(match_[v])) { match_[v] = u; return true; }
    }
    return false;
}
int main() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    memset(head, -1, sizeof(head));
    cin >> n >> m >> e;
    for (int i = 0, u, v; i < e; i++) { cin >> u >> v; if (u <= n && v <= m) addEdge(u, v); }   // 左 u，右 v
    int ans = 0;
    for (int i = 1; i <= n; i++) { memset(used, 0, sizeof(used)); if (hungary(i)) ans++; }
    cout << ans << "\n";
    return 0;
}
```

### 9.4 例题 8：P1525 [NOIP2010] 关押罪犯

N 个罪犯分到两所监狱，M 对冲突关系各有冲突值 ci。同监狱的两罪犯冲突值即 ci；求"同监狱中最大冲突值"的最小值。N ≤ 5e4，M ≤ 1e5。

**思路**：二分答案 mid，把"冲突值 > mid 的对"视为需要在两所监狱（即二分图）中分开。若此时图是二分图 → mid 可行，下调；否则上调。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXN = 5e4 + 10, MAXM = 2e5 + 10;
int head[MAXN], to[MAXM], nxt[MAXM], w[MAXM], tot = 0;
int color[MAXN], n, m;
void addEdge(int u, int v, int ww) { to[tot] = v; w[tot] = ww; nxt[tot] = head[u]; head[u] = tot++; }
bool check(int mid) {                            // 冲突值 > mid 的边必须分到两侧
    for (int i = 1; i <= n; i++) color[i] = 0;
    for (int s = 1; s <= n; s++) {
        if (color[s]) continue;
        queue<int> q; q.push(s); color[s] = 1;
        while (!q.empty()) {
            int u = q.front(); q.pop();
            for (int e = head[u]; ~e; e = nxt[e]) {
                if (w[e] <= mid) continue;       // 冲突值小可同监狱
                int v = to[e];
                if (!color[v]) { color[v] = 3 - color[u]; q.push(v); }
                else if (color[v] == color[u]) return false;
            }
        }
    }
    return true;
}
int main() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    memset(head, -1, sizeof(head));
    cin >> n >> m;
    int lo = 0, hi = 0;
    for (int i = 0, u, v, c; i < m; i++) {
        cin >> u >> v >> c; addEdge(u, v, c); addEdge(v, u, c);
        hi = max(hi, c);
    }
    int ans = hi;
    while (lo <= hi) { int mid = (lo + hi) >> 1; if (check(mid)) { ans = mid; hi = mid - 1; } else lo = mid + 1; }
    cout << ans << "\n";
    return 0;
}
```

**变式**：① P1892 团伙 = 朋友并查集 + 敌人反集（也属二分模型）；② P2486 染色判二分图并统计。**易错**：① 二分答案要先 `lo=0 hi=最大冲突` 再二分，不要写死 hi；② 染色 BFS 多组连通分量都要枚举起点；③ `color` 必须按"未染 / 同色 / 异色"三态精确判断。

---

## 十、欧拉路径与哈密顿路径（简介）

| 概念 | 定义 | 判定 |
|---|---|---|
| 欧拉路径 | 经过每条边恰好一次的路径 | 无向图连通且仅 0 或 2 个奇度顶点；有向图基底连通且"出度 − 入度 = 1 的点 + = 1 的点"或全部相等 |
| 欧拉回路 | 闭合的欧拉路径 | 无向图所有顶点度数均为偶数且连通；有向图所有顶点出入度相等且弱连通 |
| 哈密顿路径 | 经过每个顶点恰好一次的路径 | NP-Hard，无简单判定；竞赛常用状压 DP O(2^n · n²) |
| 哈密顿回路 | 闭合的哈密顿路径 | 同上，TSP 经典模型 |

欧拉路径用 **Hierholzer 算法**：从起点 DFS，访问一条边就删除（无向图走双向，链式前向星 `e ^ 1` 标记），回溯时把顶点入栈，最终栈逆序即欧拉路径。复杂度 O(V + E)。哈密顿路径在 n ≤ 20 时状压 DP：`dp[mask][i]` 表示访问点集为 mask 且终点为 i 是否可行。

---

## 十一、各算法大对比表

### 11.1 最短路算法对比

| 算法 | 适用图 | 时间复杂度 | 能否负权 | 能否判负环 | 核心思想 | 典型规模 |
|---|---|---|---|---|---|---|
| 朴素 Dijkstra | 非负权有/无向 | O(V²) | ✗ | ✗ | 贪心 + 邻接矩阵 | V ≤ 1000 |
| 堆 Dijkstra | 非负权有/无向 | O(E log V) | ✗ | ✗ | 贪心 + 优先队列 | V, E ≤ 1e6 |
| Bellman-Ford | 任意权（无负环） | O(V·E) | ✓ | ✓ | V−1 轮全边松弛 | V, E ≤ 1e3 |
| SPFA | 任意权（无负环） | 平均 O(k·E)，最坏 O(V·E) | ✓ | ✓ | 队列优化 BF | 判负环专用 |
| Floyd | 任意权（无负环） | O(V³) | ✓ | 间接 | DP 三重循环 | V ≤ 200 |

### 11.2 最小生成树算法对比

| 算法 | 适用图 | 时间复杂度 | 核心思想 | 适合场景 |
|---|---|---|---|---|
| Prim 朴素 | 无向连通带权 | O(V²) | 加点法（树内→树外最短横跨边） | 稠密图，V ≤ 1000 |
| Prim 堆优化 | 无向连通带权 | O(E log V) | 加点法 + 优先队列 | 稀疏图 |
| Kruskal | 无向连通带权 | O(E log E) | 加边法 + 并查集判环 | 通用首选，写法简洁 |

### 11.3 连通性问题对比

| 问题 | 算法 | 复杂度 | 关键判据 |
|---|---|---|---|
| 拓扑排序 | Kahn / DFS 后序逆序 | O(V + E) | 拓扑序长度 = V ⇔ DAG 无环 |
| 强连通分量 | Tarjan | O(V + E) | `dfn[u] == low[u]` 为 SCC 根 |
| 割点 / 桥 | Tarjan | O(V + E) | `low[v] >= dfn[u]` 割点；`low[v] > dfn[u]` 桥 |
| 二分图最大匹配 | 匈牙利 / BFS 染色 | O(V·E) / O(V+E) | 增广路 / 相邻点异色无冲突 |

---

## 十二、本章易错点汇总

1. **Dijkstra 不支持负权**：哪怕只有一条负权边，贪心"定型"前提就被破坏，可能给出错误最短路。负权图必须用 SPFA/Bellman-Ford。
2. **Floyd 的 k 循环必须在最外层**：写成 i-j-k 会把"允许中转点 1..k"的递推语义破坏，松弛时用了未完成的中间结果，得到的不是闭式最短路。
3. **Kruskal 合并前必须先 find()**：`fa[edges[i].u] = edges[i].v` 直接合并的是叶子节点而非根，判环与连通性全错；正确写法 `fa[find_(u)] = find_(v)`。
4. **SPFA 判负环用入队次数而非松弛次数**：`cnt[v]` 记录 v 入队次数，`≥ n` 才判负环；若用"松弛次数 ≥ n"在某些图上判错（多次松弛可能来自同一路径）。
5. **链式前向星下标与哨兵约定**：`tot=0, head=-1` 用 `~e` 判空；若用 `tot=1, head=0`（XOR 找反向边）则用 `e` 判空。**两套约定不能混用**，否则要么死循环要么漏边。
6. **数组大小按数据范围开 1.5~2 倍**：M = 2e5 时 `MAXM` 至少开 4e5（无向图需 2 倍）；`MAXN` 加 5~10 防边界。开小典型症状是局部段错误 RE。
7. **`head[]` 初始化**：建图前必须 `memset(head, -1, sizeof(head))` 或 `memset(head, 0, ...)`（按哨兵约定）。漏初始化会让 `nxt[0]` 指向随机地址，TLE 或 RE。
8. **`INF` 取值防溢出**：两 INF 相加不应溢出 long long；推荐 `0x3f3f3f3f3f3f3f3fLL`（约 4.6e18）或题目明确上界乘 2。`int` 用 `0x3f3f3f3f`（约 1e9）。
9. **堆优化 Dijkstra 跳过过期值**：`pq` 中同一顶点可能有多份记录，必须 `if (d != dist[u]) continue` 或 `if (vis[u]) continue`，否则同点反复松弛会 TLE。
10. **`priority_queue` 默认大根堆**：小根堆必须 `priority_queue<T, vector<T>, greater<T>>`，漏写 `greater<>` 变大根堆直接 WA。
11. **Tarjan 横叉边更新用 dfn 而非 low**：碰到非树边时，`low[u] = min(low[u], dfn[v])`——只在 v 还在栈中时才能这样更新；用 `low[v]` 更新会让多个 SCC 错合并。
12. **多组数据全清空**：每组前必须清空 `head`、`tot`、`dfn`、`low`、`sccno`、`match_`、`color`、`timer_`、`scc_cnt` 等。漏清空导致上一组残留跨组污染。
13. **匈牙利 `used[]` 每轮重置**：每次为左部点找增广路前 `memset(used, 0, ...)`；`match_[]` 跨轮持续，不能清。
14. **拓扑排序判环**：拓扑序长度 < n ⇔ 有环。Kahn 用"已输出顶点数 < n"判；DFS 法用"遇到 vis=1（栈中）节点即有环"。
15. **无向图 Tarjan 跳过入边**：必须用边编号 `(e ^ 1) == faEdge` 判断（成对存边 + XOR 配对），仅靠 `v == fa` 在重边图上会漏判桥。`tot` 起步为 1 才能保证 XOR 配对正确。

---

## 附:可运行演示

> 下列程序均在交付时真实编译运行过(g++/clang, `-std=c++17 -O2 -Wall` 零警告),输出为**实际运行结果**而非手写;源文件存于本目录 [演示/](演示/) 下,可直接复制运行。竞赛场上可统一改用 `#include <bits/stdc++.h>`(GCC 提供)。


### 演示 1:Dijkstra 每轮 dist 表([演示/01-Dijkstra过程演示.cpp](演示/01-Dijkstra过程演示.cpp))

**演示点**:邻接矩阵版 O(n²) 贪心:每轮选未定型中 dist 最小者并松弛,逐轮打印 dist 表,直观理解"定型"含义。

```cpp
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
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/01-Dijkstra过程演示.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
起点 1,每轮选出未定型中 dist 最小的顶点:
轮次  选定  dist[1..5]
  1    1    0 INF INF INF INF 
  2    3    0 4 1 INF INF 
  3    2    0 3 1 6 INF 
  4    4    0 3 1 6 7 
  5    5    0 3 1 6 7 
最终 1 到各点最短距离:1:0 2:3 3:1 4:6 5:7 
(注意 2 号在轮次 2 定型为 3——先经 3 中转更短,体现贪心;
 邻接矩阵版 O(n^2),n=5 的演示规模刚好;堆优化版 O(m log n))
```


### 演示 2:Kruskal 最小生成树([演示/02-Kruskal最小生成树.cpp](演示/02-Kruskal最小生成树.cpp))

**演示点**:边排序 + 并查集判环,打印每条边"采纳/拒绝"的理由,选满 n−1 条边即得 MST。

```cpp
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
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/02-Kruskal最小生成树.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
边按权排序后逐条尝试(权小的先选):
  边(1-3)权 1: 采纳(连通 1 与 3 所在分量)
  边(4-6)权 2: 采纳(连通 4 与 6 所在分量)
  边(2-5)权 3: 采纳(连通 2 与 5 所在分量)
  边(3-6)权 4: 采纳(连通 3 与 6 所在分量)
  边(1-4)权 5: 拒绝(1 与 4 已连通,会成环)
  边(2-3)权 5: 采纳(连通 2 与 3 所在分量)
共选 5 条边,总权值 = 15
```


### 演示 3:拓扑排序全过程([演示/03-拓扑排序.cpp](演示/03-拓扑排序.cpp))

**演示点**:入度削减 + 队列(或栈),打印每步弹出的顶点与后继入度变化、检测有环、讨论序列不唯一性。

```cpp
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
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/03-拓扑排序.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
初始入度:1:0 2:1 3:2 4:1 5:2 6:1 

每步弹出队头、削减后继入度:
  弹出 1 → 序列 { 1 },后继入度更新:2:0 4:0 
  弹出 2 → 序列 { 1 2 },后继入度更新:6:0 
  弹出 4 → 序列 { 1 2 4 },后继入度更新:3:1 
  弹出 6 → 序列 { 1 2 4 6 },后继入度更新:3:0 5:1 
  弹出 3 → 序列 { 1 2 4 6 3 },后继入度更新:5:0 
  弹出 5 → 序列 { 1 2 4 6 3 5 },后继入度更新:

一个合法拓扑序列:1 2 4 6 3 5 
(弹出时若同时有多个入度 0 的顶点,序列不唯一)
```
