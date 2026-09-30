# LRU 与 LFU 缓存设计（扩展知识点）

> LRU 是操作系统"页面置换"的必考算法（见 [03-操作系统](../../03-操作系统/03-内存管理/README.md)），本篇换一个视角：**从数据结构设计角度**回答"如何让 LRU 的每次访问都是 O(1)"。这是 408 链表 + 查找（哈希）两章的综合应用，也是算法设计题的热门原型；LFU 是它的进阶兄弟。学完本篇，"设计一个 O(1) 缓存"这类大题就有了完整模板。

**目录**

1. [问题定义与朴素做法的瓶颈](#一问题定义与朴素做法的瓶颈)
2. [LRU 的 O(1) 设计：哈希 + 双向链表](#二lru-的-o1-设计哈希--双向链表)
3. [完整可运行 C 代码（LRU）](#三完整可运行-c-代码lru)
4. [LFU 与频次桶](#四lfu-与频次桶)
5. [常考题型与例题](#五常考题型与例题)
6. [易错点与延伸](#六易错点与延伸)

---

## 一、问题定义与朴素做法的瓶颈

缓存容量 CAP，两种操作：

- `put(k, v)`：键 k 存入值 v；若缓存已满，按淘汰策略踢掉一个；
- `get(k)`：返回 k 的值，不存在返回 −1；**命中也算一次"使用"**。

淘汰策略用"最久未使用"（LRU）时，朴素实现的代价：

| 实现 | get | put | 瓶颈 |
|---|---|---|---|
| 数组（尾部为最新） | O(n) 找键 + O(n) 搬移 | O(n) | 顺序查找、整体平移 |
| 单链表（头=最新） | O(n) 找键 | O(n) 找键 + O(n) 删尾 | 删尾要先找到前驱 |
| **哈希 + 双向链表** | **O(1)** | **O(1)** | 无——这就是正解 |

单链表删尾是 O(n)，因为单链表"知道后继不知道前驱"；双向链表 O(1) 摘除任意结点——这正是 408 链表章节"为什么需要双链表"的最好应用题。

## 二、LRU 的 O(1) 设计：哈希 + 双向链表

两个组件分工：

- **双向链表**维护"使用时序"：头部 = 最近使用（MRU），尾部 = 最久未用（LRU，淘汰位）；
- **哈希表**维护"键 → 链表结点"的映射：让"找到结点"从 O(n) 降为 O(1)。

```text
head ⇄ (4:44) ⇄ (3:33) ⇄ (2:22) ⇄ (1:11) ⇄ tail
 MRU端 ───────────────────────────────────── LRU端

get(3)：哈希定位结点3 → 从链上摘下 → 头插 → O(1)
put(5) 且已满：摘 tail.prev（结点1）→ 哈希删 1 → 头插结点5 → O(1)
```

三条铁律（考题最爱在此设陷阱）：

1. `get` 命中后**也要**把结点移到头部——"使用"包括读；
2. `put` 更新已有键 = 覆盖值 + 移到头部，**不新增结点、不触发淘汰**；
3. 淘汰永远取 `tail.prev`，双向链表保证 O(1) 拿到它。

## 三、完整可运行 C 代码（LRU）

键域较小（0～7）时用**直接寻址数组代替哈希表**（`nd[k]` 即键 k 的结点，本质是一张完美的哈希表），代码聚焦链表操作本身：

```c
#include <stdio.h>
#define CAP 4
#define KEYMAX 8

typedef struct { int key, val, prev, next; } Node;
Node nd[KEYMAX + 2];              /* [0..KEYMAX-1] 真实结点；KEYMAX、KEYMAX+1 为头尾哨兵 */
int head = KEYMAX, tail = KEYMAX + 1, cnt = 0;
int exist[KEYMAX];                /* 键是否在缓存中（哈希表的"存在位"） */

void pushFront(int k) {           /* 结点 k 头插到 MRU 端 */
    nd[k].prev = head; nd[k].next = nd[head].next;
    nd[nd[k].next].prev = k; nd[head].next = k;
}
void unlink(int k) {              /* 把结点 k 从链上摘下 */
    nd[nd[k].prev].next = nd[k].next;
    nd[nd[k].next].prev = nd[k].prev;
}
void moveToMru(int k) { unlink(k); pushFront(k); }

int lruGet(int k) {
    if (!exist[k]) return -1;
    moveToMru(k);                 /* 命中也是"使用"，要提为最新 */
    return nd[k].val;
}
void lruPut(int k, int v) {
    if (exist[k]) { nd[k].val = v; moveToMru(k); return; }
    if (cnt == CAP) {             /* 已满：淘汰尾部（最久未用） */
        int victim = nd[tail].prev;
        unlink(victim); exist[victim] = 0; cnt--;
        printf("  淘汰键 %d（最久未用）\n", victim);
    }
    nd[k].key = k; nd[k].val = v; pushFront(k); exist[k] = 1; cnt++;
}
void show(void) {
    printf("MRU->LRU: ");
    for (int p = nd[head].next; p != tail; p = nd[p].next)
        printf("(%d:%d) ", nd[p].key, nd[p].val);
    printf("\n");
}
int main(void) {
    nd[head].next = tail; nd[tail].prev = head;
    lruPut(1, 11); lruPut(2, 22); lruPut(3, 33); lruPut(4, 44); show();
    printf("get(2)=%d\n", lruGet(2)); show();   /* 命中，2 提为最新 */
    lruPut(5, 55); show();                       /* 满，淘汰 1 */
    printf("get(1)=%d\n", lruGet(1));            /* 已被淘汰 */
    lruPut(3, 333); show();                      /* 更新已有键，同样提为最新 */
    return 0;
}
```

**运行输出**（实测）：

```text
MRU->LRU: (4:44) (3:33) (2:22) (1:11) 
get(2)=22
MRU->LRU: (2:22) (4:44) (3:33) (1:11) 
  淘汰键 1（最久未用）
MRU->LRU: (5:55) (2:22) (4:44) (3:33) 
get(1)=-1
MRU->LRU: (3:333) (5:55) (2:22) (4:44) 
```

对照输出逐行验证三条款铁律：get(2) 后 2 跳到最前；淘汰的是 1 而不是 3（3 比 1 更"新"吗？不——3 在 2 之前访问过，1 是最早访问且未再命中的）；最后更新 (3:333) 也被提到了最前。

## 四、LFU 与频次桶

LFU（最不经常使用）淘汰**访问次数最少**的键；次数相同时淘汰其中最久未访问的（次序规则必须写清，否则结果不唯一）。

**简化版实现**（每键记 `freq` 和 `stamp`，淘汰时线性扫描找 `freq` 最小、`stamp` 最旧者）——O(CAP) 一次淘汰，但逻辑一目了然，适合考试手算：

```c
#include <stdio.h>
#define CAP 3
#define KEYMAX 8

int val[KEYMAX], freq[KEYMAX], stamp[KEYMAX], exist[KEYMAX];
int cnt, clock_ = 0;              /* clock_：全局访问计数，当作时间戳 */

int lfuGet(int k) {
    if (!exist[k]) return -1;
    freq[k]++; stamp[k] = ++clock_;
    return val[k];
}
void lfuPut(int k, int v) {
    if (exist[k]) { val[k] = v; freq[k]++; stamp[k] = ++clock_; return; }
    if (cnt == CAP) {
        int victim = -1;
        for (int i = 0; i < KEYMAX; i++)            /* 扫描找受害者 */
            if (exist[i] && (victim == -1 ||
                freq[i] < freq[victim] ||
                (freq[i] == freq[victim] && stamp[i] < stamp[victim])))
                victim = i;
        printf("  淘汰键 %d（频次 %d）\n", victim, freq[victim]);
        exist[victim] = 0; cnt--;
    }
    val[k] = v; freq[k] = 1; stamp[k] = ++clock_; exist[k] = 1; cnt++;
}
int main(void) {
    lfuPut(1, 11); lfuPut(2, 22); lfuPut(3, 33);
    lfuGet(1); lfuGet(1);        /* 1 的频次升到 3 */
    lfuGet(2);                   /* 2 的频次升到 2 */
    lfuPut(4, 44);               /* 满：3 的频次只有 1，被淘汰 */
    lfuPut(5, 55);               /* 4、5 频次都是 1，4 更旧，淘汰 4 */
    return 0;
}
```

**运行输出**（实测）：

```text
  淘汰键 3（频次 1）
  淘汰键 4（频次 1）
```

**工业级 O(1) LFU** 用"频次桶"：外层一条双链表把所有**频次**从高到低串起来，每个频次结点挂一条**按键的访问时序**排列的双链表。命中一次 = 结点从频次 f 桶摘下、尾插/头插进 f+1 桶（相邻桶 O(1) 可达）；淘汰 = 取最小频次桶的链尾。`minFreq` 只在"新键插入"时重置为 1、只增不减，所以全程 O(1)。结构与"桶排序"同源。

## 五、常考题型与例题

**题型 1：手算操作序列后的缓存状态**（算法设计题的前置小问）

例 1：容量 3 的 LRU 缓存，依次执行 `put(1,1) put(2,2) put(3,3) get(1) put(4,4) get(2) put(5,5)`，最后缓存内容与淘汰顺序？
解：put4 时淘汰 2（1 刚被 get 过）；get(2) 返回 −1；put5 时淘汰 3。最终缓存 = {1, 4, 5}，链表（MRU→LRU）为 5→4→1。

**题型 2：对比淘汰策略**

例 2：访问序列 1 2 3 4 1 2 5 1 2 3 4 5，缓存 3 块，分别数 LRU 与 LFU 的缺页（未命中）次数。
解：LRU 缺页 10 次（经典 Belady 序列，LRU 在此序列上比 FIFO 还多 1 次——说明"贪心最近"不是万能）；LFU 简化版会淘汰刚装入而频次低的块，实战中需配合"新块初始频次继承"或老化机制抑制其迟钝。两类算法的失效场景各能出一道辨析题。

**题型 3：复杂度证明**

例 3：说明为什么"单链表 + 哈希"无法做到 O(1) 的 LRU。
解：淘汰需要删除链表尾结点，单链表定位尾结点的前驱必须从头遍历 O(n)；双向链表尾结点的 `prev` 指针直接给出前驱，故 O(1)。

**题型 4：设计题答题模板**

要点四件套：① 存储结构图（哈希 + 双链表，标出 MRU/LRU 端）；② get/put 伪代码（命中移动、满时淘汰）；③ 每步复杂度结论；④ 关键边界（更新已有键不淘汰、空缓存 get）。

## 六、易错点与延伸

1. **命中不移动 = 退化成 FIFO**：这是 LRU 实现题最高频错误；读操作同样是"使用"。
2. **同频次淘汰规则必须显式声明**：LFU 不写"频次相同取最久未用"则答案不唯一，阅卷即扣分。
3. **哨兵结点**：头尾各设哨兵后，链表判空、头插、尾删全部无需特判——链表大题的减错利器（本篇代码 `head/tail` 即哨兵下标）。
4. **与页面置换的联动**：LRU 缓存淘汰与 LRU 页面置换是同一机制，页表里的"访问位"是硬件对"是否最近使用"的近似（-clock 算法）；区别在于页面无法真的搬动链表，只能用位近似——两章对读，设计题两用。
5. **哈希表选型**：键域小而密集用直接寻址；键稀疏或为字符串时用链地址哈希，结点里存 `(key, 链表指针)`——考研哈希章节的链地址法在这里直接派上用场。

---

*关联：页面置换（Clock/LRU 对比）见 [03-操作系统/03-内存管理](../../03-操作系统/03-内存管理/README.md)；哈希冲突处理见查找章节；同目录 [04-跳表](04-跳表.md) 是"链表 + 多级索引"的另一种 O(log n) 检索设计，与本篇"哈希 + 双链表"的 O(1) 设计互为参照。*
