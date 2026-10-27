# 04-数据结构进阶

> 算法竞赛入门模块的核心章。本章数据结构不再以"手算模拟"为目标，而是直接服务于解题：并查集、树状数组、线段树、单调栈/队列是竞赛中使用频率最高的中级数据结构，务必做到模板默写、边界不翻车。

- [x] 章节主体完成（核心思想 + 完整可编译 C++ 模板 + 例题 + 复杂度分析）
- [ ] 习题：`习题-数据结构进阶刷题清单.md`（目标 200 道）
- [ ] 整理错题

## 目录

1. [并查集（DSU）](#一并查集dsu)
2. [堆（优先队列）](#二堆优先队列)
3. [树状数组（BIT）](#三树状数组bit)
4. [线段树](#四线段树)
5. [单调栈](#五单调栈)
6. [单调队列](#六单调队列)
7. [稀疏表 ST](#七稀疏表-st)
8. [字符串数据结构预告：Trie 与 KMP](#八字符串数据结构预告trie-与-kmp)
9. [各数据结构适用场景大对比](#九各数据结构适用场景大对比)
10. [本章易错点汇总](#十本章易错点汇总)

---

## 一、并查集（DSU）

### 1.1 解决的问题与核心思想

**解决的问题**：动态维护若干元素的"分组归属"关系——合并两个组、查询两个元素是否同组。典型场景：无向图连通块、Kruskal 判环、亲戚/朋友关系传递。朴素数组标记每次操作 O(n)，并查集压到近乎 O(1)。

**核心思想**：用一片森林表示所有集合，**每棵树的根就是集合的代表元**：

- `find(x)`：沿父指针找到根；**路径压缩**——沿途节点直接挂到根下。
- `merge(x, y)`：各自 find 出根后把一个根挂到另一个根下；**按秩合并（启发式合并）**——矮树挂到高树下，避免退化成链。

两个优化**同时启用**时单次操作均摊 **O(α(n))**（反阿克曼函数，可视为常数）；只做路径压缩也有均摊 O(log n)。

### 1.2 操作与复杂度

| 操作 | 朴素数组标记 | 并查集（双优化） |
|---|---|---|
| find / merge | O(n) | **均摊 O(α(n)) ≈ O(1)** |
| 空间 | O(n) | O(n) |

### 1.3 完整模板

```cpp
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;

int fa[MAXN];   // fa[i]：i 的父节点编号
int rk[MAXN];   // rk[i]：以 i 为根的树的秩（高度上界）

void init(int n) {                        // 初始化：各自独立成集合
    for (int i = 1; i <= n; i++) { fa[i] = i; rk[i] = 0; }
}

int find(int x) {                         // 找根 + 路径压缩
    return fa[x] == x ? x : fa[x] = find(fa[x]);
}

void merge(int x, int y) {                // 合并（按秩：矮树挂到高树下）
    int rx = find(x), ry = find(y);
    if (rx == ry) return;                 // 已在同一集合
    if (rk[rx] < rk[ry]) swap(rx, ry);    // 保证 rx 的秩更大
    fa[ry] = rx;
    if (rk[rx] == rk[ry]) rk[rx]++;       // 秩相等则新根秩加一
}
```

**例题 1（连通块个数统计）**：n 个城市（编号 1..n），m 条双向道路，求连通块个数。`n ≤ 1e5, m ≤ 2e5`。

**解析**：每读一条边 merge 两端点；读完后统计根节点个数（`find(i) == i` 的 i 的数量）即连通块数。

```cpp
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int fa[MAXN];

int find(int x) { return fa[x] == x ? x : fa[x] = find(fa[x]); }

int main() {
    int n, m;
    scanf("%d%d", &n, &m);
    for (int i = 1; i <= n; i++) fa[i] = i;
    for (int i = 0; i < m; i++) {
        int a, b;
        scanf("%d%d", &a, &b);
        fa[find(a)] = find(b);          // 合并两个端点所在集合
    }
    int cnt = 0;
    for (int i = 1; i <= n; i++)
        if (find(i) == i) cnt++;        // 统计根（连通块代表元）个数
    printf("%d\n", cnt);
    return 0;
}
```

**例题 2（亲戚关系判定，洛谷 P1551 风格）**：n 个人，m 条亲戚关系（亲戚的亲戚是亲戚），之后 p 次询问两人是否为亲戚。`n, m, p ≤ 5000`。

**解析**：亲戚关系有传递性，等价于"同处一个集合"：读入关系即 merge，询问即比较 `find` 结果。

```cpp
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 5005;
int fa[MAXN];

int find(int x) { return fa[x] == x ? x : fa[x] = find(fa[x]); }
void merge(int x, int y) { fa[find(x)] = find(y); }

int main() {
    int n, m, p;
    scanf("%d%d%d", &n, &m, &p);
    for (int i = 1; i <= n; i++) fa[i] = i;
    while (m--) {
        int a, b;
        scanf("%d%d", &a, &b);
        merge(a, b);
    }
    while (p--) {
        int a, b;
        scanf("%d%d", &a, &b);
        printf("%s\n", find(a) == find(b) ? "Yes" : "No");
    }
    return 0;
}
```

### 1.4 扩展：带权并查集与种类并查集（概念简介）

| 扩展 | 解决的问题 | 核心思路 |
|---|---|---|
| 带权并查集 | 维护元素间**相对关系**（如"比……重多少"、到根距离） | 每个节点多记 `d[x]`（到父节点的权值），路径压缩时累加更新 |
| 种类并查集 | 维护**同类/天敌**等互斥关系（如三类动物食物链） | 每个元素拆成 k 个分身（i、i+n、i+2n），用分身间合并表达关系 |

入门阶段掌握普通并查集即可，遇到"食物链""银河英雄传说"类题目再回来补扩展。

### 1.5 易错点

- `find` 必须路径压缩；`merge` 必须先 find 出根再挂接，**绝不能**直接 `fa[x] = y`。
- 统计连通块用 `find(i) == i`，不是 `fa[i] == i`（未压缩节点的 fa 不指向根）。

---

## 二、堆（优先队列）

### 2.1 解决的问题与核心思想

**解决的问题**：动态维护一组元素中的最值——反复"插入一个元素、取出最大/最小值"。典型场景：堆排序、Dijkstra 堆优化、动态中位数、合并果子类贪心。

**核心思想**：完全二叉树 + 堆序性。大根堆中任意节点 ≥ 两个孩子，最大值在堆顶；插入时"上浮"、删堆顶时末尾元素补到根再"下沉"，均只沿一条路径调整 O(log n) 次。408 阶段已学手写上浮/下沉，竞赛中直接用 STL。

### 2.2 STL priority_queue 速查

```cpp
#include <bits/stdc++.h>
using namespace std;

priority_queue<int> q1;                              // 默认大根堆
priority_queue<int, vector<int>, greater<int>> q2;   // 小根堆（top 为最小值）
struct Node {
    int val, id;
    bool operator<(const Node& o) const { return val < o.val; } // 按 val 大根堆
};
priority_queue<Node> q3;
```

| 操作 | 写法 | 复杂度 |
|---|---|---|
| 插入 / 删堆顶 | `q.push(x)` / `q.pop()` | O(log n) |
| 取堆顶 | `q.top()` | O(1) |
| 判空 / 大小 | `q.empty()` / `q.size()` | O(1) |

**注意**：`priority_queue` 不支持删任意元素、不支持改堆中元素；需要"可删堆"时用双堆懒删除或 `multiset`。

### 2.3 堆排序思想（衔接 408）

建堆 O(n)（从最后一个非叶子向前依次下沉）；每次把堆顶与堆尾交换、堆规模减一并下沉新堆顶，重复 n−1 次得升序序列。总复杂度 O(n log n)，**不稳定**，原地排序。竞赛中不手写堆排序（`sort` 更快），但"取前 k 大""动态最值"离不开堆。

### 2.4 例题

**例题 3（对顶堆求动态中位数）**：依次读入 n 个整数，每读入**奇数**个数时输出当前中位数。`n ≤ 1e5`。

**解析**：维护两个堆——**大根堆 L 存较小一半，小根堆 R 存较大一半**，保持 `|L| = |R|` 或 `|L| = |R| + 1`，则中位数永远是 `L.top()`。每插入一个数：与 `L.top()` 比较决定进哪个堆 → 调整两堆规模平衡 → 奇数时刻输出 `L.top()`。总复杂度 O(n log n)。

```cpp
#include <bits/stdc++.h>
using namespace std;

// 对顶堆：L 为较小一半（大根堆），R 为较大一半（小根堆）
priority_queue<int> L;
priority_queue<int, vector<int>, greater<int>> R;

int main() {
    int n, x;
    scanf("%d", &n);
    for (int i = 1; i <= n; i++) {
        scanf("%d", &x);
        if (L.empty() || x <= L.top()) L.push(x);   // 1. 决定进哪个堆
        else R.push(x);
        // 2. 平衡：保证 |L| == |R| 或 |L| == |R| + 1
        if (L.size() > R.size() + 1) { R.push(L.top()); L.pop(); }
        if (R.size() > L.size())     { L.push(R.top()); R.pop(); }
        if (i & 1) printf("%d\n", L.top());         // 3. 奇数时中位数即 L 顶
    }
    return 0;
}
```

### 2.5 易错点

- 默认是**大根堆**！要最小值忘写 `greater<int>` 是最常见的翻车点；取 `top` 前先判 `empty`。
- 对顶堆平衡条件两个方向都要检查（L 多匀给 R、R 多匀给 L），每次插入后都要重查。

---

## 三、树状数组（BIT）

### 3.1 解决的问题与 lowbit 原理

**解决的问题**：数组频繁**单点修改 + 前缀和查询**。直接前缀和数组查询 O(1) 但修改 O(n)；树状数组（Binary Indexed Tree / Fenwick Tree）让两种操作都是 **O(log n)**，且代码量极小、常数极小。

**lowbit 原理**：`lowbit(x) = x & -x`，取 x 二进制最低位的 1 所代表的值（如 `lowbit(6)=2`）。树状数组 `c[i]` 管理原数组区间 **`(i - lowbit(i), i]`** 的和：

- **修改** `a[x]`：影响 `c[x], c[x+lowbit(x)], …` 一路向上跳；
- **查询** 前缀和 `s[x]`：累加 `c[x], c[x-lowbit(x)], …` 一路向下跳。

示例：`c[8]` 管 `a[1..8]`、`c[6]` 管 `a[5..6]`；查询 `s[7] = c[7] + c[6] + c[4]`（下标 7→6→4→0）。

### 3.2 单点修改 + 前缀查询模板（30 行以内的美感）

```cpp
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;
int n;
int c[MAXN];   // 树状数组：c[i] 管理区间 (i-lowbit(i), i] 的和

int lowbit(int x) { return x & -x; }

void add(int x, int v) {                      // 单点修改：a[x] += v
    for (; x <= n; x += lowbit(x)) c[x] += v;
}

int query(int x) {                            // 前缀查询：a[1]+...+a[x]
    int s = 0;
    for (; x > 0; x -= lowbit(x)) s += c[x];
    return s;
}
// 区间查询 [l, r] 的和 = query(r) - query(l - 1)
```

**整个数据结构核心只有三个函数、十来行**——这就是竞赛中"能用 BIT 绝不用线段树"的原因。

### 3.3 区间修改 + 单点查询（差分思想）

对原数组 a 维护**差分数组** `d[i] = a[i] - a[i-1]` 的树状数组："区间 `[l, r]` 全部加 v" ⟺ `d[l] += v, d[r+1] -= v`；"查询 `a[x]`" ⟺ 求 d 的前缀和。在 3.2 模板基础上只需加一个函数：

```cpp
// c 数组改为维护差分数组 d，add/query 与 3.2 完全相同
void rangeAdd(int l, int r, long long v) {   // 区间修改：[l, r] 全部加 v
    add(l, v);
    add(r + 1, -v);                          // 差分右端点抵消
}
// 单点查询：a[x] 的当前值 = query(x)（差分的前缀和即原值）
```

更进一步的"区间修改 + 区间查询"需维护两棵树状数组，推导较繁，入门阶段直接用线段树更稳。

### 3.4 例题

**例题 4（逆序对统计，含离散化）**：给定 n 个整数（值域 ±1e9），求逆序对个数（i < j 且 a[i] > a[j]）。`n ≤ 5e5`。

**解析**：从左往右扫，BIT 记录已出现值的频次；扫到 a[i] 时，已出现的 i−1 个数中比它大的个数 = `(i-1) − query(rank(a[i]))`，累加即答案。值域太大先**离散化**（排序去重后映射为排名）。复杂度 O(n log n)。

```cpp
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 500005;
int n;
int a[MAXN], b[MAXN];       // a：原数组；b：离散化辅助数组
long long c[MAXN];          // 树状数组（存频次）
long long ans = 0;          // 逆序对数可能爆 int，必须 long long

int lowbit(int x) { return x & -x; }
void add(int x) { for (; x <= n; x += lowbit(x)) c[x] += 1; }
long long query(int x) {
    long long s = 0;
    for (; x > 0; x -= lowbit(x)) s += c[x];
    return s;
}

int main() {
    scanf("%d", &n);
    for (int i = 1; i <= n; i++) {
        scanf("%d", &a[i]);
        b[i] = a[i];
    }
    // 离散化：排序去重，之后用 lower_bound 把原值映射为 1..m 的排名
    sort(b + 1, b + n + 1);
    int m = unique(b + 1, b + n + 1) - b - 1;
    for (int i = 1; i <= n; i++) {
        int r = lower_bound(b + 1, b + m + 1, a[i]) - b;  // a[i] 的排名
        ans += (i - 1) - query(r);   // 已出现个数 − ≤a[i]的个数 = 比它大的个数
        add(r);                      // 记录 a[i] 出现一次
    }
    printf("%lld\n", ans);
    return 0;
}
```

### 3.5 树状数组 vs 前缀和

| 项目 | 前缀和数组 | 树状数组 |
|---|---|---|
| 单点修改 | **O(n)**（后面全要重算） | **O(log n)** |
| 前缀查询 | O(1) | O(log n) |
| 适用 | 静态数组（只查不改） | 动态数组（边改边查） |

### 3.6 易错点

- **下标必须从 1 开始**！`lowbit(0) = 0`，x 为 0 时 `x += lowbit(x)` 是死循环。
- 差分法 `add(r + 1, -v)` 的 r+1 可达 n+1，数组开 `n + 2`；逆序对计数必须开 **long long**。

---

## 四、线段树

### 4.1 解决的问题与懒惰标记原理

**解决的问题**：**区间修改 + 区间查询**——如"区间 [l, r] 全部加 v""求 [l, r] 的和/最值/gcd"。树状数组只能处理"前缀型"信息，线段树（Segment Tree）能维护**任意可合并的区间信息**，修改与查询均 **O(log n)**。

**核心思想**：

- 把区间 `[1, n]` 建成二叉树：根管 `[1, n]`，左右儿子各管一半，叶子管单点；节点用堆式编号：**左儿子 `p*2`，右儿子 `p*2+1`**。
- 每个节点存区间汇总信息（如区间和），由两个儿子合并而来（`pushup`）。
- **懒惰标记（lazy propagation）**：区间修改时若当前节点被**完全覆盖**，直接整体更新该节点并把增量记在 `lazy` 上、**不再向下递归**；以后需要访问子区间时（`pushdown`）再把标记摊给儿子。一句话：lazy = "账我先记着，你要往下查时我再分给两个孩子"。

### 4.2 操作与复杂度

| 操作 | 复杂度 | 说明 |
|---|---|---|
| 建树 build | O(n) | 共约 2n 个节点 |
| 区间修改 modify | O(log n) | lazy 保证完全覆盖即停 |
| 区间查询 query | O(log n) | 最多访问 4·log n 个节点 |
| 空间 | **O(4n)** | 堆式编号最坏需 4 倍空间 |

### 4.3 完整模板与例题

**例题 5（区间加、区间求和，洛谷 P3372 风格）**：已知数列 a[1..n]，执行 m 个操作：① `1 x y k`：把 [x, y] 每个数加 k；② `2 x y`：输出 [x, y] 的和。`n, m ≤ 1e5`。

**解析**：标准"区间修改 + 区间查询"，用带懒惰标记的线段树。模板即完整代码：

```cpp
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int n, m;
long long a[MAXN];
long long sum[MAXN * 4];   // sum[p]：节点 p 管辖区间的和
long long lazy[MAXN * 4];  // lazy[p]：节点 p 待下传的区间加标记

void build(int p, int l, int r) {                // 建树：p 管辖 [l, r]
    if (l == r) { sum[p] = a[l]; return; }       // 叶子：单点值
    int mid = (l + r) / 2;
    build(p * 2, l, mid);                        // 左子树 [l, mid]
    build(p * 2 + 1, mid + 1, r);                // 右子树 [mid+1, r]
    sum[p] = sum[p * 2] + sum[p * 2 + 1];        // pushup：合并子信息
}

void pushdown(int p, int l, int r) {             // 下传标记：摊给两个儿子
    if (lazy[p] == 0) return;
    int mid = (l + r) / 2;
    sum[p * 2]     += lazy[p] * (mid - l + 1);   // 左儿子整段加 lazy[p]
    sum[p * 2 + 1] += lazy[p] * (r - mid);       // 右儿子整段加 lazy[p]
    lazy[p * 2]     += lazy[p];                  // 标记传给左儿子
    lazy[p * 2 + 1] += lazy[p];                  // 标记传给右儿子
    lazy[p] = 0;                                 // 清空自身标记
}

void modify(int p, int l, int r, int ql, int qr, long long v) {  // [ql,qr] 加 v
    if (ql <= l && r <= qr) {                    // 完全覆盖：整体更新 + 打标记
        sum[p] += v * (r - l + 1);
        lazy[p] += v;
        return;
    }
    pushdown(p, l, r);                           // 要往下走，先下传标记
    int mid = (l + r) / 2;
    if (ql <= mid) modify(p * 2, l, mid, ql, qr, v);
    if (qr > mid)  modify(p * 2 + 1, mid + 1, r, ql, qr, v);
    sum[p] = sum[p * 2] + sum[p * 2 + 1];        // pushup
}

long long query(int p, int l, int r, int ql, int qr) {           // 求 [ql,qr] 和
    if (ql <= l && r <= qr) return sum[p];       // 完全覆盖：直接取
    pushdown(p, l, r);                           // 要往下走，先下传标记
    int mid = (l + r) / 2;
    long long res = 0;
    if (ql <= mid) res += query(p * 2, l, mid, ql, qr);
    if (qr > mid)  res += query(p * 2 + 1, mid + 1, r, ql, qr);
    return res;
}

int main() {
    scanf("%d%d", &n, &m);
    for (int i = 1; i <= n; i++) scanf("%lld", &a[i]);
    build(1, 1, n);                              // 根节点 1 管 [1, n]
    while (m--) {
        int op, x, y;
        scanf("%d%d%d", &op, &x, &y);
        if (op == 1) {
            long long k;
            scanf("%lld", &k);
            modify(1, 1, n, x, y, k);            // [x, y] += k
        } else printf("%lld\n", query(1, 1, n, x, y));
    }
    return 0;
}
```

**代码结构记忆法**：`build / pushdown / modify / query` 四个函数；modify 与 query 骨架相同（覆盖即返回 → pushdown → 递归左右 → 汇总），只是汇总方式不同。

### 4.4 线段树 vs 树状数组

| 项目 | 树状数组 | 线段树 |
|---|---|---|
| 能维护的信息 | 仅"可差分"信息（和、异或和） | **任意可合并信息**（和、最值、gcd……） |
| 区间修改 + 区间查询 | 需双树状数组，推导繁 | 懒惰标记直接支持 |
| 单次操作常数 | 极小（简单循环） | 较大（递归 + 多分支） |
| 代码量 / 空间 | ~10 行 / n | ~70 行 / **4n** |

**经验法则**：只涉及"单点改 + 前缀查"或差分后能转前缀的用 BIT，其余一律线段树。

### 4.5 易错点

- 数组开 **`4 * MAXN`**，开 2 倍会 RE；左儿子 `p*2`、右儿子 `p*2+1`。
- 递归向下**之前必须先 pushdown**（modify 和 query 都是），pushdown 后自身 `lazy` 清零。
- 完全覆盖时 `sum[p] += v * (r - l + 1)` 别忘乘区间长度；递归边界是 `ql <= mid` / `qr > mid`。

---

## 五、单调栈

### 5.1 解决的问题与核心思想

**解决的问题**：对每个元素，找它左侧/右侧**第一个**比它大（或小）的元素。暴力 O(n²)，单调栈 O(n)。典型题：下一个更大元素、柱状图最大矩形、接雨水。

**核心思想**：维护一个值单调的栈，新元素入栈前把栈顶所有"不可能再是答案"的元素弹出。每个元素**恰好入栈一次、出栈一次**，总复杂度 O(n)。

### 5.2 例题

**例题 6（下一个更大元素）**：给定数组 a[1..n]，对每个 i 求右侧第一个比 a[i] 大的元素下标（不存在记 0）。

**解析**：**从右往左**扫，栈内值单调不减；扫到 a[i] 时弹出所有 ≤ a[i] 的栈顶（它们被 a[i] 挡住，不可能再是别人的答案），剩下的栈顶即答案。

```cpp
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int a[MAXN], nxt[MAXN];   // nxt[i]：i 右侧第一个比 a[i] 大的元素下标

int main() {
    int n;
    scanf("%d", &n);
    for (int i = 1; i <= n; i++) scanf("%d", &a[i]);
    stack<int> st;                       // 存下标，值从栈底到栈顶单调不减
    for (int i = n; i >= 1; i--) {       // 求"右侧第一个"：从右往左扫
        while (!st.empty() && a[st.top()] <= a[i]) st.pop();
        nxt[i] = st.empty() ? 0 : st.top();
        st.push(i);
    }
    for (int i = 1; i <= n; i++) printf("%d ", nxt[i]);
    return 0;
}
```

**例题 7（柱状图中最大的矩形，LeetCode 84 风格）**：n 个相邻柱子，高度 h[1..n]，宽度均为 1，求能勾勒出的最大矩形面积。

**思路图解**：以柱子 i 为矩形高度时，矩形能向左右扩展到**第一个比 h[i] 矮**的位置为止：

```text
h = [2, 1, 5, 6, 2, 3]
          ┌──┬──┐
          │5 │6 │        以 h[3]=5 为高：向左扩到 L[3]=2（h[2]=1<5 停下）
   ┌──┬──┬┤  │  ├──┬──┐  向右扩到 R[3]=5（h[5]=2<5 停下）
   │2 │1 ││  │  │2 │3 │  面积 = 5 × (R[3] − L[3] − 1) = 5 × 2 = 10
   └──┴──┴┴──┴──┴──┴──┘
```

**解析**：对每根柱子 i 用单调栈求 `L[i]`、`R[i]`（左右第一个更矮的位置），贡献面积 `h[i] * (R[i] - L[i] - 1)`，取最大值。两遍单调栈，总 O(n)。

```cpp
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int h[MAXN];
int L[MAXN], R[MAXN];   // L[i]/R[i]：i 左右两侧第一个比 h[i] 矮的位置

int main() {
    int n;
    scanf("%d", &n);
    for (int i = 1; i <= n; i++) scanf("%d", &h[i]);
    stack<int> st;
    for (int i = 1; i <= n; i++) {            // 求 L[i]：左侧第一个更矮的
        while (!st.empty() && h[st.top()] >= h[i]) st.pop();
        L[i] = st.empty() ? 0 : st.top();     // 0 是虚拟边界
        st.push(i);
    }
    while (!st.empty()) st.pop();             // 清空栈复用
    for (int i = n; i >= 1; i--) {            // 求 R[i]：右侧第一个更矮的
        while (!st.empty() && h[st.top()] >= h[i]) st.pop();
        R[i] = st.empty() ? n + 1 : st.top(); // n+1 是虚拟边界
        st.push(i);
    }
    long long ans = 0;
    for (int i = 1; i <= n; i++)
        ans = max(ans, (long long)h[i] * (R[i] - L[i] - 1));
    printf("%lld\n", ans);
    return 0;
}
```

### 5.3 易错点

- 方向别搞反：求**右侧**第一个更大 → **从右往左**扫；求左侧 → 从左往右。
- 栈里存**下标**不存值（值可由下标取，下标还能算宽度）；找大弹 `<=`、找小弹 `>=`。

---

## 六、单调队列

### 6.1 解决的问题与核心思想

**解决的问题**：**滑动窗口内的最值**——窗口右移一格，均摊 O(1) 得到当前窗口最大/最小值；也用于单调队列优化 DP。

**核心思想**：双端队列 `deque` 维护窗口内"可能成为最大值"的元素下标，对应值**单调递减**：新元素入队前弹出队尾所有 ≤ 它的元素（被压制者永远不可能是最大值）；队首下标滑出窗口即弹出；队首即当前窗口最大值。每个元素进出各一次，总 O(n)。

### 6.2 例题

**例题 8（滑动窗口最大值）**：数组 a[1..n]，窗口大小 k，输出每个窗口 `a[i-k+1..i]` 的最大值。`n ≤ 1e6`。

**解析**：按下文"删过期 → 维护单调 → 入队 → 取队首"四步走，均摊 O(n)。

```cpp
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
int a[MAXN];

int main() {
    int n, k;
    scanf("%d%d", &n, &k);
    for (int i = 1; i <= n; i++) scanf("%d", &a[i]);
    deque<int> dq;   // 存下标，对应值单调递减
    for (int i = 1; i <= n; i++) {
        // 1. 队首过期：下标滑出窗口 [i-k+1, i]
        while (!dq.empty() && dq.front() <= i - k) dq.pop_front();
        // 2. 维护单调性：队尾比 a[i] 小的永远不可能再是最大值
        while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
        dq.push_back(i);
        // 3. 窗口形成后，队首即最大值
        if (i >= k) printf("%d ", a[dq.front()]);
    }
    return 0;
}
```

### 6.3 单调栈 vs 单调队列

| 项目 | 单调栈 | 单调队列 |
|---|---|---|
| 解决问题 | 每个元素**左/右侧第一个**更大/更小 | **滑动窗口**内最值 |
| 数据结构 | 栈（一端操作） | 双端队列（两端操作） |
| 过期处理 | 无（弹出即永久） | **队首按下标过期** |
| 扫描方向 | 与所求方向有关 | 固定从左到右滑窗 |

### 6.4 易错点

- 顺序固定：**先删过期队首 → 再弹队尾维护单调性 → 入队 → 取队首当答案**，次序错了边界数据必错。
- 队首过期判断用**下标**（`dq.front() <= i - k`）不是用值；队列存下标，比较时写 `a[dq.back()]`。

---

## 七、稀疏表 ST

### 7.1 RMQ 与倍增原理

**解决的问题**：**静态数组的区间最值查询（RMQ）**——数组不改，但要回答很多次"区间 [l, r] 的最值"。线段树每次 O(log n)，稀疏表（Sparse Table）**预处理 O(n log n)、查询 O(1)**。

**倍增原理**：`f[i][j]` 表示**从 i 开始、长度为 2^j 的区间**的最大值，转移为两个半段拼接：`f[i][j] = max(f[i][j-1], f[i + 2^(j-1)][j-1])`。

查询 `[l, r]`：令 `k = ⌊log2(r-l+1)⌋`，取 `max(f[l][k], f[r-2^k+1][k])`。两段**可能有重叠，但对 max/min 这类幂等运算无影响**（这也是 ST 表不能做区间和的原因）。

### 7.2 例题

**例题 9（RMQ 模板题）**：静态数组 a[1..n]，m 次询问 [l, r] 最大值。`n ≤ 1e5, m ≤ 2e5`。

**解析**：预处理 log 表与倍增数组 f，之后每次查询两段取 max，O(1)。

```cpp
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 100005;
int n, m;
int a[MAXN];
int f[MAXN][18];   // f[i][j]：从 i 开始长 2^j 的区间最大值（2^17 > 1e5）
int lg[MAXN];      // lg[x] = floor(log2(x))

int main() {
    scanf("%d%d", &n, &m);
    for (int i = 1; i <= n; i++) {
        scanf("%d", &a[i]);
        f[i][0] = a[i];                            // 长度为 1 的区间
    }
    for (int i = 2; i <= n; i++) lg[i] = lg[i / 2] + 1;   // 预处理 log 表
    for (int j = 1; (1 << j) <= n; j++)                   // 倍增预处理
        for (int i = 1; i + (1 << j) - 1 <= n; i++)
            f[i][j] = max(f[i][j - 1], f[i + (1 << (j - 1))][j - 1]);
    while (m--) {                                  // O(1) 查询
        int l, r;
        scanf("%d%d", &l, &r);
        int k = lg[r - l + 1];
        printf("%d\n", max(f[l][k], f[r - (1 << k) + 1][k]));
    }
    return 0;
}
```

### 7.3 易错点

- **只适用于静态数据**：一旦有修改，预处理全部作废（不如线段树）。
- 第二维开 `⌊log2(n)⌋ + 1`（n=1e5 时至少 17）；两段重叠只对 max/min/gcd 等幂等运算成立。

---

## 八、字符串数据结构预告：Trie 与 KMP

本节只做入门预告：给出模板与使用方式，原理深挖放在字符串专题。

### 8.1 字典树 Trie

**解决的问题**：大量字符串的**快速插入与查询**（查某串是否出现过、出现几次、有无某前缀的串）。核心思想：公共前缀合并成一条从根出发的路径，插入/查询都是 O(串长）。

**例题 10（单词计数）**：n 个单词插入 Trie，q 次询问某单词出现次数。

**解析**：沿字符边走，没边就新建节点，结尾打 `cnt` 标记；查询走到底返回 `cnt`。

```cpp
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;   // 节点总数上限 = 所有字符串长度之和 + 1
int tr[MAXN][26];           // tr[p][c]：节点 p 经字符 c 到达的子节点编号
int cnt[MAXN];              // cnt[p]：以节点 p 结尾的单词个数
int idx = 0;                // 已分配的节点数；0 号节点是根

void insert(char s[]) {          // 插入一个字符串
    int p = 0;
    for (int i = 0; s[i]; i++) {
        int c = s[i] - 'a';
        if (!tr[p][c]) tr[p][c] = ++idx;   // 没有这条边就新建节点
        p = tr[p][c];
    }
    cnt[p]++;                    // 在单词结尾打标记
}

int query(char s[]) {            // 返回单词 s 的出现次数（0 表示不存在）
    int p = 0;
    for (int i = 0; s[i]; i++) {
        int c = s[i] - 'a';
        if (!tr[p][c]) return 0;
        p = tr[p][c];
    }
    return cnt[p];
}

int main() {
    int n, q;
    char s[105];
    scanf("%d", &n);
    while (n--) { scanf("%s", s); insert(s); }
    scanf("%d", &q);
    while (q--) {
        scanf("%s", s);
        printf("%d\n", query(s));
    }
    return 0;
}
```

### 8.2 KMP 的 next 数组（概念预告）

**解决的问题**：在文本串 s 中快速找模式串 p 的所有出现位置。暴力 O(nm)，KMP 利用 `next` 数组让匹配失败时不回退文本指针，复杂度 **O(n + m)**。

`next[i]` 定义：`p[1..i]` 的"最长的、既是前缀又是后缀的真子串"的长度。失配时模式串指针跳到 `next[j]` 继续，相当于模式串整体右移、已匹配的公共前后缀不浪费。

**例题 11（字符串匹配）**：给定 s 和 p，输出 p 在 s 中的所有出现位置。

**解析**：先 `getNext` 预处理模式串，再一遍扫描文本串；失配按 next 回退。递推证明留待字符串专题，入门先做到模板会默写。

```cpp
#include <bits/stdc++.h>
using namespace std;

const int MAXN = 1000005;
int nxt[MAXN];

void getNext(char p[], int m) {              // 求模式串 p（下标 1..m）的 next
    nxt[1] = 0;
    for (int i = 2, j = 0; i <= m; i++) {
        while (j && p[i] != p[j + 1]) j = nxt[j];  // 失配：按 next 回退
        if (p[i] == p[j + 1]) j++;
        nxt[i] = j;
    }
}

void kmp(char s[], int n, char p[], int m) { // 输出 p 在 s 中所有起点（1-based）
    for (int i = 1, j = 0; i <= n; i++) {
        while (j && s[i] != p[j + 1]) j = nxt[j];
        if (s[i] == p[j + 1]) j++;
        if (j == m) {                  // 完整匹配到一次
            printf("%d ", i - m + 1);
            j = nxt[j];                // 回退继续找下一个
        }
    }
}
```

---

## 九、各数据结构适用场景大对比

| 问题类型 | 首选结构 | 单次复杂度 | 备注 |
|---|---|---|---|
| 动态分组、判连通 | 并查集 | 均摊 O(α(n)) | 不支持删边/拆分 |
| 动态取最值（插入+删最值） | 堆（priority_queue） | O(log n) | 不支持删任意元素 |
| 单点修改 + 前缀和查询 | 树状数组 | O(log n) | 代码最短，下标从 1 |
| 区间修改 + 区间查询 | 线段树（lazy） | O(log n) | 万能但代码长、开 4 倍 |
| 静态数组区间最值 | 稀疏表 ST | **O(1)** | 不支持修改 |
| 下一个更大/小元素 | 单调栈 | 均摊 O(1) | 每个元素进出栈各一次 |
| 滑动窗口最值 | 单调队列 | 均摊 O(1) | deque 双端操作 |
| 多串存在性/计数查询 | Trie | O(串长) | 空间换时间 |
| 单模式串匹配 | KMP | O(n + m) | next 数组下标从 1 |
| 静态数组前缀和 | 前缀和数组 | O(1) | 不能修改 |

**口诀**：能 BIT 不线段树，能 ST 不线段树，能单调栈/队列不任何树形结构——竞赛里代码越短越不容易错。

---

## 十、本章易错点汇总

1. **并查集**：`merge` 前必须先 `find` 根再合并；`find` 必须路径压缩；统计连通块用 `find(i) == i` 而不是 `fa[i] == i`。
2. **并查集**：只做按秩合并不做路径压缩，复杂度退化为 O(log n)，且递归 find 深度大可能爆栈——两个优化一起写。
3. **堆**：`priority_queue` 默认**大根堆**，要最小值必须写 `priority_queue<int, vector<int>, greater<int>>`；取 `top` 前判空。
4. **对顶堆**：平衡条件两个方向都要检查（L 多则匀给 R，R 多则匀给 L），每次插入后都要重查。
5. **树状数组**：**下标必须从 1 开始**，`lowbit(0) = 0` 会让 `x += lowbit(x)` 变成死循环。
6. **树状数组**：差分法 `add(r + 1, -v)` 的 r+1 可能达到 n+1，数组开 `n + 2`；逆序对计数必须开 **long long**。
7. **线段树**：数组开 **4 倍**空间；堆式编号左儿子 `p*2`、右儿子 `p*2+1`，开成 2 倍会 RE。
8. **线段树**：`modify` 和 `query` 递归向下**之前必须先 `pushdown`**；`pushdown` 后记得把自身 `lazy` 清零。
9. **线段树**：完全覆盖时 `sum[p] += v * (r - l + 1)` 别忘乘区间长度；递归边界判断是 `ql <= mid` / `qr > mid`，写错会漏查。
10. **单调栈**：求"右侧第一个更大"要**从右往左**扫；栈存下标不存值；找大弹 `<=`、找小弹 `>=`。
11. **单调队列**：操作顺序固定——**先删过期队首 → 再弹队尾维护单调性 → 入队 → 取队首当答案**，顺序写反窗口边界必错。
12. **ST 表**：只支持静态数据；查询两段 `f[l][k]`、`f[r-2^k+1][k]` 允许重叠，仅对 max/min/gcd 等幂等运算成立，**不能用来求区间和**。
13. **Trie**：节点数上限按"所有字符串总长 + 1"开，不是按串数开；`insert` 结尾必须在最后一个节点打 `cnt` 标记，`query` 返回的是 `cnt[p]` 而不是"是否走到底"。
14. **KMP**：next 数组与字符串统一从**下标 1** 开始；失配回退是 `j = nxt[j]`，循环条件 `while (j && ...)` 的 `j &&` 防止 j=0 时数组越界。
15. **通用**：所有下标从 1 的模板（BIT/线段树/KMP）读入时数组也要从 1 存；任何涉及 n² 量级计数（逆序对、矩形面积）先想清楚要不要 `long long`。

---

## 附：模板复杂度速查表

| 数据结构 | 预处理 | 修改 | 查询 | 空间 | 代码量 |
|---|---|---|---|---|---|
| 并查集 | O(n) | O(α(n)) | O(α(n)) | O(n) | ~15 行 |
| 堆 / priority_queue | O(n) | O(log n) | O(1) 取顶 | O(n) | STL |
| 树状数组 | O(n log n) | O(log n) | O(log n) | O(n) | ~10 行 |
| 线段树（lazy） | O(n) | O(log n) | O(log n) | O(4n) | ~70 行 |
| 单调栈 | — | 均摊 O(1) | 均摊 O(1) | O(n) | ~10 行 |
| 单调队列 | — | 均摊 O(1) | 均摊 O(1) | O(k) | ~10 行 |
| 稀疏表 ST | O(n log n) | 不支持 | **O(1)** | O(n log n) | ~15 行 |
| Trie | — | O(串长) | O(串长) | O(总长×字符集) | ~20 行 |
| KMP | O(m) | — | O(n + m) | O(m) | ~15 行 |

---

## 附:可运行演示

> 下列程序均在交付时真实编译运行过(g++/clang, `-std=c++17 -O2 -Wall` 零警告),输出为**实际运行结果**而非手写;源文件存于本目录 [演示/](演示/) 下,可直接复制运行。竞赛场上可统一改用 `#include <bits/stdc++.h>`(GCC 提供)。


### 演示 1:并查集(路径压缩 + 按大小合并)([演示/01-并查集.cpp](演示/01-并查集.cpp))

**演示点**:find 路径压缩、unite 小树挂大树与无效合并跳过、每次合并的过程输出、最终代表元与连通分量计数。

```cpp
// 演示 1:并查集(路径压缩 + 按大小合并)—— 打印合并与压缩过程
// 编译:g++ -std=c++17 -O2 01-并查集.cpp -o demo && ./demo
#include <iostream>
#include <vector>
using namespace std;

vector<int> fa, siz;

int find(int x) {
    if (fa[x] == x) return x;
    return fa[x] = find(fa[x]);          // 路径压缩:沿途结点直接挂到根
}

bool unite(int a, int b) {
    int ra = find(a), rb = find(b);
    if (ra == rb) {
        cout << "  Union(" << a << "," << b << "):已在同一集合,跳过\n";
        return false;
    }
    if (siz[ra] < siz[rb]) swap(ra, rb);  // 按大小合并:小树挂大树
    fa[rb] = ra;
    siz[ra] += siz[rb];
    cout << "  Union(" << a << "," << b << "):根 " << rb << " 挂到根 " << ra
         << ",新集合大小 " << siz[ra] << "\n";
    return true;
}

int main() {
    int n = 8;
    fa.resize(n + 1);
    siz.assign(n + 1, 1);
    for (int i = 1; i <= n; i++) fa[i] = i;

    vector<pair<int, int>> ops = {{1, 2}, {3, 4}, {2, 4}, {5, 6}, {1, 4}, {7, 8}, {1, 7}, {3, 6}};
    cout << "依次合并:\n";
    for (auto [a, b] : ops) unite(a, b);

    cout << "\n最终每个元素所在集合的代表元:\n";
    for (int i = 1; i <= n; i++) cout << i << " → " << find(i) << "\n";
    int cnt = 0;
    for (int i = 1; i <= n; i++) cnt += (find(i) == i);
    cout << "连通分量(集合)个数:" << cnt << "\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/01-并查集.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
依次合并:
  Union(1,2):根 2 挂到根 1,新集合大小 2
  Union(3,4):根 4 挂到根 3,新集合大小 2
  Union(2,4):根 3 挂到根 1,新集合大小 4
  Union(5,6):根 6 挂到根 5,新集合大小 2
  Union(1,4):已在同一集合,跳过
  Union(7,8):根 8 挂到根 7,新集合大小 2
  Union(1,7):根 7 挂到根 1,新集合大小 6
  Union(3,6):根 5 挂到根 1,新集合大小 8

最终每个元素所在集合的代表元:
1 → 1
2 → 1
3 → 1
4 → 1
5 → 1
6 → 1
7 → 1
8 → 1
连通分量(集合)个数:1
```


### 演示 2:树状数组单点加与区间和([演示/02-树状数组.cpp](演示/02-树状数组.cpp))

**演示点**:lowbit 原理可视化(打印 add 时被更新的下标)、前缀和查询、与暴力双重循环对全部区间验证一致。

```cpp
// 演示 2:树状数组 —— 单点加 + 区间和,与暴力对照验证
// 编译:g++ -std=c++17 -O2 02-树状数组.cpp -o demo && ./demo
#include <iostream>
#include <vector>
#include <cstring>
using namespace std;

struct BIT {
    int n;
    vector<long long> t;
    BIT(int n) : n(n), t(n + 1, 0) {}
    int lowbit(int x) { return x & (-x); }
    void add(int i, long long v) {           // 单点加
        for (; i <= n; i += lowbit(i)) t[i] += v;
    }
    long long ask(int i) {                   // 前缀和 [1..i]
        long long s = 0;
        for (; i > 0; i -= lowbit(i)) s += t[i];
        return s;
    }
    long long range(int l, int r) { return ask(r) - ask(l - 1); }
};

int main() {
    vector<int> a = {0, 5, 2, 7, 1, 9, 4};   // 下标从 1 开始,a[0] 不用
    int n = (int)a.size() - 1;
    BIT bit(n);
    cout << "建树状数组(逐个单点加):\n";
    for (int i = 1; i <= n; i++) {
        bit.add(i, a[i]);
        cout << "  add(" << i << "," << a[i] << ")  树内被更新的下标:";
        for (int j = i; j <= n; j += bit.lowbit(j)) cout << j << " ";
        cout << "\n";
    }
    cout << "区间 [2,5] 的和:树状数组 = " << bit.range(2, 5);
    long long brute = 0;
    for (int i = 2; i <= 5; i++) brute += a[i];
    cout << ",暴力 = " << brute << " ✓\n";

    cout << "执行 add(3, 10) 后:\n";
    bit.add(3, 10);
    for (int l = 1; l <= n; l++)
        for (int r = l; r <= n; r++) {
            long long s1 = bit.range(l, r), s2 = 0;
            for (int i = l; i <= r; i++) s2 += a[i] + (i == 3 ? 10 : 0);
            if (s1 != s2) { cout << "验证失败 [" << l << "," << r << "]\n"; return 1; }
        }
    cout << "  全部 " << n * (n + 1) / 2 << " 个区间的区间和与暴力一致 ✓\n";
    cout << "区间 [2,6] 的和 = " << bit.range(2, 6) << "\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/02-树状数组.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
建树状数组(逐个单点加):
  add(1,5)  树内被更新的下标:1 2 4 
  add(2,2)  树内被更新的下标:2 4 
  add(3,7)  树内被更新的下标:3 4 
  add(4,1)  树内被更新的下标:4 
  add(5,9)  树内被更新的下标:5 6 
  add(6,4)  树内被更新的下标:6 
区间 [2,5] 的和:树状数组 = 19,暴力 = 19 ✓
执行 add(3, 10) 后:
  全部 21 个区间的区间和与暴力一致 ✓
区间 [2,6] 的和 = 33
```


### 演示 3:单调队列滑动窗口最大值([演示/03-单调队列滑动窗口.cpp](演示/03-单调队列滑动窗口.cpp))

**演示点**:队头出界弹出、队尾劣值弹出、队列内下标单调递减,逐步打印窗口与队列状态,O(n) 结论。

```cpp
// 演示 3:单调队列 —— 滑动窗口最大值,打印每一步窗口与队列状态
// 编译:g++ -std=c++17 -O2 03-单调队列滑动窗口.cpp -o demo && ./demo
#include <iostream>
#include <vector>
#include <deque>
using namespace std;

int main() {
    vector<int> a = {4, 3, 5, 4, 3, 3, 6, 7};
    int k = 3, n = a.size();
    deque<int> dq;                            // 存下标,队列内值单调递减(求最大值)
    cout << "数组:";
    for (int x : a) cout << x << " ";
    cout << "\n窗口大小 k = " << k << "\n\n";

    for (int i = 0; i < n; i++) {
        /* 1. 队头出界(下标 <= i-k)则弹出 */
        if (!dq.empty() && dq.front() <= i - k) dq.pop_front();
        /* 2. 队尾比当前元素小或等 → 永远当不了最大值,弹出 */
        while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
        dq.push_back(i);
        /* 3. 窗口形成后输出 */
        if (i >= k - 1) {
            cout << "窗口 [" << a[i - k + 1];
            for (int j = i - k + 2; j <= i; j++) cout << "," << a[j];
            cout << "] 最大值 = " << a[dq.front()]
                 << "(队内下标:";
            for (int j : dq) cout << j << " ";
            cout << ")\n";
        }
    }
    cout << "\n每个元素最多进出队一次,总时间 O(n)。\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/03-单调队列滑动窗口.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
数组:4 3 5 4 3 3 6 7 
窗口大小 k = 3

窗口 [4,3,5] 最大值 = 5(队内下标:2 )
窗口 [3,5,4] 最大值 = 5(队内下标:2 3 )
窗口 [5,4,3] 最大值 = 5(队内下标:2 3 4 )
窗口 [4,3,3] 最大值 = 4(队内下标:3 5 )
窗口 [3,3,6] 最大值 = 6(队内下标:6 )
窗口 [3,6,7] 最大值 = 7(队内下标:7 )

每个元素最多进出队一次,总时间 O(n)。
```
