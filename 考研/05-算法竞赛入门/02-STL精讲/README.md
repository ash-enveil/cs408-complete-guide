# 02-STL 精讲

> 算法竞赛（ACM/蓝桥杯/PAT/机试）的生产力核心就是 STL。本章按"特性 → 操作表格（含复杂度）→ 最小代码 → 竞赛用法 → 避坑"组织，是可当速查手册使用的一章。所有代码均可直接编译运行（`#include <bits/stdc++.h>` + `using namespace std;`）。

- [x] 章节主体完成（容器特性 + 操作复杂度表 + 完整 C++ 代码 + 例题）
- [ ] 习题：各容器配套刷题清单（目标 200 道）
- [ ] 整理错题

## 目录

1. [vector：动态数组](#一vector动态数组)
2. [string：竞赛骚操作](#二string竞赛骚操作)
3. [stack / queue / deque：容器适配器](#三stack--queue--deque容器适配器)
4. [priority_queue：堆](#四priority_queue堆)
5. [set / multiset / unordered_set](#五set--multiset--unordered_set)
6. [map / unordered_map](#六map--unordered_map)
7. [pair / tuple](#七pair--tuple)
8. [algorithm 库高频函数](#八algorithm-库高频函数)
9. [各容器大对比表](#九各容器大对比表)
10. [例题精选（完整代码 + 解析）](#十例题精选完整代码--解析)
11. [本章易错点汇总](#十一本章易错点汇总)

---

## 一、vector：动态数组

### 1.1 特性

- 底层是**连续内存**的动态数组，下标访问 `O(1)`；
- 尾部增删均摊 `O(1)`，中间插入/删除 `O(n)`；
- 空间不够时自动翻倍扩容，扩容会使**所有迭代器、指针、引用失效**。

### 1.2 常用操作（复杂度）

| 操作 | 写法 | 复杂度 | 说明 |
|---|---|---|---|
| 尾插 | `v.push_back(x)` / `v.emplace_back(x)` | 均摊 O(1) | emplace 原地构造，省一次拷贝 |
| 尾删 | `v.pop_back()` | O(1) | 先 back() 取值再 pop |
| 访问 | `v[i]` / `v.at(i)` | O(1) | at 越界抛异常，[] 越界是未定义行为 |
| 首尾元素 | `v.front()` / `v.back()` | O(1) | — |
| 大小 / 判空 | `v.size()` / `v.empty()` | O(1) | size() 返回无符号数，减法需强转 |
| 中途插入 | `v.insert(pos, x)` | O(n) | pos 是迭代器 |
| 中途删除 | `v.erase(pos)` / `v.erase(l, r)` | O(n) | 返回**下一个有效迭代器** |
| 清空 | `v.clear()` | O(n) | size 归 0，capacity 不变 |
| 预分配 | `v.reserve(n)` | O(n) | 只分配空间不改 size |
| 改大小 | `v.resize(n, val)` | O(n) | 多退少补 |

### 1.3 最小代码示例

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    vector<int> v = {3, 1, 4, 1, 5};
    v.push_back(9);                     // 尾插
    v.pop_back();                       // 尾删

    for (int x : v) cout << x << " ";   // 范围 for 遍历最常用

    // 二维 vector（建图/DP 表常用）
    int n = 3, m = 4;
    vector<vector<int>> g(n, vector<int>(m, 0));

    // 变长邻接表
    vector<vector<int>> adj(n + 1);
    adj[1].push_back(2);
    return 0;
}
```

### 1.4 竞赛经典用法

1. **代替定长数组**：运行期才知道大小时直接用 `vector<int> a(n)`。
2. **邻接表存图**：`vector<int> g[N]` 加边 `g[u].push_back(v)`。
3. **reserve 优化**：已知要 push_back 约 n 次时先 `v.reserve(n)`，避免反复扩容。

### 1.5 避坑点

- `v.size()` 返回 `size_t`（无符号），`(int)v.size() - 1` 在空 vector 上会得到巨大正数。
- `v[i]` 越界不报错（未定义行为，可能 WA/RE）；调试期可换 `v.at(i)` 定位异常。
- 扩容后旧迭代器全部失效；push_back 循环里不要缓存 `v.end()`。

---

## 二、string：竞赛骚操作

与 `01-数据结构/01-串` 章衔接：考研侧重 KMP 等匹配算法，竞赛侧重**字符串处理工具化**。string 本质是 `vector<char>` 的特化，支持大部分 vector 操作。

### 2.1 常用操作（复杂度）

| 操作 | 写法 | 复杂度 | 说明 |
|---|---|---|---|
| 拼接 | `s + t` / `s += t` | O(len) | += 比 + 快 |
| 取子串 | `s.substr(pos, len)` | O(len) | 省略 len 取到末尾 |
| 查找 | `s.find(t)` | O(n·m) 朴素 | 找不到返回 `string::npos` |
| 反转 | `reverse(s.begin(), s.end())` | O(n) | 来自 algorithm |
| 字典序比较 | `s < t` / `s == t` | O(n) | 按 ASCII 字典序 |
| 长度 | `s.size()` / `s.length()` | O(1) | 两者等价 |
| 转数字 | `stoi(s)` / `stoll(s)` / `stod(s)` | O(n) | int / long long / double |
| 数字转串 | `to_string(x)` | O(位数) | 整数小数都行 |
| 插入/删除 | `s.insert(pos, t)` / `s.erase(pos, len)` | O(n) | — |
| 读入整行 | `getline(cin, s)` | O(n) | 含空格读入 |

### 2.2 最小代码示例

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    string s = "hello";
    s += " world";
    reverse(s.begin(), s.end());        // dlrow olleh

    string a = "apple", b = "apply";
    cout << (a < b) << "\n";            // 1：e < y
    // 字符串与数字互转
    int x = stoi("12345");
    long long y = stoll("9999999999");
    string t = to_string(3.14);         // "3.140000"
    // 查找子串
    string h = "ababcab";
    int p = h.find("abc");              // p = 2
    if (h.find("xyz") == string::npos) cout << "不存在\n";
    return 0;
}
```

### 2.3 竞赛经典用法

1. **大数相加/高精度**：当 `long long` 不够时，用 string 模拟竖式运算。
2. **按字典序排序**：`sort(a, a+n)` 对 string 数组默认就是字典序。
3. **回文判定**：`s == string(s.rbegin(), s.rend())`。

### 2.4 避坑点

- `s.find(t)` 返回值要**先和 `string::npos` 比较**再当下标使用。
- `stoi` 遇到非法字符抛 `invalid_argument`，竞赛数据非法时可能 RE。
- 频繁拼接大字符串时 `s = s + c` 是 O(n) 每次，改用 `s += c` 或 `s.push_back(c)`。

---

## 三、stack / queue / deque：容器适配器

### 3.1 特性

stack / queue 是**容器适配器**——在底层容器（默认 deque）上限制接口：stack 只能栈顶进出（LIFO），queue 只能队尾进队头出（FIFO）。deque 是双端队列，两端都支持 O(1) 增删。

**竞赛场景**：DFS 手写栈、BFS 队列、滑动窗口最值用 deque（单调队列）。

### 3.2 常用操作（复杂度全为 O(1)）

| 操作 | stack | queue | deque |
|---|---|---|---|
| 入 | `push(x)`（栈顶） | `push(x)`（队尾） | `push_back/push_front` |
| 出 | `pop()`（栈顶） | `pop()`（队头） | `pop_back/pop_front` |
| 看 | `top()` | `front()` / `back()` | `front()` / `back()` / `d[i]` |
| 判空 | `empty()` | `empty()` | `empty()` |
| 大小 | `size()` | `size()` | `size()` |

**注意**：pop() 不返回值，必须先 top/front 取值再 pop；对空容器 top/pop 是未定义行为。

### 3.3 最小代码示例

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    // --- stack：括号匹配 ---
    string s = "(()())";
    stack<char> stk;
    bool ok = true;
    for (char c : s) {
        if (c == '(') stk.push(c);
        else {
            if (stk.empty()) { ok = false; break; }
            stk.pop();
        }
    }
    if (!stk.empty()) ok = false;
    cout << (ok ? "匹配" : "不匹配") << "\n";

    // --- queue：BFS 骨架 ---
    vector<vector<int>> g(7);      // 假设已建边
    vector<int> dist(7, -1);
    queue<int> q;
    dist[1] = 0; q.push(1);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int v : g[u])
            if (dist[v] == -1) { dist[v] = dist[u] + 1; q.push(v); }
    }

    // --- deque：滑动窗口最大值（单调队列 O(n)）---
    vector<int> a = {1, 3, -1, -3, 5, 3, 6, 7};
    int k = 3;
    deque<int> dq;                   // 存下标，对应值单调递减
    for (int i = 0; i < (int)a.size(); i++) {
        while (!dq.empty() && dq.front() <= i - k) dq.pop_front();
        while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
        dq.push_back(i);
        if (i >= k - 1) cout << a[dq.front()] << " ";
    }
    return 0;
}
```

### 3.4 避坑点

- stack 没有 `clear()`，清空用 `while (!s.empty()) s.pop();` 或 `stack<int>().swap(s)`。
- stack/queue **没有迭代器，不能遍历**；想遍历就换 deque。
- deque 支持下标 `d[i]` 但**不保证连续内存**，且中间插入是 O(n)。

---

## 四、priority_queue：堆

### 4.1 特性

- 底层是**堆**（默认 vector + 堆算法），队首永远是**优先级最高**的元素；
- **默认大根堆**（top() 是最大值）；插入/删除 O(log n)，取顶 O(1)；
- 不能遍历、不能修改中间元素、不支持按值删除任意元素。

### 4.2 大根堆 / 小根堆三种写法

```cpp
priority_queue<int> pq1;                              // 大根堆（默认）
priority_queue<int, vector<int>, greater<int>> pq2;   // 小根堆（写法一）
// 写法二：存负数取反（不用 greater）
// 写法三：自定义结构体重载比较（见下）
```

### 4.3 常用操作

| 操作 | 复杂度 |
|---|---|
| `push(x)` / `emplace(...)` | O(log n) |
| `top()` | O(1) |
| `pop()` | O(log n) |
| `size()` / `empty()` | O(1) |

### 4.4 最小代码示例

```cpp
#include <bits/stdc++.h>
using namespace std;

struct Node {
    int val, id;
    bool operator<(const Node& o) const {   // 大根堆：val 大者在上
        return val < o.val;                 // 想要小根堆写 return val > o.val;
    }
};

int main() {
    priority_queue<int> pq;                 // 大根堆
    pq.push(3); pq.push(1); pq.push(4); pq.push(1); pq.push(5);
    cout << pq.top() << "\n";               // 5（最大值！）

    priority_queue<int, vector<int>, greater<int>> mnq;  // 小根堆
    mnq.push(3); mnq.push(1); mnq.push(4);
    cout << mnq.top() << "\n";              // 1

    // pair 存堆：默认按 first 再 second
    priority_queue<pair<int,int>> hp;
    hp.push({2, 100}); hp.push({5, 1});
    cout << hp.top().second << "\n";        // 1（first=5 最大）
    return 0;
}
```

### 4.5 竞赛经典用法

1. **第 K 大 / 动态中位数**：维护大小为 k 的小根堆。
2. **合并果子（哈夫曼）**：每次取两个最小合并再放回。
3. **Dijkstra 堆优化**（预告）：堆中存 `pair<距离, 顶点>` 小根堆，复杂度 O((n+e)·log n)。

### 4.6 避坑点

- **top() 是最大值**（默认大根堆）！要小根堆必须写 `greater<int>`。
- 结构体重载 `operator<` 与 sort 的 cmp 方向**相反**，极易写反。
- 堆中"懒删除"：无法删除任意元素，可打标记取顶时跳过。

---

## 五、set / multiset / unordered_set

### 5.1 特性对比

| 容器 | 底层结构 | 有序性 | 允许重复 | 查/增/删 |
|---|---|---|---|---|
| `set` | 红黑树（平衡 BST） | 按 key 升序 | 否 | O(log n) |
| `multiset` | 红黑树 | 按 key 升序 | **是** | O(log n) |
| `unordered_set` | 哈希表 | 无序 | 否 | 平均 O(1)，最坏 O(n) |

### 5.2 常用操作

| 操作 | 写法 | 复杂度（set） | 说明 |
|---|---|---|---|
| 插入 | `s.insert(x)` | O(log n) | set 中已存在则无效 |
| 删除（按值） | `s.erase(x)` | O(log n) | multiset 会删掉**所有**等于 x 的 |
| 删除（按迭代器） | `s.erase(it)` | O(log n) | multiset 只删一个 |
| 查找 | `s.find(x)` | O(log n) | 找不到返回 `s.end()` |
| 判存在 | `s.count(x)` | O(log n) | set 返回 0/1；multiset 返回个数 |
| 首个 ≥ x | `s.lower_bound(x)` | O(log n) | 返回迭代器 |
| 首个 > x | `s.upper_bound(x)` | O(log n) | 返回迭代器 |
| 最小/最大 | `*s.begin()` / `*s.rbegin()` | O(1) | 利用有序性 |

### 5.3 最小代码示例

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    // set：自动去重 + 自动排序
    set<int> s;
    s.insert(3); s.insert(1); s.insert(3); s.insert(5);
    for (int x : s) cout << x << " ";    // 1 3 5

    if (s.find(7) == s.end()) cout << "7 不存在\n";

    auto it = s.lower_bound(3);          // 指向 3（首个 >= 3）
    it = s.upper_bound(3);               // 指向 5（首个 > 3）
    cout << *s.rbegin() << "\n";         // 5（最大元素）
    // multiset：允许重复
    multiset<int> ms;
    ms.insert(2); ms.insert(2); ms.insert(3);
    ms.erase(2);                         // 删掉所有 2！
    ms.insert(2); ms.insert(2);
    auto it2 = ms.find(2);
    if (it2 != ms.end()) ms.erase(it2);  // 只删迭代器指向的那一个
    return 0;
}
```

### 5.4 竞赛经典用法

1. **去重后查排名**：`set<int>` 去重排序 + 转 vector 二分。
2. **动态维护有序序列**：查询第 k 小/前驱后继。
3. **multiset 当可删堆用**：删除任意值 O(log n)，弥补 priority_queue 短板。

### 5.5 避坑点

- **multiset.erase(x) 删全部**！只删一个用 `ms.erase(ms.find(x))`。
- set 元素**不可修改**（key 变了破坏红黑树），想改先删再插。
- `lower_bound` 找不到返回 `end()`，解引用前必须判空。

---

## 六、map / unordered_map

### 6.1 特性

- `map`：key 有序的键值对（红黑树），查/增/删 O(log n)；
- `unordered_map`：key 无序（哈希表），平均 O(1)；
- key 唯一，重复插入同 key 用 `[]` 会覆盖，用 `insert` 会无效。

### 6.2 常用操作

| 操作 | 写法 | 复杂度（map） | 说明 |
|---|---|---|---|
| 插入/赋值 | `mp[key] = val` | O(log n) | key 不存在会**自动插入**默认值 |
| 插入 | `mp.insert({k, v})` | O(log n) | 已存在则不覆盖 |
| 查找 | `mp.find(k)` | O(log n) | 找不到返回 `mp.end()` |
| 判存在 | `mp.count(k)` | O(log n) | 0 或 1 |
| 删除 | `mp.erase(k)` / `mp.erase(it)` | O(log n) | — |
| 遍历 | `for (auto [k, v] : mp)` | O(n) | map 按 key 升序输出 |
| 键二分 | `mp.lower_bound(k)` | O(log n) | unordered_map 没有 |

### 6.3 最小代码示例

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    // map：统计词频（按 key 升序输出）
    map<string, int> cnt;
    string words[] = {"apple", "banana", "apple", "orange", "banana", "apple"};
    for (auto& w : words) cnt[w]++;      // [] 不存在时自动插入 0 再自增

    for (auto [k, v] : cnt)              // C++17 结构化绑定
        cout << k << ": " << v << "\n";

    // count 判存在（不要用 mp[k] 判！会插入）
    if (cnt.count("grape")) cout << "有 grape\n";

    // map 按 key 有序：可以做 key 的二分
    map<int, string> m2 = {{1, "a"}, {3, "b"}, {7, "c"}};
    auto lb = m2.lower_bound(4);         // 指向 key=7（首个 >= 4）
    return 0;
}
```

### 6.4 竞赛经典用法

1. **离散化/哈希映射**：把大范围数映射成 0..n-1 小下标。
2. **统计出现次数**：`cnt[x]++` 一行解决。
3. **map 当平衡树**：利用 key 有序查"≥ x 的最小 key"。

### 6.5 避坑点

- **`mp[k]` 会插入**：只查询用 `count` / `find`；否则 map 越变越大。
- `unordered_map` **会被卡哈希**退化为 O(n)：CF 等比赛需自定义哈希，或换 map。
- 遍历时 erase 当前元素：`it = mp.erase(it)`（返回下一个迭代器）。

---

## 七、pair / tuple

### 7.1 特性

- `pair<T1, T2>`：二元组，字段为 `first` / `second`；
- `tuple<T...>`：多元组，用 `get<i>(t)` 访问；
- 内置了**字典序比较**：先比 first，相等再比 second——sort 对 pair 默认排序的依据。

### 7.2 最小代码示例

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    // pair
    pair<int, string> p = {1, "one"};
    p = make_pair(2, "two");
    cout << p.first << " " << p.second << "\n";

    // sort 默认先按 first 再按 second 升序
    vector<pair<int,int>> v = {{2, 1}, {1, 5}, {2, 0}};
    sort(v.begin(), v.end());             // {(1,5),(2,0),(2,1)}

    // pair 作为 map 的 key
    map<pair<int,int>, int> grid;
    grid[{0, 0}] = 1;

    // tuple：多元组
    tuple<int, string, double> t = make_tuple(1, "pi", 3.14);
    cout << get<0>(t) << "\n";
    auto [id, name, val] = t;             // C++17 结构化绑定
    return 0;
}
```

### 7.3 竞赛经典用法

1. **多关键字排序**：直接存 pair 用默认字典序比较，免写 cmp。
2. **图存边权**：`vector<pair<int,int>> g[N]`，存 `{邻点, 边权}`。
3. **返回多个值**：函数返回 `pair` 或 `tuple`。

### 7.4 避坑点

- 嵌套 pair 可读性差，三层以上建议写 struct。
- `tuple` 的 `get<i>` 下标必须是**编译期常量**，不能用变量。

---

## 八、algorithm 库高频函数

### 8.1 函数速查表

| 函数 | 作用 | 复杂度 | 返回值/说明 |
|---|---|---|---|
| `sort(first, last, cmp)` | 排序 | O(n log n) | cmp 省略为升序；**必须严格弱序** |
| `stable_sort` | 稳定排序 | O(n log n) | 相等元素保持原相对顺序 |
| `reverse(first, last)` | 反转区间 | O(n) | — |
| `next_permutation(first, last)` | 下一个全排列 | O(n) | 需先升序排序；有下一个返回 true |
| `lower_bound(first, last, x)` | 首个 ≥ x 位置 | O(log n) | **前提：区间有序**；返回迭代器 |
| `upper_bound(first, last, x)` | 首个 > x 位置 | O(log n) | 减 begin() 得下标 |
| `binary_search(first, last, x)` | 是否存在 | O(log n) | 返回 bool |
| `max_element / min_element` | 最值位置 | O(n) | 返回迭代器，取值要 `*` |
| `accumulate(first, last, init)` | 求和 | O(n) | 在 `<numeric>`；init 决定类型 |
| `count(first, last, x)` | 统计 x 个数 | O(n) | — |
| `fill(first, last, val)` | 区间赋值 | O(n) | — |
| `unique(first, last)` | 相邻去重 | O(n) | 返回新逻辑末尾；**需先排序** |

### 8.2 最小代码示例

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    vector<int> a = {5, 2, 8, 2, 1, 9};

    // sort：默认升序；降序两种写法
    sort(a.begin(), a.end());
    sort(a.begin(), a.end(), greater<int>());       // 降序

    // 自定义比较：分数降序，同分按学号升序
    struct Stu { int id, score; };
    vector<Stu> stus = {{1, 90}, {2, 90}, {3, 85}};
    sort(stus.begin(), stus.end(), [](const Stu& x, const Stu& y) {
        if (x.score != y.score) return x.score > y.score;   // 不能写 >=
        return x.id < y.id;
    });

    // next_permutation：全排列枚举（n <= 9）
    vector<int> p = {1, 2, 3};
    do { for (int x : p) cout << x; cout << " "; }
    while (next_permutation(p.begin(), p.end()));
    // 输出：123 132 213 231 312 321

    // lower_bound / upper_bound：有序数组二分
    vector<int> b = {1, 3, 5, 7, 9};
    int pos = lower_bound(b.begin(), b.end(), 5) - b.begin();   // 2

    // 去重套路：sort + unique + erase
    vector<int> c = {3, 1, 3, 2, 1};
    sort(c.begin(), c.end());
    c.erase(unique(c.begin(), c.end()), c.end());   // c = {1, 2, 3}

    long long sum = accumulate(a.begin(), a.end(), 0LL);  // 0LL 保证 long long
    return 0;
}
```

### 8.3 避坑点

- `lower_bound` 系列**只能用于有序区间**。
- `unique` 只去**相邻**重复且不改大小，必须 `sort` 后配合 `erase`。
- `accumulate` 初值写 `0LL` 防 int 溢出；sort 的 cmp 不能带等号（非严格弱序是 UB）。

---

## 九、各容器大对比表

| 容器 | 底层结构 | 有序性 | 随机访问 | 头部增删 | 尾部增删 | 中间增删 | 查找 | 典型场景 |
|---|---|---|---|---|---|---|---|---|
| `vector` | 动态数组 | 否 | **O(1)** | O(n) | 均摊 O(1) | O(n) | O(n) | 万能数组、邻接表 |
| `string` | 字符数组 | 否 | O(1) | O(n) | O(1) | O(n) | O(n·m) | 字符串处理 |
| `deque` | 分段连续 | 否 | O(1) | **O(1)** | **O(1)** | O(n) | O(n) | 滑动窗口、BFS |
| `stack` | 适配器(deque) | 否 | ✗ | 仅栈顶 O(1) | — | ✗ | ✗ | 括号匹配、DFS |
| `queue` | 适配器(deque) | 否 | ✗ | 队头 O(1) | 队尾 O(1) | ✗ | ✗ | BFS、拓扑排序 |
| `priority_queue` | 堆(vector) | 仅堆顶 | ✗ | ✗ | O(log n) | ✗ | 堆顶 O(1) | 第 K 大、Dijkstra |
| `set` | 红黑树 | **升序** | ✗ | ✗ | ✗ | O(log n) | **O(log n)** | 去重排序、前驱后继 |
| `multiset` | 红黑树 | 升序 | ✗ | ✗ | ✗ | O(log n) | O(log n) | 可重复的动态有序集 |
| `unordered_set` | 哈希表 | 无序 | ✗ | ✗ | ✗ | 平均 O(1) | **平均 O(1)** | 快速判重 |
| `map` | 红黑树 | 按 key 升序 | ✗ | ✗ | ✗ | O(log n) | O(log n) | 词频统计、有序映射 |
| `unordered_map` | 哈希表 | 无序 | ✗ | ✗ | ✗ | 平均 O(1) | 平均 O(1) | 海量计数 |

**选择口诀**：要下标选 vector；要 LIFO/FIFO 选 stack/queue；要双端选 deque；要最值选 priority_queue；要有序去重选 set；要计数选 map；要快选 unordered_*。

---

## 十、例题精选（完整代码 + 解析）

### 例题 1：第 K 大元素（priority_queue）

**题意**：给定 n 个数，求第 k 大的值。n ≤ 1e5。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n, k; cin >> n >> k;
    priority_queue<int, vector<int>, greater<int>> pq;  // 小根堆
    for (int i = 0, x; i < n; i++) {
        cin >> x; pq.push(x);
        if ((int)pq.size() > k) pq.pop();   // 只保留最大的 k 个
    }
    cout << pq.top() << "\n";               // 堆顶即第 k 大
    return 0;
}
```

**解析**：维护大小为 k 的**小根堆**，堆里始终是"目前见过的最大的 k 个数"，堆顶就是这 k 个里最小的——即全局第 k 大。复杂度 O(n log k)。注意若写成大根堆会求得"第 k 小"，方向极易搞反。

### 例题 2：词频统计（map）

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; cin >> n;
    map<string, int> cnt;
    for (int i = 0; i < n; i++) {
        string w; cin >> w;
        cnt[w]++;                       // 不存在则插入 0 再自增
    }
    for (auto [k, v] : cnt) cout << k << ": " << v << "\n";
    return 0;
}
```

**解析**：`cnt[w]++` 一行完成统计。map 按 key 升序输出；若要按次数排序，把 `{次数, 单词}` 存入 vector 后用 pair 字典序排序。

### 例题 3：set 去重后二分查询

**题意**：n 个数去重升序，回答 q 次询问：有多少个数 ≤ x。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n, q; cin >> n;
    set<int> s;
    for (int i = 0, x; i < n; i++) { cin >> x; s.insert(x); }
    vector<int> a(s.begin(), s.end());  // set 不支持随机访问，转 vector 才能 O(log n) 二分
    cin >> q;
    while (q--) {
        int x; cin >> x;
        cout << upper_bound(a.begin(), a.end(), x) - a.begin() << "\n";
    }
    return 0;
}
```

**解析**：set 负责去重排序；但 set 的迭代器是双向的，`distance` 是 O(n)。转成 vector 后用 `upper_bound - begin()` 得 O(log n)。

### 例题 4：滑动窗口最大值（deque 单调队列）

**题意**：数组 a[1..n]，窗口大小 k，输出每个窗口的最大值。n ≤ 1e6，要求 O(n)。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    int n, k; cin >> n >> k;
    vector<int> a(n);
    for (auto& x : a) cin >> x;
    deque<int> dq;   // 存下标，对应值从队头到队尾单调递减
    for (int i = 0; i < n; i++) {
        while (!dq.empty() && dq.front() <= i - k) dq.pop_front();  // 过期出队
        while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();  // 比新元素小的再无机会
        dq.push_back(i);
        if (i >= k - 1) cout << a[dq.front()] << " \n"[i == n - 1];
    }
    return 0;
}
```

**解析**：单调队列核心——"**如果一个元素比新元素小且比新元素先出窗，那它永远不可能是答案**"，直接弹出。每个元素至多进出队各一次，总 O(n)。

### 例题 5：合并果子（priority_queue 小根堆 / Huffman）

**题意**：n 堆果子，每次合并两堆代价为两堆重量之和，求最小总代价。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; cin >> n;
    priority_queue<long long, vector<long long>, greater<long long>> pq;
    for (int i = 0, x; i < n; i++) { cin >> x; pq.push(x); }
    long long ans = 0;
    while (pq.size() > 1) {
        long long a = pq.top(); pq.pop();
        long long b = pq.top(); pq.pop();
        ans += a + b;
        pq.push(a + b);
    }
    cout << ans << "\n";
    return 0;
}
```

**解析**：哈夫曼贪心——每次合并当前**最小**的两堆最优。注意代价总和可能爆 int，必须开 `long long`。

### 例题 6：离散化（vector + sort + unique）

**题意**：n 个数（值域 ±1e9），替换为排名（从 1 开始，相同数同排名）。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; cin >> n;
    vector<int> a(n);
    for (auto& x : a) cin >> x;
    vector<int> b = a;
    sort(b.begin(), b.end());
    b.erase(unique(b.begin(), b.end()), b.end());
    for (int i = 0; i < n; i++) {
        a[i] = lower_bound(b.begin(), b.end(), a[i]) - b.begin() + 1;
        cout << a[i] << " ";
    }
    return 0;
}
```

**解析**："排序 + 去重 + 二分"三板斧是竞赛离散化标准模板，比 map 版常数更小。

---

## 十一、本章易错点汇总

1. **vector 越界**：`v[i]` 越界是未定义行为；空 vector 上 `v.size() - 1` 因无符号数变巨大值，先 `(int)v.size()`。
2. **vector 扩容**：扩容后迭代器/指针/引用全部失效；循环中不要缓存 `v.end()`。
3. **遍历时 erase 迭代器失效**：正确写法 `it = c.erase(it);`（erase 返回下一个有效迭代器），而不是 `c.erase(it++);`。
4. **priority_queue 默认大根堆**：top() 是**最大**值；要小根堆必须显式写 `greater<int>`。
5. **堆比较方向与 sort 相反**：结构体重载 `operator<` 时，`return a.x < b.x` 表示 x 大者优先级高（在堆顶），与 sort 的 cmp 语义相反，必写错率第一名。
6. **map 的 [] 判存在会插入**：`if (mp[k])` 会把 k 插入 map！只查询用 `mp.count(k)` 或 `mp.find(k)`。
7. **multiset.erase(x) 删全部**：删除所有等于 x 的元素；只删一个用 `ms.erase(ms.find(x))`。
8. **unordered_map 被卡哈希**：恶意数据可使哈希表退化为 O(n)，CF 等赛事需自定义哈希（`splitmix64` + 随机种子），或换 map。
9. **sort 比较函数必须严格弱序**：cmp 写 `a <= b`（带等号）是 UB，可能死循环/RE；相等时必须返回 false。
10. **next_permutation 需先升序**：初始序列不升序会漏掉字典序更小的排列；想枚举全排列先 `sort`。
11. **lower_bound 要求区间有序**：无序区间上二分结果无意义；返回的是**迭代器**，求下标需 `- begin()`。
12. **unique 只去相邻重复且不改大小**：必须 `sort` 后配合 `erase(unique(...), end())` 才完成真正去重。
13. **stack/queue 的 pop() 不返回值**：先 `top()/front()` 取值再 `pop()`；对空容器调用是 UB。
14. **accumulate 初值决定结果类型**：求 long long 和必须写 `accumulate(first, last, 0LL)`，写 0 会 int 溢出。
15. **string::find 返回值**：找不到返回 `string::npos`（-1 的无符号形式），必须先与 npos 比较再用作下标。

---

## 附:可运行演示

> 下列程序均在交付时真实编译运行过(g++/clang, `-std=c++17 -O2 -Wall` 零警告),输出为**实际运行结果**而非手写;源文件存于本目录 [演示/](演示/) 下,可直接复制运行。竞赛场上可统一改用 `#include <bits/stdc++.h>`(GCC 提供)。


### 演示 1:priority_queue 大小根堆 + 合并果子([演示/01-堆与自定义比较.cpp](演示/01-堆与自定义比较.cpp))

**演示点**:默认大根堆、greater 三参数小根堆、结构体自定义比较器、堆做"合并果子"(哈夫曼思想)的全过程。

```cpp
// 演示 1:priority_queue 大小根堆 + 合并果子(哈夫曼思想)
// 编译:g++ -std=c++17 -O2 01-堆与自定义比较.cpp -o demo && ./demo
#include <iostream>
#include <queue>
#include <vector>
#include <functional>
using namespace std;

/* 自定义比较:让 Fruit 按 w 升序(小根堆)。口诀:与 sort 相反,"a 优先级低于 b"返回 true */
struct Fruit { int w; };
struct CmpFruit {
    bool operator()(const Fruit &a, const Fruit &b) const { return a.w > b.w; }
};

int main() {
    priority_queue<int> maxHeap;                              // 大根堆(默认)
    priority_queue<int, vector<int>, greater<int>> minHeap;   // 小根堆(三参数模板)
    for (int x : {3, 1, 4, 1, 5}) { maxHeap.push(x); minHeap.push(x); }
    cout << "大根堆依次弹出:";
    while (!maxHeap.empty()) { cout << maxHeap.top() << " "; maxHeap.pop(); }
    cout << "\n小根堆依次弹出:";
    while (!minHeap.empty()) { cout << minHeap.top() << " "; minHeap.pop(); }

    /* 应用:合并果子 —— 每次合并两堆代价为两堆之和,求最小总代价 */
    priority_queue<int, vector<int>, greater<int>> q;
    priority_queue<Fruit, vector<Fruit>, CmpFruit> fq;        // 结构体小根堆写法演示
    for (int x : {1, 2, 3, 4, 8}) { q.push(x); fq.push({x}); }
    cout << "\n结构体小根堆堆顶:" << fq.top().w << "\n";
    cout << "合并果子过程:\n";
    long long cost = 0;
    while (q.size() > 1) {
        int a = q.top(); q.pop();
        int b = q.top(); q.pop();
        cost += a + b;
        cout << "  合并 " << a << " + " << b << " = " << a + b
             << ",累计代价 " << cost << "\n";
        q.push(a + b);
    }
    cout << "最小总代价:" << cost << "\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/01-堆与自定义比较.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
大根堆依次弹出:5 4 3 1 1 
小根堆依次弹出:1 1 3 4 5 
结构体小根堆堆顶:1
合并果子过程:
  合并 1 + 2 = 3,累计代价 3
  合并 3 + 3 = 6,累计代价 9
  合并 4 + 6 = 10,累计代价 19
  合并 8 + 10 = 18,累计代价 37
最小总代价:37
```


### 演示 2:map 词频统计 + set 去重([演示/02-map-set统计与去重.cpp](演示/02-map-set统计与去重.cpp))

**演示点**:map 下标访问自动建键、按 key 有序遍历、C++17 结构化绑定、set 构造去重、count 查找。

```cpp
// 演示 2:map 词频统计 + set 去重 —— 关联容器最常用的两个套路
// 编译:g++ -std=c++17 -O2 02-map-set统计与去重.cpp -o demo && ./demo
#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <set>
using namespace std;

int main() {
    vector<string> words = {"apple", "banana", "apple", "cherry",
                            "banana", "apple", "date", "cherry"};

    /* map 统计词频:遍历时自动按 key 字典序升序 */
    map<string, int> cnt;
    for (auto &w : words) cnt[w]++;          // 不存在时自动创建并置 0
    cout << "词频统计(map 按 key 升序):\n";
    for (auto &[w, c] : cnt)                  // C++17 结构化绑定
        cout << "  " << w << " 出现 " << c << " 次\n";

    /* set 去重:构造时迭代器区间直接建集合 */
    set<string> uniq(words.begin(), words.end());
    cout << "去重后共 " << uniq.size() << " 种单词\n";

    /* 查找:count 返回 0/1;find 返回迭代器 */
    cout << "count(apple) = " << cnt.count("apple")
         << ",count(pear) = " << cnt.count("pear") << "\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/02-map-set统计与去重.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
词频统计(map 按 key 升序):
  apple 出现 3 次
  banana 出现 2 次
  cherry 出现 2 次
  date 出现 1 次
去重后共 4 种单词
count(apple) = 1,count(pear) = 0
```


### 演示 3:algorithm 高频函数一屏速演([演示/03-algorithm函数速演.cpp](演示/03-algorithm函数速演.cpp))

**演示点**:sort、lower_bound/upper_bound 计数、unique 去重(须先排序)、reverse、max/min_element、accumulate。

```cpp
// 演示 3:algorithm 高频函数一屏速演 —— 每个都是赛场常客
// 编译:g++ -std=c++17 -O2 03-algorithm函数速演.cpp -o demo && ./demo
#include <iostream>
#include <vector>
#include <algorithm>
#include <numeric>
using namespace std;

void show(const char *tag, const vector<int> &v) {
    cout << tag << ":";
    for (int x : v) cout << " " << x;
    cout << "\n";
}

int main() {
    vector<int> v = {5, 2, 8, 2, 9, 1, 5, 5};
    show("原始      ", v);

    sort(v.begin(), v.end());
    show("sort 后   ", v);

    /* 有序序列上的二分:lower_bound 第一个 >= x,upper_bound 第一个 > x */
    cout << "lower_bound(5) 下标 = " << lower_bound(v.begin(), v.end(), 5) - v.begin()
         << ",upper_bound(5) 下标 = " << upper_bound(v.begin(), v.end(), 5) - v.begin() << "\n";
    cout << "5 的个数 = upper − lower = "
         << upper_bound(v.begin(), v.end(), 5) - lower_bound(v.begin(), v.end(), 5) << "\n";

    /* unique 只把重复元素挪到尾部并返回新逻辑尾,需先有序;配合 erase/resize 收缩 */
    int n = (int)(unique(v.begin(), v.end()) - v.begin());
    v.resize(n);
    show("unique 后 ", v);

    vector<int> w = v;
    reverse(w.begin(), w.end());
    show("reverse 后", w);

    cout << "max = " << *max_element(v.begin(), v.end())
         << ",min = " << *min_element(v.begin(), v.end())
         << ",sum = " << accumulate(v.begin(), v.end(), 0) << "\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/03-algorithm函数速演.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
原始      : 5 2 8 2 9 1 5 5
sort 后   : 1 2 2 5 5 5 8 9
lower_bound(5) 下标 = 3,upper_bound(5) 下标 = 6
5 的个数 = upper − lower = 3
unique 后 : 1 2 5 8 9
reverse 后: 9 8 5 2 1
max = 9,min = 1,sum = 25
```
