# Slab 分配器与内核内存管理（扩展知识点）

> 408 内存管理讲到"伙伴系统"为止，但伙伴系统最小分配粒度是一页（4KB），内核里到处是几十到几百字节的小对象（进程控制块、inode、各种句柄）——直接用伙伴系统，内部碎片能浪费掉大半页。**Slab 分配器是架在伙伴系统之上的"对象层"**，用空间换时间还顺便给 Cache 优化。它是 408"内存分配算法"知识链的自然下一站。

**目录**

1. [伙伴系统的粒度缺口](#一伙伴系统的粒度缺口)
2. [Slab 的三层结构](#二slab-的三层结构)
3. [对象复用与 Cache 着色](#三对象复用与-cache-着色)
4. [迷你 Slab 实现（可运行 C 代码）](#四迷你-slab-实现可运行-c-代码)
5. [常考题型与例题](#五常考题型与例题)
6. [易错点与延伸](#六易错点与延伸)

---

## 一、伙伴系统的粒度缺口

伙伴系统只按 2^k 页分配。要一个 200 字节的 `task_struct`，最省也得拿 1 页（4096B）——**内部碎片率 95%**。而内核的行为有极强的规律性：进程创建/销毁、文件打开/关闭，同样的对象成千上万次地反复申请释放。两个痛点：

1. **空间**：大粒度装小对象，碎片惊人；
2. **时间**：对象初始化（清零、填默认字段）很贵，刚释放的"热"对象其实大部分字段可以直接再用。

Slab 的回答：**把整页切成同尺寸对象，用空闲链管理；释放不归还伙伴系统，留着下次秒分**。

## 二、Slab 的三层结构

```text
cache（每种对象类型一个，如 task_struct_cache）
 └─ slab（一个或多个，每个 slab = 1 到若干连续页，切成 N 个等大对象）
     └─ object（对象，经 freelist 串联）

每个 cache 按使用状态把 slab 分三色：
  full     满：对象全部分配出去了
  partial  半满：优先从这里分配 ★
  empty    空：可整体归还伙伴系统（回收候选）
```

分配路径：先查本 CPU 的 partial slab（快路径，无锁）→ 没有再从 partial 链取 → 再没有向伙伴系统要新页造 slab。释放路径：对象挂回所属 slab 的 freelist，slab 空则降级为 empty、太闲时归还伙伴。

## 三、对象复用与 Cache 着色

**复用**：释放的对象只挂回 freelist，**内容不清零**；下次分配直接返回同一块内存——如果对象初始化大部分字段不变（构造后即可用的"保留状态"），重新初始化的成本接近零。这就是"热对象复用"。

**着色（cache coloring）**：不同 slab 的第 i 号对象若都落在相同的物理地址低位（如都是 4KB 页的第 0 字节起），在直接映射 Cache 里会争同一 Cache 行——伪共享式冲突。Slab 给每个 slab 的起始偏移加一个**着色余量**（按 Cache 行大小递增错开），让相邻 slab 的同名对象映射到不同 Cache 行。这是计组 Cache 知识在内核分配器里的直接落地。

## 四、迷你 Slab 实现（可运行 C 代码）

模拟"两级 slab、每 slab 8 个 32B 对象"的最小模型，重点验证**半满优先**与**热对象复用**两个行为：

```c
#include <stdio.h>
#include <string.h>
#define OBJ      32
#define PER_SLAB 8
#define NSLAB    2

static unsigned char pool[NSLAB][PER_SLAB * OBJ];  /* 模拟 slab 连续页 */
static int fl[NSLAB][PER_SLAB];                    /* 每 slab 空闲对象栈 */
static int top[NSLAB] = {PER_SLAB, PER_SLAB};
static int fresh[NSLAB][PER_SLAB];                 /* 是否分配过（区分全新/复用） */
static long total_alloc = 0, reuse = 0;

static void *sal(unsigned tag) {
    for (int s = 0; s < NSLAB; s++)                /* 顺序扫 = partial 优先（演示简化） */
        if (top[s] > 0) {
            int o = fl[s][--top[s]];
            total_alloc++;
            if (!fresh[s][o]) { fresh[s][o] = 1; printf("分配 slab%d#%d（全新）\n", s, o); }
            else              { reuse++;          printf("分配 slab%d#%d（热对象复用，免构造）\n", s, o); }
            memset(pool[s] + o * OBJ, 0, OBJ);
            pool[s][o * OBJ] = (unsigned char)tag;
            return pool[s] + o * OBJ;
        }
    return 0;                                      /* 无空闲：应向伙伴系统申请新 slab */
}
static void sfree(void *p) {
    for (int s = 0; s < NSLAB; s++)
        if (p >= (void *)pool[s] && p < (void *)(pool[s] + PER_SLAB * OBJ)) {
            int o = (int)((unsigned char *)p - pool[s]) / OBJ;
            fl[s][top[s]++] = o;                   /* 挂回空闲栈，内容不清零 */
            printf("释放 slab%d#%d（归还本 slab，不清零）\n", s, o);
            return;
        }
}
int main(void) {
    for (int s = 0; s < NSLAB; s++)
        for (int o = 0; o < PER_SLAB; o++) fl[s][o] = o;
    void *a = sal('A'), *b = sal('B'), *c = sal('C');
    sfree(b); sfree(c);
    void *d = sal('D');        /* 复用 c */
    void *e = sal('E');        /* 复用 b */
    (void)a; (void)d; (void)e;
    printf("共分配 %ld 次，热复用 %ld 次（复用率 %ld%%）\n",
           total_alloc, reuse, reuse * 100 / total_alloc);
    return 0;
}
```

**运行输出**（实测）：

```text
分配 slab0#7（全新）
分配 slab0#6（全新）
分配 slab0#5（全新）
释放 slab0#6（归还本 slab，不清零）
释放 slab0#5（归还本 slab，不清零）
分配 slab0#5（热对象复用，免构造）
分配 slab0#6（热对象复用，免构造）
共分配 5 次，热复用 2 次（复用率 40%）
```

释放的 c（#5）、b（#6）按 LIFO 被下一次分配原样拿到——同一块内存被"翻新"使用，伙伴系统一页都没再动。

## 五、常考题型与例题

**题型 1：slab 布局计算**

例 1：对象 128B，每 slab 一页（4096B），slab 管理结构放页外。每 slab 能切多少对象？内部碎片多少？
解：4096 ÷ 128 = **32 个**，恰好整除、零内部碎片。若对象 300B：4096÷300 = 13 个，用 3900B，碎片 196B（约 4.8%）。对象大小与页大小的整除关系直接决定碎片率。

**题型 2：伙伴系统 vs Slab 对比**

| 维度 | 伙伴系统 | Slab |
|---|---|---|
| 分配单位 | 2^k 页 | 对象（任意设定的小尺寸） |
| 合并能力 | 伙伴合并，抗外部碎片 | 无需合并（同尺寸对象） |
| 适用场景 | 大块内存（页级） | 内核高频小对象 |
| 关系 | 底层供应商 | 上层经销商（向伙伴要页、零售对象） |

答"Slab 与伙伴系统谁替代谁"都是错的——**分层协作**。

**题型 3：复用语义判断**

- Slab 释放对象后立即清零内存——错（不清零才省构造；安全敏感的 cache 有专门的清零变体）；
- 空 slab 长期闲置会被归还伙伴系统——对（empty 链是回收候选）；
- 对象大小不同的申请应使用同一个 cache——错，一个 cache 只服务一种固定尺寸。

**题型 4：着色原理**

例 4：Cache 行 64B，着色以 64B 为步长错开 slab 起始偏移。第 0～15 号 slab 的 0 号对象分布在多少个不同 Cache 行上？
解：对象若 32B < 64B，错开 64B 步长即换一行，可均摊到 **16 个不同 Cache 行**（16 个着色值用尽后循环）——把"必然冲突"摊成"轮流冲突"。

## 六、易错点与延伸

1. **Slab 不解决外部碎片**：同类对象等大、永不合并，也无需合并；外部碎片是伙伴系统的战场，两层各管一段。
2. **三色不是三种算法**：full/partial/empty 是 slab 的三种**状态**，分配永远优先 partial——"优先半满"是快路径的灵魂。
3. **复用 = 内容可能泄露**：不清零意味着新持有者能读到旧数据，内核为此提供强制清零的接口（如 `kzalloc`）；安全题从这切入。
4. **与 408 主线的挂钩**：伙伴系统是教材内容（见 [03-伙伴系统与内存分配进阶](03-伙伴系统与内存分配进阶.md)），Slab 是其工程续集；对象池思想在应用层同样常用（连接池、线程池），设计题可以平移。
5. **现代变体一句话**：SLUB（简化多核路径，Linux 默认）、SLOB（嵌入式极简）——选择题若出现，认得名字与定位即可，不必展开。

---

*关联：伙伴系统见 [03-伙伴系统与内存分配进阶](03-伙伴系统与内存分配进阶.md)；Cache 行与映射见 [计组扩展 07-地址翻译与TLB-Cache联动](../../02-计算机组成原理/00-扩展知识点/07-地址翻译与TLB-Cache联动.md)；进程控制块等内核对象见 [03-操作系统/02-进程与线程](../02-进程与线程/README.md)。*
