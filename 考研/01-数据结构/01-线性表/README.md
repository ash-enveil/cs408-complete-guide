# 01-线性表

> 数据结构的开篇章节，是后续栈、队列、串、数组乃至树和图的链式存储的基础。408 考查规律非常稳定：**选择题**考概念辨析、存储结构、复杂度计算、指针操作次序；**综合题**考顺序表/链表上的算法设计（原地逆置、删除、合并、双指针），几乎每年都有。本章务必做到"概念清楚 + 代码能手写 + 复杂度会推导"。

- [x] 章节主体完成（概念 + 完整C代码 + 复杂度分析 + 图解 + 例题）
- [x] 代码逐行注释：[02-代码逐行注释.md](02-代码逐行注释.md)（22 段逐行注释 + 5 个完整程序实测输出，注释版全部编译运行通过）
- [x] 习题：[题库](题库/README.md)（已建 5/5 卷共 500 题，含答案解析与来源标签）
- [ ] 整理错题

## 配套文件

| 文件 | 内容 | 用法 |
|---|---|---|
| [02-代码逐行注释.md](02-代码逐行注释.md) | 本章 22 段 C 代码的逐行注释版 | 对照正文代码逐行精读 |
| [题库/README.md](题库/README.md) | 500 题总索引：顺序表 / 单链表 / 双链循环静态 / 综合创新 / 算法设计 五卷，含命题依据与来源配比 | 按下方各节 ✍ 指引刷题 |

## 目录

