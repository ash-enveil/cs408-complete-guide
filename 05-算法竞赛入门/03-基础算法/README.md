# 03-基础算法

> 算法竞赛入门模块的核心大章。本章覆盖枚举/模拟、排序、二分、双指针/滑动窗口、贪心、递归与分治、DFS、BFS、动态规划、前缀和与差分全部基础范式，是 CSP-J/S、蓝桥杯、ICPC 省赛等入门级竞赛的高频考点；同时与 408 数据结构模块形成完整闭环。本章代码采用 C++ 风格（`#include <bits/stdc++.h>` + `using namespace std;`），可直接编译运行。

- [x] 章节主体完成（思想 + 适用特征 + 完整 C++ 代码 + 复杂度分析 + 例题）
- [ ] 习题：`习题-基础算法.md`（目标 300 道分章节精选）
- [ ] 整理错题

## 目录

1. [枚举与模拟](#一枚举与模拟)
2. [排序](#二排序)
3. [二分查找与二分答案](#三二分查找与二分答案)
4. [双指针与滑动窗口](#四双指针与滑动窗口)
5. [贪心](#五贪心)
6. [递归与分治](#六递归与分治)
7. [深度优先搜索 DFS](#七深度优先搜索-dfs)
8. [广度优先搜索 BFS](#八广度优先搜索-bfs)
9. [动态规划入门](#九动态规划入门)
10. [前缀和与差分](#十前缀和与差分)
11. [本章易错点汇总](#十一本章易错点汇总)

---

## 一、枚举与模拟

枚举与模拟是竞赛中"无算法胜有算法"的基本功：题目没有套路化的策略，但只要把所有可能情况枚举到位、把题目描述的流程一步步模拟清楚，就能拿到分。

### 1.1 枚举的思想与剪枝意识

**思想**：在不遗漏的前提下，把所有可能解全部列举出来，逐一验证。复杂度通常较高，但对小数据范围（n ≤ 20、状态数 ≤ 1e6）非常实用。**剪枝意识**：枚举过程中一旦发现部分解已不满足约束或不可能改进最优值，立即停止该分支展开。

| 剪枝类型 | 含义 | 示例 |
|---|---|---|
| 可行性剪枝 | 当前部分解已违反约束 | 选了超过 k 个元素就停止 |
| 最优性剪枝 | 当前解不会比已知最优更好 | 子集和已超过目标和就停 |
| 顺序剪枝 | 按特定顺序枚举避免重复 | 升序枚举保证 a<b<c |

**例题 1（完全平方数判定）**：判断正整数 n（n ≤ 1e9）是否是完全平方数。

**解析**：直接枚举 i = 1, 2, …，直到 i*i > n。i 接近 √1e9 ≈ 31623 时 i*i 约 1e9 仍在 int 范围，但保险起见用 `long long`。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    long long n;
    cin >> n;
    bool ok = false;
    for (long long i = 1; i * i <= n; i++)   // i 用 long long 防溢出
        if (i * i == n) { ok = true; break; }
    cout << (ok ? "Yes" : "No") << endl;
    return 0;
}
```

**复杂度**：O(√n)；**易错**：循环变量必须与 n 同类型，否则 i*i 可能溢出。

### 1.2 模拟题读题要点与例题

模拟题难点不在算法，而在**精确还原题目描述**。读题四步：①逐句翻译，每句对应一步操作；②画状态图/流程图；③自造边界用例（最小、最大、空、单元素）；④确认 1-indexed/0-indexed、端点是否包含、是否有 0。

**例题 2（蛇形矩阵）**：给定正整数 n（1 ≤ n ≤ 100），输出 n×n 蛇形矩阵。从左上角 (1,1) 开始，第一行从左到右填 1…n，第二行从右到左填 n+1…2n，依次往复。样例（n=3）：`1 2 3 / 6 5 4 / 7 8 9`。

**解析**：维护"方向"变量 `dir`：0=右，1=左。每到行末翻转方向并换行。

```cpp
#include <bits/stdc++.h>
using namespace std;
int a[105][105];
int main() {
    int n; cin >> n;
    int cnt = 1, row = 1, dir = 0;   // 0=向右，1=向左
    while (cnt <= n * n) {
        if (dir == 0)
            for (int j = 1; j <= n; j++) a[row][j] = cnt++;
        else
            for (int j = n; j >= 1; j--) a[row][j] = cnt++;
        row++; dir ^= 1;             // 方向翻转
    }
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= n; j++)
            cout << a[i][j] << " \n"[j == n];
    return 0;
}
```

**复杂度**：O(n²)；**变式**：螺旋矩阵（顺时针绕圈）、回形矩阵、Z 字形填数。

---

## 二、排序

### 2.1 `sort` 与自定义比较函数

C++ STL 的 `sort` 底层是 IntroSort（快排 + 堆排 + 插排混合），平均与最坏均为 `O(n log n)`。原型：`sort(首指针, 尾后指针 [, 比较函数])`，默认升序。

| 比较函数形式 | 适用 | 示例 |
|---|---|---|
| `less<T>()` | 内置类型升序（默认） | `sort(a, a+n)` |
| `greater<T>()` | 内置类型降序 | `sort(a, a+n, greater<int>())` |
| 自定义函数指针 | 多关键字、复杂规则 | `sort(a, a+n, cmp)` |
| Lambda | 简单规则 | `sort(a, a+n, [](auto x,auto y){return x>y;})` |

```cpp
#include <bits/stdc++.h>
using namespace std;
struct Student { string name; int chinese, math, english; };

// 多关键字比较：语文降序 → 数学降序 → 英语降序 → 姓名升序
bool cmp(const Student &a, const Student &b) {
    if (a.chinese  != b.chinese)  return a.chinese  > b.chinese;
    if (a.math     != b.math)     return a.math     > b.math;
    if (a.english  != b.english)  return a.english  > b.english;
    return a.name < b.name;
}

int main() {
    Student s[105]; int n; cin >> n;
    for (int i = 0; i < n; i++)
        cin >> s[i].name >> s[i].chinese >> s[i].math >> s[i].english;
    sort(s, s + n, cmp);
    for (int i = 0; i < n; i++)
        cout << s[i].name << " " << s[i].chinese << " "
             << s[i].math << " " << s[i].english << endl;
    return 0;
}
```

**要点**：比较函数必须满足**严格弱序**：`cmp(a, a)` 必须返回 false（不可返回 true，否则 `sort` 可能段错误或越界）。

### 2.2 计数排序与桶排思想

`sort` 有 `O(n log n)` 下界；当元素取值范围小（值域 ≤ 1e7）时，计数排序（值当桶号）能跑到 `O(n + V)`，常用于"统计频次"类题目：维护 `cnt[v]`，读入时 `cnt[a[i]]++`，输出时按值从小到大、按 `cnt[v]` 次数打印即可。**适用**：值域小、数据量大、需稳定输出的场合。**变式**：桶排序把值域分桶，桶内再用 `sort`。

### 2.3 逆序对概念（引出归并）

若 i < j 而 a[i] > a[j]，则称 (a[i], a[j]) 为一对**逆序对**。逆序对数衡量数组的"无序程度"，逆序对为 0 即数组有序。暴力统计 O(n²) 在 n ≤ 5000 时可用；归并统计可降至 O(n log n)。

**例题 3（逆序对计数）**：给定 n ≤ 1e5 的整数数组，求逆序对数。

**解析**：归并排序过程中统计。归并时若左半 `a[i] > 右半 a[j]`，则左半 `[i, mid]` 全部与 `a[j]` 构成逆序对，一次累加 `mid - i + 1`。结果可能达 O(n²) 量级，需用 `long long`。

```cpp
#include <bits/stdc++.h>
using namespace std;
typedef long long LL;
const int N = 100005;
int a[N], tmp[N]; LL inv = 0;
void mergeSort(int l, int r) {
    if (l >= r) return;
    int mid = (l + r) >> 1;
    mergeSort(l, mid);
    mergeSort(mid + 1, r);
    int i = l, j = mid + 1, k = l;
    while (i <= mid && j <= r) {
        if (a[i] <= a[j]) tmp[k++] = a[i++];
        else { tmp[k++] = a[j++]; inv += mid - i + 1; }  // 左半剩余全部构成逆序对
    }
    while (i <= mid) tmp[k++] = a[i++];
    while (j <= r)  tmp[k++] = a[j++];
    for (int t = l; t <= r; t++) a[t] = tmp[t];
}

int main() {
    int n; cin >> n;
    for (int i = 0; i < n; i++) cin >> a[i];
    mergeSort(0, n - 1);
    cout << inv << endl;
    return 0;
}
```

**复杂度**：O(n log n)；**易错**：必须用 `<=` 而非 `<`，否则相等的元素也会被计入逆序对；结果开 long long。

---

## 三、二分查找与二分答案

### 3.1 二分查找四种模板

二分查找要求**单调性**（数组有序或函数单调）。竞赛常考四种"找位置"模板：

| 模板 | 含义 | 等价 STL | 区间收敛 |
|---|---|---|---|
| 找第一个 ≥ x | lower_bound 手写版 | `lower_bound` | `l = mid + 1` / `r = mid` |
| 找第一个 > x | upper_bound 手写版 | `upper_bound` | 同上 |
| 找最后一个 ≥ x | 即最后一个 < x 的后一位 | `upper_bound - 1` | `l = mid` / `r = mid - 1` |
| 找最后一个 ≤ x | 即 < x 的最后位 | `lower_bound - 1` | 同上 |

**手写"第一个 ≥ x"与"最后一个 ≤ x"**：

```cpp
#include <bits/stdc++.h>
using namespace std;

int firstGE(int a[], int n, int x) {   // 返回下标，未找到返回 n
    int l = 0, r = n;                  // 注意 r = n（开区间右端）
    while (l < r) {
        int mid = (l + r) >> 1;
        if (a[mid] >= x) r = mid;       // mid 可能是答案，保留
        else             l = mid + 1;  // mid 一定不是答案
    }
    return l;
}

int lastLE(int a[], int n, int x) {   // 返回最后一个 <= x 的下标，未找到返回 -1
    int l = -1, r = n - 1;            // 左端开
    while (l < r) {
        int mid = (l + r + 1) >> 1;   // 向上取整防死循环
        if (a[mid] <= x) l = mid;
        else             r = mid - 1;
    }
    return l;
}
int main() {
    int a[] = {1, 2, 2, 2, 3, 5, 7}, n = 7, x = 2;
    cout << firstGE(a, n, x) << " " << lastLE(a, n, x) << endl;  // 1 3
    return 0;
}
```

**要点**：①区间端点要配合"开/闭"语义一致，避免死循环；②`mid = (l + r + 1) >> 1` 用于 `l = mid` 分支，否则 `r = l + 1` 时死循环；③实战优先用 STL `lower_bound`/`upper_bound`。**复杂度**：O(log n)；**易错**：边界写法、`l = mid` 死循环、整数溢出（用 `l + (r - l) / 2`）。

### 3.2 二分答案

**核心思想**：若"判定问题"（给定答案 x 是否可行？）可在多项式时间内验证，且答案 x 与可行性具有单调性，则可对答案二分。

| 题型 | 单调性 | check 写法 |
|---|---|---|
| 最大值最小化 | x 越大越难达 | 验证能否让所有段 ≤ x |
| 最小值最大化 | x 越小越难达 | 验证能否切出 ≥ x 的段 |
| 第 k 小 | x 越大累计越多 | 验证 ≤ x 的元素个数 ≥ k |

**例题 4（木材切割）**：有 n 根木材长度 L[i]，要切出 k 段等长小段（不能拼接），求小段长度最大值。无解输出 0。1 ≤ n ≤ 1e5, 1 ≤ k ≤ 1e9, L[i] ≤ 1e8。

**解析**：小段长度越长越难凑够 k 段，具有单调性。对长度 x 二分，`check(x) = Σ L[i] / x ≥ k`。

```cpp
#include <bits/stdc++.h>
using namespace std;
typedef long long LL;
const int N = 100005;
int L[N]; int n; LL k;
bool check(LL x) {            // 验证：能否切出至少 k 段长度 x
    if (x == 0) return true;  // 0 永远可行，避开除零
    LL sum = 0;
    for (int i = 0; i < n; i++) {
        sum += L[i] / x;
        if (sum >= k) return true;   // 提前剪枝
    }
    return sum >= k;
}

int main() {
    cin >> n >> k;
    for (int i = 0; i < n; i++) cin >> L[i];
    LL l = 0, r = 1e9 + 5;     // 答案范围 [0, 1e8]
    while (l < r) {            // 找最大的可行 x
        LL mid = (l + r + 1) >> 1;
        if (check(mid)) l = mid;
        else            r = mid - 1;
    }
    cout << l << endl;
    return 0;
}
```

**复杂度**：O(n log V)，V 是答案值域；**变式**：跳石头（最小跳跃距离最大化）、分书（每人页数最大化）、第 k 小数。

---

## 四、双指针与滑动窗口

双指针利用"序列单调性"或"答案区间单调性"把朴素 O(n²) 降到 O(n)。常见三类：

| 类型 | 指针走向 | 适用 |
|---|---|---|
| 对撞指针 | 头尾相向而行 | 有序数组两数和、回文判定 |
| 快慢指针 | 同向不同速 | 链表中点、找环 |
| 滑动窗口 | 同向保持窗口性质 | 最长/最短子串、子数组和 |

### 4.1 对撞指针

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n, target; cin >> n >> target;
    vector<int> a(n);
    for (auto &x : a) cin >> x;
    sort(a.begin(), a.end());          // 双指针两数和前提：有序
    int i = 0, j = n - 1;
    while (i < j) {
        int s = a[i] + a[j];
        if (s == target) { cout << a[i] << " " << a[j] << endl; break; }
        else if (s < target) i++;
        else                 j--;
    }
    return 0;
}
```

**复杂度**：O(n log n)（排序主导），已有序则 O(n)；**变式**：三数和（外层枚举 + 内层对撞）、四数和、容器盛水。

### 4.2 滑动窗口

**例题 5（最长无重复子串）**：给定字符串 s（长度 ≤ 1e5，仅小写字母），求最长无重复字符的连续子串长度。

**解析**：维护窗口 [l, r]，r 右移扩展；遇到 s[r] 已在窗口内时不断右移 l 直至无重复。用 `cnt[26]` 统计窗口内字符频次。

```cpp
#include <bits/stdc++.h>
using namespace std;
int cnt[26];
int main() {
    string s; cin >> s;
    int n = s.size(), l = 0, ans = 0;
    for (int r = 0; r < n; r++) {
        int c = s[r] - 'a';
        while (cnt[c]) {              // 窗口内有重复，收缩左端
            cnt[s[l] - 'a']--;
            l++;
        }
        cnt[c]++;                     // 加入 s[r]
        ans = max(ans, r - l + 1);
    }
    cout << ans << endl;
    return 0;
}
```

**复杂度**：O(n)（每个字符进出窗口各至多一次）；**变式**：长度最短的子数组和 ≥ k、含至多 k 种字符的最长子串、最小覆盖子串。

---

## 五、贪心

### 5.1 贪心证明意识（交换论证）

贪心算法以局部最优选择期望全局最优，但**并非所有问题都能用贪心**。证明贪心正确的常用手段是**交换论证**：假设存在最优解与贪心解不同，找到第一个不同位置，把最优解中的选择换成贪心选择，证明调整后仍最优（或不变差）。

| 经典反例 | 朴素贪心做法 | 反例 |
|---|---|---|
| 0/1 背包 | 单位价值降序贪心 | 价值高的物品体积大，可能错失整体最优 |
| 找零钱 | 优先大面额 | 面额 {1,3,4} 凑 6：贪心 4+1+1=3 枚，最优 3+3=2 枚 |

**例题 6（区间选点）**：数轴上有 n 个闭区间 [a_i, b_i]，选最少的点使得每个区间至少包含一个点。1 ≤ n ≤ 1e5。

**解析**：把区间按**右端点升序**排，从左到右遍历，每次若当前点不在区间内则在该区间右端放一个点。交换论证：把最左区间的点挪到其右端，不会减少覆盖区间数。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; cin >> n;
    vector<pair<int,int>> seg(n);
    for (auto &p : seg) cin >> p.first >> p.second;
    sort(seg.begin(), seg.end(), [](auto &a, auto &b){
        return a.second < b.second;     // 按右端升序
    });
    int ans = 0, last = INT_MIN;
    for (auto &p : seg) {
        if (p.first > last) {           // 当前点未覆盖此区间
            last = p.second;            // 在右端放点
            ans++;
        }
    }
    cout << ans << endl;
    return 0;
}
```

**复杂度**：O(n log n)；**变式**：区间调度（选最多互不相交区间，按右端升序）、区间覆盖。

### 5.2 排队接水

**例题 7（排队接水）**：n 人排队接水，第 i 人接水时间 T[i]，求使所有人等待总时间最短的顺序，输出最小平均等待时间。

**解析**：短的人先接。设顺序为 p1, p2, …, pn，第 k 人等待时间是前面 k-1 人时间之和，总等待和 = Σ T[p_i] × (n - i)。要让总和小，应让系数大的 T 小，即 T 升序。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; cin >> n;
    vector<int> T(n);
    for (auto &x : T) cin >> x;
    sort(T.begin(), T.end());           // 升序：短者先
    long long total = 0;
    for (int i = 0; i < n; i++)
        total += (long long)T[i] * (n - 1 - i);   // 后面每人都要等他接完
    cout << fixed << setprecision(2) << (double)total / n << endl;
    return 0;
}
```

**复杂度**：O(n log n)；**变式**：双机调度 Johnson 法则、流水线作业。

### 5.3 合并果子（霍夫曼思想）

**例题 8（合并果子）**：n 堆果子，第 i 堆重量 a_i。每次合并两堆，代价为两堆重量之和。把所有堆合并成一堆的最小总代价？

**解析**：优先合并最小的两堆——经典霍夫曼编码思想。用小根堆维护：每次弹出两个最小、合并、压回。交换论证：若某次没合并最小的，可把这次合并替换成合并最小的两堆，代价不增。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; cin >> n;
    priority_queue<int, vector<int>, greater<int>> pq;   // 小根堆
    for (int i = 0, x; i < n; i++) { cin >> x; pq.push(x); }
    long long ans = 0;
    while (pq.size() >= 2) {
        int a = pq.top(); pq.pop();
        int b = pq.top(); pq.pop();
        ans += a + b;
        pq.push(a + b);
    }
    cout << ans << endl;
    return 0;
}
```

**复杂度**：O(n log n)；**变式**：霍夫曼编码、文件合并、石子合并（环形需区间 DP，不能用本贪心）。

---

## 六、递归与分治

### 6.1 递归三要素与汉诺塔

写任何递归函数都要想清楚三件事：①**终止条件**（base case，何时不再递归）；②**本层做什么**（当前状态的处理）；③**下一层调用**（如何把问题规模缩小并递归）。汉诺塔是最经典的递归范例：

```cpp
#include <bits/stdc++.h>
using namespace std;
void hanoi(int n, char A, char B, char C) {   // 借 C 把 n 个从 A 移到 B
    if (n == 0) return;                        // 终止
    hanoi(n - 1, A, C, B);                     // 上面 n-1 个先到 C
    printf("%c -> %c\n", A, B);                 // 最底下那个移到 B
    hanoi(n - 1, C, B, A);                     // 再把 C 上的移回 B
}
int main() {
    int n; cin >> n;
    hanoi(n, 'A', 'B', 'C');
    cout << "总步数: " << ((1 << n) - 1) << endl;
    return 0;
}
```

**复杂度**：T(n) = 2·T(n-1) + 1，解 T(n) = 2ⁿ − 1，指数级。

### 6.2 归并排序与分治范式

第二节例题 3 已给出归并排序 + 逆序对计数的完整代码。归并排序是分治范式的代表，分三阶段：

| 阶段 | 操作 | 复杂度 |
|---|---|---|
| 分 | 把数组对半切 | O(1) |
| 治 | 递归排两半 | 2·T(n/2) |
| 合 | 双指针合并两段 + 统计逆序对 | O(n) |

总复杂度 T(n) = 2·T(n/2) + O(n) = O(n log n)。分治范式同样适用于快速排序（按基准值分区）、最近点对（按横坐标切分）等问题。

### 6.3 快速幂

**例题 9（快速幂取模）**：求 a^b mod p，a, b, p ≤ 1e9 + 7。朴素 O(b) 太慢。

**解析**：把 b 看作二进制，a^b = a^(b0 + b1·2 + b2·4 + …)，逐位累积。

```cpp
#include <bits/stdc++.h>
using namespace std;
typedef long long LL;
const int MOD = 1e9 + 7;
LL qpow(LL a, LL b, LL p) {
    LL res = 1 % p;       // 注意 b=0 时也要对 p 取模
    a %= p;
    while (b > 0) {
        if (b & 1) res = res * a % p;   // 当前位为 1，累乘
        a = a * a % p;                  // 底数平方
        b >>= 1;                       // 处理下一位
    }
    return res;
}

int main() {
    LL a, b; cin >> a >> b;
    cout << qpow(a, b, MOD) << endl;
    return 0;
}
```

**复杂度**：O(log b)；**易错**：`res` 初值取 `1 % p`（p=1 时仍正确）；中间乘法可能溢出 int，必须用 `LL`。

---

## 七、深度优先搜索 DFS

DFS 像"走迷宫，一条路走到黑再回头"。借助递归（隐式栈）或显式栈实现。所有回溯、连通块、路径搜索类题目都用它。

### 7.1 回溯框架

全排列（n 个不同元素的全排列）是最经典回溯模板：

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 15;
int path[N], n; bool vis[N];
void dfs(int step) {
    if (step == n) {                       // 终止：填满 n 位
        for (int i = 0; i < n; i++) cout << path[i] << " \n"[i == n - 1];
        return;
    }
    for (int i = 1; i <= n; i++) {
        if (vis[i]) continue;
        vis[i] = true; path[step] = i;     // 选
        dfs(step + 1);
        vis[i] = false;                   // 撤销选择（恢复现场）
    }
}

int main() { cin >> n; dfs(0); return 0; }
```

**回溯三步**：①选（修改状态）②递归（进入下一层）③撤销（恢复状态）。**易错**：忘记"撤销"导致结果错误。

### 7.2 N 皇后

**例题 10（N 皇后）**：在 n×n 棋盘上放 n 个皇后使其互不攻击（同行/列/对角线不能同时有），求方案数。1 ≤ n ≤ 13。

**解析**：逐行放置，每行恰一个。设 col[i] 为第 i 行皇后所在列，递归枚举；用三个布尔数组记录列、主对角（`row-col`）、副对角（`row+col`）是否被占。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 20;
int n, ans = 0;
bool col[N], diag1[2 * N], diag2[2 * N];   // 主对角 row-col+n，副对角 row+col
void dfs(int r) {
    if (r == n) { ans++; return; }
    for (int c = 0; c < n; c++) {
        if (col[c] || diag1[r - c + n] || diag2[r + c]) continue;  // 剪枝
        col[c] = diag1[r - c + n] = diag2[r + c] = true;           // 选
        dfs(r + 1);
        col[c] = diag1[r - c + n] = diag2[r + c] = false;           // 撤销
    }
}

int main() { cin >> n; dfs(0); cout << ans << endl; return 0; }
```

**复杂度**：最坏 O(n!)，但剪枝后实际远小于此。**变式**：数独、解迷宫、组合枚举。

### 7.3 连通块 Flood Fill

**例题 11（连通块计数）**：n×m 的字符矩阵，`#` 表示陆地，`.` 表示水，四连通求陆地区块数。1 ≤ n, m ≤ 1000。

**解析**：遍历每个格子，遇未访问的 `#` 就 DFS 把整个连通块染成已访问，计数 +1。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 1005;
char mp[N][N]; bool vis[N][N];
int n, m, dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
void dfs(int x, int y) {
    vis[x][y] = true;
    for (int i = 0; i < 4; i++) {
        int nx = x + dx[i], ny = y + dy[i];
        if (nx < 0 || nx >= n || ny < 0 || ny >= m) continue;
        if (vis[nx][ny] || mp[nx][ny] != '#') continue;
        dfs(nx, ny);
    }
}

int main() {
    cin >> n >> m;
    for (int i = 0; i < n; i++) cin >> mp[i];
    int ans = 0;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < m; j++)
            if (!vis[i][j] && mp[i][j] == '#') { dfs(i, j); ans++; }
    cout << ans << endl;
    return 0;
}
```

**复杂度**：O(nm)；**变式**：八连通（dx/dy 加四个斜方向）、岛屿数量、最大岛屿面积。

---

## 八、广度优先搜索 BFS

BFS 像"水波扩散"，借助队列逐层扩展。**两点核心性质**：①在无权图上，BFS 第一次到达某点所经边数即为最短路径长度；②同一层顶点距起点等距，天然支持"最少步数"类问题。

### 8.1 队列模板与迷宫最短路

**例题 12（迷宫最短路）**：n×m 迷宫，`S` 起点、`T` 终点、`#` 障碍、`.` 可走，四连通，求 S 到 T 最短步数，不可达输出 -1。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 1005;
char mp[N][N]; int dist[N][N];
int n, m, sx, sy, tx, ty;
int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
int bfs() {
    if (sx == tx && sy == ty) return 0;
    queue<pair<int,int>> q;
    memset(dist, -1, sizeof dist);
    q.push({sx, sy}); dist[sx][sy] = 0;
    while (!q.empty()) {
        auto [x, y] = q.front(); q.pop();
        for (int i = 0; i < 4; i++) {
            int nx = x + dx[i], ny = y + dy[i];
            if (nx < 0 || nx >= n || ny < 0 || ny >= m) continue;
            if (mp[nx][ny] == '#' || dist[nx][ny] != -1) continue;
            dist[nx][ny] = dist[x][y] + 1;
            if (nx == tx && ny == ty) return dist[nx][ny];
            q.push({nx, ny});
        }
    }
    return -1;
}

int main() {
    cin >> n >> m;
    for (int i = 0; i < n; i++) {
        cin >> mp[i];
        for (int j = 0; j < m; j++) {
            if (mp[i][j] == 'S') { sx = i; sy = j; }
            if (mp[i][j] == 'T') { tx = i; ty = j; }
        }
    }
    cout << bfs() << endl;
    return 0;
}
```

**复杂度**：O(nm)；**易错**：入队时即标记 `dist`，否则可能重复入队爆空间。

### 8.2 多源 BFS 概念

如果同时有多个起点，把所有起点**同时入队**、`dist` 初始为 0，即可一次性求出每个格子到"最近起点"的距离。经典应用：多源最短路（如"最近的补给站"问题）、矩阵 01 问题（求每个 0 到最近 1 的距离）。等价于"虚拟超级源点"做单源 BFS——不要逐个源点跑 BFS 取 min（会退化到 O(源点数 × nm)）。

---

## 九、动态规划入门

### 9.1 DP 五步法

| 步骤 | 内容 | 说明 |
|---|---|---|
| 1 状态定义 | `dp[i]`/`dp[i][j]` 表示什么 | 表达要清晰，是"前 i 个…"还是"以 i 结尾…" |
| 2 转移方程 | 从哪些子状态转移来 | 通常枚举上一步决策 |
| 3 初始化 | 哪些 dp 值需要预设 | 一般 dp[0] / dp[1][1] 是基础 |
| 4 遍历顺序 | i、j 怎么走 | 一维升序；二维看依赖方向 |
| 5 答案位置 | dp 哪一项是最终答案 | 可能是 max、也可能是 dp[n] |

### 9.2 爬楼梯

**例题 13（爬楼梯）**：n 级台阶，每次可走 1 或 2 级，问多少种走法。n ≤ 50。

**解析**：`dp[i] = dp[i-1] + dp[i-2]`（最后一步要么走 1 级来自 i-1，要么 2 级来自 i-2）。

```cpp
#include <bits/stdc++.h>
using namespace std;
typedef long long LL;
LL dp[55];
int main() {
    int n; cin >> n;
    dp[0] = 1; dp[1] = 1;          // 初始化
    for (int i = 2; i <= n; i++)
        dp[i] = dp[i - 1] + dp[i - 2];
    cout << dp[n] << endl;
    return 0;
}
```

**复杂度**：O(n)，空间 O(n) 可压缩为 O(1)；**变式**：每次可走 1~k 级、带代价的爬楼梯。

### 9.3 01 背包（含滚动数组优化）

**例题 14（01 背包）**：n 个物品，第 i 个重量 w_i、价值 v_i，背包容量 W，每件最多装一次，求最大价值。n ≤ 1000, W ≤ 1e5。

**解析**：状态 `dp[i][j]` 表示前 i 件物品、容量 j 时的最大价值。转移：`dp[i][j] = max(dp[i-1][j], dp[i-1][j-w_i] + v_i)`（前提 j ≥ w_i）。**一维优化**：`dp[j]` 表示容量 j 时最大价值，逆序遍历 j（保证每件只用一次）：

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXW = 100005;
int dp[MAXW];
int main() {
    int n, W; cin >> n >> W;
    for (int i = 0; i < n; i++) {
        int w, v; cin >> w >> v;
        for (int j = W; j >= w; j--)           // 逆序！保证每件只取一次
            dp[j] = max(dp[j], dp[j - w] + v);
    }
    cout << dp[W] << endl;
    return 0;
}
```

**复杂度**：O(nW)，空间 O(W)；**易错**：01 背包必须**逆序**遍历 j，否则同一物品会被多次取用。

### 9.4 完全背包

**例题 15（完全背包）**：与 01 背包同，但每件物品可无限次使用。求最大价值。

**解析**：转移方程形式不变 `dp[j] = max(dp[j], dp[j - w_i] + v_i)`，但 j **正序**遍历——同件物品在一轮里可被多次累加，恰好实现"无限次使用"。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MAXW = 100005;
int dp[MAXW];
int main() {
    int n, W; cin >> n >> W;
    for (int i = 0; i < n; i++) {
        int w, v; cin >> w >> v;
        for (int j = w; j <= W; j++)           // 正序：每件可多次使用
            dp[j] = max(dp[j], dp[j - w] + v);
    }
    cout << dp[W] << endl;
    return 0;
}
```

**复杂度**：O(nW)；**易错**：与 01 背包唯一区别就是遍历顺序——这是面试/笔试常考点。

### 9.5 LIS 最长上升子序列

**例题 16（LIS）**：给定 n 个整数序列，求最长严格上升子序列长度。n ≤ 1e5。

**解析（O(n²)）**：`dp[i] = max(dp[j]) + 1`，其中 `j < i` 且 `a[j] < a[i]`。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 10005;
int a[N], dp[N];
int main() {
    int n; cin >> n;
    for (int i = 0; i < n; i++) cin >> a[i];
    int ans = 0;
    for (int i = 0; i < n; i++) {
        dp[i] = 1;                              // 至少单独成序列
        for (int j = 0; j < i; j++)
            if (a[j] < a[i]) dp[i] = max(dp[i], dp[j] + 1);
        ans = max(ans, dp[i]);
    }
    cout << ans << endl;
    return 0;
}
```

**解析（O(n log n)）**：维护数组 `low`，`low[k]` 表示长度为 k+1 的所有上升子序列末尾最小值。每来一个 a[i]，二分找到第一个 ≥ a[i] 的位置并替换；若都比它小就追加（LIS 长度 +1）。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; cin >> n;
    vector<int> a(n), low;   // low[k]: 长度为 k+1 的 LIS 末尾最小值
    for (auto &x : a) cin >> x;
    for (int i = 0; i < n; i++) {
        auto it = lower_bound(low.begin(), low.end(), a[i]);
        if (it == low.end()) low.push_back(a[i]);   // 全比它小，延长
        else                  *it = a[i];            // 替换末尾，保留潜力
    }
    cout << low.size() << endl;    // 长度即答案
    return 0;
}
```

**复杂度**：O(n²) 与 O(n log n)；**易错**：要求"严格上升"用 `lower_bound`，"非降"用 `upper_bound`。

### 9.6 LCS 最长公共子序列

**例题 17（LCS）**：给定两个字符串 s1（长度 m）、s2（长度 n），1 ≤ m, n ≤ 1000，求 LCS 长度。

**解析**：`dp[i][j]` 表示 s1 前 i 字符与 s2 前 j 字符的 LCS 长度。转移：若 `s1[i-1] == s2[j-1]` 则 `dp[i][j] = dp[i-1][j-1] + 1`；否则 `dp[i][j] = max(dp[i-1][j], dp[i][j-1])`。

```cpp
#include <bits/stdc++.h>
using namespace std;
int dp[1005][1005];
int main() {
    string s1, s2; cin >> s1 >> s2;
    int m = s1.size(), n = s2.size();
    for (int i = 1; i <= m; i++)
        for (int j = 1; j <= n; j++) {
            if (s1[i - 1] == s2[j - 1]) dp[i][j] = dp[i - 1][j - 1] + 1;
            else dp[i][j] = max(dp[i - 1][j], dp[i][j - 1]);
        }
    cout << dp[m][n] << endl;
    return 0;
}
```

**复杂度**：O(mn)；**一维优化**：滚动数组可降至 O(n)（只保留前一行 + 一个对角元素），但实现要小心避免覆盖。

---

## 十、前缀和与差分

### 10.1 一维前缀和与差分

设 `S[i] = a[1] + a[2] + … + a[i]`，则区间和 `a[l] + … + a[r] = S[r] - S[l-1]`。差分是前缀和的逆运算：`d[i] = a[i] - a[i-1]`。差分核心用途是**区间加法**——对 [l, r] 整体加 v，只需 `d[l] += v, d[r+1] -= v`，最后求一次前缀和还原。

**一维前缀和**（下标从 1 起，`S[0] = 0`）：

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 100005;
long long S[N];
int main() {
    int n, q; cin >> n >> q;
    for (int i = 1; i <= n; i++) { int x; cin >> x; S[i] = S[i-1] + x; }
    while (q--) { int l, r; cin >> l >> r; cout << S[r] - S[l-1] << endl; }
    return 0;
}
```

**一维差分**（区间加法 + 前缀和还原）：

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 100005;
long long d[N];
int main() {
    int n, op; cin >> n >> op; long long prev = 0;
    for (int i = 1; i <= n; i++) { long long x; cin >> x; d[i] += x-prev; d[i+1] -= x-prev; prev = x; }
    while (op--) { int l, r; long long v; cin >> l >> r >> v; d[l] += v; d[r+1] -= v; }
    long long cur = 0;
    for (int i = 1; i <= n; i++) { cur += d[i]; cout << cur << " \n"[i == n]; }
    return 0;
}
```

**复杂度**：预处理 O(n)，每次区间查询/修改 O(1)；**坑**：`S[0] = 0` 必须初始化，下标从 1 开始；用 long long 防和溢出；差分端点 `r+1` 不是 `r`。

### 10.2 二维前缀和与差分

`S[i][j] = S[i-1][j] + S[i][j-1] - S[i-1][j-1] + a[i][j]`；子矩阵 (x1,y1)~(x2,y2) 的和：`S[x2][y2] - S[x1-1][y2] - S[x2][y1-1] + S[x1-1][y1-1]`。二维差分：对子矩阵整体加 v，只需四点修改 `d[x1][y1]+=v, d[x2+1][y1]-=v, d[x1][y2+1]-=v, d[x2+1][y2+1]+=v`，最后做二维前缀和还原。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 1005;
long long S[N][N], d[N][N];
int main() {
    int n, m; cin >> n >> m;
    for (int i = 1; i <= n; i++)        // 构造前缀和
        for (int j = 1; j <= m; j++) { int x; cin >> x; S[i][j] = S[i-1][j] + S[i][j-1] - S[i-1][j-1] + x; }
    int q1; cin >> q1;                   // 子矩阵和查询
    while (q1--) { int x1,y1,x2,y2; cin >> x1 >> y1 >> x2 >> y2;
        cout << S[x2][y2] - S[x1-1][y2] - S[x2][y1-1] + S[x1-1][y1-1] << endl; }
    int q2; cin >> q2;                   // 二维差分：子矩阵加 v
    while (q2--) { int x1,y1,x2,y2; long long v; cin >> x1 >> y1 >> x2 >> y2 >> v;
        d[x1][y1] += v; d[x2+1][y1] -= v; d[x1][y2+1] -= v; d[x2+1][y2+1] += v; }
    for (int i = 1; i <= n; i++)        // 前缀和还原
        for (int j = 1; j <= m; j++) d[i][j] += d[i-1][j] + d[i][j-1] - d[i-1][j-1];
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= m; j++) cout << d[i][j] << " \n"[j == m];
    return 0;
}
```

**复杂度**：O(nm + q)；**易错**：四个角的减加号顺序容易记错，画图对照；差分四个修改点中三个是 +1 越界点。

---

## 十一、本章易错点汇总

1. **二分边界死循环**：当 `l = mid` 时必须 `mid = (l + r + 1) >> 1`（向上取整），否则 `r = l + 1` 时会陷入 `l = mid = l` 死循环；`r = mid` 时则用 `mid = (l + r) >> 1`。
2. **二分答案的单调性必须先证**：若 check(x) 不具有"随 x 单调"性质，二分完全失效——这是二分答案类题最容易踩的坑。
3. **DFS 恢复现场**：选了就要撤销，修改了就要还原（`vis[i] = true` 后递归返回必须 `vis[i] = false`）。少一句撤销，结果错乱甚至 TLE。
4. **DFS 剪枝顺序**：可行性剪枝先于最优性剪枝；最优性剪枝前需已有"当前最优"初值；顺序剪枝靠枚举顺序保证不重。
5. **01 背包逆序 vs 完全背包正序**：这是背包遍历顺序最常考的反例。01 背包逆序保证每件只取一次；完全背包正序允许同件多次累加。混淆即错。
6. **背包初始化**：求"恰好装满"的最大价值时 `dp[0] = 0, dp[1..W] = -∞`；求"不超过 W"的最大价值时 `dp[0..W] = 0`。两者题意不同初始化不同。
7. **前缀和下标偏移**：必须从 1 开始存（`S[0] = 0`），否则 `S[l-1]` 在 `l=1` 时会访问 `S[0]`；二维前缀和的四角公式 `(x1-1, y1-1)` 才正确。
8. **差分端点要 +1**：`d[l] += v` 后必须 `d[r+1] -= v`（不是 `d[r]`），否则最后一个元素不会加 v；二维差分四个点中三个是 +1 越界点，少一个都错。
9. **贪心反例意识**：写贪心前务必自问"是否所有输入都成立"，并构造 1~2 个反例验证。常见反例：0/1 背包不能用单位价值贪心；硬币面额 {1,3,4} 凑 6 用贪心凑出 4+1+1 而非 3+3。
10. **贪心证明**：能写交换论证就写（用"把最优解换成贪心解，代价不增"证明）；不能证就别贪心，转 DP。
11. **LIS 严格 vs 非降**：题目说"严格上升"（`a[j] < a[i]`）用 `lower_bound` 替换；"非降"（`a[j] ≤ a[i]`）用 `upper_bound`。弄反会导致长度错误。
12. **LCS 索引**：`dp[i][j]` 的语义是 s1 前 **i** 字符、s2 前 **j** 字符；转移中比较的是 `s1[i-1]` 与 `s2[j-1]`（差一位）。
13. **DP 答案位置**：爬楼梯答案在 `dp[n]`；01 背包在 `dp[W]`；LIS 在 `max(dp[i])`；LCS 在 `dp[m][n]`。不是所有题答案都在最后一格。
14. **快速幂取模**：`res` 初值用 `1 % p`（p=1 时返回 0）；中间乘法可能溢出 int，全程用 `long long`；`b` 为负数要先处理符号或题目保证非负。
15. **BFS 入队即标记**：必须入队时立刻 `dist[nx][ny] = dist[x][y] + 1`，不能等出队时再标记——否则同一格子会重复入队，队列爆炸。
16. **汉诺塔步数 2ⁿ − 1**：n=64 永远算不完；不要尝试对大 n 实际运行递归，直接用公式输出步数。
17. **多源 BFS**：所有源点同时入队、`dist` 同时初始化为 0，等价于"虚拟超级源点"做单源 BFS；不要逐个源点跑 BFS 取 min（会退化到 O(源点数 × nm)）。
18. **模拟题的 1-indexed vs 0-indexed**：题目用 1-indexed 而代码用 0-indexed 时极易越界；建议统一约定一种并贯穿全代码，输入处做一次转换。

---

## 附:可运行演示

> 下列程序均在交付时真实编译运行过(g++/clang, `-std=c++17 -O2 -Wall` 零警告),输出为**实际运行结果**而非手写;源文件存于本目录 [演示/](演示/) 下,可直接复制运行。竞赛场上可统一改用 `#include <bits/stdc++.h>`(GCC 提供)。


### 演示 1:二分答案——打印每轮判断过程([演示/01-二分答案.cpp](演示/01-二分答案.cpp))

**演示点**:"最小化最大值"问题的二分答案写法、check 函数设计、lo/hi 收缩与答案记录,输出显示完整搜索轨迹。

```cpp
// 演示 1:二分答案 —— "最大值最小化/最小值最大化"套路,打印每轮判断过程
// 编译:g++ -std=c++17 -O2 01-二分答案.cpp -o demo && ./demo
#include <iostream>
#include <vector>
using namespace std;

/* 问题:把 K 根木头锯成若干段,每段长度为整数,至少要得到总长 >= L 的木材,
   求"单段长度上限"——不,经典化:每根只能锯成若干"长度不超过 cap"的段,
   问最小的 cap 使能凑出总长 >= L 的段总长。此处演示更直观的版本:
   n 根木头长度 a[i],最多锯 k 次(成 k+1 段),最小化最大段长。 */
bool check(const vector<long long> &a, int k, long long cap) {
    long long need = 0;
    for (long long x : a) need += (x - 1) / cap;   // 长 x 的木头锯成 <=cap 的段需切 (x-1)/cap 次
    return need <= k;
}

int main() {
    vector<long long> a = {9, 8, 15, 22};
    int k = 4;                       // 最多切 4 刀
    long long lo = 1, hi = 22, ans = -1;
    cout << "木头:{9, 8, 15, 22},最多切 " << k << " 刀,最小化最大段长\n";
    while (lo <= hi) {
        long long mid = (lo + hi) / 2;
        bool ok = check(a, k, mid);
        cout << "  尝试 cap = " << mid << " → " << (ok ? "可行" : "不可行");
        if (ok) { ans = mid; hi = mid - 1; cout << ",答案候选,继续向左\n"; }
        else    { lo = mid + 1; cout << ",向右\n"; }
    }
    cout << "最小可能的最大段长 = " << ans << "\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/01-二分答案.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
木头:{9, 8, 15, 22},最多切 4 刀,最小化最大段长
  尝试 cap = 11 → 可行,答案候选,继续向左
  尝试 cap = 5 → 不可行,向右
  尝试 cap = 8 → 可行,答案候选,继续向左
  尝试 cap = 6 → 不可行,向右
  尝试 cap = 7 → 不可行,向右
最小可能的最大段长 = 8
```


### 演示 2:BFS 迷宫最短路([演示/02-BFS迷宫最短路.cpp](演示/02-BFS迷宫最短路.cpp))

**演示点**:网格 BFS 四方向扩散、距离场打印、pre 数组回溯路径,C++17 结构化绑定与 pair 队列。

```cpp
// 演示 2:BFS 迷宫最短路 —— 队列逐层扩散,打印距离场
// 编译:g++ -std=c++17 -O2 02-BFS迷宫最短路.cpp -o demo && ./demo
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

int main() {
    /* '.' 可走,'#' 墙,S 起点,E 终点 */
    vector<string> g = {
        "S..#.",
        ".#...",
        ".#.#.",
        "...#E",
        ".....",
    };
    int n = g.size(), m = g[0].size();
    pair<int, int> S = {0, 0}, E = {3, 4};
    vector<vector<int>> dist(n, vector<int>(m, -1));
    vector<vector<pair<int, int>>> pre(n, vector<pair<int, int>>(m, {-1, -1}));
    queue<pair<int, int>> q;
    dist[S.first][S.second] = 0;
    q.push(S);
    int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
    while (!q.empty()) {
        auto [x, y] = q.front(); q.pop();       // C++17 结构化绑定
        for (int d = 0; d < 4; d++) {
            int nx = x + dx[d], ny = y + dy[d];
            if (nx < 0 || nx >= n || ny < 0 || ny >= m) continue;
            if (g[nx][ny] == '#' || dist[nx][ny] != -1) continue;
            dist[nx][ny] = dist[x][y] + 1;
            pre[nx][ny] = {x, y};
            q.push({nx, ny});
        }
    }
    cout << "距离场(-1 表示墙或不可达):\n";
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < m; j++) cout << dist[i][j] << "\t";
        cout << "\n";
    }
    cout << "最短步数 = " << dist[E.first][E.second] << "\n";

    /* 回溯路径 */
    vector<pair<int, int>> path;
    for (auto cur = E; cur.first != -1; cur = pre[cur.first][cur.second])
        path.push_back(cur);
    cout << "路径(倒序):";
    for (int i = path.size() - 1; i >= 0; i--)
        cout << "(" << path[i].first << "," << path[i].second << ") ";
    cout << "\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/02-BFS迷宫最短路.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
距离场(-1 表示墙或不可达):
0	1	2	-1	6	
1	-1	3	4	5	
2	-1	4	-1	6	
3	4	5	-1	7	
4	5	6	7	8	
最短步数 = 7
路径(倒序):(0,0) (0,1) (0,2) (1,2) (1,3) (1,4) (2,4) (3,4) 
```


### 演示 3:前缀和与差分([演示/03-前缀和与差分.cpp](演示/03-前缀和与差分.cpp))

**演示点**:前缀和 O(1) 区间求和、差分数组 O(1) 区间加、两次区间操作后的还原输出,lambda 封装 add。

```cpp
// 演示 3:前缀和与差分 —— 区间修改 + 单点查询的经典组合
// 编译:g++ -std=c++17 -O2 03-前缀和与差分.cpp -o demo && ./demo
#include <iostream>
#include <vector>
using namespace std;

int main() {
    vector<int> a = {3, 1, 4, 1, 5, 9, 2, 6};
    int n = a.size();

    /* 前缀和:O(1) 回答区间和 */
    vector<long long> pre(n + 1, 0);
    for (int i = 0; i < n; i++) pre[i + 1] = pre[i] + a[i];
    cout << "前缀和数组:";
    for (int i = 1; i <= n; i++) cout << pre[i] << " ";
    cout << "\n区间 [3,6] 的和 = " << pre[6] - pre[2] << "\n";

    /* 差分:O(1) 完成区间加 */
    vector<long long> d(n + 1, 0);
    for (int i = 0; i < n; i++) d[i] = a[i] - (i ? a[i - 1] : 0);
    auto add = [&](int l, int r, int v) {   // 区间 [l,r] 每个数加 v
        d[l] += v; d[r + 1] -= v;
    };
    add(2, 5, 3);    // 下标 2..5 各 +3
    add(0, 3, 10);   // 下标 0..3 各 +10
    cout << "执行 [2,5]+3 与 [0,3]+10 后:\n";
    long long cur = 0;
    for (int i = 0; i < n; i++) {
        cur += d[i];
        cout << "a[" << i << "] = " << cur << "\n";
    }
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/03-前缀和与差分.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
前缀和数组:3 4 8 9 14 23 25 31 
区间 [3,6] 的和 = 19
执行 [2,5]+3 与 [0,3]+10 后:
a[0] = 13
a[1] = 11
a[2] = 17
a[3] = 14
a[4] = 8
a[5] = 12
a[6] = 2
a[7] = 6
```
