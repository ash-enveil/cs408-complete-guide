# 01-线性表

> 数据结构 45 分值中的基础章节，也是后续栈、队列、串、树、图的"语法基础"。选择题高频考查存储结构辨析、平均移动元素次数推导、指针操作语句排序与复杂度；算法设计题中链表操作更是"御用考场"，逆置、归并、双指针等题型反复出现。

- [x] 章节主体完成（概念+完整C代码+复杂度分析+例题）
- [ ] 整理错题

## 目录

1. [线性表的定义与基本操作](#一线性表的定义与基本操作)
2. [顺序表](#二顺序表)
3. [单链表](#三单链表)
4. [双链表、循环链表与静态链表](#四双链表循环链表与静态链表)
5. [顺序表与链表的全面对比](#五顺序表与链表的全面对比)
6. [算法设计题专题](#六算法设计题专题)
7. [本章易错点汇总](#七本章易错点汇总)

---

## 一、线性表的定义与基本操作

线性表是具有**相同数据类型**的 n（n ≥ 0）个数据元素的**有限序列**，记作 `L = (a₁, a₂, …, aₙ)`，n 为表长，n = 0 时为空表。逻辑特征：除首元素外每个元素有唯一前驱，除尾元素外每个元素有唯一后继，元素间一对一。

注意：线性表是一种**逻辑结构**；顺序表和链表是它的两种**物理结构（存储结构）**，二者不要混为一谈。

### 1.1 基本操作（考纲九件套）

| 操作 | 含义 | C 风格接口 |
|---|---|---|
| InitList | 初始化空表 | `void InitList(SqList *L)` |
| DestroyList | 销毁表、释放资源 | `void DestroyList(SqList *L)` |
| ListInsert | 在第 i 个位置插入 e | `bool ListInsert(SqList *L, int i, ElemType e)` |
| ListDelete | 删除第 i 个元素，e 带回其值 | `bool ListDelete(SqList *L, int i, ElemType *e)` |
| LocateElem | **按值查找**：返回位序 | `int LocateElem(SqList *L, ElemType e)` |
| GetElem | **按位序查找**：取第 i 个元素 | `bool GetElem(SqList *L, int i, ElemType *e)` |
| Length | 求表长 | `int Length(SqList *L)` |
| PrintList | 遍历输出 | `void PrintList(SqList *L)` |
| Empty | 判空 | `bool Empty(SqList *L)` |

约定：**位序 i 从 1 开始**（408 与王道教材统一口径），C 数组下标从 0 开始，二者相差 1。

**例题 1**：下列运算中，不属于线性表基本操作的是（ ）。
A. 在第 i 个位置插入一个元素　B. 删除第 i 个元素　C. 对表中所有元素进行快速排序　D. 按元素值查找其位序

**答案：C**。**解析**：基本操作是逻辑结构层面定义的最小常用运算（初始化、销毁、插入、删除、查找、求长、输出、判空），排序是建立在基本操作之上的复合算法，并非线性表必须定义的基本操作。

---

## 二、顺序表

顺序表：用一组**地址连续**的存储单元依次存储线性表中的元素——逻辑上相邻的元素，物理位置也相邻。

### 2.1 存储结构：静态分配与动态分配

**① 静态分配**：定长数组，容量写死，满了不能扩容。**② 动态分配**：指针指向 `malloc` 申请的连续空间，容量不够时重新申请并复制数据（408 表述为 malloc/free 或 realloc）。

```c
#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>

#define MaxSize 50          /* 静态顺序表的最大容量 */
#define InitSize 10         /* 动态顺序表的初始容量 */
typedef int ElemType;       /* 元素类型，按需修改 */

/* 静态分配顺序表 */
typedef struct {
    ElemType data[MaxSize]; /* 定长数组，下标从 0 开始 */
    int length;             /* 当前表长 */
} SqList;

/* 动态分配顺序表 */
typedef struct {
    ElemType *data;         /* 指向动态数组首地址 */
    int MaxSize, length;    /* 最大容量、当前表长 */
} SeqList;

bool InitDynList(SeqList *L) {                       /* 初始化动态顺序表 */
    L->data = (ElemType *)malloc(InitSize * sizeof(ElemType));
    if (L->data == NULL) return false;
    L->MaxSize = InitSize; L->length = 0;
    return true;
}

/* 扩容 len 个位置（malloc + 复制 + free；亦可用 realloc） */
bool IncreaseSize(SeqList *L, int len) {
    int i; ElemType *p = L->data;
    L->data = (ElemType *)malloc((L->MaxSize + len) * sizeof(ElemType));
    if (L->data == NULL) { L->data = p; return false; }
    for (i = 0; i < L->length; i++) L->data[i] = p[i];  /* 复制旧数据 */
    L->MaxSize += len; free(p);
    return true;
}

void DestroyDynList(SeqList *L) {                    /* 销毁动态顺序表 */
    free(L->data); L->data = NULL;
    L->length = L->MaxSize = 0;
}
```

> 动态分配依然是**顺序存储**，扩容时要整体复制，并非链式存储；它只解决"容量固定"的问题。

### 2.2 顺序表的完整 C 实现

```c
void InitList(SqList *L) { L->length = 0; }         /* 静态数组无需申请空间 */
bool Empty(SqList *L) { return L->length == 0; }
int  Length(SqList *L) { return L->length; }

/* 按位序查找：位序 i 从 1 开始，结果由 e 带回 */
bool GetElem(SqList *L, int i, ElemType *e) {
    if (i < 1 || i > L->length) return false;       /* 位序越界检查 */
    *e = L->data[i - 1];
    return true;
}

/* 按值查找：返回元素第一次出现的位序，找不到返回 0 */
int LocateElem(SqList *L, ElemType e) {
    int i;
    for (i = 0; i < L->length; i++)
        if (L->data[i] == e) return i + 1;
    return 0;
}

/* 在位序 i（合法范围 1..length+1）处插入元素 e */
bool ListInsert(SqList *L, int i, ElemType e) {
    int j;
    if (L->length >= MaxSize) return false;         /* 表满 */
    if (i < 1 || i > L->length + 1) return false;   /* i 非法 */
    for (j = L->length; j >= i; j--)                /* 第 i 个及其后元素后移 */
        L->data[j] = L->data[j - 1];
    L->data[i - 1] = e;
    L->length++;
    return true;
}

/* 删除位序 i 的元素，被删值由 e 带回 */
bool ListDelete(SqList *L, int i, ElemType *e) {
    int j;
    if (i < 1 || i > L->length) return false;       /* 位序越界 */
    *e = L->data[i - 1];
    for (j = i; j < L->length; j++)                 /* 后继整体前移 */
        L->data[j - 1] = L->data[j];
    L->length--;
    return true;
}

void PrintList(SqList *L) {                         /* 遍历打印 */
    int i;
    for (i = 0; i < L->length; i++) printf("%d ", L->data[i]);
    printf("\n");
}

void DestroyList(SqList *L) { L->length = 0; }      /* 静态表无需 free */
```

### 2.3 插入与删除：平均移动次数推导（选择题必考）

**插入**：表长 n，合法位置 n+1 个（i = 1,…,n+1）。在第 i 位插入需移动 `n − i + 1` 个元素。等概率（1/(n+1)）下：

```text
平均移动次数 = (n + (n−1) + … + 0)/(n+1) = n(n+1)/2 / (n+1) = n/2
```

时间 O(n)：最好插表尾 O(1)，最坏插表头 O(n)。

**删除**：合法位置 n 个（i = 1,…,n），删第 i 位移动 `n − i` 个元素。等概率（1/n）下：

```text
平均移动次数 = ((n−1) + … + 0)/n = n(n−1)/2 / n = (n−1)/2
```

时间 O(n)：最好删表尾 O(1)，最坏删表头 O(n)。

**例题 2**：长度为 n 的顺序表，等概率插入一个元素所需移动元素的平均次数为（ ）。
A. n　B. n/2　C. (n−1)/2　D. (n+1)/2

**答案：B**。**解析**：插入位置共 n+1 个，各位置移动次数依次为 n, n−1, …, 0，平均 n/2 次。

**例题 3**：长度为 10 的顺序表，等概率删除一个元素平均移动 \_\_\_\_ 次；在表尾插入与在表头插入分别移动 \_\_\_\_ 次。

**答案：4.5；0、10**。**解析**：删除平均 (n−1)/2 = 4.5 次（期望值可以是小数）；表尾插入无需后移，表头插入要把全部 10 个元素后移。

### 2.4 查找：随机存取与按值查找

- **按位序查找（随机存取）**：首地址 + 下标直接定位，`data[i-1]`，时间 **O(1)**——顺序表最核心的优势。
- **按值查找**：只能逐个比较，最坏 n 次；等概率下平均比较 `(1+2+…+n)/n = (n+1)/2`，时间 **O(n)**；若表有序可折半查找 O(log n)。

**例题 4**：无序顺序表长度为 n，按值查找成功且各位置概率相等时，平均比较次数为（ ）。
A. n/2　B. (n−1)/2　C. (n+1)/2　D. n

**答案：C**。**解析**：第 i 个位置的元素需比较 i 次，ASL = (1+2+…+n)/n = (n+1)/2。按**值**查找是 O(n) 的顺序比较，按**位序**查找才是 O(1) 的随机存取。

### 2.5 顺序表的特点与适用场景

| 优点 | 缺点 |
|---|---|
| 随机存取，按位序 O(1) | 插删需大量移动元素，O(n) |
| 存储密度高（无指针开销） | 静态分配容量固定；动态扩容要整体复制 |
| 物理相邻，缓存友好 | 要求连续内存，受碎片限制 |

适用：**表长变化不大、查询多、插删少**的场合。

**例题 5**：下列关于顺序表的说法中，正确的是（ ）。
A. 顺序表支持随机存取，所以按值查找也是 O(1)
B. 动态分配的顺序表插入元素时不需要移动元素
C. 顺序表存储密度高，链表结点除数据外还有指针域开销
D. 顺序表按位序与按值查找的时间复杂度都是 O(1)

**答案：C**。**解析**：随机存取只保证按下标取元素 O(1)，按值查找仍要顺序扫描 O(n)，A、D 错；动态分配只改变容量分配方式，插入后移元素的代价不变，B 错。

---

## 三、单链表

链表通过**指针**把零散内存块（结点）串联：逻辑相邻 ≠ 物理相邻。单链表结点只含指向后继的指针。

### 3.1 结点结构与头结点

```c
typedef int ElemType;
/* 单链表结点 */
typedef struct LNode {
    ElemType data;          /* 数据域 */
    struct LNode *next;     /* 指针域：指向后继结点 */
} LNode, *LinkList;        /* LinkList 等价于 LNode*，强调它是头指针 */

bool InitList(LinkList *L) {                       /* 初始化带头结点空表 */
    *L = (LNode *)malloc(sizeof(LNode));
    if (*L == NULL) return false;
    (*L)->next = NULL;                             /* 头结点后继为空 */
    return true;
}
bool Empty(LinkList L) { return L->next == NULL; } /* 判空 */
```

| 概念 | 含义 |
|---|---|
| 头指针 L | 指向链表第一个结点（有头结点时指向头结点）；有头指针才能称为一个表 |
| 头结点 | 数据域不存信息（或存表长）、指针域指向首元结点；**不计入表长** |
| 首元结点 | 存放第一个数据元素 a₁ 的结点 |
| 空表判定 | 带头结点 `L->next == NULL`；不带头结点 `L == NULL` |

带头结点的好处：① 在首元结点前插入、删除首元结点时与其他位置操作**统一**，不必修改头指针；② 空表与非空表处理统一。

**例题 6**：下列关于带头结点单链表的叙述中，错误的是（ ）。
A. 头指针始终指向头结点，插入删除首元结点时头指针不会改变
B. 空表的判定条件是头结点的 next 为 NULL
C. 头结点中存储第一个数据元素 a₁
D. 头结点不计入链表长度

**答案：C**。**解析**：头结点数据域不放数据元素，a₁ 存放在首元结点；头结点的意义是让首元结点也"有前驱"，统一插删操作。

### 3.2 建表：头插法与尾插法

```c
/* 头插法：新结点始终插在头结点之后；建成的表与输入顺序相反（逆序） */
LinkList List_HeadInsert(LinkList L, ElemType a[], int n) {
    LNode *s; int i;
    for (i = 0; i < n; i++) {
        s = (LNode *)malloc(sizeof(LNode));
        s->data = a[i];
        s->next = L->next;  /* 新结点指向原首元结点 */
        L->next = s;
    }
    return L;
}

/* 尾插法：尾指针 r 始终跟踪表尾；建成的表与输入顺序相同 */
LinkList List_TailInsert(LinkList L, ElemType a[], int n) {
    LNode *s, *r = L;       /* r 初始指向头结点 */
    int i;
    for (i = 0; i < n; i++) {
        s = (LNode *)malloc(sizeof(LNode));
        s->data = a[i]; s->next = NULL;
        r->next = s;        /* 当前尾结点挂上 s */
        r = s;              /* 尾指针后移，勿漏 */
    }
    return L;
}
```

**例题 7**：依次读入数据 1, 2, 3, 4 建立带头结点单链表，头插法与尾插法得到的序列分别是？

**答案：4, 3, 2, 1 和 1, 2, 3, 4**。**解析**：头插法每个新元素都插在最前面，结果逆序——利用此特性可实现链表逆置；尾插法始终在尾部追加，保持原序。

### 3.3 查找与求表长

```c
/* 按位序查找：返回第 i 个元素结点指针；i=0 返回头结点；找不到返回 NULL */
LNode *GetElem(LinkList L, int i) {
    int j = 1;
    LNode *p = L->next;     /* p 从首元结点起步，计数从 1 开始 */
    if (i == 0) return L;
    if (i < 1) return NULL;
    while (p != NULL && j < i) { p = p->next; j++; }
    return p;
}

/* 按值查找：返回第一个数据等于 e 的结点指针，找不到返回 NULL */
LNode *LocateElem(LinkList L, ElemType e) {
    LNode *p = L->next;
    while (p != NULL && p->data != e) p = p->next;
    return p;
}

/* 求表长：遍历计数，头结点不计入 */
int Length(LinkList L) {
    int len = 0; LNode *p = L->next;
    while (p != NULL) { len++; p = p->next; }
    return len;
}
```

链表**不支持随机存取**：按位序、按值查找都只能从表头顺链扫描，均为 O(n)。

### 3.4 插入：后插、前插、按位序插入

```c
/* 后插操作：在结点 p 之后插入元素 e */
bool InsertNextNode(LNode *p, ElemType e) {
    LNode *s = (LNode *)malloc(sizeof(LNode));
    if (p == NULL || s == NULL) return false;
    s->data = e;
    s->next = p->next;      /* 先接住 p 的后继 */
    p->next = s;            /* 再让 p 指向 s——顺序不可颠倒 */
    return true;
}

/* 前插操作（后插 + 交换数据技巧）：在 p 之前插入 e，时间 O(1) */
bool InsertPriorNode(LNode *p, ElemType e) {
    LNode *s = (LNode *)malloc(sizeof(LNode));
    if (p == NULL || s == NULL) return false;
    s->next = p->next; p->next = s;
    s->data = p->data;      /* p 的原数据挪到新结点 */
    p->data = e;            /* e 放进 p——逻辑上 e 插到了 p 前面 */
    return true;
}

/* 按位序插入：找到第 i-1 个结点后做后插 */
bool ListInsert(LinkList L, int i, ElemType e) {
    LNode *p = GetElem(L, i - 1);   /* i=1 时"前驱"正是头结点 */
    if (p == NULL) return false;
    return InsertNextNode(p, e);
}
```

**例题 8**：在单链表指针 p 所指结点后插入新结点 s，正确的语句序列是（ ）。
A. `p->next=s; s->next=p->next;`
B. `s->next=p->next; p->next=s;`
C. `p->next=s; p->next->next=s;`
D. `s->next=p->next; s=p->next;`

**答案：B**。**解析**：必须先让 s 接住 p 的后继，再让 p 指向 s。若先执行 `p->next=s`，p 原后继的地址永久丢失，链表断链。

### 3.5 删除：按位序删除与"偷天换日"

```c
/* 按位序删除：找第 i-1 个结点 p，删其后继 q，被删值由 e 带回 */
bool ListDelete(LinkList L, int i, ElemType *e) {
    LNode *p = GetElem(L, i - 1), *q;
    if (p == NULL || p->next == NULL) return false;
    q = p->next;            /* q 指向被删结点 */
    *e = q->data;
    p->next = q->next;      /* 前驱绕过 q 直连后继 */
    free(q);
    return true;
}

/* 删除指定结点 p（偷天换日法）：后继数据覆盖 p，再删后继；p 不能是尾结点 */
bool DeleteNode(LNode *p) {
    LNode *q = p->next;
    if (p == NULL || q == NULL) return false;  /* 尾结点无后继可借 */
    p->data = q->data;
    p->next = q->next;
    free(q);
    return true;            /* 无需找前驱，O(1) */
}

void PrintList(LinkList L) {                        /* 遍历打印 */
    LNode *p = L->next;
    while (p != NULL) { printf("%d ", p->data); p = p->next; }
    printf("\n");
}

void DestroyList(LinkList L) {                      /* 从头结点起逐个释放 */
    LNode *p = L, *q;
    while (p != NULL) { q = p->next; free(p); p = q; }
}
```

**例题 9**：已知单链表中某非尾结点的指针为 p，删除 p 所指结点的最优时间复杂度为（ ）。
A. O(1)　B. O(log n)　C. O(n)　D. O(n²)

**答案：A**。**解析**：偷天换日法——把后继数据复制到 p，再删除后继，无需找前驱，O(1)。但若 p 是尾结点则此法失效，只能从表头找前驱，退化 O(n)。

### 3.6 不带头结点时的特殊处理

不带头结点时头指针 L 直接指向首元结点，空表 `L == NULL`；在第一个位置插入需单独修改头指针：`s->next = L; L = s;`，删除首元结点同理。因此 408 算法题除题目明确说明外，**默认带头结点**。

---

## 四、双链表、循环链表与静态链表

### 4.1 双链表

结点增加指向前驱的 `prior` 指针，可双向遍历，找前驱 O(1)（单链表找前驱必须从表头扫描 O(n)）。

```c
typedef struct DNode {
    ElemType data;
    struct DNode *prior;    /* 前驱指针 */
    struct DNode *next;     /* 后继指针 */
} DNode, *DLinkList;

/* 在 p 之后插入 s：先连后、再连前，最后才动 p->next */
bool InsertNextDNode(DNode *p, DNode *s) {
    if (p == NULL || s == NULL) return false;
    s->next = p->next;              /* ① s 接上 p 原后继 */
    if (p->next != NULL)
        p->next->prior = s;         /* ② 原后继前驱回指 s */
    s->prior = p;                   /* ③ s 前驱指向 p */
    p->next = s;                    /* ④ p 后继指向 s */
    return true;
}

/* 删除 p 的后继 q */
bool DeleteNextDNode(DNode *p) {
    DNode *q = p->next;
    if (q == NULL) return false;
    p->next = q->next;
    if (q->next != NULL) q->next->prior = p;
    free(q);
    return true;
}
```

**例题 10**：在双链表中 p 所指结点后插入 s 所指结点，语句执行顺序合理的是（ ）。
A. `p->next=s; s->next=p->next; p->next->prior=s; s->prior=p;`
B. `s->next=p->next; p->next->prior=s; s->prior=p; p->next=s;`
C. `s->prior=p; p->next=s; s->next=p->next; p->next->prior=s;`
D. `p->next->prior=s; s->next=p->next; p->next=s; s->prior=p;`

**答案：B**。**解析**：必须先借 `p->next` 找到原后继完成接线，最后再改 `p->next`，否则原后继地址丢失。四句口诀"先连后、再连前"。

### 4.2 循环单链表

尾结点的 next 不置 NULL，而是**回头指向头结点**；判空条件 `L->next == L`，尾结点判定 `p->next == L`。

```c
bool InitCirList(LinkList *L) {                     /* 初始化带头结点循环单链表 */
    *L = (LNode *)malloc(sizeof(LNode));
    if (*L == NULL) return false;
    (*L)->next = *L;        /* 头结点后继指向自己——空表标志 */
    return true;
}
```

常只设**尾指针 rear**：`rear` 定位表尾 O(1)，`rear->next` 即头结点（表头也 O(1)）；合并两个循环单链表只需改少量指针，连接 O(1)。

### 4.3 循环双链表

头结点 `prior` 指向尾结点、尾结点 `next` 指向头结点，形成双向环。空表：`L->next = L; L->prior = L;`（判空 `L->next == L`）；尾结点判定 `p->next == L`。插删改指针与普通双链表相同，但环上**没有 NULL**，所有"后继是否为 NULL"的判断都改为"是否等于 L"，可省去判空分支。

### 4.4 静态链表

借助**数组**描述链表：结点含数据域与**游标（cursor）**，游标存后继的数组下标，用分配/回收下标代替 malloc/free，供没有指针的语言使用。

```c
#define StaticMax 50
typedef struct {
    ElemType data;      /* 数据域 */
    int next;           /* 游标：后继下标，-1 表示表尾 */
} SNode;
typedef struct {
    SNode nodes[StaticMax];
    int first;          /* 数据链表头结点下标（通常取 0 号） */
    int avail;          /* 备用空闲链表的头下标 */
} SLinkList;
```

0 号结点一般作头结点，未用结点以游标链成"备用链表"：插入时摘一个、删除时挂回去。插删只改游标不移动元素，但**不能随机存取**，仍要顺游标遍历，容量固定。

**例题 11**：只设尾指针 rear 的循环单链表，访问首元结点与尾结点的时间复杂度分别为（ ）。
A. O(1)、O(1)　B. O(1)、O(n)　C. O(n)、O(1)　D. O(n)、O(n)

**答案：A**。**解析**：尾结点即 rear，O(1)；`rear->next` 是头结点，其 next 即首元结点，也 O(1)。这是循环单链表配尾指针而不是头指针的原因；只设头指针时找表尾要 O(n)。

---

## 五、顺序表与链表的全面对比

| 对比项 | 顺序表 | 链表 |
|---|---|---|
| 存取方式 | **随机存取**：按位序 O(1) | **顺序存取**：按位序顺链扫描 O(n) |
| 逻辑/物理结构 | 逻辑相邻，物理也相邻 | 逻辑相邻，物理可不相邻（指针维系） |
| 按值查找 | O(n)（有序可折半 O(log n)） | O(n) |
| 插入/删除 | O(n)，大量移动元素 | 找到位置后改指针 O(1)；但**找位置仍 O(n)** |
| 空间分配 | 静态定长或动态整体扩容 | 按需 malloc/free，随时增减 |
| 存储密度 | 高（数组无额外开销） | 低（每结点含 1～2 个指针域） |
| 内存要求 | 连续大块空间 | 零散块即可 |
| 适用场景 | 查询多、插删少、表长可预估 | 插删频繁、表长变化大 |

单链表省空间只能向后走；双链表空间换时间、双向移动；循环链表适合环型数据（如进程轮转调度）与从任意点遍历全表。

**例题 12**：下列关于顺序表和链表的比较，正确的是（ ）。
A. 顺序表插入删除的效率一定低于链表
B. 链表插入删除不需移动元素，所以在链表任何位置插入删除都是 O(1)
C. 若线性表最常用的操作是按下标存取元素，则宜选用顺序表
D. 链表的存储密度高于顺序表

**答案：C**。**解析**：按下标存取即随机存取，顺序表 O(1)，C 对。A、B 是同一陷阱：链表"改指针"O(1)，但**定位插入点**要先顺链找前驱 O(n)，综合仍 O(n)；只有已持有插入点指针时才 O(1)。链表带指针开销，存储密度更低，D 错。

---

## 六、算法设计题专题

以下代码均针对**带头结点的单链表**（LinkList L），可直接作为答题模板。

### ① 就地逆置单链表（三指针头插法）

思路：把原链结点逐个摘下头插到头结点后；pre 指向已逆置部分，p 扫描原链，r 暂存 p 的后继防断链。时间 O(n)，空间 O(1)。

```c
LinkList ReverseList(LinkList L) {
    LNode *pre = NULL, *p = L->next, *r;
    L->next = NULL;         /* 摘下原链，头结点充当新链头 */
    while (p != NULL) {
        r = p->next;        /* 暂存后继 */
        p->next = pre;      /* p 头插到已逆置部分前面 */
        pre = p; p = r;
    }
    L->next = pre;          /* 头结点接上逆置后的首元结点 */
    return L;
}
```

### ② 找中间结点（快慢指针）

思路：慢指针走一步、快指针走两步；快指针到尾时慢指针恰在中间。时间 O(n)，空间 O(1)。

```c
LNode *FindMiddle(LinkList L) {  /* n 为偶数时返回第 n/2+1 个结点 */
    LNode *slow = L->next, *fast = L->next;
    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;
    }
    return slow;
}
```

### ③ 删除所有值为 x 的结点（双指针）

思路：pre 为 p 的前驱；匹配时 pre 不动只绕过 p，不匹配时双指针齐进。头结点使首元结点无需特判。时间 O(n)，空间 O(1)。

```c
void DeleteAllX(LinkList L, ElemType x) {
    LNode *pre = L, *p = L->next, *q;
    while (p != NULL) {
        if (p->data == x) {
            q = p;
            pre->next = p->next;   /* 前驱绕过 p（pre 保持不动） */
            p = p->next; free(q);
        } else { pre = p; p = p->next; }
    }
}
```

### ④ 两个有序表归并（顺序表版与链表版）

思路：两表各设游标取小者，游标后移；一表取空后整体接上另一表剩余部分。时间 O(m+n)。

```c
/* 顺序表版：归并两个递增顺序表到 C（C 容量需足够），不计结果空间 O(1) */
void MergeSq(SqList *A, SqList *B, SqList *C) {
    int i = 0, j = 0, k = 0;
    while (i < A->length && j < B->length) {
        if (A->data[i] <= B->data[j]) C->data[k++] = A->data[i++];
        else C->data[k++] = B->data[j++];
    }
    while (i < A->length) C->data[k++] = A->data[i++];  /* 接上剩余 */
    while (j < B->length) C->data[k++] = B->data[j++];
    C->length = k;
}

/* 链表版：复用原结点，不新申请；空间 O(1) */
LinkList MergeLink(LinkList A, LinkList B) {
    LNode *pa = A->next, *pb = B->next, *r = A;
    while (pa != NULL && pb != NULL) {
        if (pa->data <= pb->data) { r->next = pa; r = pa; pa = pa->next; }
        else { r->next = pb; r = pb; pb = pb->next; }
    }
    r->next = (pa != NULL) ? pa : pb;  /* 挂上剩余链段 */
    free(B);                           /* B 的头结点不再使用 */
    return A;
}
```

### ⑤ 判断链表有环及找环入口（快慢指针）

思路：快指针两步、慢指针一步，有环必在环内相遇；相遇后一指针回表头，两指针同速再走，**二次相遇点即环入口**。时间 O(n)，空间 O(1)。

```c
bool HasCycle(LinkList L) {
    LNode *slow = L->next, *fast = L->next;
    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) return true;   /* 环内相遇 */
    }
    return false;
}

LNode *CycleEntry(LinkList L) {
    LNode *slow = L->next, *fast = L->next, *p = L->next;
    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) {                    /* 第一次相遇 */
            while (p != slow) { p = p->next; slow = slow->next; }
            return p;                           /* 第二次相遇：环入口 */
        }
    }
    return NULL;
}
```

**例题 13（算法设计）**：证明"快慢指针第一次相遇后，一指针回表头、两指针同速前进会在环入口再次相遇"，并给出复杂度。

**答案**：设表头到环入口距离为 a，入口到首次相遇点沿环距离为 b，相遇点沿环回到入口距离为 c（环长 b+c）。相遇时慢指针走 a+b，快指针走 a+b+k(b+c)，由二倍速关系得 `a+b+k(b+c) = 2(a+b)`，即 `a = (k−1)(b+c) + c`：表头到入口的距离，恰等于"从相遇点沿环走 c 到入口再绕若干整圈"的长度。故一指针从表头、一指针从相遇点同速出发，必在入口重逢。时间 O(n)、空间 O(1)。**解析**：每轮须先判 `fast` 与 `fast->next` 均非空再走两步，否则解引用 NULL 出错。

### ⑥ 找倒数第 k 个结点（双指针一次遍历）

思路：p 先走 k 步，再与 q 同步后移；p 到尾时 q 距尾部恰为 k。时间 O(n)，空间 O(1)。

```c
LNode *FindKthToTail(LinkList L, int k) {  /* k 从 1 起；表长不足 k 返回 NULL */
    LNode *p = L->next, *q = L->next;
    int i = 0;
    if (k < 1) return NULL;
    while (p != NULL && i < k) { p = p->next; i++; }
    if (i < k) return NULL;
    while (p != NULL) { p = p->next; q = q->next; }
    return q;
}
```

### ⑦ 两个链表的第一个公共结点

思路：公共部分是同一条"Y 字形"尾巴；先求两表长度，长表指针先走长度差，再同步前进，第一次指针相等处即公共起点。时间 O(m+n)，空间 O(1)。

```c
static int GetLen(LNode *h) { int n = 0; while (h != NULL) { n++; h = h->next; } return n; }

LNode *FindFirstCommon(LNode *A, LNode *B) {  /* A、B 传两表首元指针 */
    int la = GetLen(A), lb = GetLen(B), d = la - lb;
    LNode *p = A, *q = B;
    while (d > 0) { p = p->next; d--; }   /* 长表先走差步 */
    while (d < 0) { q = q->next; d++; }
    while (p != NULL && p != q) { p = p->next; q = q->next; }
    return p;      /* 同时走到 NULL 说明无公共结点 */
}
```

### ⑧ 顺序表去重 / 删除有序表重复项（双指针）

思路：k 指向已保留部分的最后位置；扫描指针 i 发现与保留值不同的元素才前移写入，相同者跳过。时间 O(n)，空间 O(1)。

```c
int DedupSq(SqList *L) {                    /* 有序顺序表就地去重，返回新表长 */
    int i, k = 0;
    if (L->length == 0) return 0;
    for (i = 1; i < L->length; i++)
        if (L->data[i] != L->data[k])
            L->data[++k] = L->data[i];      /* 新值才保留 */
    L->length = k + 1;
    return L->length;
}
```

无序顺序表去重可用"逐个检查是否已出现"的朴素法 O(n²)，或先排序再去重 O(n log n)。

### ⑨ 单链表奇偶位序重排

思路：奇数位结点、偶数位结点各链一条链，最后奇数链接偶数链头；相对顺序均不变。时间 O(n)，空间 O(1)。

```c
LinkList OddEvenList(LinkList L) {
    LNode *odd, *even, *evenHead;
    if (L->next == NULL) return L;
    odd = L->next; even = odd->next; evenHead = even;
    while (even != NULL && even->next != NULL) {
        odd->next = even->next;     /* 奇数链接下一个奇数位 */
        odd = odd->next;
        even->next = odd->next;     /* 偶数链接下一个偶数位 */
        even = even->next;
    }
    odd->next = evenHead;           /* 奇尾接偶头 */
    return L;
}
```

**例题 14（算法设计）**：设计算法找出两个单链表的第一个公共结点，要求时间 O(m+n)、空间 O(1)。

**答案**：见 ⑦ 的长度差对齐法。**解析**：公共结点的本质是两表从某点起**共享同一段链**（指针相同，而非仅数据相等，故不能只按值比较）。求长 → 长表先走差值 → 同步比较指针，第一次指针相等处即答案；两指针同时到 NULL 则无公共结点。该思路与⑥"倒数第 k 个"同属"双指针制造同步差"的经典套路。

---

## 七、本章易错点汇总

1. **"随机存取"的含义**：指按下标（位序）直接定位 O(1)，不是"按值随便存取"；顺序表按值查找仍是 O(n)。
2. **位序从 1、下标从 0**：GetElem 取第 i 个元素对应 `data[i-1]`；插入合法范围 `1..length+1`，删除合法范围 `1..length`。
3. **平均移动次数**：插入 n/2、删除 (n−1)/2，分母不同（插入 n+1 个位置、删除 n 个位置）；期望值可以是小数（如 4.5 次）。
4. **头结点不计入表长**，数据域不存 a₁；带头结点空表判 `L->next==NULL`，不带头判 `L==NULL`。
5. **链表插删改指针的顺序**：先"接住后继"再改前向指针（`s->next=p->next; p->next=s;`），颠倒即断链；双链表四句"先连后、再连前"，最后才动 `p->next`。
6. **链表插删的复杂度**：已知插入点指针时改指针 O(1)，但从头定位该点仍 O(n)；笼统说"链表插删都是 O(1)"是常见错误。
7. **偷天换日法删不掉尾结点**：删指定结点 O(1) 依赖后继存在；p 为尾结点时只能回表头找前驱，退化 O(n)。
8. **循环链表判别看 L 不看 NULL**：循环单链表空表 `L->next==L`、尾结点 `p->next==L`；配尾指针表头表尾都 O(1)；循环双链表空表 `L->next==L && L->prior==L`。
9. **边界表长 n=0 与 n=1**：空表插入、单结点表删除/逆置、快慢指针判环等必须单独验证；删除最后一个结点后要保证链尾收束正确。
10. **头插法建表结果逆序、尾插法保序**；尾插法忘记尾指针后移会导致结点挂接错误或断链；malloc 后必检查、删除后必 free；动态扩容是 malloc+复制+free，仍是顺序存储；**静态链表**插删只改游标不移动元素，但不能随机存取。

---

## 附：算法复杂度速查表

| 操作 / 算法 | 顺序表 | 单链表 | 备注 |
|---|---|---|---|
| 初始化 / 判空 / 求表长 | O(1) / O(1) / O(1) | O(1) / O(1) / O(n) | 链表求长需遍历 |
| 按位序查找 GetElem | **O(1)** | O(n) | 顺序表随机存取 |
| 按值查找 LocateElem | O(n)（有序可 O(log n)） | O(n) | — |
| 插入 / 删除 | O(n)（移动元素） | O(n) 定位 + O(1) 改指针 | 已知结点指针时插删 O(1) |
| 就地逆置 | O(n) | O(n)，空间 O(1) | 三指针头插法 |
| 找中间 / 判环 / 环入口 | — | O(n)，空间 O(1) | 快慢指针 |
| 删除所有值为 x | O(n) | O(n)，空间 O(1) | 链表双指针 |
| 两有序表归并 | O(m+n) | O(m+n)，空间 O(1) | 链表版复用原结点 |
| 倒数第 k / 第一个公共结点 | — | O(n) / O(m+n) | 双指针 |
| 有序表去重 / 奇偶重排 | O(n)，空间 O(1) | O(n)，空间 O(1) | 双指针 |