1. [线性表的定义与基本操作](#一线性表的定义与基本操作)
2. [顺序表](#二顺序表)
3. [单链表](#三单链表)
4. [双链表](#四双链表)
5. [循环链表](#五循环链表)
6. [静态链表](#六静态链表)
7. [四种存储结构对比](#七四种存储结构对比)
8. [常考题型汇总](#八常考题型汇总)
9. [易错点总结](#九易错点总结)
10. [真题解析 2 道](#十真题解析2道)
11. [本章小结](#十一本章小结)

---

## 一、线性表的定义与基本操作

### 1.1 定义

线性表（Linear List）是**具有相同数据类型的 n（n ≥ 0）个数据元素的有限序列**，记作：

```text
L = (a1, a2, …, ai, ai+1, …, an)
```

其中 a1 是唯一的**表头元素**，an 是唯一的**表尾元素**；除 a1 外每个元素有且仅有一个直接前驱，除 an 外每个元素有且仅有一个直接后继。

**两个关键点（选择题辨析用）**：

- 逻辑结构：线性表是**线性逻辑结构**（元素之间是一对一关系），但**存储结构**既可以是顺序的（顺序表），也可以是链式的（链表）——不能说"线性表就是顺序存储"。
- 元素类型相同、个数有限、元素之间有序（位序有意义）：空表 n = 0 也是线性表。

### 1.2 基本操作（考试要求的接口约定）

| 操作 | 含义 |
|---|---|
| `InitList(&L)` | 初始化表，构造空表 |
| `Length(L)` | 求表长（元素个数） |
| `LocateElem(L, e)` | 按值查找，返回元素 e 的位序 |
| `GetElem(L, i)` | 按位序查找，返回第 i 个元素 |
| `ListInsert(&L, i, e)` | 在第 i 个**位置**插入 e（位序从 1 开始，插入后表长 +1） |
| `ListDelete(&L, i, &e)` | 删除第 i 个元素，其值由 e 带回 |
| `PrintList(L)` / `Empty(L)` / `DestroyList(&L)` | 输出 / 判空 / 销毁 |

> **约定**：位序 i 从 1 开始，数组下标从 0 开始，二者差 1。所有"位置不合法"的判断都围绕 `1 ≤ i ≤ length + 1`（插入）和 `1 ≤ i ≤ length`（删除）展开，这是综合题第一问的采分点。
>
> 教材（严蔚敏/王道）使用 C++ 引用参数 `&L`；本文全部代码为**纯 C 等价写法**（指针传参 `*L` / 返回值），逻辑与教材一致，可直接 `gcc` 编译运行。

### 1.3 两种存储结构总览

| | 顺序存储（顺序表） | 链式存储（链表） |
|---|---|---|
| 本质 | 用**物理位置相邻**体现逻辑相邻 | 用**指针**体现逻辑相邻 |
| 优点 | 随机存取 O(1)、存储密度高 | 插入删除不必移动元素、容量可变 |
| 缺点 | 插入删除要移动大量元素、容量固定（静态） | 不能随机存取、指针占额外空间 |

---

## 二、顺序表

### 2.1 定义与存储结构

顺序表 = 线性表的**顺序存储**：用一段**地址连续**的存储单元依次存放表中元素，逻辑相邻 ⇒ 物理相邻。

**静态分配**（容量固定，考试最常用）：

```c
#define MaxSize 50              /* 表最大长度 */

typedef int ElemType;           /* 元素类型，考试常设为 int */

typedef struct {
    ElemType data[MaxSize];     /* 连续数组，存放元素 */
    int length;                 /* 当前表长 */
} SqList;
```

**动态分配**（容量可扩，C 用 `malloc/realloc`）：

```c
typedef struct {
    ElemType *data;             /* 指向动态数组首地址 */
    int MaxSize;                /* 当前容量 */
    int length;                 /* 当前表长 */
} SeqList;

/* 初始化动态顺序表 */
void InitList(SeqList *L) {
    L->data = (ElemType *)malloc(sizeof(ElemType) * 10);  /* 初始容量10 */
    L->MaxSize = 10;
    L->length = 0;
}

/* 增容：满了就把容量翻倍 */
void IncreaseSize(SeqList *L, int len) {
    ElemType *p = (ElemType *)realloc(L->data, sizeof(ElemType) * (L->MaxSize + len));
    if (p != NULL) {            /* realloc 成功才更新，失败时原空间仍在 */
        L->data = p;
        L->MaxSize += len;
    }
}
```

**存储结构图解**（静态分配，表长 5）：

```text
        data[0] data[1] data[2] data[3] data[4] data[5] …  data[MaxSize-1]
       ┌───────┬───────┬───────┬───────┬───────┬───────┬───┬───────┐
       │  a1   │  a2   │  a3   │  a4   │  a5   │  ▒▒▒  │ … │  ▒▒▒  │   length = 5
       └───────┴───────┴───────┴───────┴───────┴───────┴───┴───────┘
        ↑ 位序1   ↑位序2   ↑位序3   ↑位序4   ↑位序5
        注意：数组下标从0开始，位序从1开始，data[i] 存放第 i+1 个元素
        length 之后的存储单元是"已分配但未使用"的空闲区
```

### 2.2 地址计算（选择题高频）

设首元素地址为 `LOC(a1)`，每个元素占 `d` 个存储单元，则第 i 个元素的地址：

```text
LOC(ai) = LOC(a1) + (i - 1) × d
```

- **例**：`LOC(a1) = 100`，每元素 4 字节，则 `LOC(a5) = 100 + (5-1)×4 = 116`。
- 若问"第 i 个元素的**存储地址**"用上式；若问"元素 a[i] 存放的**下标**"，答案是 `i-1`——看清问的是地址还是下标。

### 2.3 完整 C 代码实现（可直接编译运行）

```c
#include <stdio.h>
#include <stdbool.h>

#define MaxSize 50                      /* 顺序表最大容量 */

typedef int ElemType;                   /* 元素类型 */

/* ---------- 静态分配的顺序表 ---------- */
typedef struct {
    ElemType data[MaxSize];             /* 连续数组 */
    int length;                         /* 当前表长 */
} SqList;

/* 初始化：空表 */
void InitList(SqList *L) {
    L->length = 0;
}

/* 判空 */
bool Empty(SqList *L) {
    return L->length == 0;
}

/* 求表长 */
int Length(SqList *L) {
    return L->length;
}

/* 按值查找：返回位序(1开始)，失败返回0 */
int LocateElem(SqList *L, ElemType e) {
    for (int i = 0; i < L->length; i++)
        if (L->data[i] == e)
            return i + 1;               /* 下标 i 对应位序 i+1 */
    return 0;
}

/* 按位序取元素：第 i 个元素由 e 带回 */
bool GetElem(SqList *L, int i, ElemType *e) {
    if (i < 1 || i > L->length)         /* 位序越界 */
        return false;
    *e = L->data[i - 1];                /* 位序 i -> 下标 i-1 */
    return true;
}

/* 插入：在第 i 个位置插入 e，合法位序 1 <= i <= length+1 */
bool ListInsert(SqList *L, int i, ElemType e) {
    if (i < 1 || i > L->length + 1)     /* 位置不合法 */
        return false;
    if (L->length >= MaxSize)           /* 表满不能插 */
        return false;
    for (int j = L->length; j >= i; j--)/* 从最后一个元素起，依次后移一位 */
        L->data[j] = L->data[j - 1];
    L->data[i - 1] = e;                 /* 空出的第 i 位放入 e */
    L->length++;                        /* 表长加 1 */
    return true;
}

/* 删除：删除第 i 个元素，值由 e 带回，合法位序 1 <= i <= length */
bool ListDelete(SqList *L, int i, ElemType *e) {
    if (i < 1 || i > L->length)         /* 位置不合法 */
        return false;
    *e = L->data[i - 1];                /* 先保存被删元素 */
    for (int j = i; j < L->length; j++) /* 第 i+1 个元素起依次前移一位 */
        L->data[j - 1] = L->data[j];
    L->length--;                        /* 表长减 1 */
    return true;
}

/* 打印 */
void PrintList(SqList *L) {
    for (int i = 0; i < L->length; i++)
        printf("%d ", L->data[i]);
    printf("\n");
}

int main(void) {
    SqList L;
    InitList(&L);
    for (int i = 1; i <= 5; i++)        /* 依次在表尾插入 10 20 30 40 50 */
        ListInsert(&L, i, i * 10);
    PrintList(&L);                      /* 输出: 10 20 30 40 50 */

    ListInsert(&L, 3, 99);              /* 在第3个位置插入99 */
    PrintList(&L);                      /* 输出: 10 20 99 30 40 50 */

    ElemType e;
    ListDelete(&L, 1, &e);              /* 删除第1个元素 */
    printf("删除了 %d\n", e);           /* 删除了 10 */
    PrintList(&L);                      /* 输出: 20 99 30 40 50 */

    printf("99 的位序: %d\n", LocateElem(&L, 99));  /* 99 的位序: 2 */
    return 0;
}
```

### 2.4 插入算法：思路、图解与复杂度

**算法思想**：在第 i 个位置插入，必须先把原表中**位序 i 到 n 的元素从后往前依次后移一位**，腾出第 i 个位置，再写入 e，表长加 1。**从后往前**移动是为了不覆盖后面还未移动的元素。

**图解**（在第 3 位插入 x，n = 5）：

```text
移动前:  [a1][a2][a3][a4][a5][  ][  ]
          1   2   3   4   5  ←位序
移动方向:          a5→后移  a4→后移  a3→后移   (必须从a5开始, 从前往后会覆盖)
移动后:  [a1][a2][ x][a3][a4][a5][  ]
          1   2   3   4   5   6
                      ↑ x 落在位序3, 表长5→6
```

**复杂度分析**（重点：会算平均移动次数）：

| 插入位置 | 移动次数 | 说明 |
|---|---|---|
| i = n+1（表尾） | 0 次 | 最好情况 O(1) |
| i = 1（表头） | n 次 | 最坏情况 O(n) |
| 平均（各位置等概率 p = 1/(n+1)） | Σp·(n-i+1) = **n/2** | 平均 O(n) |

移动次数 = `n - i + 1`（位序 i 之后的元素含自身共 n-i+1 个都要后移）。

### 2.5 删除算法：图解与复杂度

**算法思想**：删除第 i 个元素，把**位序 i+1 到 n 的元素从前往后依次前移一位**覆盖被删位置，表长减 1。**从前往后**移动（与插入相反！），且要先保存被删元素的值再移动。

**图解**（删除第 2 位元素 a2，n = 5）：

```text
删除前:  [a1][a2][a3][a4][a5][  ]
          1   2   3   4   5
移动方向:      a3→前移  a4→前移  a5→前移   (必须从a3开始, 从后往前会覆盖)
删除后:  [a1][a3][a4][a5][▒▒][  ]   (a2被a3覆盖, 表尾遗留脏数据无意义)
          1   2   3   4        表长5→4
```

| 删除位置 | 移动次数 | 说明 |
|---|---|---|
| i = n（表尾） | 0 次 | 最好情况 O(1) |
| i = 1（表头） | n-1 次 | 最坏情况 O(n) |
| 平均（各位置等概率 p = 1/n） | Σp·(n-i) = **(n-1)/2** | 平均 O(n) |

移动次数 = `n - i`。插入删除的空间复杂度均为 O(1)（只用了常数个辅助变量）。

> **记忆口诀**：插入"从后往前移，移动 n-i+1"；删除"从前往后移，移动 n-i"。插入是"腾位置"，删除是"补位置"。

### 2.6 顺序表例题 3 道

#### 例题 1：删除顺序表中的最小值

**题**：从顺序表 L（元素互不相同）中删除最小值元素，并由函数返回被删元素的值；空表则返回 false 并中止操作。

**思路**：一趟扫描记下最小值**下标** k，删除时不必整体前移——用**最后一个元素**填补空位（表长减 1），这样只需 O(n) 时间且不做大量移动。

```c
bool DelMin(SqList *L, ElemType *min) {
    if (L->length == 0)                     /* 空表 */
        return false;
    int k = 0;                              /* k 记最小值下标 */
    for (int i = 1; i < L->length; i++)
        if (L->data[i] < L->data[k])
            k = i;
    *min = L->data[k];                      /* 带回最小值 */
    L->data[k] = L->data[L->length - 1];    /* 用表尾元素填补空位 */
    L->length--;
    return true;
}
```

时间 O(n)，空间 O(1)。**评分点**：空表判断；若题目要求"保持其余元素次序不变"，则不能这样填补，必须整体前移——看清题目要求。

#### 例题 2：原地逆置顺序表

**题**：设计一个时间 O(n)、空间 O(1) 的算法，将顺序表 L 的所有元素逆置。

**思路**：双下标 i、j 分别从两端向中间走，交换 `data[i]` 与 `data[j]`，直到 i ≥ j。共交换 n/2 次。

```c
void ReverseList(SqList *L) {
    for (int i = 0, j = L->length - 1; i < j; i++, j--) {
        ElemType t = L->data[i];
        L->data[i] = L->data[j];
        L->data[j] = t;
    }
}
```

时间 O(n)（交换 n/2 次），空间 O(1)。**此题是 2010 年真题"数组循环左移"的核心子过程**（见本章第十节真题 2）。

#### 例题 3：删除顺序表中所有值为 x 的元素

**题**：对长度为 n 的顺序表 L，删除其中所有值为 x 的元素，要求时间 O(n)、空间 O(1)。

**思路**：一遍扫描，用 k 统计**不等于 x** 的元素个数（同时它也是重构后应写入的下标），凡是不等于 x 的元素都前移到下标 k 处，最后表长改为 k。

```c
void DelAllX(SqList *L, ElemType x) {
    int k = 0;                          /* k: 不等于x的元素个数 = 新表下标 */
    for (int i = 0; i < L->length; i++)
        if (L->data[i] != x)
            L->data[k++] = L->data[i];  /* 不等于x的元素前移 */
    L->length = k;
}
```

时间 O(n)（一遍扫描），空间 O(1)。**易错**：写成两层循环"找到一个删一个、后面整体前移"是 O(n²)，虽然正确但拿不到"尽可能高效"的分。

> ✍ 配套练习：题库卷 1（第 1–100 题，顺序表）→ [打开](题库/01-选择题-第1-100题-顺序表.md)

---
## 三、单链表

### 3.1 定义与结点结构

单链表（Singly Linked List）用**结点**存储元素，每个结点包含**数据域**和**指针域**，指针域存放后继结点的地址。结点之间逻辑相邻但**物理地址可以不连续**。

```c
typedef struct LNode {
    ElemType data;              /* 数据域 */
    struct LNode *next;         /* 指针域：指向后继结点 */
} LNode, *LinkList;
```

`LNode` 强调"结点"，`LinkList` 强调"链表（头指针）"，二者是同一类型。

**头指针 / 头结点 / 首元结点（必考概念辨析）**：

| 名称 | 含义 |
|---|---|
| **头指针** | 指向链表第一个结点的指针，是链表的**必要**标识，无论有无头结点都存在 |
| **头结点** | 在首元结点之前附加的一个结点，data 域一般不放数据（也可放表长等附加信息） |
| **首元结点** | 第一个存放数据的结点 |

**带头结点 vs 不带头结点**：

| | 带头结点 | 不带头结点 |
|---|---|---|
| 空表判据 | `L->next == NULL` | `L == NULL` |
| 第 1 个位置插入/删除 | 与其他位置**统一**：从头结点开始找前驱 | 需**特殊处理**：修改头指针 L 本身 |
| 考试建议 | 408 综合题默认带头结点（题目会说明），代码最简洁 | 需要注意首位置的边界 |

**结构图解**（带头结点，存 12、13、21）：

```text
头指针 L
   │
   ▼
┌──────┐    ┌──────┐    ┌──────┐    ┌──────┐
│ head │    │  12  │    │  13  │    │  21  │
│  ▒▒  │───▶│ next │───▶│ next │───▶│ next │──▶ NULL
└──────┘    └──────┘    └──────┘    └──────┘
 头结点      首元结点
```

### 3.2 完整 C 代码实现（带头结点，可直接编译运行）

```c
#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>

typedef int ElemType;

typedef struct LNode {
    ElemType data;              /* 数据域 */
    struct LNode *next;         /* 指针域：后继结点地址 */
} LNode, *LinkList;

/* 初始化：建立头结点，返回链表（纯C写法；教材为 bool InitList(LinkList &L)） */
LinkList InitList(void) {
    LNode *head = (LNode *)malloc(sizeof(LNode));
    head->next = NULL;                          /* 空表 */
    return head;
}

/* 按序号查找：返回第 i 个结点指针；i = 0 返回头结点；越界返回 NULL */
LNode *GetElem(LinkList L, int i) {
    if (i < 0)
        return NULL;
    LNode *p = L;                               /* p 从头结点出发(位序0) */
    int j = 0;
    while (p != NULL && j < i) {                /* 向后走 i 步 */
        p = p->next;
        j++;
    }
    return p;
}

/* 按值查找：返回第一个值为 e 的结点指针，无则 NULL */
LNode *LocateElem(LinkList L, ElemType e) {
    for (LNode *p = L->next; p != NULL; p = p->next)
        if (p->data == e)
            return p;
    return NULL;
}

/* 插入：在第 i 个位置插入 e（先找到第 i-1 个结点，在其后插入） */
bool ListInsert(LinkList L, int i, ElemType e) {
    LNode *p = GetElem(L, i - 1);               /* p：第 i-1 个结点 */
    if (p == NULL)
        return false;                           /* i-1 越界 */
    LNode *s = (LNode *)malloc(sizeof(LNode));
    s->data = e;
    s->next = p->next;                          /* ① 新结点接上 p 的后继 */
    p->next = s;                                /* ② p 接上新结点 */
    return true;
}

/* 删除：删除第 i 个结点，值由 e 带回 */
bool ListDelete(LinkList L, int i, ElemType *e) {
    LNode *p = GetElem(L, i - 1);               /* p：被删结点的前驱 */
    if (p == NULL || p->next == NULL)
        return false;                           /* i-1 越界或 i 不存在 */
    LNode *q = p->next;                         /* q：被删结点 */
    *e = q->data;
    p->next = q->next;                          /* 摘下 q */
    free(q);                                    /* 释放空间 */
    return true;
}

/* 求表长（不含头结点） */
int Length(LinkList L) {
    int n = 0;
    for (LNode *p = L->next; p != NULL; p = p->next)
        n++;
    return n;
}

/* 打印 */
void PrintList(LinkList L) {
    for (LNode *p = L->next; p != NULL; p = p->next)
        printf("%d ", p->data);
    printf("\n");
}

/* 就地逆置：把结点依次摘下，用头插法插回头结点之后 */
void Reverse(LinkList L) {
    LNode *p = L->next, *q;                     /* p：待处理的结点 */
    L->next = NULL;                             /* 断开，重新建表 */
    while (p != NULL) {
        q = p->next;                            /* 先保存 p 的后继，防断链 */
        p->next = L->next;                      /* 头插 p */
        L->next = p;
        p = q;                                  /* 继续处理原后继 */
    }
}

/* 头插法建表：用数组 a 的 n 个元素建表，结果次序与 a 相反 */
LinkList HeadCreate(ElemType a[], int n) {
    LinkList L = InitList();
    for (int i = 0; i < n; i++) {
        LNode *s = (LNode *)malloc(sizeof(LNode));
        s->data = a[i];
        s->next = L->next;                      /* 新结点总插在头结点后 */
        L->next = s;
    }
    return L;
}

/* 尾插法建表：结果次序与 a 相同 */
LinkList TailCreate(ElemType a[], int n) {
    LinkList L = InitList();
    LNode *tail = L;                            /* tail 始终指向表尾 */
    for (int i = 0; i < n; i++) {
        LNode *s = (LNode *)malloc(sizeof(LNode));
        s->data = a[i];
        s->next = NULL;
        tail->next = s;                         /* 接到表尾 */
        tail = s;                               /* tail 后移 */
    }
    return L;
}

int main(void) {
    ElemType a[] = {1, 2, 3, 4, 5};

    LinkList L1 = HeadCreate(a, 5);
    PrintList(L1);                              /* 头插法：5 4 3 2 1（逆序！） */

    LinkList L = TailCreate(a, 5);
    PrintList(L);                               /* 尾插法：1 2 3 4 5 */

    ListInsert(L, 2, 99);
    PrintList(L);                               /* 1 99 2 3 4 5 */

    ElemType e;
    ListDelete(L, 1, &e);
    printf("删除 %d 后：", e);
    PrintList(L);                               /* 99 2 3 4 5 */

    Reverse(L);
    PrintList(L);                               /* 逆置：5 4 3 2 99 */

    printf("表长 = %d\n", Length(L));           /* 5 */
    return 0;
}
```

### 3.3 头插法与尾插法（建表方式对比，高频考点）

**头插法图解**（依次插入 a、b、c）：

```text
初始:      head ──▶ NULL
插入a:     head ──▶ a ──▶ NULL              (s->next=L->next; L->next=s)
插入b:     head ──▶ b ──▶ a ──▶ NULL        (b插到最前面)
插入c:     head ──▶ c ──▶ b ──▶ a ──▶ NULL  (次序与输入相反!)
```

**尾插法图解**（依次插入 a、b、c）：

```text
初始:      head ──▶ NULL   (tail=head)
插入a:     head ──▶ a ──▶ NULL   (tail=a)
插入b:     head ──▶ a ──▶ b ──▶ NULL   (tail=b)
插入c:     head ──▶ a ──▶ b ──▶ c ──▶ NULL   (次序与输入相同!)
```

| | 头插法 | 尾插法 |
|---|---|---|
| 建表时间 | O(n) | O(n) |
| 结果次序 | 与读入次序**相反**（逆序） | 与读入次序**相同** |
| 关键动作 | 新结点接 head 后：`s->next=L->next; L->next=s;` | 需设尾指针 tail：`tail->next=s; tail=s;` |
| 典型应用 | 逆置链表、倒序输出 | 一般建表、合并 |

### 3.4 插入与删除的指针操作图解（步骤次序是选择题高频考点）

**插入**（在结点 p 之后插入 s）：

```text
操作前:        p ──────▶ p->next
                │   ╲
          ①s->next = p->next
          ②p->next = s
操作后:        p ──▶ s ──▶ (原 p->next)

   ┌──────────────────────────────┐
   │  s->next = p->next;  (①先接后) │
   │  p->next = s;        (②再接前) │
   └──────────────────────────────┘
   ✗ 若先执行 p->next = s，p 原后继的地址丢失 → 后半段链表断链!
```

**删除**（删除 p 的后继 q）：

```text
操作前:     p ──▶ q ──▶ q->next
操作:       p->next = q->next;   (绕过 q)
            free(q);             (释放 q)
操作后:     p ─────────▶ q->next     (q 已释放)
   ✗ 若先 free(q) 再 p->next = q->next，q 的数据域已被释放，q->next 不可访问
```

**前插问题**：若题目给的是结点 p，要求在 p **之前**插入 e——单链表找前驱要 O(n)，但可以**偷天换日**：把 e 插到 p 之后，再交换两结点的数据域，仍是 O(1)：

```c
bool InsertBefore(LNode *p, ElemType e) {   /* 在结点p之前插入e */
    if (p == NULL) return false;
    LNode *s = (LNode *)malloc(sizeof(LNode));
    s->next = p->next;
    p->next = s;
    s->data = p->data;      /* 交换数据域：s拿p的旧值 */
    p->data = e;            /* p换成e */
    return true;
}
```

### 3.5 复杂度分析

| 操作 | 单链表 | 顺序表 |
|---|---|---|
| 按位序查找 GetElem | O(n) | O(1) |
| 按值查找 LocateElem | O(n) | O(n) |
| 在 **p 结点后**插入 / 删除 p 的后继 | **O(1)**（指针改接，不动元素） | O(n)（移动元素） |
| 在**位序 i** 处插入/删除 | O(n)——大头在**找第 i-1 个结点**，改接本身 O(1) | O(n)——大头在移动元素 |
| 头插 / 头删 | O(1) | O(n) |
| 尾插（有尾指针） | O(1) | O(1)（length 处） |

> **答题语言**：单链表"插入删除不需移动元素，只需修改指针，但定位前驱需要 O(n) 查找"。对比顺序表"存取任意元素 O(1)，但插入删除平均移动一半元素 O(n)"——这是最经典的简答对比。

### 3.6 单链表例题 3 道

#### 例题 1：删除链表中所有值为 x 的结点

**题**：在带头结点的单链表 L 中删除所有值为 x 的结点（值可能重复），释放其空间。

**思路**：pre 始终指向 p 的前驱；p 扫描全表，等于 x 就摘除释放并让 p 接回 pre 的后继，否则双指针同步后移。

```c
void DelX(LinkList L, ElemType x) {
    LNode *pre = L, *p = L->next;       /* pre：p 的前驱 */
    while (p != NULL) {
        if (p->data == x) {
            pre->next = p->next;        /* 摘下 p */
            free(p);
            p = pre->next;              /* p 指向新后继，pre 不动 */
        } else {
            pre = p;                    /* 双指针同步后移 */
            p = p->next;
        }
    }
}
```

时间 O(n)，空间 O(1)。**易错**：删除后 p 已被 free，必须从 `pre->next` 重新取后继；若写 `p = p->next` 是访问已释放内存。另有一个不需要前驱的写法（尾插法重建）：扫描中把不等于 x 的结点尾插到新链上。

#### 例题 2：找链表的中间结点（快慢指针）

**题**：带头结点单链表，设计尽可能高效的算法找中间结点；若有偶数个结点返回前一个中间结点。要求一遍扫描。

**思路**：快慢指针——slow 每次走 1 步，fast 每次走 2 步；fast 到达表尾时 slow 恰在中点。类比"操场跑圈，甲速是乙速 2 倍，甲到终点时乙在中点"。

```c
LNode *FindMid(LinkList L) {
    LNode *slow = L->next, *fast = L->next;
    if (slow == NULL)                   /* 空表 */
        return NULL;
    while (fast->next != NULL && fast->next->next != NULL) {
        slow = slow->next;              /* 慢指针走1步 */
        fast = fast->next->next;        /* 快指针走2步 */
    }
    return slow;
}
/* 验证：5个结点 a1..a5，结束时 slow=a3 ✓；6个结点 a1..a6，slow=a3（前一个中间）✓ */
```

时间 O(n)（一遍扫描），空间 O(1)。**变体**：求倒数第 k 个结点也是双指针（见第十节真题 1）；判环也是快慢指针（fast 追上 slow 即有环）。

#### 例题 3：合并两个递增有序单链表（保持递增）

**题**：两个元素递增排列的单链表 ha、hb（带头结点），将二者合并为一个递增有序的单链表，要求利用原表结点、时间 O(n+m)。

**思路**：双指针 pa、pb 分别扫描两表，**比较后挑小的尾插**到结果表（复用 ha 的头结点），最后把没扫完的一条链整体接上。

```c
LinkList MergeInc(LinkList ha, LinkList hb) {
    LNode *pa = ha->next, *pb = hb->next;
    LinkList hc = ha;                   /* 复用 ha 的头结点 */
    LNode *tail = hc;                   /* 结果表的尾指针 */
    while (pa != NULL && pb != NULL) {
        if (pa->data <= pb->data) {
            tail->next = pa;            /* 摘下 pa，尾插 */
            tail = pa;
            pa = pa->next;
        } else {
            tail->next = pb;
            tail = pb;
            pb = pb->next;
        }
    }
    tail->next = (pa != NULL) ? pa : pb;/* 剩余整段直接接上 */
    free(hb);                           /* 释放多余的头结点 */
    return hc;
}
```

时间 O(m+n)（两表各扫一遍），空间 O(1)。**对比题**：若要求合并成**递减**有序，则改用**头插法**接收挑出的结点——这是考试常见的镜像变体。

> ✍ 配套练习：题库卷 2（第 101–200 题，单链表）→ [打开](题库/02-选择题-第101-200题-单链表.md)

---
## 四、双链表

### 4.1 动机与结点结构

单链表的痛点：找某结点的**后继 O(1)**，但找**前驱必须从头扫描 O(n)**；且单链表无法从表尾倒着走。双链表给每个结点增加一个**前驱指针 prior**，两个方向都能 O(1) 移动。

```c
typedef struct DNode {
    ElemType data;                  /* 数据域 */
    struct DNode *prior, *next;     /* 前驱、后继指针 */
} DNode, *DLinkList;
```

**结构图解**：

```text
NULL ◀──┌──────┐    ┌──────┐    ┌──────┐
        │ head │◀───│ a1   │◀───│ a2   │──▶ NULL
        │  ▒▒  │───▶│ next │───▶│ next │
        └──────┘    └──────┘    └──────┘
        每个结点两条链：prior 指向前驱，next 指向后继
        头结点 prior 通常为 NULL（循环双链表则指向表尾）
```

### 4.2 插入与删除：四步次序（最高频考点）

**在 p 之后插入 s** —— 记住口诀"**先接新结点的两条链，再改旧结点的两条链**"，其中 `p->next = s` 必须最后做：

```c
bool InsertAfter(DNode *p, DNode *s) {
    if (p == NULL || s == NULL)
        return false;
    s->next = p->next;          /* ① s 的后继 = p 的后继 */
    s->prior = p;               /* ② s 的前驱 = p */
    if (p->next != NULL)        /* ③ p 原后继的前驱改指 s（非循环要判空） */
        p->next->prior = s;
    p->next = s;                /* ④ p 的后继改指 s —— 必须最后！ */
    return true;
}
```

**图解**（①②③④为执行次序）：

```text
        ┌───────────────────────────────────────────────┐
        │                    ③ p->next->prior = s        │
        │                   ┌─────────────────────────┐  │
        │                   ▼                         │  │
   p ───┼──▶  (p 原后继)         ④ p->next = s          │
   ◀────┼─────────────────────────────────────┐        │
        │         ① s->next = p->next ──────────▶│      │
        │  ② s->prior = p ──▶ p                 ▼      │
        │                                     s ──▶ (原后继)
```

```text
最终结果:   p ◀──▶ s ◀──▶ (原 p->next)
   ✗ 若先执行 p->next = s，p->next->prior 中的 p->next 已变成 s，
     第③步会把 s 自己的前驱改指 s，原后继结点的前驱丢失 → 逻辑错误
```

**删除 p 的后继 q**：

```c
bool DeleteNext(DNode *p) {
    DNode *q = p->next;
    if (q == NULL)              /* p 是尾结点，无后继 */
        return false;
    p->next = q->next;          /* 绕过 q */
    if (q->next != NULL)        /* q 不是尾结点才需要改前驱 */
        q->next->prior = p;
    free(q);
    return true;
}
```

### 4.3 完整 C 代码实现（可直接编译运行）

```c
#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>

typedef int ElemType;

typedef struct DNode {
    ElemType data;
    struct DNode *prior, *next;
} DNode, *DLinkList;

/* 尾插法建双链表 */
DLinkList CreateList(ElemType a[], int n) {
    DNode *head = (DNode *)malloc(sizeof(DNode));
    head->prior = NULL;
    head->next = NULL;
    DNode *tail = head;
    for (int i = 0; i < n; i++) {
        DNode *s = (DNode *)malloc(sizeof(DNode));
        s->data = a[i];
        s->prior = tail;        /* 新结点前驱接表尾 */
        s->next = NULL;
        tail->next = s;         /* 表尾后继接新结点 */
        tail = s;
    }
    return head;
}

/* 按位序查找：返回第 i 个结点（i=0 为头结点），越界返回 NULL */
DNode *GetElem(DLinkList L, int i) {
    if (i < 0) return NULL;
    DNode *p = L;
    int j = 0;
    while (p != NULL && j < i) {
        p = p->next;
        j++;
    }
    return p;
}

/* 按值查找 */
DNode *LocateElem(DLinkList L, ElemType e) {
    for (DNode *p = L->next; p != NULL; p = p->next)
        if (p->data == e)
            return p;
    return NULL;
}

/* 在第 i 个位置插入 e：先找第 i-1 个结点，再在其后插入（4步） */
bool ListInsert(DLinkList L, int i, ElemType e) {
    DNode *p = GetElem(L, i - 1);
    if (p == NULL)
        return false;
    DNode *s = (DNode *)malloc(sizeof(DNode));
    s->data = e;
    s->next = p->next;          /* ① */
    s->prior = p;               /* ② */
    if (p->next != NULL)
        p->next->prior = s;     /* ③ */
    p->next = s;                /* ④ */
    return true;
}

/* 删除第 i 个结点 */
bool ListDelete(DLinkList L, int i, ElemType *e) {
    DNode *p = GetElem(L, i - 1);
    if (p == NULL || p->next == NULL)
        return false;
    DNode *q = p->next;
    *e = q->data;
    p->next = q->next;
    if (q->next != NULL)
        q->next->prior = p;
    free(q);
    return true;
}

/* 正向遍历 */
void PrintForward(DLinkList L) {
    for (DNode *p = L->next; p != NULL; p = p->next)
        printf("%d ", p->data);
    printf("\n");
}

/* 反向遍历：先走到尾，再沿 prior 回溯到头结点为止 */
void PrintBackward(DLinkList L) {
    DNode *p = L;
    while (p->next != NULL)     /* 走到尾结点 */
        p = p->next;
    for (; p != L; p = p->prior)/* 回溯，不打印头结点 */
        printf("%d ", p->data);
    printf("\n");
}

int main(void) {
    ElemType a[] = {1, 2, 3, 4, 5};
    DLinkList L = CreateList(a, 5);

    PrintForward(L);            /* 1 2 3 4 5 */
    PrintBackward(L);           /* 5 4 3 2 1 （双向都走得通） */

    ListInsert(L, 3, 99);       /* 在位序3插入99 */
    PrintForward(L);            /* 1 2 99 3 4 5 */

    ElemType e;
    ListDelete(L, 1, &e);       /* 删除 1 */
    PrintForward(L);            /* 2 99 3 4 5 */

    DNode *p = LocateElem(L, 4);
    printf("4 的前驱是 %d\n", p->prior->data);   /* 3 —— 单链表做不到! */
    return 0;
}
```

### 4.4 复杂度

按位序查找仍是 O(n)（还是要顺链走）；但**给定某结点 p** 后，取前驱 O(1)、在 p 前后插入删除均 O(1)。空间上每结点多一个指针，存储密度低于单链表。

---

## 五、循环链表

### 5.1 循环单链表

在单链表基础上，把**尾结点的 next 改指头结点**（而不是 NULL），整表形成一个环。

| 判断 | 条件 | 对比普通单链表 |
|---|---|---|
| 空表 | `L->next == L` | `L->next == NULL` |
| p 是尾结点 | `p->next == L` | `p->next == NULL` |
| 遍历结束 | 从首元出发再次遇到 L | 遇到 NULL |
| 从任一结点出发 | **可遍历全表** | 只能走到该结点之后 |

**设置尾指针 rear 的好处（考点）**：只给头指针时，"找表尾"要 O(n)；若只设**尾指针 rear**，则 `rear->next` 就是头结点——表头、表尾都 O(1) 可达，**两表合并也只要 O(1)**（改 4 个指针），这是循环单链表相对单链表最重要的优势。

**合并两表图解**（rear1、rear2 为两表尾指针）：

```text
合并前:   L1: head1 ◀─…─ a_n ◀─ rear1(尾) ─▶ head1 (成环)
          L2: head2 ◀─…─ b_m ◀─ rear2(尾) ─▶ head2 (成环)

① p = rear1->next        (暂存L1头结点)
② rear1->next = rear2->next->next   (L1尾 → L2首元)
③ free(rear2->next)      (释放L2头结点)
④ rear2->next = p        (L2尾 → L1头结点)
合并后:   head1 ◀─…─ a_n ─▶ b_1 ─▶ … ─▶ b_m ─▶ head1 (一个环)
```

### 5.2 循环单链表完整 C 代码（可直接编译运行）

```c
#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>

typedef int ElemType;

typedef struct LNode {
    ElemType data;
    struct LNode *next;
} LNode, *LinkList;

/* 初始化：头结点的 next 指向自己 */
LinkList InitList(void) {
    LNode *head = (LNode *)malloc(sizeof(LNode));
    head->next = head;              /* 判空条件: L->next == L */
    return head;
}

bool Empty(LinkList L) {
    return L->next == L;
}

/* 尾插法建表：注意新结点要接回环上 */
LinkList CreateList(ElemType a[], int n) {
    LinkList L = InitList();
    LNode *tail = L;
    for (int i = 0; i < n; i++) {
        LNode *s = (LNode *)malloc(sizeof(LNode));
        s->data = a[i];
        s->next = tail->next;       /* 接上"原来的后继"（空表时即头结点） */
        tail->next = s;
        tail = s;
    }
    return L;
}

/* 遍历：从首元结点出发，转回头结点即结束 */
void PrintList(LinkList L) {
    if (Empty(L)) {
        printf("(空表)\n");
        return;
    }
    for (LNode *p = L->next; p != L; p = p->next)
        printf("%d ", p->data);
    printf("\n");
}

/* 合并两个以尾指针表示的循环单链表，返回新表尾 —— O(1) */
LNode *Merge(LNode *rear1, LNode *rear2) {
    LNode *p = rear1->next;             /* ① 暂存 L1 的头结点 */
    rear1->next = rear2->next->next;    /* ② L1 尾接 L2 首元结点 */
    free(rear2->next);                  /* ③ 释放 L2 的头结点 */
    rear2->next = p;                    /* ④ L2 尾接 L1 头结点 */
    return rear2;
}

int main(void) {
    ElemType a[] = {1, 2, 3}, b[] = {7, 8, 9};
    LinkList L1 = CreateList(a, 3);
    LinkList L2 = CreateList(b, 3);

    PrintList(L1);                      /* 1 2 3 */
    PrintList(L2);                      /* 7 8 9 */

    /* 找两个表的尾指针（实际使用中尾指针会一直保存着，这里仅为演示） */
    LNode *r1 = L1;  while (r1->next != L1) r1 = r1->next;
    LNode *r2 = L2;  while (r2->next != L2) r2 = r2->next;

    LNode *rear = Merge(r1, r2);
    LinkList L = rear->next;            /* 新表的头结点 */
    PrintList(L);                       /* 1 2 3 7 8 9 */
    printf("表尾结点值 = %d\n", rear->data);     /* 9 */
    printf("表尾next->data = %d\n", rear->next->next->data); /* 1，环仍在 */
    return 0;
}
```

**典型应用**：约瑟夫问题（n 个人围成圈报数出列）——天然适合循环链表；环形缓冲区。

### 5.3 循环双链表

把双链表的首尾相接：**尾结点 next 指头结点，头结点 prior 指尾结点**。好处：从任何结点出发都能遍历全表，尾结点 O(1) 可达（`L->prior`），插入删除时**不再需要判空**。

| 判断 | 条件 |
|---|---|
| 空表 | `L->next == L`（同时 `L->prior == L`） |
| p 是尾结点 | `p->next == L` |
| p 是首元结点 | `p->prior == L` |

**核心操作**（与普通双链表相比，去掉所有 `!= NULL` 判断即可）：

```c
/* 初始化：两个指针都指向自己 */
DLinkList InitCircList(void) {
    DNode *head = (DNode *)malloc(sizeof(DNode));
    head->next = head;
    head->prior = head;
    return head;
}

/* 在 p 后插入 s（环中 p->next 一定存在，③无需判空） */
void InsertAfter(DNode *p, DNode *s) {
    s->next = p->next;          /* ① */
    s->prior = p;               /* ② */
    p->next->prior = s;         /* ③ p->next 哪怕是头结点也成立 */
    p->next = s;                /* ④ */
}

/* 删除 p 的后继 q（环中 q、q->next 一定存在） */
void DeleteNext(DNode *p) {
    DNode *q = p->next;
    p->next = q->next;
    q->next->prior = p;
    free(q);
}
```

> 把第 4.3 节双链表程序的 `CreateList` 改为尾插后执行 `head->next = head; head->prior = tail; tail->next = head;`，再换用上面两个无判空版本的操作，即可得到可运行的循环双链表程序。判空、判尾条件务必按上表记忆，这是选择题最爱。

---

## 六、静态链表

### 6.1 定义与存储结构

静态链表：用**数组**模拟链表——每个数组元素含数据域和**游标（cursor）**，游标存放**后继元素在数组中的下标**（不是内存地址！）。适用于**不支持指针的语言**（早期 Basic/Fortran），以及需要链表逻辑但内存受限的场合。

```c
#define MaxSize 50
#define NIL -1                      /* 游标 -1 表示"空指针" */

typedef struct {
    ElemType data;                  /* 数据域 */
    int next;                       /* 游标：后继结点的数组下标 */
} SNode, SLinkList[MaxSize];        /* SLinkList 即"含50个结点的静态链表类型" */
```

**结构图解**（0 号作数据链表头结点，1 号作备用链头，2 号起可分配；表内容 10→99→20→30）：

```text
下标   data   next          说明
 0     ▒▒     2    ← 数据链头结点，next指向首元结点(下标2)
 1     ▒▒     7    ← 备用链头结点，next指向第一个空闲结点
 2     10     6    ← 数据: a1=10, 后继在下标6
 3     20     4    ← 数据: a3=20
 4     30     NIL  ← 数据: a4=30, 表尾
 5     40     6    ← 已删除的结点, 挂回备用链
 6     99     3    ← 数据: a2=99
 7     ▒▒     8    ← 空闲结点(备用链: 1→7→8→9→NIL)
 8     ▒▒     9
 9     ▒▒     NIL
逻辑链: 头(0) → 2(10) → 6(99) → 3(20) → 4(30) → NIL
要点: ①逻辑次序由"游标"给出，与数组下标次序无关
      ②插入/删除只改游标，不移动元素 —— 与链表同理
      ③下标0/1为特殊头结点（本实现的约定）
```

### 6.2 完整 C 代码实现（可直接编译运行）

```c
#include <stdio.h>
#include <stdbool.h>

#define MaxSize 10                  /* 演示用小容量，便于打印数组全貌 */
#define NIL -1

typedef int ElemType;

typedef struct {
    ElemType data;
    int next;                       /* 游标：后继的数组下标 */
} SNode, SLinkList[MaxSize];

/* 初始化：下标0作数据链头结点，1作备用链头结点，其余串成备用链 */
void InitList(SLinkList L) {
    L[0].next = NIL;                /* 数据链为空表 */
    for (int i = 1; i < MaxSize - 1; i++)
        L[i].next = i + 1;          /* 1 → 2 → 3 → … */
    L[MaxSize - 1].next = NIL;
}

/* 从备用链头部摘一个空闲结点，返回下标；备用链空返回 NIL */
int NewNode(SLinkList L) {
    int k = L[1].next;
    if (k != NIL)
        L[1].next = L[k].next;      /* 备用链头后移 */
    return k;
}

/* 回收结点 k：头插回备用链 */
void FreeNode(SLinkList L, int k) {
    L[k].next = L[1].next;
    L[1].next = k;
}

/* 插入：在位序 i 处插入 e（与单链表同思路：找第 i-1 个结点） */
bool ListInsert(SLinkList L, int i, ElemType e) {
    if (i < 1)
        return false;
    int p = 0;                      /* 从数据链头结点出发 */
    for (int j = 0; j < i - 1 && p != NIL; j++)
        p = L[p].next;              /* 沿游标走 i-1 步 */
    if (p == NIL)
        return false;               /* i-1 越出表长 */
    int k = NewNode(L);
    if (k == NIL)
        return false;               /* 备用链空：表满 */
    L[k].data = e;
    L[k].next = L[p].next;          /* 改两条游标：先新后旧 */
    L[p].next = k;
    return true;
}

/* 删除位序 i 的元素 */
bool ListDelete(SLinkList L, int i, ElemType *e) {
    if (i < 1)
        return false;
    int p = 0;
    for (int j = 0; j < i - 1 && p != NIL && L[p].next != NIL; j++)
        p = L[p].next;
    if (p == NIL || L[p].next == NIL)
        return false;               /* i 不存在 */
    int k = L[p].next;              /* k：被删结点下标 */
    *e = L[k].data;
    L[p].next = L[k].next;          /* 摘下 k */
    FreeNode(L, k);                 /* 归还备用链 */
    return true;
}

/* 沿游标遍历打印 */
void PrintList(SLinkList L) {
    for (int p = L[0].next; p != NIL; p = L[p].next)
        printf("%d ", L[p].data);
    printf("\n");
}

/* 打印数组全貌：看清"游标 ≠ 次序" */
void DumpArray(SLinkList L) {
    printf("下标: ");
    for (int i = 0; i < MaxSize; i++) printf("%3d ", i);
    printf("\ndata: ");
    for (int i = 0; i < MaxSize; i++) printf("%3d ", L[i].data);
    printf("\nnext: ");
    for (int i = 0; i < MaxSize; i++) printf("%3d ", L[i].next);
    printf("\n");
}

int main(void) {
    SLinkList L;
    InitList(L);
    for (int i = 1; i <= 4; i++)    /* 插入 10 20 30 40 */
        ListInsert(L, i, i * 10);
    PrintList(L);                   /* 10 20 30 40 */

    ListInsert(L, 2, 99);           /* 第2位插99 */
    PrintList(L);                   /* 10 99 20 30 40 */

    ElemType e;
    ListDelete(L, 4, &e);           /* 删除30 */
    printf("删除 %d 后：", e);
    PrintList(L);                   /* 10 99 20 40 */

    DumpArray(L);                   /* 观察游标：逻辑次序≠下标次序 */
    return 0;
}
```

### 6.3 复杂度与特点

| 项目 | 说明 |
|---|---|
| 查找 / 按位序定位 | O(n)——沿游标走 |
| 插入 / 删除 | 定位 O(n)，**改游标 O(1)**，不移动数据元素 |
| 空间 | 预先分配 MaxSize，容量固定；"指针"是 int 下标，无 free/malloc |
| 失败情形 | 表满 = 备用链空（NewNode 返回 NIL） |

> ✍ 配套练习：题库卷 3（第 201–300 题，双链表/循环链表/静态链表）→ [打开](题库/03-选择题-第201-300题-双链循环静态.md)

---
## 七、四种存储结构对比

### 7.1 顺序表 vs 链表（总对比，简答题背这段）

| 维度 | 顺序表 | 链表 |
|---|---|---|
| 存取方式 | **随机存取** O(1) | **顺序存取**，从表头顺链走 O(n) |
| 逻辑 vs 物理 | 逻辑相邻 ⇒ 物理相邻 | 逻辑相邻，物理不一定相邻 |
| 查找 | 按值 O(n)（有序可折半 O(log n)） | 按值 O(n) |
| 插入/删除 | O(n)，大头在**移动元素**（平均 n/2、(n-1)/2 次） | O(1) 改指针，但定位前驱 O(n) |
| 空间分配 | 静态：容量定死可能溢出/浪费；动态：需扩容搬移 | 运行时按需分配，灵活 |
| 存储密度 | = 1（只存数据） | < 1（指针占空间） |
| 适用场景 | 表长变化不大、**按位序频繁访问**、频繁按值查找（配合有序+折半） | 长度动态变化、**频繁插入删除**、不知表长 |

**一句话总结**：顺序表"查找快、增删慢"，链表"增删快（改指针）、查找慢"；考题问"最省时间/空间"时，先看操作是存取型还是增删型。

### 7.2 链表各变体对比

| | 单链表 | 双链表 | 循环单链表 | 循环双链表 | 静态链表 |
|---|---|---|---|---|---|
| 找前驱 | O(n) | **O(1)** | O(n)（绕一圈） | **O(1)** | O(n) |
| 空表判据 | `L->next==NULL` | `L->next==NULL` | `L->next==L` | `L->next==L` | 头结点游标为 NIL |
| 尾结点判据 | `p->next==NULL` | `p->next==NULL` | `p->next==L` | `p->next==L` | 游标为 NIL |
| 表头/表尾插入 | 头 O(1)，尾 O(n) | 头 O(1)，尾 O(n) | 设**尾指针**后均 O(1) | `L->prior` 即尾，均 O(1) | O(n) 定位 |
| 两表合并 | O(n) 找尾 | O(n) 找尾 | 尾指针表示时 **O(1)** | O(1) | O(n) |
| 额外空间/结点 | 1 个指针 | 2 个指针 | 1 个指针 | 2 个指针 | 1 个 int 游标 |
| 典型应用 | 一般线性表 | 需双向操作 | 约瑟夫问题、环形缓冲 | 需双向+循环 | 无指针语言 |

---

## 八、常考题型汇总

**选择题高频（按出现频率排序）**：

1. **地址计算**：给 LOC(a1) 和元素大小，求 LOC(ai)（套 `LOC(a1)+(i-1)d`）；注意"第 i 个元素"与"下标 i"差 1。
2. **复杂度比较**：给操作场景（表头插/表尾插/按序号取/按值删），问顺序表与链表谁更快；或问最坏/平均移动次数（n/2、(n-1)/2）。
3. **头插法输出次序**：给定输入序列，问建表后（或依次出表）的输出序列——头插法结果为**逆序**。
4. **指针操作次序**：给四条打乱次序的语句（双链表插入的 4 步），问正确执行顺序。
5. **判空/判尾条件**：循环单链表、循环双链表、带头/不带头结点的各种条件辨析。
6. **头指针/头结点/首元结点**概念辨析：头指针是链表的"必要条件"；头结点不是必需。
7. **静态链表**：游标的含义（后继的**数组下标**而非地址）、表满的判定、插入删除改的是哪个分量。
8. **快慢/双指针模型**：找中点、找倒数第 k、判环——问"最少扫描几遍""指针怎么走"。

**综合题高频算法清单**（每个都建议动手默写）：

| 模型 | 核心技巧 | 本章位置 |
|---|---|---|
| 原地逆置 | 顺序表双端交换 / 链表头插法重建 | 2.6 例 2、3.2 Reverse |
| 删除所有值 x | 计数前移（顺序表）/ 前驱摘除（链表） | 2.6 例 3、3.6 例 1 |
| 删除最小值 | 一趟扫描记下标 + 表尾填补 | 2.6 例 1 |
| 合并有序表 | 双指针挑小尾插（递增）/ 头插（递减） | 3.6 例 3 |
| 找中点 / 倒数第 k / 判环 | 快慢指针、前后双指针 | 3.6 例 2、第十节真题 1 |
| 循环左移 p 位 | 三次逆置法 | 第十节真题 2 |
| 约瑟夫问题 | 循环链表 + 计数出队 | 5.2 |
| 拆分链表（奇偶/正负） | 尾插法分流到多条链 | 题库卷5 |

> ✍ 综合检验：题库卷 4（第 301–400 题，综合辨析与创新，含四科联动题）→ [打开](题库/04-选择题-第301-400题-综合辨析与创新.md)

---

## 九、易错点总结

1. **位序 vs 下标**：位序从 1 起，下标从 0 起。插入合法位序 `1 ≤ i ≤ n+1`，删除 `1 ≤ i ≤ n`。问"第 i 个元素的地址"与"data[i] 的地址"不是一回事。
2. **移动方向**：顺序表插入从**后往前**移、删除从**前往后**移；写反了会覆盖元素。平均移动次数：插入 n/2，删除 (n-1)/2。
3. **指针改接次序**：单链表插入必须 `s->next = p->next` 在 `p->next = s` **之前**；先改 p->next 会**断链**丢失后半表。
4. **双链表四步**：`s->next`、`s->prior` 先做，`p->next->prior = s` 再做，**`p->next = s` 最后做**；次序错则原后继的前驱改错人。
5. **删除结点后 free 与访问次序**：先 `free(q)` 再用 `q->next` 是访问已释放内存；应先 `p->next = q->next` 再 `free(q)`。链表删除后取"下一个待处理结点"要用**前驱**的 next（例题 1 的坑）。
6. **循环链表判空**：`L->next == L`（不是 `L == NULL`，也不是 `L->next == NULL`）；判尾 `p->next == L`。循环双链表空表时 `L->next == L && L->prior == L`。
7. **头结点不算表长**：Length 从首元结点数起；头结点不存数据、不计入长度。有的教材头结点存表长——做题以题目说明为准。
8. **头插法逆序**：头插法建表结果与输入**相反**；若题目要求"保持原序"却用了头插法，直接错。逆置的本质恰好就是"再来一次头插法"。
9. **静态链表游标**：`next` 是**数组下标**不是地址；判空用 NIL（-1）不是 NULL；表满判据是**备用链空**，不是 length==MaxSize（除非用别的实现约定）。
10. **循环链表遍历的终止**：用 `p != L`（回到头）终止，不要写成 `p != NULL`（永远不成立，死循环）；建表尾插时新结点必须接回环上（`s->next = tail->next` 而非 NULL）。
11. **"就地"/"尽可能高效"的要求**：题目写"就地"⇒ 空间 O(1)；写"尽可能高效"⇒ 一般要 O(n) 一遍扫描。双层循环 O(n²) 的写法正确但拿不到设计分。
12. **不带头结点的边界**：首位置插入要改头指针 L 本身、首结点删除后 L 要更新——用函数实现时头指针必须按"指针的指针"或返回值处理，直接传 L 改不动调用者的头指针。

---

## 十、真题解析2道

### 真题 1【2009 年 42 题】找倒数第 k 个结点（双指针/一次遍历）

**题目**：已知一个带有表头结点的单链表，结点结构为 `(data, link)`，假设该链表只给出了头指针 `list`。在不改变链表的前提下，设计一个尽可能高效的算法，查找链表中**倒数第 k 个**位置上的结点（k 为正整数）。若查找成功，输出该结点的 data 域的值，并返回 1；否则返回 0。要求：（1）描述算法的基本设计思想；（2）给出算法实现（C 语言）；（3）说明算法的时间复杂度。

**设计思想（标准答案要点）**：定义两个指针 p、q，初始都指向首元结点。让 q 先沿链走 k 步；若未走满 k 步就到达表尾（q 为空），说明表长不足 k，查找失败返回 0。之后 p、q **同步**后移，直到 q 到达表尾；此时 p 与 q 的距离恰为 k-1，p 即指向倒数第 k 个结点。全程只扫描链表一遍。

```c
typedef struct Node {
    int data;
    struct Node *link;          /* 真题给的结点结构 */
} Node;

int SearchK(Node *list, int k) {
    Node *p = list->link, *q = list->link;   /* p、q 都指向首元结点 */
    int cnt = 0;
    while (q != NULL) {
        q = q->link;            /* q 每轮都后移一步 */
        if (cnt < k)
            cnt++;              /* 前 k 轮：q 单独走，拉开距离 */
        else
            p = p->link;        /* 之后 p、q 同步走 */
    }
    if (cnt < k)                /* q 走到头时仍未拉开 k 步距离 */
        return 0;               /* 表长不足 k，失败 */
    printf("%d\n", p->data);    /* p 即倒数第 k 个结点 */
    return 1;
}
```

**验证**：表长 5（a1..a5），k=2。q 走 2 步到 a3 时 cnt=2，此后 p 开始走；q 再走 3 步到 NULL，p 走 3 步到 a4 = 倒数第 2 个 ✓。

**复杂度**：时间 O(n)（q 扫一遍，p 同步走）；空间 O(1)。

**评分点/易错**：① 表长 < k 的失败判定（cnt < k 返回 0）漏写扣分；② 两次遍历（先求表长再找第 n-k+1 个）也能得分但非"尽可能高效"，一次遍历双指针是满分答案；③ p、q 应从**首元结点**出发（若从头结点出发，同步时距离会多 1，需相应调整）。

### 真题 2【2010 年 42 题】数组循环左移 p 位（三次逆置法）

**题目**：设将 n（n > 1）个整数存放到一维数组 R 中。设计一个在时间和空间两方面都尽可能高效的算法，将 R 中保存的序列循环**左移 p**（0 < p < n）个位置，即将 R 中的数据由 (X0, X1, …, Xn-1) 变换为 (Xp, Xp+1, …, Xn-1, X0, X1, …, Xp-1)。要求：（1）给出算法的基本设计思想；（2）给出算法实现；（3）说明时间、空间复杂度。

**设计思想（标准答案要点）**：将数组看成两段 A = 前 p 个、B = 后 n-p 个，目标是 (A, B) → (B, A)。三次逆置可完成：先逆置 A，再逆置 B，最后整体逆置——即 `(A'B')' = (B, A)`。只借助一个辅助变量，时间 O(n)。

**图解**（R = {a b c d e f}，p = 2，目标 {c d e f a b}）：

```text
初始:        [a b | c d e f]      两段: A=ab, B=cdef
第1次逆置A:  [b a | c d e f]
第2次逆置B:  [b a | f e d c]
第3次整体逆置:[c d e f | a b]    ✓ 得到目标序列
```

```c
/* 将 R[from..to] 原地逆置 */
void Reverse(int R[], int from, int to) {
    int t;
    while (from < to) {
        t = R[from];            /* 两端交换 */
        R[from] = R[to];
        R[to] = t;
        from++;
        to--;
    }
}

void LeftShift(int R[], int n, int p) {
    if (p <= 0 || p >= n)       /* 题设 0<p<n，此处防御性判断 */
        return;
    Reverse(R, 0, p - 1);       /* ① 逆置前段 A */
    Reverse(R, p, n - 1);       /* ② 逆置后段 B */
    Reverse(R, 0, n - 1);       /* ③ 整体逆置 */
}
```

**验证**：R={a,b,c,d,e,f}, p=2：①→{b,a,c,d,e,f}，②→{b,a,f,e,d,c}，③→{c,d,e,f,a,b} ✓。

**复杂度**：时间 O(n)（每个元素被交换常数次，三次逆置共移动约 n 次）；空间 O(1)。

**评分点/易错**：① 本题属"顺序表"综合题（本题章的逆置模型直接套用，见 2.6 例 2）；② 常见次优解：循环 p 次、每次整体左移一位（O(p·n) 时间）或开辅助数组整体搬移（O(n) 时间但 O(n) 空间）——题目明确要求"时间和空间两方面尽可能高效"，这两类拿不满分；③ 下标范围写错（如 `Reverse(R, 0, p)`）是卷面常见笔误，务必用小样例验证。

> ✍ 动手检验：题库卷 5（第 401–500 题，算法设计综合题，含 2012-42 / 2015-42 / 2019-41 真题与四科联动题）→ 已生成，从 [题库索引](题库/README.md) 或 [卷5](题库/05-综合题-第401-500题-算法设计.md) 进入

---

## 十一、本章小结

```text
线性表 (逻辑结构: 线性)
├── 顺序存储 —— 顺序表
│     ├── 静态分配 data[MaxSize] / 动态分配 *data + realloc 扩容
│     ├── 随机存取 O(1)；LOC(ai)=LOC(a1)+(i-1)d
│     ├── 插入: 后往前移, 平均 n/2；删除: 前往后移, 平均 (n-1)/2 —— 均为 O(n)
│     └── 模型: 逆置(双端交换)、删除x(计数前移)、删最小值(表尾填补)
└── 链式存储 —— 链表
      ├── 单链表: 头指针/头结点/首元结点；头插(逆序)与尾插(同序)建表
      │     ├── 插入: s->next=p->next 先于 p->next=s；删除: 先改链再 free
      │     ├── 按位序 O(n) 定位 + O(1) 改指针；就地逆置 = 头插法重建
      │     └── 模型: 删x(前驱摘除)、找中点(快慢指针)、合并有序表(挑小尾插)
      ├── 双链表: prior+next；插入四步(先新后旧, p->next=s 最后)、删除两链
      ├── 循环单链表: 判空 L->next==L；尾指针 rear 可 O(1) 表头表尾操作、O(1) 合并
      ├── 循环双链表: 判空 L->next==L 且 L->prior==L；操作无需判空
      └── 静态链表: 数组+游标(后继的下标)；插删改游标不动元素；表满=备用链空
```

**学习建议**：① 上表每个"模型"至少独立手写一遍代码（可在题库对应分卷按标签找题练手）；② 指针操作题在纸上画图确认次序再落笔；③ 复杂度不要背结论，要会从"移动/比较次数"推导。

---
