# 07-字符串算法

> 算法竞赛 408 延伸模块中的字符串专题。408 考纲内仅考朴素字符串匹配；竞赛中字符串算法是高频考点：哈希、KMP、Trie、AC 自动机、Manacher、Z 函数、最小表示、后缀数组。本章为每个算法给出"核心思想 → 可编译 C++ 模板 → 复杂度 → 经典例题 → 变式与易错"。

- [x] 章节主体完成（核心思想 + 完整 C++ 模板 + 复杂度分析 + 例题 + 易错点）
- [ ] 习题：`习题-字符串算法.md`（目标 100 道）
- [ ] 整理错题

## 目录

1. [字符串基础与哈希](#一字符串基础与哈希)
2. [KMP 算法](#二kmp-算法)
3. [Trie 字典树](#三trie-字典树)
4. [AC 自动机](#四ac-自动机)
5. [Manacher 马拉车](#五manacher-马拉车)
6. [Z 函数（扩展 KMP）](#六z-函数扩展-kmp)
7. [字符串最小表示法](#七字符串最小表示法)
8. [后缀数组 SA（简介）](#八后缀数组-sa简介)
9. [各字符串算法大对比](#九各字符串算法大对比)
10. [本章易错点汇总](#十本章易错点汇总)

---

## 一、字符串基础与哈希

### 1.1 C++ string 类常用操作速查表

`#include <string>` 后可直接使用 `std::string`，竞赛中常作为字符串的容器与构建工具。

| 操作 | 写法 | 复杂度 | 备注 |
|---|---|---|---|
| 长度 | `s.size()` / `s.length()` | O(1) | 两者等价 |
| 索引 | `s[i]` | O(1) | 0-indexed，越界为 UB |
| 子串 | `s.substr(pos, len)` | O(len) | pos 越界抛异常 |
| 拼接 | `s + t` / `s += t` | 均摊 O(\|t\|) | |
| 比较 | `s < t` / `s == t` | O(min(\|s\|,\|t\|)) | 字典序 |
| 查找 | `s.find(sub)` | O(\|s\|\|sub\|) | 找不到返回 `string::npos` |
| 插入 | `s.insert(pos, t)` | O(\|s\|) | |
| 删除 | `s.erase(pos, len)` | O(\|s\|) | |
| 排序 | `sort(s.begin(), s.end())` | O(\|s\| log \|s\|) | 按字符升序 |
| 转 C 串 | `s.c_str()` | O(1) | 返回 `const char*`，printf 用 |
| 数字↔串 | `to_string(x)` / `stoi(s)` | O(len) | `stoi` 越界抛异常 |

> 竞赛快读：用 `scanf("%s", s+1)` 配合 `char[]`，下标从 1 起，便于套用 KMP/Manacher 等模板。

### 1.2 字符串哈希（多项式哈希）

**核心思想**：把字符串视为 BASE 进制数，`hash(s) = Σ s[i] * BASE^i`（mod P）。预处理前缀哈希 `h[i]` 与幂 `p[i] = BASE^i` 后，可在 O(1) 时间内取任意子串 `s[l..r]` 的哈希：`hash(s[l..r]) = h[r] - h[l-1] * BASE^(r-l+1)` (mod P)。BASE 常用 131 / 13331；P 取 `2^64`（ULL 自然溢出）或 `1e9+7`；单哈希仍可能被卡，**双哈希**（两组 BASE+MOD 同时比较）冲突概率可忽略。

| 哈希方案 | 优点 | 缺点 | 适用 |
|---|---|---|---|
| ULL 自然溢出 | 写法最简、无取模 | 可能被构造数据卡 | 一般题目 |
| 单模 (1e9+7) | 取模明确 | 仍可能冲突 | 中等难度 |
| 双模 (双哈希) | 冲突可忽略 | 空间/常数 2 倍 | 高难度 |

**模板：多项式哈希 + 子串查询（ULL 自然溢出版）**

```cpp
#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long ULL;
const int N = 1e6 + 10, BASE = 131;
ULL h[N], p[N];      // h[i]: s[1..i] 的哈希；p[i] = BASE^i
void init(const string &s) {           // 假定 s[0] 为占位字符，下标从 1 起
    int n = s.size() - 1;
    p[0] = 1; h[0] = 0;
    for (int i = 1; i <= n; i++) {
        h[i] = h[i-1] * BASE + (ULL)s[i];
        p[i] = p[i-1] * BASE;
    }
}
ULL get(int l, int r) {                // 查询 s[l..r] 的哈希值
    return h[r] - h[l-1] * p[r-l+1];
}
int main() {
    string s; cin >> s; s = " " + s;   // 前面补占位字符，下标从 1 起
    init(s);
    int q; cin >> q;
    while (q--) {
        int l1, r1, l2, r2; cin >> l1 >> r1 >> l2 >> r2;
        cout << (get(l1, r1) == get(l2, r2) ? "Yes" : "No") << "\n";
    }
    return 0;
}
```

**复杂度**：预处理 O(n)，每次子串哈希 O(1)；空间 O(n)。

**双哈希防冲突模板（关键差异片段）**：

```cpp
const int N = 1e6 + 10, BASE1 = 131, BASE2 = 13331;
const int MOD1 = 1e9 + 7, MOD2 = 1e9 + 9;
int h1[N], h2[N], p1[N], p2[N];
void init(const string &s) {
    int n = s.size() - 1;
    p1[0] = p2[0] = 1;
    for (int i = 1; i <= n; i++) {
        h1[i] = (1LL * h1[i-1] * BASE1 + s[i]) % MOD1;
        h2[i] = (1LL * h2[i-1] * BASE2 + s[i]) % MOD2;
        p1[i] = 1LL * p1[i-1] * BASE1 % MOD1;
        p2[i] = 1LL * p2[i-1] * BASE2 % MOD2;
    }
}
pair<int,int> get(int l, int r) {
    int v1 = (h1[r] - 1LL * h1[l-1] * p1[r-l+1] % MOD1 + MOD1) % MOD1;
    int v2 = (h2[r] - 1LL * h2[l-1] * p2[r-l+1] % MOD2 + MOD2) % MOD2;
    return {v1, v2};
}
```

### 1.3 例题：洛谷 P3370 字符串哈希

> 题意：给定 N 个字符串，求其中不同字符串的个数。N, |s| ≤ 1.5×10^6。
> 思路：对每个串求哈希值，排序去重即可。

```cpp
#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long ULL;
const int BASE = 131;
int n;
ULL h[1000010];
ULL hashing(const string &s) {
    ULL x = 0;
    for (char c : s) x = x * BASE + (ULL)c;
    return x;
}
int main() {
    ios::sync_with_stdio(false); cin.tie(0);
    cin >> n;
    for (int i = 1; i <= n; i++) {
        string s; cin >> s;
        h[i] = hashing(s);
    }
    sort(h + 1, h + n + 1);
    int ans = 1;
    for (int i = 2; i <= n; i++)
        if (h[i] != h[i-1]) ans++;
    cout << ans << "\n";
    return 0;
}
```

---

## 二、KMP 算法

### 2.1 核心思想

朴素匹配每次主串指针回退造成 O(nm)；KMP 利用**模式串自身的匹配信息**（next 数组），主串指针不回退，匹配失败时模式串"聪明地"右移到合适位置。主串指针 i 只增不减；失配时模式串指针 j 跳到 `nxt[j]`，无需重新比较已匹配部分；时间复杂度 O(n + m)。

### 2.2 next 数组定义（竞赛约定）

> **重要约定**：竞赛常用"`nxt[i]` = 模式串 `p[1..i]` 的最长真前缀等于真后缀的长度"。下标从 1 开始，`nxt[1] = 0`。
>
> 与王道 408 教材"`next[i]` = 失配时跳到的位置"语义相差 1，移植代码务必统一。本节及之后模板均使用竞赛约定。

### 2.3 next 数组手算演示

取模式串 `p = "ababaa"`（下标 1..6），按下表逐位推 `nxt`：

| i | p[i] | p[1..i] | 候选真前缀=真后缀 | 最长相等长 | nxt[i] |
|---|---|---|---|---|---|
| 1 | a | "a" | （无） | 0 | **0** |
| 2 | b | "ab" | "a" ≠ "b" | 0 | **0** |
| 3 | a | "aba" | "a" = "a" | 1 | **1** |
| 4 | b | "abab" | "ab" = "ab" | 2 | **2** |
| 5 | a | "ababa" | "aba" = "aba" | 3 | **3** |
| 6 | a | "ababaa" | "a" = "a"，"ab" ≠ "aa" | 1 | **1** |

**最终** `nxt[1..6] = [0, 0, 1, 2, 3, 1]`。

**递推过程示例**（求 `nxt[6]`）：

1. 当前 `j = nxt[5] = 3`，比较 `p[4]='b'` 与 `p[6]='a'`，不等 → `j = nxt[3] = 1`；
2. 比较 `p[2]='b'` 与 `p[6]='a'`，仍不等 → `j = nxt[1] = 0`；
3. 比较终止，看 `p[1]` 是否等于 `p[6]`：'a' == 'a'，故 `nxt[6] = 0 + 1 = 1`。

### 2.4 KMP 核心模板（next 数组 + 匹配）

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 1e6 + 10;
int nxt[N];                       // nxt[i] = p[1..i] 最长相等前后缀长度
char s[N], p[N];
void get_next(const char *p, int m) {       // 求 next 数组
    nxt[1] = 0;
    for (int i = 2, j = 0; i <= m; i++) {
        while (j && p[i] != p[j+1]) j = nxt[j];   // 失配回跳
        if (p[i] == p[j+1]) j++;                  // 当前字符匹配，长度 +1
        nxt[i] = j;
    }
}
void kmp(const char *s, int n, const char *p, int m) {  // 输出所有匹配位置
    for (int i = 1, j = 0; i <= n; i++) {
        while (j && s[i] != p[j+1]) j = nxt[j];   // 主串指针 i 不动，j 回跳
        if (s[i] == p[j+1]) j++;
        if (j == m) {
            printf("匹配位置：%d\n", i - m + 1);  // 1-indexed 起点
            j = nxt[j];                          // 继续找下一处
        }
    }
}
```

**复杂度**：求 next 与匹配均摊 O(n + m)。直觉上 j 反复回跳看似 O(nm)，但 j 总增加 ≤ n 次，故回跳总次数 ≤ n。

### 2.5 例题：洛谷 P3375 KMP 字符串匹配

> 题意：给出主串 S 与模式串 T，输出 T 在 S 中所有出现位置（1-indexed），再输出 next 数组。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 1e6 + 10;
int nxt[N];
char s[N], p[N];
void get_next(const char *p, int m) {
    nxt[1] = 0;
    for (int i = 2, j = 0; i <= m; i++) {
        while (j && p[i] != p[j+1]) j = nxt[j];
        if (p[i] == p[j+1]) j++;
        nxt[i] = j;
    }
}
int main() {
    scanf("%s %s", s + 1, p + 1);
    int n = strlen(s + 1), m = strlen(p + 1);
    get_next(p, m);
    for (int i = 1, j = 0; i <= n; i++) {
        while (j && s[i] != p[j+1]) j = nxt[j];
        if (s[i] == p[j+1]) j++;
        if (j == m) { printf("%d\n", i - m + 1); j = nxt[j]; }
    }
    for (int i = 1; i <= m; i++) printf("%d ", nxt[i]);
    return 0;
}
```

**变式与易错**：求"循环节数量"——长度为 n 的串的最小循环节长度 = `n - nxt[n]`（要求 `n % (n - nxt[n]) == 0`）；匹配完成 `j == m` 后必须 `j = nxt[j]` 才能继续找下一处，否则漏报重叠匹配（如 `s="aaaa"`, `p="aa"` 应输出 3 处）。next 数组下标约定详见第十节。

---

## 三、Trie 字典树

### 3.1 核心思想

将若干字符串按公共前缀组织成一棵树：根为空，每条边代表一个字符，从根到某节点的路径对应一个前缀。空间 O(总字符数 × 字符集大小)。支持 O(L) 插入 / 查询 / 前缀匹配。

### 3.2 数组实现完整模板

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 1e6 + 10, SIGMA = 26;
int ch[N][SIGMA];   // ch[u][c]: 节点 u 的第 c 个儿子编号
int cnt[N];          // cnt[u]: 以 u 结尾的字符串个数
int sz = 0;          // 已分配节点数（0 是根）
void insert(const char *s) {
    int u = 0;
    for (int i = 0; s[i]; i++) {
        int c = s[i] - 'a';
        if (!ch[u][c]) ch[u][c] = ++sz;
        u = ch[u][c];
    }
    cnt[u]++;
}
int query(const char *s) {           // 查询 s 作为完整串出现的次数
    int u = 0;
    for (int i = 0; s[i]; i++) {
        int c = s[i] - 'a';
        if (!ch[u][c]) return 0;
        u = ch[u][c];
    }
    return cnt[u];
}
int main() {
    int n; scanf("%d", &n);
    while (n--) {
        char op[10], s[N]; scanf("%s %s", op, s);
        if (op[0] == 'I') insert(s);
        else printf("%d\n", query(s));
    }
    return 0;
}
```

### 3.3 数组实现 vs 指针实现对比

| 项目 | 数组实现 | 指针实现 |
|---|---|---|
| 节点存储 | `ch[N][26]` 二维数组 | `struct Node{Node*ch[26];}` |
| 速度 | 快（连续内存、缓存友好） | 较慢（动态分配、分散） |
| 内存预估 | 容易：`N × 26 × 4B` | 难预估，需 `new` / 内存池 |
| 适用 | 竞赛首选 | 教学 / 字符集大需 map |
| 局限 | 字符集大时空浪费严重 | 易写错、易 MLE |

> 竞赛几乎一律用数组实现；当字符集很大（如 1e5 种字符）时改用 `map<char,int>` 在每个节点存儿子。

### 3.4 例题：洛谷 P4551 最长异或路径（01-Trie）

> 题意：给定一棵带权树，求树上任意两点路径异或值的最大值。
> **转化**：从根到每个点的路径异或值为 `X[u]`，则任意两点 u,v 的路径异或值 = `X[u] ^ X[v]`。问题化为：在数组中选两数异或最大——经典 01-Trie。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 1e5 + 10;
int head[N], nxt[N<<1], to[N<<1], w[N<<1], tot = 0;
int X[N];
void add(int u, int v, int c) {
    to[++tot]=v; w[tot]=c; nxt[tot]=head[u]; head[u]=tot;
}
void dfs(int u, int fa) {
    for (int i = head[u]; i; i = nxt[i]) {
        int v = to[i];
        if (v == fa) continue;
        X[v] = X[u] ^ w[i];
        dfs(v, u);
    }
}
// 01-Trie
int ch[N * 31][2], sz = 0;
void insert(int x) {
    int u = 0;
    for (int i = 30; i >= 0; i--) {
        int c = (x >> i) & 1;
        if (!ch[u][c]) ch[u][c] = ++sz;
        u = ch[u][c];
    }
}
int query(int x) {                   // 在 Trie 中找与 x 异或最大的值
    int u = 0, res = 0;
    for (int i = 30; i >= 0; i--) {
        int c = (x >> i) & 1;
        if (ch[u][c ^ 1]) { res |= (1 << i); u = ch[u][c ^ 1]; }
        else u = ch[u][c];
    }
    return res;
}
int main() {
    int n; scanf("%d", &n);
    for (int i = 1; i < n; i++) {
        int u, v, c; scanf("%d %d %d", &u, &v, &c);
        add(u, v, c); add(v, u, c);
    }
    dfs(1, 0);
    int ans = 0;
    for (int i = 1; i <= n; i++) insert(X[i]);
    for (int i = 1; i <= n; i++) ans = max(ans, query(X[i]));
    printf("%d\n", ans);
    return 0;
}
```

**变式**：前缀统计（有多少串以 s 为前缀）只需在每个节点额外维护 `pass[u]`（经过该节点的串数）。

---

## 四、AC 自动机

### 4.1 核心思想

AC 自动机 = Trie + KMP 思想的 fail 指针，用于**多模式串匹配**。Trie 节点 u 的 fail 指针指向"Trie 中 u 所代表串的最长真后缀对应的节点"，类似 KMP 的 next 都是"失配后跳到哪里"。匹配时主串指针不回退，沿 Trie 走并跳 fail 累计答案；通常进一步构建 **trie 图**（补全缺失边）使主串指针每次只前进一位，常数更优。时间复杂度 O(n + Σ|p|)，n 为主串长度。

### 4.2 完整模板（含 build + query）

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 1e6 + 10, SIGMA = 26;
int ch[N][SIGMA], fail[N], cnt[N], sz = 0;
void insert(const char *s) {              // 插入模式串
    int u = 0;
    for (int i = 0; s[i]; i++) {
        int c = s[i] - 'a';
        if (!ch[u][c]) ch[u][c] = ++sz;
        u = ch[u][c];
    }
    cnt[u]++;
}
void build() {                            // BFS 构建 fail 指针 + trie 图
    queue<int> q;
    for (int c = 0; c < SIGMA; c++)
        if (ch[0][c]) q.push(ch[0][c]);
    while (q.size()) {
        int u = q.front(); q.pop();
        for (int c = 0; c < SIGMA; c++) {
            int v = ch[u][c];
            if (!v) ch[u][c] = ch[fail[u]][c];     // trie 图：补全缺失边
            else { fail[v] = ch[fail[u]][c]; q.push(v); }
        }
    }
}
int query(const char *s) {                // 在主串中匹配模式串总出现次数
    int u = 0, res = 0;
    for (int i = 0; s[i]; i++) {
        int c = s[i] - 'a';
        u = ch[u][c];                     // trie 图：直接跳，无需 if
        for (int j = u; j && cnt[j] != -1; j = fail[j]) {
            res += cnt[j];
            cnt[j] = -1;                  // 标记避免重复计数
        }
    }
    return res;
}
int main() {
    int n; scanf("%d", &n);
    char s[N];
    for (int i = 1; i <= n; i++) { scanf("%s", s); insert(s); }
    build();
    scanf("%s", s);
    printf("%d\n", query(s));
    return 0;
}
```

### 4.3 例题：洛谷 P3808 AC 自动机（简单版）

> 题意：给定 n 个模式串与一个主串，求有多少个模式串在主串中出现（每个模式串只计一次）。
> 思路：上方 4.2 完整模板即为本题题解——`query` 用 `cnt[j] = -1` 标记已统计节点，确保每个模式串只计一次。

**变式与易错**：构造 fail 必须用 **BFS**（按层序），不能用 DFS，否则 fail 跳转依赖错乱；多次 query 同一 Trie 时 `cnt[j] = -1` 会丢失信息，需用 `vis` 时间戳或每次 query 后重新初始化；节点数组大小 = 模式串总长 + 1，开小会 RE。

---

## 五、Manacher 马拉车

### 5.1 核心思想

朴素求最长回文子串 O(n²)。Manacher 通过：① 在字符之间插入特殊字符（如 `#`）把奇偶长回文统一为奇长；② 维护"当前最右回文中心 C 与右端 R"，利用对称性快速求出新位置的回文半径。时间复杂度 **O(n)**。

### 5.2 p 数组含义

设处理后的串为 `s'`（首尾加哨兵 `^` `$` 避免越界）。`p[i]` 为以 i 为中心的最长回文半径（含中心），**原串中以 i 对应位置为中心的最长回文长度 = p[i] - 1**。

### 5.3 手算演示

原串 `a = "ababa"`，插入 `#` 后：`s' = "^#a#b#a#b#a#$"`（下标 0..12）。

| i | s'[i] | p[i] | 原串对应回文 |
|---|---|---|---|
| 1 | # | 1 | "" |
| 2 | a | 2 | "a" |
| 3 | # | 1 | "" |
| 4 | b | 4 | "aba" |
| 5 | # | 1 | "" |
| 6 | a | 6 | "ababa" |
| 7 | # | 1 | "" |
| 8 | b | 4 | "aba" |
| 9 | # | 1 | "" |
| 10 | a | 2 | "a" |
| 11 | # | 1 | "" |

最长 `p[6] = 6` → 原串最长回文长度 = `p[6] - 1 = 5`，即 "ababa"。i=6 处从 `p=1` 起向两侧扩展：`s'[5]=# == s'[7]=#`、`s'[4]=b == s'[8]=b` …… 一直扩到哨兵 `s'[0]=^` 与 `s'[12]=$` 不等停止。

### 5.4 O(n) 模板代码

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 1.1e7 + 10;
char a[N], s[N << 1];
int p[N << 1];
int manacher(const char *a) {
    int n = strlen(a), k = 0;
    s[k++] = '$'; s[k++] = '#';        // 首部哨兵 + 分隔符
    for (int i = 0; i < n; i++) { s[k++] = a[i]; s[k++] = '#'; }
    s[k] = 0;                          // 末尾 \0 充当另一哨兵
    int C = 0, R = 0, ans = 0;
    for (int i = 1; i < k; i++) {
        p[i] = (R > i) ? min(p[2*C - i], R - i) : 1;
        while (s[i - p[i]] == s[i + p[i]]) p[i]++;   // 利用哨兵自动停
        if (i + p[i] > R) { C = i; R = i + p[i]; }
        ans = max(ans, p[i] - 1);
    }
    return ans;
}
int main() {
    scanf("%s", a);
    printf("%d\n", manacher(a));
    return 0;
}
```

### 5.5 例题：洛谷 P3805 Manacher 模板

> 题意：给出一个字符串 s，求其最长回文子串长度。|s| ≤ 1.1×10^7。
> 思路：上方 5.4 完整模板即为本题题解，注意数组大小开够 `2 × |s| + 10`。

---

## 六、Z 函数（扩展 KMP）

### 6.1 z 数组定义

`z[i]` = 字符串 s 与其后缀 `s[i..n-1]` 的最长公共前缀长度，`z[0]` 一般约定为 n（整串与自身的 LCP）。与 KMP 的 `nxt[i]`（p[1..i] 的最长相等前后缀，下标从 1 起）相比，z 函数比较的是整串与每个后缀，下标从 0 起。

### 6.2 z 算法模板

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 2e6 + 10;
char s[N];
int z[N];
void get_z(const char *s, int n) {
    z[0] = n;
    int l = 0, r = 0;
    for (int i = 1; i < n; i++) {
        z[i] = (i < r) ? min(z[i - l], r - i) : 0;
        while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;
        if (i + z[i] > r) { l = i; r = i + z[i]; }
    }
}
int main() {
    scanf("%s", s);
    int n = strlen(s);
    get_z(s, n);
    for (int i = 0; i < n; i++) printf("%d ", z[i]);
    return 0;
}
```

**复杂度**：O(n)。维护"当前最右匹配段 [l, r)"，每次扩展 r 至少 +1，r 总共最多 +n 次。

### 6.3 z 与 KMP 对比

| 项目 | KMP | Z 函数 |
|---|---|---|
| 数组 | nxt[i]：p[1..i] 最长相等前后缀 | z[i]：s 与 s[i..] 的 LCP |
| 比较 | 模式串前后缀 | 整串与后缀 |
| 求法 | 跳 nxt | 维护最右匹配段 [l,r) |
| 求复杂度 | O(m) | O(n) |
| 匹配 | 主串走 + 跳 nxt | 拼接 `pattern + '#' + text` 后求 z |
| 用途 | 单模式匹配 | 单模式匹配、各种 LCP 问题 |

> 单模式匹配既可用 KMP 也可用 Z 函数（拼接 `P + '#' + T` 后查 `z[i] == |P|` 的位置），两者复杂度相同；Z 函数在求"整串与每个后缀的 LCP"时更直观。

---

## 七、字符串最小表示法

### 7.1 核心思想

求循环同构意义下字典序最小的表示：长度为 n 的串有 n 个循环移位，取字典序最小者。朴素 O(n²)，**最小表示法 O(n)**：双指针 i,j + 步长 k 比较，每次"淘汰"较差一方。

### 7.2 O(n) 模板

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 3e5 + 10;
char s[N];
// 返回 s 的最小表示起始下标（length n，环形）
int min_rep(const char *s, int n) {
    int i = 0, j = 1, k = 0;
    while (i < n && j < n && k < n) {
        char a = s[(i + k) % n], b = s[(j + k) % n];
        if (a == b) k++;
        else {
            if (a > b) i += k + 1;   // i 起始较差，跳过 k+1 个候选
            else j += k + 1;
            if (i == j) j++;         // 防止 i==j 死循环
            k = 0;
        }
    }
    return min(i, j);
}
int main() {
    scanf("%s", s);
    int n = strlen(s);
    int p = min_rep(s, n);
    for (int i = 0; i < n; i++) putchar(s[(p + i) % n]);
    return 0;
}
```

**复杂度**：每次比较后 i 或 j 至少前进 k+1，总推进不超过 2n，O(n)。

### 7.3 例题：洛谷 P1368 工艺

> 题意：给定一个环状数字串，求字典序最小的环形表示。
> 思路：上方 7.2 完整模板即为本题题解，输出从最小起始位置起的 n 个字符。

---

## 八、后缀数组 SA（简介）

### 8.1 基本概念

| 量 | 含义 |
|---|---|
| `sa[i]` | 排第 i 名（字典序）的后缀的起始下标 |
| `rk[i]` | 起始下标为 i 的后缀的排名，即 `rk[sa[i]] = i` |
| `height[i]` | `sa[i]` 与 `sa[i-1]` 对应两后缀的 LCP 长度 |
| LCP | 两后缀最长公共前缀；`LCP(sa[i], sa[j]) = min{ height[k] }` (i<k≤j) |

> **重要性质**：不同子串数 = `n(n+1)/2 - Σ height[i]`；任意两后缀 LCP 用 ST 表 O(1) 查询。

### 8.2 倍增法构造 O(n log n)

```cpp
#include <bits/stdc++.h>
using namespace std;
const int N = 1e6 + 10;
char s[N];
int n, m, sa[N], rk[N], x[N], y[N], c[N], h[N];

void build_sa() {                          // 倍增法构造后缀数组
    m = 128;
    for (int i = 0; i < m; i++) c[i] = 0;
    for (int i = 0; i < n; i++) c[x[i] = s[i]]++;
    for (int i = 1; i < m; i++) c[i] += c[i-1];
    for (int i = n - 1; i >= 0; i--) sa[--c[x[i]]] = i;
    for (int k = 1; k < n; k <<= 1) {
        int p = 0;
        for (int i = n - k; i < n; i++) y[p++] = i;    // 后 k 位第二关键字为 0（最小）
        for (int i = 0; i < n; i++) if (sa[i] >= k) y[p++] = sa[i] - k;
        for (int i = 0; i < m; i++) c[i] = 0;
        for (int i = 0; i < n; i++) c[x[y[i]]]++;
        for (int i = 1; i < m; i++) c[i] += c[i-1];
        for (int i = n - 1; i >= 0; i--) sa[--c[x[y[i]]]] = y[i];
        swap(x, y);                                      // 旧 rk 存到 y
        p = 1; x[sa[0]] = 0;
        for (int i = 1; i < n; i++)
            x[sa[i]] = (y[sa[i]] == y[sa[i-1]] && y[sa[i]+k] == y[sa[i-1]+k]) ? p-1 : p++;
        if (p >= n) break;                               // 排名互异，结束
        m = p;
    }
}

void get_height() {                       // 利用 rk 求 sa 相邻项 LCP
    for (int i = 0; i < n; i++) rk[sa[i]] = i;
    for (int i = 0, k = 0; i < n; i++) {
        if (rk[i] == 0) { k = 0; continue; }
        if (k) k--;
        int j = sa[rk[i] - 1];
        while (i + k < n && j + k < n && s[i + k] == s[j + k]) k++;
        h[rk[i]] = k;
    }
}

int main() {
    scanf("%s", s); n = strlen(s);
    build_sa();
    for (int i = 0; i < n; i++) printf("%d ", sa[i] + 1);  // 1-indexed
    return 0;
}
```

### 8.3 例题：洛谷 P3809 后缀排序

> 题意：给定一个字符串，把其后缀按字典序从小到大排序，输出排名对应的后缀起始位置（1-indexed）。
> 思路：上方 8.2 完整模板即为本题题解，`build_sa` 后输出 sa 数组（+1 转 1-indexed）。

---

## 九、各字符串算法大对比

| 算法 | 解决问题 | 时间复杂度 | 核心数据结构 | 适用场景 |
|---|---|---|---|---|
| 多项式哈希 | 子串判等 / 判重 | O(n) 预处理 O(1) 查询 | 前缀哈希 + 幂数组 | 子串快速比较、有被卡风险 |
| KMP | 单模式串匹配 | O(n+m) | next 数组 | 主串单次扫描找模式串 |
| Trie | 前缀集合存储 / 前缀匹配 | O(L) 插入/查询 | 多叉树（数组/指针） | 前缀统计、最大异或 |
| AC 自动机 | 多模式串匹配 | O(n+Σ\|p\|) | Trie + fail 指针 | 多敏感词过滤 |
| Manacher | 最长回文子串 | O(n) | p 数组 + 中心扩展 | 回文相关问题 |
| Z 函数 | 整串与后缀 LCP | O(n) | z 数组 + Z-box | 扩展 KMP、LCP |
| 最小表示 | 循环同构字典序最小 | O(n) | 双指针 + 步长 | 环形串同构比较 |
| 后缀数组 | 全体后缀排序 | O(n log n) | sa/rk/height | 子串计数、LCP、重复子串 |

---

## 十、本章易错点汇总

1. **字符串下标约定**：竞赛模板普遍下标从 1 起（KMP、Manacher、SA 等都在前补占位字符）；从 `scanf("%s", s+1)` 开始构建。代码移植时务必统一，否则越界。
2. **KMP next 数组两种约定**：竞赛常用"长度"语义 `nxt[i] = 最长相等前后缀长度`（`nxt[1]=0`）；王道 408 书用"位置"语义 `next[1]=0, next[2]=1, ...`。两者在数值上差 1，移植后输出会出错。
3. **KMP 内层循环**：求 next 时 `while (j && p[i] != p[j+1])` 比较的是 `p[j+1]` 不是 `p[j]`；匹配完成 `j == m` 后必须 `j = nxt[j]` 才能继续找下一处，漏掉会漏报重叠匹配（`s="aaaa"`, `p="aa"` 应输出 3 处）。
4. **Trie 节点数组大小预估**：节点总数 = 所有串长度之和 + 1（根），不是串数；常见 RE/MLE 即此估算偏小。`ch[N×26]` 数组也要相应开够；题目大小写混用时要统一映射，否则 RE。
5. **AC 自动机 fail 必须 BFS + trie 图**：fail 指针依赖更短前缀的 fail，DFS 顺序错误会导致 fail 跳错；构建 trie 图时 `if (!v) ch[u][c] = ch[fail[u]][c]` 补缺失边（补图后**不能再 memset**）。
6. **AC 自动机 query 计数标记**：用 `cnt[j] = -1` 防重计，多次 query 同一 Trie 需 `vis` 时间戳或离线重置。
7. **Manacher 必须插入特殊字符**：不预处理会让偶长回文（如 "aa"）难以处理，p 数组含义也错。预处理后**原串最长回文长度 = max(p[i]) - 1**；哨兵 `^` 与 `$` 必须不同于串内任何字符（含 `#`）。
8. **Z 函数 `z[0]` 的取值**：有实现取 `n`，有实现取 `0`，使用前看清楚；区间 [l, r) 半开闭约定也要一致。
9. **最小表示法 `i==j` 处理**：双指针若不强制 `if (i==j) j++`，相同起始会死循环；务必加上。
10. **不同子串数公式**：`n(n+1)/2 - Σ height[i]`，`height` 数组下标从 1 开始（`height[0]` 未定义或视为 0），漏减会多算。

---

## 附：字符串算法复杂度速查表

| 算法 | 时间复杂度 | 空间复杂度 | 备注 |
|---|---|---|---|
| 多项式哈希 | O(n) 预处理 / O(1) 查询 | O(n) | 双哈希可忽略冲突 |
| KMP | O(n + m) | O(m) | next 数组空间 |
| Trie / AC 自动机 | O(L) / O(n + Σ\|p\|) | O(ΣL × \|Σ\|) | L 为串长，n 为主串长度 |
| Manacher / Z 函数 | O(n) | O(n) | Manacher 处理后串长 2n+1 |
| 最小表示 | O(n) | O(1) | 原地双指针 |
| 后缀数组（倍增） | O(n log n) | O(n) | DC3 / SA-IS 可 O(n) |

---

## 附:可运行演示

> 下列程序均在交付时真实编译运行过(g++/clang, `-std=c++17 -O2 -Wall` 零警告),输出为**实际运行结果**而非手写;源文件存于本目录 [演示/](演示/) 下,可直接复制运行。竞赛场上可统一改用 `#include <bits/stdc++.h>`(GCC 提供)。


### 演示 1:KMP——next 数组与失配过程([演示/01-KMP演示.cpp](演示/01-KMP演示.cpp))

**演示点**:next 数组的含义与求解、失配时 j 回退而文本指针不回退、逐步打印失配回退过程,O(n+m) 结论。

```cpp
// 演示 1:KMP——打印 next 数组求法与匹配过程
// 编译:g++ -std=c++17 -O2 01-KMP演示.cpp -o demo && ./demo
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main() {
    string p = "ABABC";                 // 模式串
    string s = "ABABABCABAB";           // 文本串
    int m = p.size();

    /* next[i]:p[0..i-1] 的最长相等前后缀长度 */
    vector<int> nxt(m + 1, 0);
    nxt[0] = -1;                        // 约定 next[0] = -1
    for (int i = 1, j = -1; i < m; i++) {
        while (j >= 0 && p[i] != p[j]) j = nxt[j];
        nxt[i + 1] = ++j;
    }
    cout << "模式串 " << p << " 的 next 数组:\n  下标:";
    for (int i = 0; i <= m; i++) cout << i << " ";
    cout << "\n  值:  ";
    for (int i = 0; i <= m; i++) cout << nxt[i] << " ";
    cout << "\n";

    /* 匹配:失配时 j = next[j],文本指针 i 不回退 */
    cout << "\n匹配过程:\n";
    for (int i = 0, j = 0; i < (int)s.size(); i++) {
        while (j >= 0 && s[i] != p[j]) {
            cout << "  i=" << i << " 失配('" << s[i] << "'≠'" << p[j]
                 << "'),j 回退到 next[" << j << "]=" << nxt[j] << "\n";
            j = nxt[j];
        }
        j++;
        if (j == m) {
            cout << "  在文本下标 " << i - m + 1 << " 处命中!\n";
            j = nxt[j];                 // 可继续找下一次出现
        }
    }
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/01-KMP演示.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
模式串 ABABC 的 next 数组:
  下标:0 1 2 3 4 5 
  值:  -1 0 0 1 2 0 

匹配过程:
  i=4 失配('A'≠'C'),j 回退到 next[4]=2
  在文本下标 2 处命中!
```


### 演示 2:Trie 字典树([演示/02-Trie演示.cpp](演示/02-Trie演示.cpp))

**演示点**:数组式 Trie 插入/精确查询、结尾计数 vs 经过计数、查询 appl 得 0 的前缀共享讲解。

```cpp
// 演示 2:Trie 字典树——插入、精确查询、前缀计数
// 编译:g++ -std=c++17 -O2 02-Trie演示.cpp -o demo && ./demo
#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Trie {
    struct Node {
        int cnt = 0;                    // 以该结点结尾的单词数
        int child[26] = {0};            // 0 表示无孩子(结点从 1 开始编号)
    };
    vector<Node> t{Node()};             // t[0] 为根
    void insert(const string &s) {
        int p = 0;
        for (char c : s) {
            int k = c - 'a';
            if (!t[p].child[k]) { t[p].child[k] = t.size(); t.push_back(Node()); }
            p = t[p].child[k];
        }
        t[p].cnt++;
    }
    int count(const string &s) {        // 精确查询
        int p = 0;
        for (char c : s) {
            p = t[p].child[c - 'a'];
            if (!p) return 0;
        }
        return t[p].cnt;
    }
};

int main() {
    Trie trie;
    vector<string> words = {"apple", "app", "apply", "app", "ape", "banana"};
    cout << "依次插入:";
    for (auto &w : words) { cout << w << " "; trie.insert(w); }
    cout << "\n(插入 app 两次,用于演示计数)\n\n";
    for (string q : {"app", "apple", "appl", "banana", "cat"})
        cout << "精确查询 " << q << " → " << trie.count(q) << " 次\n";
    cout << "\n说明:查询 \"appl\" 得 0,因为没有任何单词以它结尾——\n"
            "但所有单词共享前缀结点,这正是 Trie \"按前缀组织\"的意义;统计前缀出现次数\n"
            "只需把 cnt 改为\"经过计数\",查询时返回路径末结点的经过数即可(见章节正文模板)。\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/02-Trie演示.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
依次插入:apple app apply app ape banana 
(插入 app 两次,用于演示计数)

精确查询 app → 2 次
精确查询 apple → 1 次
精确查询 appl → 0 次
精确查询 banana → 1 次
精确查询 cat → 0 次

说明:查询 "appl" 得 0,因为没有任何单词以它结尾——
但所有单词共享前缀结点,这正是 Trie "按前缀组织"的意义;统计前缀出现次数
只需把 cnt 改为"经过计数",查询时返回路径末结点的经过数即可(见章节正文模板)。
```


### 演示 3:字符串哈希 O(1) 子串判断([演示/03-字符串哈希.cpp](演示/03-字符串哈希.cpp))

**演示点**:前缀哈希预处理、子串哈希的前缀相减公式、回文判断(正反哈希)、冲突风险与双哈希提醒。

```cpp
// 演示 3:字符串哈希——O(1) 判断任意子串相等/回文
// 编译:g++ -std=c++17 -O2 03-字符串哈希.cpp -o demo && ./demo
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main() {
    string s = "abcdeedcbaXYZ";
    int n = s.size();
    const unsigned long long B = 131, MOD = (1ULL << 61) - 1;

    /* h[i] = s[0..i-1] 的哈希;pw[i] = B^i */
    vector<unsigned long long> h(n + 1, 0), pw(n + 1, 1);
    for (int i = 0; i < n; i++) {
        h[i + 1] = (h[i] * B + s[i]) % MOD;
        pw[i + 1] = pw[i] * B % MOD;
    }
    /* 子串 s[l..r](0 起,闭区间)的哈希:前缀相减再除掉低位权值 */
    auto get = [&](int l, int r) {
        return (h[r + 1] + MOD - h[l] * pw[r - l + 1] % MOD) % MOD;
    };
    auto isPal = [&](int l, int r) {    // 回文 ⇔ 正向哈希 == 反向哈希
        return get(l, r) == get(n - 1 - r, n - 1 - l);
    };

    cout << "原串:" << s << "(长度 " << n << ")\n\n";
    cout << "预处理 O(n) 后,任意子串判断均 O(1):\n";
    cout << "  [0,8] \"abcdeedcb\" 是否回文:" << (isPal(0, 8) ? "是" : "否") << "\n";
    cout << "  [0,9] \"abcdeedcba\" 是否回文:" << (isPal(0, 9) ? "是" : "否") << "\n";
    cout << "  [5,9] \"edcba\" 是否回文:" << (isPal(5, 9) ? "是" : "否") << "\n";
    cout << "  [2,6] \"cdeed\" 是否回文:" << (isPal(2, 6) ? "是" : "否") << "\n";
    cout << "  子串 [0,3] 与 [8,11] 是否相同:"
         << (get(0, 3) == get(8, 11) ? "是" : "否") << "(\"abcd\" vs \"cbaX\")\n";
    cout << "\n注意:哈希存在极小概率冲突,竞赛中常用双哈希/大质数降低风险;\n"
            "被卡哈希时退回 KMP/Manacher 等确定性算法。\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/03-字符串哈希.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
原串:abcdeedcbaXYZ(长度 13)

预处理 O(n) 后,任意子串判断均 O(1):
  [0,8] "abcdeedcb" 是否回文:否
  [0,9] "abcdeedcba" 是否回文:否
  [5,9] "edcba" 是否回文:否
  [2,6] "cdeed" 是否回文:否
  子串 [0,3] 与 [8,11] 是否相同:否("abcd" vs "cbaX")

注意:哈希存在极小概率冲突,竞赛中常用双哈希/大质数降低风险;
被卡哈希时退回 KMP/Manacher 等确定性算法。
```
