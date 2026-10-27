# 01-C++基础语法

> 算法竞赛入门第一章。面向已掌握 C 语言（408 水平）的读者，目标是快速切换到 C++ 竞赛写法。本章围绕"C 到 C++ 的竞赛迁移"组织：程序骨架、高速输入输出、引用、结构体自定义排序、string、内置函数、类型溢出与调试习惯。学完后应能写出规范、不 TLE、不 RE 的竞赛代码。

- [x] 章节主体完成（概念 + 可编译 C++ 代码 + 对比表格 + 例题）
- [ ] 习题：把 408 数据结构 C 代码改写为竞赛 C++ 风格
- [ ] 整理错题

## 目录

1. [竞赛程序骨架](#一竞赛程序骨架)
2. [输入输出](#二输入输出)
3. [引用](#三引用)
4. [结构体与自定义排序](#四结构体与自定义排序)
5. [运算符重载](#五运算符重载)
6. [string 类](#六string-类)
7. [常用内置函数](#七常用内置函数)
8. [类型与溢出](#八类型与溢出)
9. [调试与对拍](#九调试与对拍)
10. [本章易错点汇总](#十本章易错点汇总)

---

## 一、竞赛程序骨架

C 的竞赛骨架是 `#include <stdio.h>` + `int main(void)`；C++ 竞赛骨架固定为以下几行，务必形成肌肉记忆：

```cpp
#include <bits/stdc++.h>   // 万能头文件：包含竞赛所需几乎全部标准库头文件
using namespace std;       // 免去 std:: 前缀（竞赛惯例，工程代码不要学）
int main() {
    ios::sync_with_stdio(false);  // 关闭 C++ 流与 C 流的同步，cin/cout 提速
    cin.tie(nullptr);             // 解除 cin 对 cout 的绑定刷新
    int a, b;
    cin >> a >> b;
    cout << a + b << "\n";   // "\n" 比 endl 快：endl 会强制刷新缓冲区
    return 0;                // 返回 0 表示正常结束；评测机靠返回值判断进程状态
}
```

**要点解析**：

- `#include <bits/stdc++.h>` 是 GCC 的"全家桶"头文件，一次包含 `<iostream>`、`<vector>`、`<algorithm>` 等，OJ 评测机均为 GCC 编译，放心用（macOS 自带 clang 不支持，需装 g++）。
- `main` 返回值：评测机约定**返回 0 = 正常结束**，中途崩溃返回非 0 判 RE。标准规定 main 不写 return 隐式返回 0，但显式写是好习惯。
- 两行加速代码的原理：

| 语句 | 作用 | 原理 |
|---|---|---|
| `ios::sync_with_stdio(false);` | 关闭 iostream 与 stdio 同步 | 默认 cin/cout 与 scanf/printf 共用缓冲区以保证可混用，每次操作都维护同步；关闭后独立缓冲，速度接近 scanf |
| `cin.tie(nullptr);` | 解除 cin 与 cout 绑定 | 默认每次 cin 前自动 flush cout（保证提示语先显示），解绑后避免反复 flush |

**代价（务必记住）**：执行这两行后**严禁混用 scanf/printf 与 cin/cout**，否则输入输出顺序错乱、数据读空，直接 WA/RE。

---

## 二、输入输出

### 2.1 cin/cout 与 scanf/printf 对比（必背）

| 对比项 | cin / cout | scanf / printf |
|---|---|---|
| 速度（默认） | 慢（同步 + 绑定双重开销） | 快 |
| 速度（加速后） | 与 scanf 相当，读 1e6 级够用 | 快 |
| 类型安全 | 编译期检查 | 靠格式串，`%d` 读 long long 是未定义行为 |
| 格式化输出 | 需 `<iomanip>`，较繁琐 | `%08.3f` 一把梭，直观 |
| 读字符串 | `cin >> s`（string，遇空白停） | `scanf("%s", buf)`（char 数组，有溢出风险） |

**结论**：竞赛中二选一即可。习惯 C 的选手全程 scanf/printf 没问题；数据量大时用"加速后的 cin/cout"或"手写快读"。

### 2.2 读到 EOF 的两种写法

**例题 1**：多组输入，每行两个整数，输出其和，读到文件结束。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int a, b;
    while (cin >> a >> b)          // cin 读失败（EOF 或格式不符）时表达式为假
        cout << a + b << "\n";
    return 0;
}
```

**等价的 C 写法**：`while (~scanf("%d%d", &a, &b)) printf("%d\n", a + b);`——scanf 成功读到 k 个数据返回 k，读到 EOF 返回 -1，`~(-1) == 0` 循环结束（写 `== 2` 判断亦可）。

### 2.3 手写快读快写模板

输入规模 1e6~1e7 个整数且不想冒 cin 风险时，用 `getchar` 手写快读，速度是 scanf 的数倍。

**例题 2**：快读快写模板实战——读 n 个整数求和。

```cpp
#include <bits/stdc++.h>
using namespace std;
inline int read() {                // 快读：读一个整数（支持负数）
    int x = 0, f = 1;              // x 存结果，f 存符号
    char c = getchar();
    while (c < '0' || c > '9') { if (c == '-') f = -1; c = getchar(); }   // 跳过非数字字符
    while (c >= '0' && c <= '9') { x = x * 10 + (c - '0'); c = getchar(); } // 逐位累加
    return x * f;
}
inline void write(int x) {         // 快写：输出一个整数（支持负数）
    if (x < 0) { putchar('-'); x = -x; }
    if (x > 9) write(x / 10);      // 递归先输出高位
    putchar(x % 10 + '0');
}
int main() {
    int n = read();
    long long sum = 0;             // 求和可能超 int，用 long long
    for (int i = 0; i < n; i++) sum += read();
    write(sum);
    putchar('\n');
    return 0;
}
```

### 2.4 格式化输出：保留小数

**例题 3**：double 按指定位数输出的两种风格。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    double x = 3.14159265;
    // C 风格：printf 的 %.nf，最直观，推荐
    printf("%.2f\n", x);                          // 3.14
    printf("%08.3f\n", x);                        // 0003.142：总宽 8、补 0、3 位小数
    // C++ 风格：fixed + setprecision（<iomanip>，bits 已包含）
    cout << fixed << setprecision(2) << x << "\n";   // 3.14
    cout << setprecision(4) << x << "\n";            // 3.1416（fixed 一旦设置持续生效）
    return 0;
}
```

**要点**：`setprecision` 单独使用表示**有效数字**位数，与 `fixed` 配合才表示**小数点后**位数。竞赛输出浮点绝大多数用 `printf("%.2f")` 一把梭。

---

## 三、引用

引用是 C++ 给变量的"别名"，可理解为语法糖版的常量指针。掌握引用即可告别大部分指针传参场景。

| 对比项 | 引用 `&` | 指针 `*` |
|---|---|---|
| 本质 | 变量的别名 | 存放地址的变量 |
| 初始化 | 定义时必须初始化 | 可先声明后赋值 |
| 改指 | 一旦绑定终身不变 | 可改指其他对象 |
| 空值 | 不存在空引用 | 可为 `nullptr` |
| 使用语法 | 与普通变量相同，无需解引用 | 需 `*p`、`p->` |
| 竞赛典型用途 | 函数传参：swap、避免拷贝 | 链表/树等动态内存结构 |

**例题 4**：引用版 swap 与 const 引用传参（引用两大竞赛用途）。

```cpp
#include <bits/stdc++.h>
using namespace std;
// 用途 1：引用版 swap——a、b 就是实参本身，函数内交换即交换实参
// 对照 C 语言：void mySwap(int *a, int *b)，调用要写 mySwap(&x, &y)
void mySwap(int &a, int &b) {
    int t = a; a = b; b = t;
}
// 用途 2：const 引用传参——形参写 vector<int> a 会整个拷贝一份（O(n) 开销）
// 写 const vector<int>& 则零拷贝，且编译器保证函数内不能修改它
long long sum(const vector<int> &a) {
    long long s = 0;
    for (int x : a) s += x;            // 范围 for（C++11）：遍历容器每个元素
    return s;
}
int main() {
    int x = 3, y = 5;
    mySwap(x, y);                       // 直接传变量名，不用取地址
    cout << x << " " << y << "\n";      // 5 3
    vector<int> v = {1, 2, 3, 4, 5};
    cout << sum(v) << "\n";             // 15
    return 0;
}
```

**记忆口诀**：函数参数**只读用 const 引用，要改传引用，基本类型（int/double）直接传值**。

---

## 四、结构体与自定义排序

### 4.1 结构体的 C++ 增强

C++ 的 struct 相比 C 有三点增强：① 可以带**构造函数**（用参数初始化列表给成员赋初值）；② 可以带**成员函数**（如第五节的重载运算符）；③ 使用时不必再写 `struct` 前缀或 typedef。写法见下例中的 `Student`。

### 4.2 sort 自定义排序三种写法（必背）

| 写法 | 适用场景 | 优点 | 缺点 |
|---|---|---|---|
| cmp 全局函数 | 排序规则需复用 | 可复用、可读性好 | 须写在 main 外 |
| lambda 表达式 | 临时排序规则 | 就地书写、可捕获局部变量 | 规则复杂时臃肿 |
| 重载 operator< | 该类型的"默认序" | sort/priority_queue/set 自动生效 | 一种类型只能定义一种默认序 |

**cmp 核心规则**：`return true` 表示"a 应排在 b 前面"；必须是**严格弱序**——`cmp(a,a)` 必须为 false，因此**严禁写 `<=`**。

**例题 5**：学生信息排序——分数降序，同分年龄升序。

```cpp
#include <bits/stdc++.h>
using namespace std;
struct Student {
    string name;
    int score;
    int age;
    // 构造函数：参数初始化列表，C 的结构体做不到；全缺省参数使 Student() 也能用
    Student(string n = "", int s = 0, int a = 0) : name(n), score(s), age(a) {}
};
// 写法一：cmp 函数。多关键字模板：逐层 if
bool cmp(const Student &a, const Student &b) {
    if (a.score != b.score) return a.score > b.score;  // 主关键字：分数降序
    return a.age < b.age;                              // 次关键字：年龄升序
}
int main() {
    vector<Student> stu = {{"Tom", 90, 20}, {"Amy", 95, 19}, {"Bob", 95, 18}};
    sort(stu.begin(), stu.end(), cmp);          // 写法一：cmp 函数
    // 写法二：lambda 表达式，就地书写（单关键字示例，多关键字同上逐层 if）
    sort(stu.begin(), stu.end(), [](const Student &a, const Student &b) { return a.score > b.score; });
    for (auto &s : stu)
        cout << s.name << " " << s.score << " " << s.age << "\n";
    // cmp 排序后输出：Bob 95 18 / Amy 95 19 / Tom 90 20
    return 0;
}
```

---

## 五、运算符重载

`sort`（不传 cmp 时）、`priority_queue`、`set`、`map` 都默认用 `<` 比较元素。在结构体内重载 `operator<` 后，这些容器开箱即用。

**例题 6**：结构体重载 `<` 后直接进优先队列（大根堆）。

```cpp
#include <bits/stdc++.h>
using namespace std;
struct Node {
    int id, w;
    // 重载 <：两个 const 都不能少（参数 const + 成员函数 const）
    bool operator<(const Node &b) const {
        return w < b.w;    // w 大的"更大"
    }
    // operator== 简介：find、unordered 容器判等场景需要
    bool operator==(const Node &b) const { return id == b.id; }
};
int main() {
    // priority_queue 是大根堆：operator< 意义下"最大"的在堆顶
    priority_queue<Node> pq;
    pq.push({1, 5});
    pq.push({2, 9});
    pq.push({3, 7});
    while (!pq.empty()) {
        cout << pq.top().id << " " << pq.top().w << "\n";  // 2 9 / 3 7 / 1 5
        pq.pop();
    }
    vector<Node> v = {{1, 5}, {2, 9}, {3, 7}};
    sort(v.begin(), v.end());          // 不传 cmp：按 operator< 升序 → w: 5 7 9
    return 0;
}
```

**要点解析**：

- 成员函数形式固定写法：`bool operator<(const 类型 &b) const { ... }`。
- `priority_queue` 要**小根堆**时把 `return w < b.w` 反过来写（堆顶是"最不小"的元素，逻辑与 sort 相反，极易搞混）；`set/map` 判重只需 `operator<`（等价定义为"互不小于"），`operator==` 竞赛中用得较少。

---

## 六、string 类

C 的 `char[]` + `strlen/strcpy/strcmp` 在竞赛里又慢又易错，全面改用 string。

### 6.1 常用操作速查表

| 操作 | 写法 | 说明 |
|---|---|---|
| 长度 | `s.length()` / `s.size()` | 等价；返回 `size_t`（无符号，见易错点 11） |
| 下标访问 | `s[i]` | 从 0 开始 |
| 拼接 | `s1 + s2`、`s += c` | 直接 `+`，告别 strcat |
| 子串 | `s.substr(pos, len)` | 省略 len 取到末尾 |
| 查找 | `s.find("abc")` | 找不到返回 `string::npos` |
| 比较 | `s1 == s2`、`s1 < s2` | 字典序，直接用关系运算符 |
| 串转数值 | `stoi(s)` / `stoll(s)` | int / long long |
| 数值转串 | `to_string(x)` | 任意数值类型 |
| 读整行 | `getline(cin, s)` | 含空格；`getline(cin, s, ',')` 可指定分隔符 |
| 转 C 串 | `s.c_str()` | 需要 `const char*` 的场合（sscanf/fopen） |

### 6.2 综合演练

**例题 7**：string 常用操作一锅端。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    string s = "hello world";
    cout << s.length() << "\n";        // 11
    cout << s[0] << s[4] << "\n";      // ho
    cout << s.substr(6, 5) << "\n";    // world（下标 6 起取 5 个；省略长度取到末尾）
    size_t p = s.find("world");
    if (p != string::npos)                   // 找不到时返回 string::npos
        cout << "found at " << p << "\n";    // found at 6
    int x = stoi("123");                 // 串转数值：int 用 stoi
    long long y = stoll("9999999999");   // 超 int 的用 stoll
    string t = to_string(456);           // 数值转串
    const char *cs = s.c_str();          // 转 const char*（供 sscanf/fopen 等老接口用）
    string line;
    getline(cin, line);                  // 读一整行（含空格）
    return 0;
}
```

### 6.3 stringstream：按空格/分隔符切分

**例题 8**：一行不定个数的整数求和 + CSV 切分。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    // 场景 1：一行内空格分隔、个数不定的整数，用 stringstream 逐个读
    string line = "12 34 56 78";
    stringstream ss(line);
    int x, cnt = 0;
    long long sum = 0;
    while (ss >> x) { sum += x; cnt++; }   // 像用 cin 一样从字符串里读，读完自动停
    cout << cnt << " " << sum << "\n";   // 4 180
    // 场景 2：按逗号切分（getline 第三参数指定分隔符）
    string csv = "apple,banana,orange";
    stringstream ss2(csv);
    string item;
    while (getline(ss2, item, ','))
        cout << item << "\n";          // apple / banana / orange
    return 0;
}
```

---

## 七、常用内置函数

`<algorithm>` 与 GCC 内建函数能省掉大量手写代码（bits 已全含）：

| 函数 | 功能 | 备注 |
|---|---|---|
| `min(a,b)` / `max(a,b)` | 两数取小/大 | 同类型；`min({a,b,c})` 支持多参数 |
| `minmax(a,b)` | 同时求最小最大 | 返回 `pair`，`.first` 小 `.second` 大 |
| `abs(x)` | 整数绝对值 | 浮点用 `fabs` |
| `swap(a,b)` | 交换 | 标准库版任意类型，不用自己写 |
| `__gcd(a,b)` | 最大公约数 | **两个下划线**；C++17 起有 `std::gcd` |
| `__builtin_popcount(x)` | 二进制中 1 的个数 | long long 用 `__builtin_popcountll` |

**例题 9**：内置函数速览。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
    int a = 3, b = 7;
    cout << min(a, b) << " " << max(a, b) << "\n";   // 3 7
    cout << min({4, 2, 8, 1}) << "\n";               // 1：多参数版本（C++11）
    auto mm = minmax(a, b);                          // pair：mm.first=3, mm.second=7
    cout << abs(-5) << " " << fabs(-2.5) << "\n";    // 5 2.5
    swap(a, b);                                      // 标准库 swap
    cout << __gcd(12, 18) << "\n";                   // 6：最大公约数
    cout << __builtin_popcount(13) << "\n";          // 3：13 = 1101 有 3 个 1
    return 0;
}
```

---

## 八、类型与溢出

### 8.1 int vs long long（必背）

| 类型 | 字节 | 范围 | 竞赛建议 |
|---|---|---|---|
| `int` | 4 | 约 ±2.1×10⁹（±21 亿） | 默认类型；答案可能超 2×10⁹ 就升级 |
| `long long` | 8 | 约 ±9.2×10¹⁸ | 累加、乘法、阶乘必用 |
| `unsigned int` | 4 | 0 ~ 4.3×10⁹ | 少用，下溢坑多（易错点 11） |
| `double` | 8 | 15~17 位有效数字 | 存 >2⁵³ 的整数会丢精度 |

**经验法则**：两个 1e5 级的数相乘（1e10）就超 int；1e9+7 取模题中两个余数相乘近 1e18，必须 long long。

### 8.2 1LL 字面量与取模

**例题 10**：溢出陷阱与取模规范写法。

```cpp
#include <bits/stdc++.h>
using namespace std;
const int MOD = 1e9 + 7;      // 竞赛最常考的模数（质数）
int main() {
    // 陷阱 1：int 乘法溢出
    int n = 100000;
    // int sq = n * n;              // 1e10 > 21 亿，溢出！结果是未定义值
    long long sq = 1LL * n * n;    // 1LL 把运算提升为 long long 域
    cout << sq << "\n";            // 10000000000
    // 陷阱 2：移位溢出——1 默认是 int，写 1 << 40 溢出
    long long big = 1LL << 40;
    // 取模规范：乘法前先各自取模，用 long long 接住中间结果
    long long a = 1e9, b = 1e9;
    long long prod = a % MOD * (b % MOD) % MOD;   // 两 1e9 级数相乘 ≈ 1e18，装得下
    cout << prod << "\n";                          // 49（1e9 ≡ -7 (mod 1e9+7)，平方即 49）
    // 累加取模：i*i 也要防溢出
    long long sum = 0;
    for (int i = 1; i <= 1000000; i++)
        sum = (sum + 1LL * i * i) % MOD;
    cout << sum << "\n";
    return 0;
}
```

**要点解析**：

- 字面量 `1` 是 int、`1LL` 是 long long、`1e9` 是 double（写模数时用 `(int)1e9 + 7` 或直接 `1000000007` 更稳）。
- 中间结果溢出的本质是**运算在 int 域内完成后才赋值**——`long long x = a * b;`（a、b 为 int）同样溢出，必须先提升操作数。
- 负数取模：C++ 中 `(-7) % 3 == -1`，数学上想要 2 需写 `(x % m + m) % m`。

---

## 九、调试与对拍

### 9.1 本地调试三板斧

**例题 11**：`#ifdef LOCAL` 文件重定向 + assert 断言。

```cpp
#include <bits/stdc++.h>
using namespace std;
int main() {
#ifdef LOCAL
    // 本地调试时从文件读入；评测机未定义 LOCAL，这两行被预处理器剔除
    freopen("in.txt", "r", stdin);
    // freopen("out.txt", "w", stdout);
#endif
    int n;
    cin >> n;
    vector<int> a(n);
    for (int &x : a) cin >> x;
    assert(n > 0);                 // 断言：条件为假立即终止并报行号，验证中间假设
    long long sum = 0;
    for (int x : a) sum += x;
    cerr << "debug: n=" << n << "\n";   // 调试信息打 stderr，不混 stdout，提交前不用删
    cout << sum << "\n";
    return 0;
}
// 本地编译：g++ -DLOCAL main.cpp（-D 选项定义 LOCAL 宏）
```

**要点**：`#ifdef LOCAL` 免去提交前删 freopen 的麻烦；**对拍**（暴力 + 正解 + 随机数据比对输出）是定位 WA 的终极手段。

### 9.2 常见 RE / WA 原因速查

| 症状 | 高频原因 |
|---|---|
| RE（运行错误） | 数组越界；除以 0；递归爆栈；`main` 里开超大局部数组；空 vector 访问 `[0]` |
| WA（答案错误） | int 溢出；多组数据未清空；cmp 写成 `<=`；初始化遗漏；读入格式理解错 |
| TLE（超时） | 未加速的 cin/cout 读大数据；`endl` 频繁刷新；复杂度算错 |
| MLE（超内存） | 数组过大（1e8 个 int ≈ 400MB）；vector 无限 push |

---

## 十、本章易错点汇总

1. **加速后混用流**：写了 `ios::sync_with_stdio(false)` 后混用 scanf/printf 与 cin/cout，输入输出错乱，莫名 WA/RE。要么全程 C 式，要么全程 C++ 式。
2. **cin/cout 未加速读大数据**：1e6 级以上输入未加速的 cin 可能 TLE；再快就用 `getchar` 手写快读。
3. **endl 的坑**：`endl` = 换行 + 强制 flush，循环里用严重拖慢速度，一律用 `"\n"`。
4. **getline 吃残留换行**：`cin >> n` 后紧跟 `getline(cin, s)` 读到空串（残留的 `\n`）。解决：先 `cin.ignore()`，或全部改用 getline 读入。
5. **int 溢出**：`1e5 * 1e5`、阶乘、累加、取模乘法中间结果是重灾区；牢记 `1LL * a * b` 提升运算域，`long long x = a * b`（a、b 为 int）**依然溢出**。
6. **移位溢出**：`1 << 40` 中 1 是 int，结果未定义；写 `1LL << 40`。
7. **数组越界 RE**：下标从 1 开始用时数组开到 `n + 5`；vector 访问 `v[v.size()]` 越界。
8. **局部大数组爆栈**：`main` 里局部数组开在栈上（默认约 1~8MB），1e7 级数组必须开成**全局变量**。
9. **cmp 写成 `<=`**：sort 要求严格弱序，`return a <= b` 是未定义行为甚至 RE；一律写严格 `<` 或 `>`。
10. **多组数据忘记清空**：上一组的数组、容器、计数器残留到下一组；每组开头重新初始化，全局数组用 `memset`/`fill` 重置。
11. **无符号下溢**：`s.length()` 返回 `size_t`（无符号），`s.length() - 1` 在空串时变成天文数字；先转 `int len = (int)s.length()`。
12. **负数取模**：`(-7) % 3 == -1` 不是数学余数；要非负余数写 `(x % m + m) % m`。
13. **scanf 忘写 `&`**：`scanf("%d", x)` 把变量的值当地址，段错误 RE；但数组名和 `s.c_str()` 不写 `&`。
14. **浮点比较**：double 判等不可靠，用 `fabs(a - b) < 1e-9`；输出位数按题目要求 `printf("%.10f")`。
15. **main 返回值**：评测机约定返回 0 为正常，中途崩溃返回非 0 判 RE；结尾别忘 `return 0;`。

---

## 附：C 到 C++ 竞赛写法迁移速查表

| C 写法（408 风格） | C++ 竞赛写法 | 收益 |
|---|---|---|
| `#include <stdio.h>` 等一堆头文件 | `#include <bits/stdc++.h>` | 一行包含全部 |
| `scanf/printf` | 加速后的 `cin/cout` 或继续 scanf | 类型安全 / 保持手感 |
| qsort + 函数指针 | `sort` + cmp/lambda/operator< | 简洁、类型安全 |
| `void swap(int *a, int *b)` | `void swap(int &a, int &b)` 或库函数 swap | 免指针 |
| `char s[N]` + strcpy/strcmp | `string` | 拼接比较直接用运算符 |
| 手写 gcd | `__gcd(a, b)` | 一行搞定 |

---

## 附:可运行演示

> 下列程序均在交付时真实编译运行过(g++/clang, `-std=c++17 -O2 -Wall` 零警告),输出为**实际运行结果**而非手写;源文件存于本目录 [演示/](演示/) 下,可直接复制运行。竞赛场上可统一改用 `#include <bits/stdc++.h>`(GCC 提供)。


### 演示 1:结构体 + 多关键字排序([演示/01-结构体与多关键字排序.cpp](演示/01-结构体与多关键字排序.cpp))

**演示点**:结构体定义、const 成员函数、cmp 函数做 sort 的自定义排序(先总分降序、再姓名升序)、setw 对齐输出。

```cpp
// 演示 1:结构体 + 多关键字排序 —— 竞赛中最常用的自定义排序
// 编译:g++ -std=c++17 -O2 01-结构体与多关键字排序.cpp -o demo && ./demo
#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <iomanip>
using namespace std;

struct Student {
    string name;
    int chinese, math;
    int total() const { return chinese + math; }   // const 成员函数:不修改自身
};

/* 多关键字:总分降序;总分相同按姓名字典序升序 */
bool cmp(const Student &a, const Student &b) {
    if (a.total() != b.total()) return a.total() > b.total();
    return a.name < b.name;
}

int main() {
    vector<Student> v = {
        {"zhang", 90, 85}, {"li", 95, 80}, {"wang", 88, 87},
        {"zhao", 95, 80},  {"qian", 70, 60},
    };
    sort(v.begin(), v.end(), cmp);
    cout << "姓名    语文  数学  总分\n";
    for (auto &s : v)
        cout << left << setw(8) << s.name << setw(6) << s.chinese
             << setw(6) << s.math << s.total() << "\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/01-结构体与多关键字排序.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
姓名    语文  数学  总分
li      95    80    175
wang    88    87    175
zhang   90    85    175
zhao    95    80    175
qian    70    60    130
```


### 演示 2:string 与文本处理([演示/02-string与文本处理.cpp](演示/02-string与文本处理.cpp))

**演示点**:stringstream 按空格拆分、find 查找、substr 截取、isdigit+stoi 提取数字求和、toupper 逐字符变换。

```cpp
// 演示 2:string 与文本处理 —— 拆分、查找、截取、数字提取、逐字符变换
// 编译:g++ -std=c++17 -O2 02-string与文本处理.cpp -o demo && ./demo
#include <iostream>
#include <string>
#include <vector>
#include <sstream>
#include <cctype>
using namespace std;

int main() {
    string line = "the quick brown fox jumps 42 dogs 7 times";

    // 1. 按空格拆分:stringstream 是竞赛拆分最省事的写法
    vector<string> words;
    stringstream ss(line);
    string w;
    while (ss >> w) words.push_back(w);
    cout << "单词个数:" << words.size() << "\n";

    // 2. 查找与截取:find 返回下标,找不到返回 string::npos
    cout << "fox 首次出现的下标:" << line.find("fox") << "\n";
    cout << "截取 [4,9):" << line.substr(4, 5) << "\n";

    // 3. 提取数字并求和:isdigit 判断 + stoi 转换
    int sum = 0;
    for (auto &x : words)
        if (isdigit((unsigned char)x[0])) sum += stoi(x);
    cout << "数字之和:" << sum << "\n";

    // 4. 逐字符变换:首字母大写
    for (auto &x : words) x[0] = toupper((unsigned char)x[0]);
    for (auto &x : words) cout << x << " ";
    cout << "\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/02-string与文本处理.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
单词个数:9
fox 首次出现的下标:16
截取 [4,9):quick
数字之和:49
The Quick Brown Fox Jumps 42 Dogs 7 Times 
```


### 演示 3:对拍——用暴力解检验高效解([演示/03-对拍演示.cpp](演示/03-对拍演示.cpp))

**演示点**:mt19937 固定种子造随机数据、O(n²) 暴力与 O(n) Kadane 对比一万组、不一致时输出反例数据。

```cpp
// 演示 3:对拍 —— 用"暴力解"检验"高效解",竞赛保命技能
// 编译:g++ -std=c++17 -O2 03-对拍演示.cpp -o demo && ./demo
#include <iostream>
#include <vector>
#include <algorithm>
#include <climits>
#include <random>
using namespace std;

/* 暴力 O(n^2):枚举所有子段,求最大子段和 */
long long brute(const vector<int> &a) {
    long long best = LLONG_MIN;
    for (size_t i = 0; i < a.size(); i++) {
        long long s = 0;
        for (size_t j = i; j < a.size(); j++) {
            s += a[j];
            best = max(best, s);
        }
    }
    return best;
}

/* 高效 O(n):Kadane 动态规划 */
long long fast(const vector<int> &a) {
    long long best = LLONG_MIN, cur = LLONG_MIN;
    for (int x : a) {
        cur = max(cur + (long long)x, (long long)x);
        best = max(best, cur);
    }
    return best;
}

mt19937 rng(2026);   // 固定种子:结果可复现

int main() {
    const int ROUNDS = 10000;
    for (int t = 1; t <= ROUNDS; t++) {
        int n = (int)(rng() % 8) + 1;
        vector<int> a(n);
        for (int &x : a) x = (int)(rng() % 21) - 10;   // 元素取 [-10,10]
        if (brute(a) != fast(a)) {
            cout << "第 " << t << " 组发现不一致!数据:";
            for (int x : a) cout << x << " ";
            cout << "\n暴力=" << brute(a) << " 快解=" << fast(a) << "\n";
            return 1;
        }
    }
    cout << ROUNDS << " 组随机数据对拍全部通过\n";

    vector<int> demo = {-2, 1, -3, 4, -1, 2, 1, -5, 4};
    cout << "示例 {-2,1,-3,4,-1,2,1,-5,4} 最大子段和 = " << fast(demo)
         << "(来自子段 4,-1,2,1)\n";
    return 0;
}
```

编译运行:

```bash
g++ -std=c++17 -O2 "演示/03-对拍演示.cpp" -o demo && ./demo
```

**实际运行输出**:

```text
10000 组随机数据对拍全部通过
示例 {-2,1,-3,4,-1,2,1,-5,4} 最大子段和 = 6(来自子段 4,-1,2,1)
```
