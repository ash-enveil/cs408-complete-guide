# 08-高级动态规划

> 算法竞赛进阶模块的核心大章。本章在 03-基础算法/动态规划入门（爬楼梯、01 背包、完全背包、LIS、LCS）的基础上，系统讲解区间 DP、树形 DP、状压 DP、背包进阶、数位 DP 五大题型，以及记忆化搜索与递推两种写法的对比。每个题型按"识别特征 → 状态定义 → 转移方程 → 初始化与遍历顺序 → 完整可编译 C++ 代码 → 复杂度 → 经典例题 → 变式与优化"组织。本章代码采用 C++ 风格（`#include <bits/stdc++.h>` + `using namespace std;`），可直接编译运行。

- [x] 章节主体完成（概念 + 完整 C++ 代码 + 复杂度分析 + 例题）
- [ ] 习题：`习题-高级DP.md`（目标 300 道）
- [ ] 整理错题

## 目录

1. [DP 优化技巧总览](#一dp-优化技巧总览)
2. [区间 DP](#二区间-dp)
3. [树形 DP](#三树形-dp)
4. [状压 DP](#四状压-dp)
5. [背包 DP 进阶](#五背包-dp-进阶)
6. [数位 DP](#六数位-dp)
7. [记忆化搜索 vs 递推 DP](#七记忆化搜索-vs-递推-dp)
8. [DP 题型识别特征总结表](#八dp-题型识别特征总结表)
9. [本章易错点汇总](#九本章易错点汇总)

---

## 一、DP 优化技巧总览

进阶 DP 题目的难点不仅在"想出状态与转移"，更在"把状态空间压缩到时限内"。本节梳理三大通用优化手段，后文章节会反复用到。

### 1.1 滚动数组（空间优化）

当 `dp[i]` 只依赖 `dp[i-1]`（或前几层）时，不必开二维数组，只保留"当前层 + 上一层"即可，空间从 O(nW) 降到 O(W)。

```cpp
#include <bits/stdc++.h>
using namespace std;

// 01 背包滚动数组版：dp[j] 表示容量 j 下的最大价值
int dp[100005];

int main() {
    int n, W;
    cin >> n >> W;
    for (int i = 1; i <= n; i++) {       // 逐个物品
        int w, v;
        cin >> w >> v;
        for (int j = W; j >= w; j--)     // 逆序！保证每件只取一次
            dp[j] = max(dp[j], dp[j - w] + v);
    }
    cout << dp[W] << endl;
    return 0;
}
```

**要点**：01 背包逆序遍历 j 是为了让 `dp[j-w]` 取的是上一层的值；完全背包改为正序即可（同件可多次取）。三层以上的依赖（如区间 DP、LCS）可用 `dp[2][N]` 配合 `i & 1` 取模切换。

### 1.2 前缀和优化

当转移形如 `dp[i] = min/max{ dp[j] + cost(j+1, i) }`，且 `cost` 可拆成"与 j 有关项 + 与 i 有关项 + 常数"时，可借助前缀和把内层枚举降到 O(1)。典型场景见区间 DP 的石子合并。

### 1.3 单调队列优化

当转移形如 `dp[i] = min{ dp[j] }`（j ∈ [i-k, i-1]）即"滑动窗口内取最值"时，用单调队列维护候选下标，使每个元素入队出队各一次，总复杂度从 O(nk) 降到 O(n)。

```cpp
#include <bits/stdc++.h>
using namespace std;
// 滑动窗口最大值（单调队列模板）：求长度 k 的窗口内最大值
int a[100005], q[100005];   // q 存下标，维护递减队列

int main() {
    int n, k;
    cin >> n >> k;
    for (int i = 1; i <= n; i++) cin >> a[i];
    int head = 1, tail = 0;
    for (int i = 1; i <= n; i++) {
        while (head <= tail && a[q[tail]] <= a[i]) tail--;  // 队尾维护递减
        q[++tail] = i;
        while (q[head] <= i - k) head++;                    // 队首过期出队
        if (i >= k) cout << a[q[head]] << " \n"[i == n];    // 队首即窗口最大
    }
    return 0;
}
```

**适用场景**：多重背包单调队列优化、DP 转移含"区间最值"的题目（如 P1886 滑动窗口、P1725 琪露诺）。

---

## 二、区间 DP

### 2.1 识别特征

题目出现"**合并相邻元素**""**将序列分成若干段**""**回文/括号匹配**"等关键词，且操作只能在相邻位置间进行时，优先考虑区间 DP。

### 2.2 状态定义与转移

`dp[i][j]` 表示将区间 `[i, j]` 合并为一个元素（或解决子问题）的最小代价。转移枚举断点 k：

```
dp[i][j] = min{ dp[i][k] + dp[k+1][j] + cost(i, j) }   (i ≤ k < j)
```

`cost(i, j)` 通常是区间和（可用前缀和 O(1) 求出）。

### 2.3 初始化与遍历顺序

- **初始化**：`dp[i][i] = 0`（单个元素无需合并），其余为 `+∞`。
- **遍历顺序**：必须**先枚举区间长度 len**（从小到大），再枚举左端点 i，由 i 和 len 推出 j = i+len-1，最后枚举断点 k。这是因为大区间的答案依赖所有更小的子区间先算好。
- **答案位置**：`dp[1][n]`。

### 2.4 经典例题：石子合并（P1880）

**题目**：n 堆石子排成一行，第 i 堆有 a[i] 颗。每次合并相邻两堆，代价为两堆石子数之和，合并后的新堆石子数为两者之和。求将 n 堆合并为 1 堆的最小总代价。

**转移推导**：合并 `[i, j]` 的最后一次操作一定是把 `[i, k]` 与 `[k+1, j]` 两堆合成一堆，代价为 `sum(i, j)`（区间和，与前一次怎么合并无关）：

```
dp[i][j] = min{ dp[i][k] + dp[k+1][j] } + sum(i, j)   (i ≤ k < j)
```

**手推过程**（n=4，石子 4 4 5 9，前缀和 s={0,4,8,13,22}）：

| len=1 | dp[1][1]=0 | dp[2][2]=0 | dp[3][3]=0 | dp[4][4]=0 |
|---|---|---|---|---|
| len=2 | dp[1][2]=0+0+8=8 | dp[2][3]=0+0+13=13 | dp[3][4]=0+0+22=22 | |
| len=3 | dp[1][3]=min(dp[1][1]+dp[2][3], dp[1][2]+dp[3][3])+13 = min(13, 8)+13 = **21** | dp[2][4]=min(dp[2][2]+dp[3][4], dp[2][3]+dp[4][4])+22 = min(22, 13)+22 = **35** | | |
| len=4 | dp[1][4]=min(dp[1][1]+dp[2][4], dp[1][2]+dp[3][4], dp[1][3]+dp[4][4])+22 = min(35, 30, 21)+22 = **43** | | | |

```cpp
#include <bits/stdc++.h>
using namespace std;
const int INF = 0x3f3f3f3f;
int a[105], s[105], dp[105][105];   // s 为前缀和

int main() {
    int n;
    cin >> n;
    for (int i = 1; i <= n; i++) {
        cin >> a[i];
        s[i] = s[i - 1] + a[i];      // 前缀和
    }
    memset(dp, 0x3f, sizeof(dp));
    for (int i = 1; i <= n; i++) dp[i][i] = 0;   // 单堆代价 0
    for (int len = 2; len <= n; len++) {          // 枚举区间长度
        for (int i = 1; i + len - 1 <= n; i++) {  // 枚举左端点
            int j = i + len - 1;                  // 右端点
            for (int k = i; k < j; k++)           // 枚举断点
                dp[i][j] = min(dp[i][j], dp[i][k] + dp[k + 1][j]);
            dp[i][j] += s[j] - s[i - 1];          // 加上区间和
        }
    }
    cout << dp[1][n] << endl;
    return 0;
}
```

**复杂度**：时间 O(n³)，空间 O(n²)。

### 2.5 变式：环形石子合并

石子排成**环**而非链时，任意两堆相邻都可合并。**破环为链**：把数组复制一倍接在后面（a[1..n] 后接 a[1..n]），在长度 2n 的链上做区间 DP，最终答案为 `min{ dp[i][i+n-1] }`（i = 1..n）中所有长度为 n 的区间最小值。最大值同理取 max。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int INF = 0x3f3f3f3f;
int a[205], s[205], dpmin[205][205], dpmax[205][205];

int main() {
    int n;
    cin >> n;
    for (int i = 1; i <= n; i++) {
        cin >> a[i];
        a[i + n] = a[i];            // 复制一倍破环为链
    }
    for (int i = 1; i <= 2 * n; i++) s[i] = s[i - 1] + a[i];
    memset(dpmin, 0x3f, sizeof(dpmin));
    memset(dpmax, 0, sizeof(dpmax));
    for (int i = 1; i <= 2 * n; i++) dpmin[i][i] = dpmax[i][i] = 0;
    for (int len = 2; len <= n; len++)
        for (int i = 1; i + len - 1 <= 2 * n; i++) {
            int j = i + len - 1;
            for (int k = i; k < j; k++) {
                dpmin[i][j] = min(dpmin[i][j], dpmin[i][k] + dpmin[k + 1][j]);
                dpmax[i][j] = max(dpmax[i][j], dpmax[i][k] + dpmax[k + 1][j]);
            }
            dpmin[i][j] += s[j] - s[i - 1];
            dpmax[i][j] += s[j] - s[i - 1];
        }
    int ansmin = INF, ansmax = 0;
    for (int i = 1; i <= n; i++) {                  // 枚举所有长度为 n 的区间
        ansmin = min(ansmin, dpmin[i][i + n - 1]);
        ansmax = max(ansmax, dpmax[i][i + n - 1]);
    }
    cout << ansmin << endl << ansmax << endl;
    return 0;
}
```

**经典例题**：P1880 石子合并（环形）、P1063 能量项链（环形，合并方向有讲究）、P3146 [USACO] 248（合并相同数字）、P3205 [HNOI] 公交运输。

---

## 三、树形 DP

### 3.1 识别特征

题目给出**树形结构**（显式或隐式），要求在树上求"最大独立集""最小点覆盖""最长路径""选点方案数"等，状态需要**从叶向根递推**时考虑树形 DP。

### 3.2 树形 DP 通用 DFS 框架

树形 DP 几乎都用**后序遍历**（DFS）：先递归处理所有子树，再根据子树返回值计算当前节点的状态。模板：

```cpp
vector<int> G[6005];
int f[6005][2];   // f[u][0]: u 不选；f[u][1]: u 选
void dfs(int u, int fa) {
    for (int v : G[u])
        if (v != fa) {
            dfs(v, u);                    // 先递归子树
            f[u][0] += max(f[v][0], f[v][1]);  // u 不选，子节点可选可不选
            f[u][1] += f[v][0];                 // u 选，子节点必须不选
        }
}
```

### 3.3 经典例题：没有上司的舞会（P1352，最大独立集）

**题目**：公司有 n 人，组成一棵树（上下级关系）。每个员工有快乐值 h[i]。若一个员工参加舞会，其**直接上司**不能参加。求参加舞会员工快乐值总和的最大值。

**状态定义**：`f[u][0]` 表示以 u 为根的子树中 u **不参加**时的最大快乐值；`f[u][1]` 表示 u **参加**时的最大快乐值。

**转移方程**：
- `f[u][1] = h[u] + Σ f[v][0]`（u 参加，子节点 v 必须不参加）
- `f[u][0] = Σ max(f[v][0], f[v][1])`（u 不参加，子节点 v 可参加可不参加）

**初始化**：叶子节点 `f[u][1] = h[u], f[u][0] = 0`。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 6005;
int h[N], f[N][2], in[N];         // in 标记是否有父节点（找根用）
vector<int> G[N];

void dfs(int u, int fa) {
    f[u][1] = h[u];
    f[u][0] = 0;
    for (int v : G[u])
        if (v != fa) {
            dfs(v, u);
            f[u][0] += max(f[v][0], f[v][1]);
            f[u][1] += f[v][0];
        }
}

int main() {
    int n;
    cin >> n;
    for (int i = 1; i <= n; i++) cin >> h[i];
    for (int i = 1; i < n; i++) {
        int u, v;
        cin >> u >> v;            // v 是 u 的上司（u 的父节点是 v）
        G[v].push_back(u);
        G[u].push_back(v);
        in[u] = 1;                // u 有父节点，不是根
    }
    int root = 1;
    while (in[root]) root++;      // 找到根（无父节点者）
    dfs(root, 0);
    cout << max(f[root][0], f[root][1]) << endl;
    return 0;
}
```

**复杂度**：时间 O(n)，空间 O(n)。每个节点访问一次。

### 3.4 变式：树的直径

**题目**：求树上距离最远的两个节点之间的路径长度（边权和）。

**两种解法**：

| 解法 | 思想 | 复杂度 | 特点 |
|---|---|---|---|
| 两次 BFS | 任选起点 BFS 到最远点 u，再从 u BFS 到最远点 v，(u,v) 即直径 | O(n) | 仅适用于边权非负 |
| 树形 DP | 维护经过每个节点的最长链 = 该节点向下两条最长子链之和 | O(n) | 可处理负权边 |

**树形 DP 解法**：`d[u]` 表示从 u 出发向子树方向的最长链长度。经过 u 的最长路径 = `d[u] 的两个最大子链 + 它们到 u 的边权`。转移时用 `d[u]` 更新答案 `ans`，再回传给父节点。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 100005;
struct Edge { int v, w; };
vector<Edge> G[N];
int ans = 0;

// 返回从 u 向子树方向的最长链长度
int dfs(int u, int fa) {
    int d1 = 0, d2 = 0;            // 最长、次长子链
    for (auto &e : G[u])
        if (e.v != fa) {
            int d = dfs(e.v, u) + e.w;
            if (d >= d1) { d2 = d1; d1 = d; }   // 更新最长，原最长降为次长
            else if (d > d2) d2 = d;            // 更新次长
        }
    ans = max(ans, d1 + d2);       // 经过 u 的最长路径
    return d1;                     // 回传最长链
}

int main() {
    int n;
    cin >> n;
    for (int i = 1; i < n; i++) {
        int u, v, w;
        cin >> u >> v >> w;
        G[u].push_back({v, w});
        G[v].push_back({u, w});
    }
    dfs(1, 0);
    cout << ans << endl;
    return 0;
}
```

### 3.5 树形背包概念

当树形 DP 嵌套"在子树中选若干个、容量限制"的背包时，称树形背包。常见写法：DFS 子树时维护 `f[u][j]` 表示在 u 的子树中花费 j 个单位的最大收益，子树合并时按分组背包方式更新。后文"有依赖的背包"即典型树形背包。

**经典例题**：P1352 没有上司的舞会、P2014 [CTSC] 选课（树形背包，选 m 门课的最大学分）、P2015 二叉苹果树（保留 q 条边最大苹果数）。

---

## 四、状压 DP

### 4.1 识别特征

题目涉及"**集合状态**"且元素个数 n 较小（通常 n ≤ 20），用二进制位表示集合中每个元素是否被选中，把集合作为 DP 的一维。

### 4.2 位运算技巧速查表

| 操作 | 表达式 | 含义 |
|---|---|---|
| 取第 i 位 | `(S >> i) & 1` | 集合 S 中元素 i 是否在 |
| 加入元素 i | `S \| (1 << i)` | 把 i 并入集合 |
| 删除元素 i | `S & ~(1 << i)` | 从集合中移除 i |
| 去掉最低位的 1 | `S & (S - 1)` | 常用于枚举或判断 2 的幂 |
| 取最低位的 1 | `S & (-S)` | lowbit |
| 数集合中 1 的个数 | `__builtin_popcount(S)` | GCC 内建函数 |
| 枚举 S 的所有非空子集 | `for (int t = S; t; t = (t - 1) & S)` | t 从 S 起逐个递减到 0 |
| 枚举大小为 k 的所有子集 | 配合 `__builtin_popcount` 过滤 | 复杂度 C(n, k) |

**枚举子集的正确写法**（务必记忆）：

```cpp
// 枚举 S 的所有非空子集 t
for (int t = S; t; t = (t - 1) & S) {
    // t 是 S 的一个子集
}
// 注意：t = 0 时循环结束，空集不会进入循环体
```

### 4.3 经典例题：旅行商问题 TSP

**题目**：给定 n 个城市的完全图及边权，求从城市 0 出发经过每个城市恰好一次再回到起点的最短路径长度。n ≤ 20。

**状态定义**：`f[S][i]` 表示已访问城市集合为 S、当前位于城市 i 的最短路径长度。

**转移方程**：
```
f[S | (1 << j)][j] = min{ f[S][i] + w[i][j] }   (j ∉ S)
```

**初始化**：`f[1 << 0][0] = 0`（起点为城市 0），其余 `+∞`。

**答案**：`min{ f[(1 << n) - 1][i] + w[i][0] }`（枚举终点 i 后回到起点）。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int INF = 0x3f3f3f3f;
int w[20][20], f[1 << 20][20];

int main() {
    int n;
    cin >> n;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) cin >> w[i][j];
    memset(f, 0x3f, sizeof(f));
    f[1][0] = 0;                          // 从城市 0 出发，集合 {0}
    for (int S = 1; S < (1 << n); S++)    // 枚举已访问集合
        for (int i = 0; i < n; i++)        // 当前所在城市
            if (f[S][i] < INF)
                for (int j = 0; j < n; j++)   // 下一个城市
                    if (!((S >> j) & 1))       // j 未访问
                        f[S | (1 << j)][j] = min(f[S | (1 << j)][j], f[S][i] + w[i][j]);
    int ans = INF;
    for (int i = 0; i < n; i++)            // 枚举终点，加上回到 0 的边权
        ans = min(ans, f[(1 << n) - 1][i] + w[i][0]);
    cout << ans << endl;
    return 0;
}
```

**复杂度**：时间 O(2ⁿ · n²)，空间 O(2ⁿ · n)。n=20 时约 4×10⁸ 空间偏紧，可改用滚动或更小数据类型。

### 4.4 变式：互不相同全排列问题

当题目求"使用给定集合构造满足某条件的排列"时，把"已使用元素集合"作为状压维度，`f[S]` 表示已选集合 S 的方案数或最优值，转移枚举下一个加入的元素。

**经典例题**：P1171 售货员的麻烦（TSP 变形）、P1896 [SCOI] 互不侵犯（棋盘上放国王互不攻击，状压行）、P2704 [NOI] 炮兵阵地（状压两行）、P3959 [NOIP] 宝藏（状压子集迁移）。

---

## 五、背包 DP 进阶

### 5.1 分组背包

**识别特征**：物品分成若干组，**每组至多选一个**物品（互斥选择）。

**状态与转移**：`dp[j]` 表示容量 j 下最大价值。外层枚举组 k，中层枚举容量 j（**逆序**），内层枚举组内物品 i：

```
dp[j] = max{ dp[j], dp[j - w[i]] + v[i] }   (i ∈ 第 k 组)
```

**循环顺序关键**：必须 **组 → 容量 → 物品**。容量在内层逆序保证每组只选一个；若把物品放中层会退化成普通 01 背包。

```cpp
#include <bits/stdc++.h>
using namespace std;
int dp[1005];
vector<array<int, 2>> group[105];   // group[k] = {{w, v}, ...}

int main() {
    int n, W;
    cin >> W >> n;
    int maxg = 0;
    for (int i = 1; i <= n; i++) {
        int w, v, g;
        cin >> w >> v >> g;
        group[g].push_back({w, v});
        maxg = max(maxg, g);
    }
    for (int k = 1; k <= maxg; k++)              // 组
        for (int j = W; j >= 0; j--)             // 容量（逆序）
            for (auto &item : group[k])          // 组内物品
                if (j >= item[0])
                    dp[j] = max(dp[j], dp[j - item[0]] + item[1]);
    cout << dp[W] << endl;
    return 0;
}
```

**复杂度**：O(组数 × W × 组内平均物品数)。

### 5.2 多重背包二进制拆分优化

**识别特征**：第 i 种物品有 c[i] 件（介于 01 背包的"1 件"和完全背包的"∞ 件"之间）。

**朴素做法**：把 c[i] 件拆成 c[i] 个独立物品做 01 背包，复杂度 O(n·W·Σc[i])，太慢。

**二进制拆分**：把 c[i] 件拆成 1, 2, 4, ..., 2^k, 余数 这若干捆，每捆作为一个"新物品"。由于 1+2+4+...+2^k 能凑出 0~2^{k+1}-1 的任意数，加上余数能凑出 0~c[i] 的任意数，等价于原问题但物品数降到 O(Σlog c[i])。

```cpp
#include <bits/stdc++.h>
using namespace std;
int dp[40005];

int main() {
    int n, W;
    cin >> n >> W;
    for (int i = 1; i <= n; i++) {
        int w, v, c;
        cin >> w >> v >> c;
        // 二进制拆分：把 c 拆成 1, 2, 4, ..., rest
        for (int k = 1; k <= c; k <<= 1) {
            int ww = w * k, vv = v * k;
            for (int j = W; j >= ww; j--)        // 每捆按 01 背包处理
                dp[j] = max(dp[j], dp[j - ww] + vv);
            c -= k;
        }
        if (c > 0) {                              // 剩余部分作为一捆
            int ww = w * c, vv = v * c;
            for (int j = W; j >= ww; j--)
                dp[j] = max(dp[j], dp[j - ww] + vv);
        }
    }
    cout << dp[W] << endl;
    return 0;
}
```

**复杂度**：O(W · Σlog c[i])，比朴素快 log 倍。

### 5.3 经典例题：有依赖的背包（P1064 金明的预算方案）

**题目**：n 个物品，每个有价格、重要度、所属主件编号（0 表示自己是主件）。购买某附件**必须先购买其主件**。预算 W 元，求价格×重要度之和最大。

**思路**：主件 + 其附件构成一棵小树（主件为根，附件为子）。对每个主件及其附件组做"分组背包"：每组可选项 = {不买主件} ∪ {买主件} ∪ {买主件+附件1} ∪ {买主件+附件1+附件2} ∪ ... 互斥。

```cpp
#include <bits/stdc++.h>
using namespace std;
int dp[32005];
int vp[65];                          // 主件的价格×重要度
int vw[65];                          // 主件价格
vector<array<int, 2>> sub[65];       // sub[i]: 主件 i 的附件 {价格, 价格×重要度}

int main() {
    int W, n;
    cin >> W >> n;
    vector<int> mains;
    for (int i = 1; i <= n; i++) {
        int v, p, q;
        cin >> v >> p >> q;           // 价格、重要度、主件号
        if (q == 0) {
            vw[i] = v;
            vp[i] = v * p;
            mains.push_back(i);
        } else {
            sub[q].push_back({v, v * p});
        }
    }
    for (int i : mains) {             // 每个主件作为一组
        for (int j = W; j >= 0; j--) {
            // 枚举该组所有选择方案（子集枚举，附件数 ≤ 2 故可暴力）
            int m = sub[i].size();
            for (int mask = 0; mask < (1 << m); mask++) {
                int cost = vw[i], val = vp[i];
                for (int k = 0; k < m; k++)
                    if ((mask >> k) & 1) {
                        cost += sub[i][k][0];
                        val += sub[i][k][1];
                    }
                if (j >= cost)
                    dp[j] = max(dp[j], dp[j - cost] + val);
            }
        }
    }
    cout << dp[W] << endl;
    return 0;
}
```

**复杂度**：O(主件数 × W × 2^附件数)。附件数很小时等价于分组背包。

**变式与优化**：附件多于 2 个时改用树形背包（DFS 子树做分组背包合并）；多重背包的更优解法为单调队列优化（O(nW)）。

---

## 六、数位 DP

### 6.1 识别特征

题目求"**区间 [L, R] 内满足某条件的数字个数**"，条件与数字的**位数**相关（如不含某数字、数位之和限制、相邻位关系）。通常转化为 `solve(R) - solve(L-1)`。

### 6.2 记忆化搜索写法模板

数位 DP 几乎都用记忆化搜索。模板维度：`dfs(pos, tight, lead, ...)`：

| 参数 | 含义 | 是否记忆化 |
|---|---|---|
| `pos` | 当前处理到第几位（从高到低） | 是 |
| `tight` | 前面各位是否都贴着上界（贴着则当前位上限为上界该位，否则为 9） | **否**（影响后续所有位） |
| `lead` | 前面是否全是前导零 | **否** |
| `sum` / `last` / ... | 题目相关状态（数位和、上一位数字等） | 是（与 tight、lead 组合记忆化） |

**关键规则**：`tight == 1` 或 `lead == 1` 时**不能命中记忆化数组**（这两种状态下后续可选范围不同），只做普通递归；`tight == 0 && lead == 0` 时才查/写记忆化表。

```cpp
#include <bits/stdc++.h>
using namespace std;
typedef long long LL;
int digit[20];
LL dp[20][2];   // dp[pos][sum] 等，按题目维度设计

// 通用模板示例：求 [1, n] 中各数位之和
LL dfs(int pos, int sum, bool tight, bool lead) {
    if (pos == 0) return sum;
    if (!tight && !lead && dp[pos][sum] != -1) return dp[pos][sum];
    int up = tight ? digit[pos] : 9;
    LL res = 0;
    for (int d = 0; d <= up; d++)
        res += dfs(pos - 1, sum + d, tight && (d == up), lead && (d == 0));
    if (!tight && !lead) dp[pos][sum] = res;
    return res;
}

LL solve(LL n) {
    int len = 0;
    while (n) { digit[++len] = n % 10; n /= 10; }   // 预处理数位（低位在前）
    memset(dp, -1, sizeof(dp));
    return dfs(len, 0, true, true);
}

int main() {
    LL n;
    cin >> n;
    cout << solve(n) << endl;
    return 0;
}
```

### 6.3 经典例题：数字计数（P2602）

**题目**：求 [L, R] 中数字 0~9 各出现了多少次。L, R ≤ 1e12。

**思路**：对每个数字 d（0~9）单独计数，用数位 DP 统计 [1, n] 中 d 出现次数，再相减。`dfs(pos, cnt, tight, lead)` 中 cnt 记录 d 已出现次数。

```cpp
#include <bits/stdc++.h>
using namespace std;
typedef long long LL;
int digit[15];
LL dp[15][15];   // dp[pos][cnt]: 已统计 cnt 次 d

// 统计 [0, n] 中数字 d 出现的次数
LL dfs(int pos, int cnt, int d, bool tight, bool lead) {
    if (pos == 0) return cnt;
    if (!tight && !lead && dp[pos][cnt] != -1) return dp[pos][cnt];
    int up = tight ? digit[pos] : 9;
    LL res = 0;
    for (int i = 0; i <= up; i++) {
        // 当前位是否计入 d：i==d 且 (d!=0 或 非前导零)
        bool nlead = lead && (i == 0);
        int ncnt = cnt + ((i == d) && !(d == 0 && lead) ? 1 : 0);
        res += dfs(pos - 1, ncnt, d, tight && (i == up), nlead);
    }
    if (!tight && !lead) dp[pos][cnt] = res;
    return res;
}

LL count(LL n, int d) {
    int len = 0;
    while (n) { digit[++len] = n % 10; n /= 10; }
    memset(dp, -1, sizeof(dp));
    return dfs(len, 0, d, true, true);
}

int main() {
    LL L, R;
    cin >> L >> R;
    for (int d = 0; d <= 9; d++)
        cout << count(R, d) - count(L - 1, d) << " \n"[d == 9];
    return 0;
}
```

**复杂度**：O(位数² × 10) ≈ O(1)，对 1e12 仅约 1500 次状态。

### 6.4 变式：不含有连续 1 的二进制数

**题目**：给定 n，求 [0, n] 中二进制表示不含连续 1 的数字个数。

**思路**：把上界转为二进制位，数位 DP 时增加状态 `last` 记录上一位是否为 1，转移时若 `last == 1` 则当前位不能取 1。

**经典例题**：P2602 数字计数、P4124 [CQOI] 手机号码（号码限制：含 8/4 互斥、连续三位相同等）、P4127 [AHOI] 同类分布（数位和整除本身的数）、P3413 [SDOI] 数位和平方数。

---

## 七、记忆化搜索 vs 递推 DP

### 7.1 两种写法对比

| 对比项 | 记忆化搜索（自顶向下） | 递推 DP（自底向上） |
|---|---|---|
| 实现方式 | 递归 + 记忆化数组 | 循环按顺序填表 |
| 状态计算 | 只算用得到的状态 | 所有状态都算一遍 |
| 常数 | 较大（递归开销） | 较小 |
| 边界处理 | 在递归入口判断，自然 | 需手动初始化 |
| 适用场景 | 状态稀疏、转移方向不规整、数位 DP | 状态密集、转移规整（区间/树形/背包） |
| 调试 | 易（可打印每次调用） | 难（要观察整个表） |
| 栈溢出风险 | 有（深递归需手改迭代） | 无 |

**经验法则**：区间 DP、背包 DP、状压 DP 优先递推；树形 DP、数位 DP 优先记忆化搜索（DFS 写法天然契合树的后序与数位的前导限制）。

### 7.2 递归 + 记忆化写法模板（以爬楼梯为例）

```cpp
#include <bits/stdc++.h>
using namespace std;
int memo[1005];

int dfs(int n) {
    if (n <= 2) return n;            // 边界：1 级 1 种、2 级 2 种
    if (memo[n] != -1) return memo[n];
    return memo[n] = dfs(n - 1) + dfs(n - 2);   // 记忆化
}

int main() {
    int n;
    cin >> n;
    memset(memo, -1, sizeof(memo));
    cout << dfs(n) << endl;
    return 0;
}
```

**与递推版等价**，但只在需要时计算状态；n 不大时两者差异不显，n 较大且状态稀疏时记忆化更优。

---

## 八、DP 题型识别特征总结表

"看到什么特征 → 想什么 DP"是竞赛实战中最重要的直觉。下表汇总：

| 题目特征 | 推荐 DP 类型 | 典型关键词 |
|---|---|---|
| 合并相邻元素 / 序列分段 / 回文 | **区间 DP** | "相邻""合并""回文""括号匹配" |
| 树上求最值 / 上下级制约 | **树形 DP** | "树""上司/下属""父子关系""最大独立集" |
| 集合状态 ≤ 20 / 选或不选 | **状压 DP** | "经过每个城市""互不攻击""排列方案" |
| 求区间内满足条件的数字个数 | **数位 DP** | "[L, R] 内""不含某数字""数位和" |
| 物品分组互斥 / 每组至多选一 | **分组背包** | "每组只能选一个""互斥" |
| 物品有数量上限（非 0/1、非无限） | **多重背包** | "第 i 种有 c[i] 件" |
| 选附件必须先选主件 | **有依赖的背包** | "附件""主件""依赖" |
| 状态依赖前驱窗口最值 | **单调队列优化** | "长度为 k 的窗口""滑动" |
| 转移含区间和 | **前缀和优化** | "连续子段和""区间代价" |
| 状态只依赖上一层 | **滚动数组优化** | "空间不够""MLE" |

**通用识别口诀**：先看数据范围（n ≤ 20 想状压；n ≤ 100 想区间 O(n³)；n ≤ 1e5 想线性或单调队列）；再看题目结构（树→树形；环→破环为链；区间→区间；数字位数→数位）。

---

## 九、本章易错点汇总

1. **区间 DP 循环顺序**：必须**先枚举区间长度 len，再枚举左端点 i**，最后枚举断点 k。若先枚举 i 再枚举 j 再 k，大区间会用到尚未计算的小区间。
2. **区间 DP 初始化**：`dp[i][i] = 0`（单元素无需合并）；求最小代价时其余初始化为 `+∞`；答案在 `dp[1][n]`，环形在 `min(dp[i][i+n-1])`。
3. **环形破环为链**：把数组**复制一倍**接到后面（长度 2n），在长链上跑区间 DP，最后枚举所有长度为 n 的区间取最值。务必复制后再求前缀和。
4. **树形 DP 后序遍历**：必须先递归完所有子树再用子树返回值更新当前节点；若在递归前就更新父节点会导致子树状态未定型。
5. **树形 DP 找根**：无根树需任意选根；有根树用入度数组找到"无父节点"的节点作为根，避免从非根开始递推。
6. **最大独立集状态设计**：`f[u][0/1]` 表示 u 不选/选；u 选时子节点必须不选（`f[u][1] += f[v][0]`），u 不选时子节点可选可不选（`f[u][0] += max(f[v][0], f[v][1])`）。
7. **树的直径更新次长链**：维护 d1（最长）和 d2（次长）两条向下链，更新时若新链 ≥ d1 则 d2=d1, d1=新链；否则若 > d2 则 d2=新链。**漏更新 d2 会错过经过 u 的最长路径**。
8. **状压 DP 空间**：状态维 `f[S]` 中 S 的范围是 `1 << n` 而非 n，n=20 时数组大小为 2²⁰ ≈ 1e6；若再嵌一维 n 则达 2²⁰·20 ≈ 2e7，需注意内存。
9. **状压枚举子集**：`for (int t = S; t; t = (t - 1) & S)` 枚举 S 的所有非空子集；**t=0 不会进入循环**，需单独处理空集；复杂度 O(3^n)（所有子集的子集总数）。
10. **TSP 初始化与答案**：起点 `f[1 << start][start] = 0`（其余 INF）；最终答案 `min(f[(1 << n) - 1][i] + w[i][start])` 要**枚举终点并加上回到起点的边权**，常被遗漏。
11. **分组背包循环顺序**：**组 → 容量（逆序） → 组内物品**。容量逆序保证每组只选一件；若把"物品"放到"容量"外层会退化成普通 01 背包（每组可任选多件）。
12. **多重背包二进制拆分边界**：拆成 1, 2, 4, ..., 2^k, 余数；循环 `for (k = 1; k <= c; k <<= 1)` 后**用 `c -= k` 跟踪剩余量**，循环结束后若 `c > 0` 还要把剩余作为一捆处理。
13. **有依赖的背包**：必须**树形 DP + 分组背包**结合——先 DFS 子树得到各方案收益，再以主件为组、各"主件+附件子集"为组内物品做分组背包。直接按 01 背包处理会丢失"买附件必须买主件"的约束。
14. **数位 DP 的 lead 和 tight 必须参与记忆化判定**：`tight == 1` 或 `lead == 1` 时**不能查/写记忆化数组**（这两种状态下后续可选范围不同），只做普通递归；只有 `tight == 0 && lead == 0` 才记忆化。混淆会导致答案错误或 TLE。
15. **数位 DP 前导零处理**：统计数字 d 出现次数时，前导零中的 0 **不计入**数字 0 的出现次数（否则会把 0012 算成两个 0）。判断条件为 `!(d == 0 && lead)`。
16. **滚动数组初始化**：切换层时务必**清空新一层**（`memset` 或显式赋值），否则上一层残留会污染当前层；用 `i & 1` 还是 `(i-1) & 1` 要与循环起始一致。
17. **单调队列队首过期判定**：窗口 [i-k+1, i] 中，队首下标 `< i-k+1` 即过期；维护队尾单调性时**弹出条件含等号**（求最大值用 `<=`，保证同值时保留下标更大的）。
18. **记忆化 vs 递推 的常数差**：递归+记忆化常数约为递推的 3~5 倍；n=1e6 时递推稳过、记忆化可能 TLE；树形/数位 DP 状态数小，差异不显。

---

## 附：本章 DP 类型复杂度速查表

| DP 类型 | 典型状态规模 | 时间复杂度 | 空间复杂度 | 经典题目 |
|---|---|---|---|---|
| 区间 DP | O(n²) | O(n³) | O(n²) | 石子合并、矩阵链乘 |
| 树形 DP | O(n) | O(n) 或 O(n²)（含背包） | O(n) | 没有上司的舞会、树的直径 |
| 状压 DP | O(2ⁿ·n) | O(2ⁿ·n²) | O(2ⁿ·n) | TSP、互不侵犯 |
| 分组背包 | O(W) | O(组数·W·组内数) | O(W) | P1757 通天之分组背包 |
| 多重背包（二进制） | O(W) | O(W·Σlog c) | O(W) | P1776 宝物筛选 |
| 有依赖的背包 | O(W) | O(n·W) | O(W) | P1064 金明的预算方案 |
| 数位 DP | O(位数·状态) | O(位数·状态·10) | O(位数·状态) | P2602 数字计数 |

---

## 附:可运行演示

> 下列程序均在交付时真实编译运行过(g++/clang, `-std=c++17 -O2 -Wall` 零警告),输出为**实际运行结果**而非手写;源文件存于本目录 [演示/](演示/) 下,可直接复制运行。竞赛场上可统一改用 `#include <bits/stdc++.h>`(GCC 提供)。


### 演示 1:区间 DP——石子合并([演示/01-区间DP石子合并.cpp](演示/01-区间DP石子合并.cpp))

**演示点**:按区间长度递增的处理次序、分割点 k 枚举、前缀和 O(1) 取区间和,打印每个区间的决策结果。

```cpp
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
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/01-区间DP石子合并.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
f[0][1] = 7(区间和 7)
f[1][2] = 6(区间和 6)
f[2][3] = 7(区间和 7)
f[0][2] = 16(区间和 10)
f[1][3] = 16(区间和 10)
f[0][3] = 28(区间和 14)

最小总代价 = 28
状态数 O(n^2) × 决策 O(n) = O(n^3);前缀和把"区间和"降到 O(1)。
```


### 演示 2:树形 DP——没有上司的舞会([演示/02-树形DP舞会.cpp](演示/02-树形DP舞会.cpp))

**演示点**:后序 DFS 自底向上、f0/f1 两个状态的定义与转移、逐结点打印两组值,输出最优方案。

```cpp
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
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/02-树形DP舞会.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
逐个完成子树的决策(后序):
  结点 4:不请 = 0,请 = 5
  结点 2:不请 = 5,请 = 3
  结点 5:不请 = 0,请 = 4
  结点 6:不请 = 0,请 = 6
  结点 3:不请 = 10,请 = 8
  结点 1:不请 = 15,请 = 25

最大活跃度 = max(f0[1], f1[1]) = 25
最优方案:请 1、4、5、6 —— 活跃度 10+5+4+6 = 25
(1 来则直接下属 2、3 都不来,但 4、5、6 不受限制);方案与 f1[1] 对应。
```


### 演示 3:状压 DP——旅行商问题([演示/03-状压DP-TSP.cpp](演示/03-状压DP-TSP.cpp))

**演示点**:集合的位表示、dp[S][j] 状态设计与转移、最终各终点回起点取最小,复杂度 O(2^n·n²)。

```cpp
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
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/03-状压DP-TSP.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
最终状态 FULL 中的取值(回到城市 0):
  终点为 1:dp[FULL][1] = 20,回到 0 后 = 21
  终点为 2:dp[FULL][2] = 18,回到 0 后 = 33
  终点为 3:dp[FULL][3] = 16,回到 0 后 = 22
最短回路长度 = 21

复杂度:状态 O(2^n · n) × 转移 O(n) = O(2^n · n^2);
n=4 时共 64 个状态——状压 DP 把"子集枚举"变成位运算下标。
```
