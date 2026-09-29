# 01-STL 容器速查

> 全部按 C++17 标准。复杂度写的是"平均/期望"情况。竞赛里能用 STL 就别手写——**写对比写快重要，STL 帮你保证写对**。

## 一、序列容器

### vector（动态数组，最常用）

```cpp
#include <vector>
vector<int> a;              // 空数组
vector<int> b(n, 0);        // n 个 0
vector<int> c = {1,2,3};
a.push_back(x);             // 尾部插入 O(1) 摊还
a.pop_back();               // 尾部删除 O(1)
a.size(); a.empty();        // 长度 / 是否为空
a.back(); a.front();        // 尾 / 首元素
a[i];                       // 随机访问 O(1)
sort(a.begin(), a.end());   // 排序
```

- **遍历**：`for (auto &x : a)`（加引用可改值）
- **二维**：`vector<vector<int>> g(n, vector<int>(m));`
- **去重**：`sort + unique + erase`

```cpp
sort(a.begin(), a.end());
a.erase(unique(a.begin(), a.end()), a.end());   // 去重，长度变小
```

- **删除指定位置**：`a.erase(a.begin() + i);` O(n)
- **注意**：`size()` 返回 `size_t`（无符号），与负数比较会出问题，`(int)a.size()` 更安全。

### string（字符串）

```cpp
string s = "abc";
s += 'd';                    // 拼接
s.substr(pos, len);          // 子串，O(len)
s.find("bc");                // 找不到返回 string::npos
s.size(); s.empty();
stoi(s); stoll(s);           // 字符串转整数
to_string(x);                // 整数转字符串
```

- 字符与数字互转：`s[i] - '0'`、`char('0' + x)`
- 读一行含空格：`getline(cin, s);`

### deque / list

| 容器 | 特点 | 常用 |
|---|---|---|
| deque | 双端队列，头尾 O(1) | `push_front / pop_front / push_back / pop_back`，可用下标访问 |
| list | 双向链表，插入删除 O(1) | 用得少，竞赛基本用不到 |

---

## 二、适配器容器

### stack（栈）

```cpp
stack<int> st;
st.push(x); st.pop(); st.top(); st.empty(); st.size();
```

### queue（队列）

```cpp
queue<int> q;
q.push(x); q.pop(); q.front(); q.back(); q.empty();
```

> 注意：**没有 `front()` 之外的下标访问**；`queue` 不能遍历。

### priority_queue（优先队列 = 堆）

```cpp
// 默认大根堆（最大值在 top）
priority_queue<int> pq;
pq.push(x); pq.top(); pq.pop();

// 小根堆：
priority_queue<int, vector<int>, greater<int>> pq_min;

// 自定义结构体排序（大根堆，按 val 降序）：
struct Node { int val, id; };
struct cmp { bool operator()(const Node&a, const Node&b) const { return a.val < b.val; } };
priority_queue<Node, vector<Node>, cmp> pq;
```

- 修改堆内元素：先 `top()` 取出、修改、`pop()` 再 `push()` 回去。

---

## 三、关联容器

### set / multiset（有序集合，红黑树）

```cpp
set<int> st;
st.insert(x);               // 插入 O(log n)，自动去重
st.erase(x);                // 删除 O(log n)
st.count(x);                // 是否存在（0/1）
st.find(x);                 // 迭代器，找不到返回 st.end()
st.lower_bound(x);          // 第一个 ≥ x 的迭代器
st.upper_bound(x);          // 第一个 > x 的迭代器
*st.begin(); *st.rbegin();  // 最小 / 最大元素
```

- **multiset**：允许重复，`st.count(x)` 返回个数。`erase(x)` 会删掉**所有** x，只想删一个要 `st.erase(st.find(x))`。

### map / unordered_map

```cpp
map<string, int> mp;        // 有序，key 按字典序，O(log n)
mp["apple"] = 3;            // 不存在则自动创建
mp.count(k);                // 是否存在 key
mp.erase(k);
for (auto &[k, v] : mp)     // 遍历（C++17 结构化绑定）
    cout << k << " " << v << "\n";

unordered_map<int,int> um;  // 无序哈希，平均 O(1)，key 需可哈希
```

- 竞赛经验：**数量大、只求 O(1) 时用 unordered_map**；需要有序遍历/二分时用 map。
- 对结构体用 unordered_map 需自写哈希，麻烦——**优先 map + 自定义比较**。

---

## 四、其他常用

### pair / tuple

```cpp
pair<int,int> p = {1,2};
p.first; p.second;
sort(v.begin(), v.end());   // 先按 first 后按 second 排

tuple<int,int,int> t = {1,2,3};
auto [a,b,c] = t;           // 解包
```

### array（定长数组）

```cpp
array<int, 3> a = {1,2,3};  // 栈上定长，比 vector 略快
```

### bitset（位集合，压位神器）

```cpp
bitset<100000> bs;
bs.set(i); bs.reset(i); bs.flip(i); bs.test(i);
bs.count();                 // 1 的个数
bs[i] = 1;
```

- 集合运算：`bs1 & bs2`、`|`、`^` 都是 O(位数/机器字长)，**十万级集合交并可秒过**。

---

## 五、复杂度速查表

| 容器 | 插入 | 删除 | 查找 | 有序遍历 | 备注 |
|---|---|---|---|---|---|
| vector | 尾 O(1) | 尾 O(1) | 按下标 O(1) | 有 | 中间插入 O(n) |
| deque | 头尾 O(1) | 头尾 O(1) | 按下标 O(1) | 有 | 中间 O(n) |
| stack/queue | O(1) | O(1) | 只访问端点 | 无 | 适配器 |
| priority_queue | O(log n) | O(log n) | 只访问堆顶 | 无 | 堆 |
| set/multiset | O(log n) | O(log n) | O(log n) | 有 | 红黑树 |
| map | O(log n) | O(log n) | O(log n) | 有 | 红黑树 |
| unordered_map/set | O(1) 平均 | O(1) 平均 | O(1) 平均 | **无** | 哈希 |
| bitset | O(1) | O(1) | O(1) | 无 | 位运算快 |

---

## 六、使用原则（避坑）

1. **迭代器失效**：对 vector 插入/删除后，之前的迭代器、下标可能失效——删完重新获取；
2. **`size()` 无符号**：`for (int i = 0; i < a.size(); i++)` 在 a 为空时没问题，但 `i < a.size() - 1` 会崩（无符号下溢），写成 `(int)a.size() - 1`；
3. **map 用 `[]` 会自动插入**：只想查不想建，用 `mp.count(k)` 或 `mp.find(k)`；
4. **priority_queue 不能遍历/改中间**：要改元素用 `set` 或自己维护；
5. **string 的 `find` 找不到返回 `npos`**：判断 `if (s.find(x) != string::npos)`，不要和 -1 比。
