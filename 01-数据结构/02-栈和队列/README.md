# 02-栈和队列

> 数据结构选择题的高频小章：栈的出栈序列计数（卡特兰数）、循环队列的判空判满与元素个数几乎年年出现；综合题常考括号匹配、中缀表达式转后缀并求值的手算过程；栈与递归、队列与树的层次遍历/图 BFS 的结合也是大题常客。

- [x] 章节主体完成（概念 + 完整C代码 + 手算例题）
- [ ] 整理错题

## 目录

1. [栈](#一栈)
2. [队列](#二队列)
3. [栈的应用](#三栈的应用)
4. [队列的应用](#四队列的应用)
5. [数组与特殊矩阵的压缩存储](#五数组与特殊矩阵的压缩存储)
6. [本章易错点汇总](#六本章易错点汇总)

---

## 一、栈

### 1.1 栈的定义与基本运算

栈（Stack）是只允许在**表尾（栈顶 top）**进行插入和删除的线性表，又称为后进先出表（**LIFO，Last In First Out**）。另一端称为栈底（bottom）；不含任何元素时为空栈。

| 基本运算 | 含义 | 时间复杂度 |
|---|---|---|
| InitStack(&S) | 初始化空栈 | O(1) |
| Push(&S, x) | 入栈（压栈）：新元素放到栈顶 | O(1) |
| Pop(&S, &x) | 出栈（弹栈）：删除并返回栈顶元素 | O(1) |
| GetTop(S, &x) | 读栈顶元素（不修改栈） | O(1) |
| StackEmpty(S) | 判空 | O(1) |

栈的插入删除位置受限，但存取仍都是 O(1)；栈的数学性质、判空判满条件是选择题的主要命题点。

### 1.2 数学性质：合法出栈序列数（卡特兰数）

n 个**互不相同**的元素按固定顺序依次进栈，进栈过程中可以随时出栈，则可能得到的不同出栈序列个数为第 n 个**卡特兰数**（Catalan 数）：

```text
C_n = 1/(n+1) · C(2n, n) = C(2n,n)/(n+1)
```

| n | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| C_n | 1 | 1 | 2 | **5** | **14** | 42 | 132 |

以 n=3（入栈 1,2,3）为例，5 种合法出栈序列是：`123、132、213、231、321`；唯一不合法的是 `312`（3 第一个出栈时 1、2 均在栈内且 2 压在 1 上面，不可能先出 1 再出 2）。

> 注意适用前提：**元素互不相同、入栈次序固定、每个元素恰好入栈一次**。若元素有重复或入栈次序可变，不能套用卡特兰数。

### 1.3 顺序栈

用一组连续存储单元存放数据，附一个栈顶指针 top。top 有**两种常见约定**，对应的空/满条件与入出栈语句完全不同，做题前必须先看清题目约定：

| 约定 | top 含义 | 初始值 | 入栈 | 出栈 | 栈空 | 栈满 |
|---|---|---|---|---|---|---|
| 约定一 | top 指向**栈顶元素** | -1 | `S.data[++top]=x` | `x=S.data[top--]` | top == -1 | top == MaxSize-1 |
| 约定二 | top 指向**栈顶元素的下一位置** | 0 | `S.data[top++]=x` | `x=S.data[--top]` | top == 0 | top == MaxSize |

以下采用约定一给出完整 C99 实现：

```c
#include <stdio.h>
#include <stdbool.h>

#define MaxSize 100

typedef int ElemType;

/* 顺序栈：top 指向栈顶元素，空栈 top = -1 */
typedef struct {
    ElemType data[MaxSize];
    int top;
} SqStack;

void InitStack(SqStack *S) {
    S->top = -1;
}

bool StackEmpty(SqStack *S) {
    return S->top == -1;
}

bool Push(SqStack *S, ElemType x) {
    if (S->top == MaxSize - 1) return false;   /* 栈满，拒绝入栈 */
    S->data[++S->top] = x;                      /* 指针先加，再放元素 */
    return true;
}

bool Pop(SqStack *S, ElemType *x) {
    if (S->top == -1) return false;             /* 栈空，拒绝出栈 */
    *x = S->data[S->top--];                     /* 先取元素，指针再减 */
    return true;
}

bool GetTop(SqStack *S, ElemType *x) {
    if (S->top == -1) return false;
    *x = S->data[S->top];
    return true;
}
```

### 1.4 共享栈

让两个顺序栈**共享同一段一维数组空间**：两个栈的栈底分别设在数组两端，栈 0 从左向右增长，栈 1 从右向左增长。这样两个栈可以互相调节余缺，只有当整个数组被占满时才算栈满，比分别给两个栈各开一个数组更省空间。

- 初始 `top0 = -1`（栈 0 栈顶指针，约定一），`top1 = MaxSize`（栈 1 从右端反向增长）；
- 栈 0 入栈：`data[++top0] = x`；栈 1 入栈：`data[--top1] = x`；
- **栈满条件：`top0 + 1 == top1`**（两个栈顶指针相邻，中间没有空位）。

```c
/* 共享栈：两个栈相向增长，总容量 MaxSize */
typedef struct {
    ElemType data[MaxSize];
    int top0, top1;
} ShStack;

void InitShStack(ShStack *S) {
    S->top0 = -1;
    S->top1 = MaxSize;
}

/* 向 0 号栈（左侧）压入 x */
bool Push0(ShStack *S, ElemType x) {
    if (S->top0 + 1 == S->top1) return false;   /* 共享栈已满 */
    S->data[++S->top0] = x;
    return true;
}

/* 向 1 号栈（右侧）压入 x */
bool Push1(ShStack *S, ElemType x) {
    if (S->top0 + 1 == S->top1) return false;
    S->data[--S->top1] = x;
    return true;
}
/* 出栈方向相反：0 号栈 x=data[top0--]（空栈 top0==-1）；1 号栈 x=data[top1++]（空栈 top1==MaxSize） */
```

### 1.5 链式栈

链式栈通常采用**不带头结点**的单链表实现，栈顶指针即链表头指针：入栈用**头插法**（新结点插在表头），出栈删除表头结点。优点是多个栈共享存储、一般不会栈满（仅受内存限制）。

```c
#include <stdlib.h>

typedef struct Linknode {
    ElemType data;
    struct Linknode *next;
} Linknode, *LiStack;

void InitStack(LiStack *S) {
    *S = NULL;                  /* 不带头结点：空栈即头指针为 NULL */
}

bool Push(LiStack *S, ElemType x) {
    Linknode *p = (Linknode *)malloc(sizeof(Linknode));
    if (p == NULL) return false;
    p->data = x;
    p->next = *S;               /* 头插法：新结点指向原栈顶 */
    *S = p;
    return true;
}

bool Pop(LiStack *S, ElemType *x) {
    Linknode *p;
    if (*S == NULL) return false;
    p = *S;
    *x = p->data;
    *S = p->next;               /* 栈顶指针后移 */
    free(p);
    return true;
}

bool GetTop(LiStack S, ElemType *x) {
    if (S == NULL) return false;
    *x = S->data;
    return true;
}
```

### 1.6 出栈序列合法性判断（模拟法）

给定固定入栈序列，判断某个出栈序列是否可行，通用做法是**用栈模拟一遍**：按入栈序列逐个入栈，每入栈一个就反复检查"栈顶是否等于下一个待出栈元素"，相等则弹出；全部入栈后栈被清空则合法。

```c
#include <stdbool.h>

/* 入栈序列 pushSeq[0..n-1]（元素互不相同），判断 popSeq[0..n-1] 是否为合法出栈序列 */
bool IsValidPopOrder(const ElemType pushSeq[], const ElemType popSeq[], int n) {
    ElemType st[MaxSize];
    int top = -1;
    int i = 0, j = 0;                 /* i 扫描入栈序列，j 指向下一个待出栈元素 */

    for (i = 0; i < n; i++) {
        st[++top] = pushSeq[i];       /* 依次入栈 */
        while (top != -1 && st[top] == popSeq[j]) {
            top--;                    /* 栈顶正好是当前要出栈的元素：弹出 */
            j++;
        }
    }
    return top == -1;                 /* 所有元素都能按 popSeq 弹出 */
}
```

快速手算判据（入栈 1..n）：若序列中某个大数先出，则当时仍在栈中的小数之后必须**按递减次序**出现。例如 3 先出栈后，1 不可能排在 2 前面出栈。

**例题 1**：n 个不同元素依次进栈（进栈过程中可随时出栈），当 n=4 时合法出栈序列共有多少种？
**答案：14 种**。由卡特兰数 C₄ = C(8,4)/(4+1) = 70/5 = 14。常见取值建议直接背：n=1,2,3,4,5 对应 1,2,5,14,42。注意该结论以"元素互不相同、入栈顺序固定"为前提。

**例题 2**：元素 1,2,3,4 依次进栈，以下出栈序列中不可能的是（ ）。
A. 2,3,4,1　B. 3,4,2,1　C. 3,4,1,2　D. 1,4,3,2

**答案：C**。模拟法检验 C：push 1,2,3 后 pop 出 3；push 4 后 pop 出 4；此时栈内自底向上为 1,2，栈顶是 2，只能先出 2 再出 1，不可能得到 1,2。其余各项均可模拟实现：A（push1,2 出2，push3 出3，push4 出4，出1）、B（push1,2,3 出3，push4 出4，再出2、1）、D（push1 即出1，再 push2,3,4，依次出4,3,2）。

**例题 3**：对空栈依次执行：Push(a)、Push(b)、Pop、Push(c)、Push(d)、Pop。写出出栈序列，以及操作结束后栈中元素（自栈底到栈顶）。
**答案**：两次 Pop 依次得到 `b、d`，出栈序列为 b,d；结束后栈内自底向上为 `a, c`，栈顶为 c，再执行一次 Pop 得到 c。

**例题 4**：共享栈总容量 MaxSize=10，当前 top0=4，top1=7。两个栈当前共存放多少个元素？还能再存放多少个元素？
**答案**：0 号栈有 top0+1=5 个，1 号栈有 MaxSize−top1=3 个，共 8 个；两栈顶之间的空位数为 `top1 − top0 − 1 = 7−4−1 = 2`，还能存 2 个；存满时 top0+1==top1（指针相邻）。

**例题 5**：下列关于链式栈的叙述正确的是（ ）。
A. 链式栈必须带头结点　B. 入栈操作在链表尾部进行　C. 除内存分配失败外一般不会栈满　D. 出栈需遍历全表找栈顶

**答案：C**。链式栈通常**不带头结点**（A 错），入栈是在表头做**头插**、出栈删表头（B 错），栈顶指针直接定位栈顶，无需遍历（D 错）；其容量随用随申请，仅当 malloc 失败时才无法入栈。

---

## 二、队列

### 2.1 队列的定义

队列（Queue）是只允许在**表尾（队尾 rear）插入**、在**表头（队头 front）删除**的线性表，又称先进先出表（**FIFO，First In First Out**）。入队 EnQueue 在队尾，出队 DeQueue 在队头。

### 2.2 顺序队列的"假溢出"

用数组加 front、rear 两个指针实现顺序队列（约定 front 指向队头元素、rear 指向队尾元素的下一位置），不断入队、出队后，rear 会一路后移直到数组末端，此时即使数组前端因出队腾出了大量空位，rear 也无法后移——这种"数组没满却不能入队"的现象称为**假溢出**。解决办法是把数组看成首尾相接的环，即**循环队列**。

### 2.3 循环队列

把一维数组逻辑上视为环形，指针移动时对 MaxSize 取模：

- 初始化：`front = rear = 0`；
- 入队：`Q.data[rear] = x; rear = (rear+1) % MaxSize;`
- 出队：`x = Q.data[front]; front = (front+1) % MaxSize;`
- **队空：`front == rear`**；
- 队列中元素个数：**`(rear − front + MaxSize) % MaxSize`**（加 MaxSize 是为了消除 rear < front 时的负数）。

由于"队空"和"队满"时都可能出现 front==rear，必须额外设计判满条件，考纲给出三种方案：

| 判满方案 | 队空条件 | 队满条件 | 最多存放元素数 |
|---|---|---|---|
| ① 牺牲一个存储单元 | front == rear | **(rear+1)%MaxSize == front** | MaxSize−1 |
| ② 增设 size 成员 | size == 0 | size == MaxSize | MaxSize |
| ③ 增设 tag 标记 | front==rear && tag==0 | front==rear && **tag==1** | MaxSize |

方案③中 tag 记录"最近一次操作"：入队成功置 tag=1，出队成功置 tag=0。front 与 rear 相遇时，若是刚入队导致的相遇（tag=1）则为队满，若是刚出队导致的相遇（tag=0）则为队空。

方案①的完整 C99 实现：

```c
#include <stdbool.h>

/* 循环队列：牺牲一个单元判满，实际容量为 MaxSize-1 */
typedef struct {
    ElemType data[MaxSize];
    int front;     /* 指向队头元素 */
    int rear;      /* 指向队尾元素的下一位置 */
} SqQueue;

void InitQueue(SqQueue *Q) {
    Q->front = Q->rear = 0;
}

bool QueueEmpty(SqQueue *Q) {
    return Q->front == Q->rear;
}

bool EnQueue(SqQueue *Q, ElemType x) {
    if ((Q->rear + 1) % MaxSize == Q->front)   /* 队满 */
        return false;
    Q->data[Q->rear] = x;
    Q->rear = (Q->rear + 1) % MaxSize;         /* 队尾指针循环后移 */
    return true;
}

bool DeQueue(SqQueue *Q, ElemType *x) {
    if (Q->front == Q->rear)                   /* 队空 */
        return false;
    *x = Q->data[Q->front];
    Q->front = (Q->front + 1) % MaxSize;       /* 队头指针循环后移 */
    return true;
}

/* 当前队列元素个数 */
int QueueSize(SqQueue *Q) {
    return (Q->rear - Q->front + MaxSize) % MaxSize;
}
```

方案②③只需在结构体中增设一个成员并在入出队时维护：

```c
/* 方案②：增设 size，实时记录元素个数，初始为 0 */
typedef struct { ElemType data[MaxSize]; int front, rear, size; } SizeQueue;
/* 入队成功 size++，出队成功 size--；队空 size==0，队满 size==MaxSize */

/* 方案③：增设 tag：tag=1 最近一次是入队，tag=0 最近一次是出队 */
typedef struct { ElemType data[MaxSize]; int front, rear, tag; } TagQueue;
/* 入队成功置 tag=1，出队成功置 tag=0；front==rear 时凭 tag 区分空/满 */
```

### 2.4 链式队列

链式队列用**带头结点**的单链表实现，同时保留队头、队尾两个指针：front 永远指向头结点，rear 指向尾结点。入队在尾结点后链接并后移 rear；出队删除头结点后的第一个结点（注意删除最后一个结点时要把 rear 拉回头结点，否则 rear 变野指针）。链式队列不存在队满问题。

```c
#include <stdlib.h>

typedef struct LinkNode {
    ElemType data;
    struct LinkNode *next;
} LinkNode;

/* 链式队列：带头结点，front 指头结点，rear 指尾结点 */
typedef struct {
    LinkNode *front, *rear;
} LinkQueue;

void InitQueue(LinkQueue *Q) {
    Q->front = Q->rear = (LinkNode *)malloc(sizeof(LinkNode));
    Q->front->next = NULL;
}

bool QueueEmpty(LinkQueue *Q) {
    return Q->front == Q->rear;
}

bool EnQueue(LinkQueue *Q, ElemType x) {
    LinkNode *s = (LinkNode *)malloc(sizeof(LinkNode));
    if (s == NULL) return false;
    s->data = x;
    s->next = NULL;
    Q->rear->next = s;        /* 接到尾结点之后 */
    Q->rear = s;              /* rear 后移 */
    return true;
}

bool DeQueue(LinkQueue *Q, ElemType *x) {
    LinkNode *p;
    if (Q->front == Q->rear) return false;   /* 队空 */
    p = Q->front->next;                     /* p 指向真正的队头结点 */
    *x = p->data;
    Q->front->next = p->next;
    if (Q->rear == p)                       /* 出队的恰是最后一个结点 */
        Q->rear = Q->front;                 /* rear 必须回到头结点 */
    free(p);
    return true;
}
```

### 2.5 双端队列

双端队列（Deque）允许在**两端都进行插入和删除**，逻辑上是栈与队列的推广。考纲要求掌握两种受限形式：

| 类型 | 插入（入队） | 删除（出队） |
|---|---|---|
| 输入受限双端队列 | 只允许**一端**插入 | 两端均可删除 |
| 输出受限双端队列 | 两端均可插入 | 只允许**一端**删除 |

判定某个输出序列能否得到，仍然用**模拟法**：在纸上画出双端队列，按输入顺序把元素从允许的一端放入；每放一个元素就检查"下一个待输出元素是否正好处在某个允许删除的端点"，在则取出。被取元素夹在队列中间取不到即为非法序列。

**例题 6**：某循环队列容量 MaxSize=10（采用牺牲一个单元法），当前 front=8，rear=2。队列中有多少个元素？还能入队多少个元素？
**答案**：元素个数 = (rear−front+MaxSize)%MaxSize = (2−8+10)%10 = **4**。牺牲单元法实际容量为 9，还能入队 9−4 = **5** 个。注意取模公式中务必先 +MaxSize 防止负数（本题 2−8=−6 不取模就是负数）。

**例题 7**：关于循环队列判满的三种方案，下列说法正确的是（ ）。
A. 牺牲一个单元法中 rear==front 表示队满
B. 增设 size 后队满条件为 size==MaxSize，可存满 MaxSize 个元素
C. 增设 tag 后，front==rear 且 tag==0 表示队满
D. 三种方案的最大容量都是 MaxSize−1

**答案：B**。A 错：rear==front 是队空，队满为 (rear+1)%MaxSize==front；C 错：tag=0 表示最近一次是出队，front==rear 且 tag==0 是**队空**，tag==1 才是队满；D 错：size 法和 tag 法都能存满 MaxSize 个元素，只有牺牲单元法少存一个。

**例题 8**：某**输入受限**双端队列只允许从右端插入，两端均可删除。将 1,2,3,4 依次从右端插入，判断输出序列 `3,1,2,4` 与 `4,2,3,1` 是否可行。
**答案**：`3,1,2,4` **可行**：依次入 1,2,3，队列 [1,2,3]；右端取 3 → [1,2]，左端取 1 → [2]，取 2；再入 4、取 4。
`4,2,3,1` **不可行**：要先取 4 必须先把 1,2,3,4 全部放入，右端取走 4 后队列 [1,2,3]，两个端点是 1 和 3，而下一个要取的 2 被夹在中间，任何一端都取不到。

---

## 三、栈的应用

### 3.1 括号匹配

检验表达式中圆括号 `()`、方括号 `[]`、花括号 `{}` 是否正确配对：从左到右扫描，遇到左括号压栈；遇到右括号则弹出栈顶左括号检查是否同类，栈空或不匹配则失败；扫描结束后栈必须为空（否则有左括号 unmatched）。

```c
#include <stdbool.h>

/* 检查长度为 n 的括号串是否匹配 */
bool BracketCheck(const char str[], int n) {
    char stack[MaxSize];
    int top = -1;
    int i;

    for (i = 0; i < n; i++) {
        if (str[i] == '(' || str[i] == '[' || str[i] == '{') {
            stack[++top] = str[i];                 /* 左括号一律压栈 */
        } else {
            if (top == -1) return false;           /* 右括号无对应左括号 */
            char c = stack[top--];
            if (str[i] == ')' && c != '(') return false;
            if (str[i] == ']' && c != '[') return false;
            if (str[i] == '}' && c != '{') return false;
        }
    }
    return top == -1;                              /* 栈空才全部配对 */
}
```

### 3.2 表达式求值

#### （1）三种表示形式

| 表示法 | 别称 | 形式 | a+b 举例 | a+b*c |
|---|---|---|---|---|
| 中缀表达式 | — | 运算符在两操作数**之间**，需括号规定次序 | a+b | a+b*c |
| 后缀表达式 | 逆波兰式 | 运算符在两操作数**之后** | ab+ | abc*+ |
| 前缀表达式 | 波兰式 | 运算符在两操作数**之前** | +ab | +a*bc |

后缀/前缀表达式不含括号，只需一个栈即可求值，计算机内部普遍采用后缀式。

#### （2）后缀表达式求值（栈算法）

从左到右扫描：① 遇到**操作数**压栈；② 遇到**运算符**，连续弹出两个操作数——**先弹出的是右操作数 b，后弹出的是左操作数 a**——计算 `a op b` 后将结果压栈（减法/除法次序绝不能反）；③ 扫描结束，栈中唯一元素即表达式值。

```c
/* 后缀表达式求值（简化版：操作数均为一位整数，各项以空格分隔） */
int PostfixEval(const char expr[]) {
    int stack[MaxSize];
    int top = -1;
    int i;

    for (i = 0; expr[i] != '\0'; i++) {
        if (expr[i] >= '0' && expr[i] <= '9') {
            stack[++top] = expr[i] - '0';         /* 操作数压栈 */
        } else if (expr[i] == '+' || expr[i] == '-' ||
                   expr[i] == '*' || expr[i] == '/') {
            int b = stack[top--];                 /* 先弹出：右操作数 */
            int a = stack[top--];                 /* 后弹出：左操作数 */
            switch (expr[i]) {
                case '+': stack[++top] = a + b; break;
                case '-': stack[++top] = a - b; break;
                case '*': stack[++top] = a * b; break;
                case '/': stack[++top] = a / b; break;
            }
        }
        /* 空格跳过 */
    }
    return stack[top];                            /* 栈中唯一元素即结果 */
}
```

#### （3）中缀表达式转后缀表达式（栈算法）

借助一个**运算符栈**，从左到右扫描中缀式：

1. **操作数**：直接加入输出序列；
2. **左括号 `(`**：直接压栈；
3. **右括号 `)`**：依次弹出栈顶运算符加入输出，直到遇到左括号为止；左括号弹出但**不输出**，右括号也不压栈；
4. **运算符**：只要栈非空、栈顶不是 `(`、且**栈顶运算符优先级 ≥ 当前运算符**（左结合用 ≥），就弹出栈顶加入输出；比较完毕后把当前运算符压栈；
5. 扫描结束：把栈中剩余运算符依次弹出加入输出。

| 运算符 | `(` | `+` `−` | `*` `/` |
|---|---|---|---|
| 栈内/栈外优先级 | 最低（作栈顶时停止比较） | 1 | 2 |

```c
#include <string.h>

/* 返回运算符优先级：* / 高于 + -，左括号在栈顶时优先级最低 */
int Priority(char op) {
    if (op == '*' || op == '/') return 2;
    if (op == '+' || op == '-') return 1;
    return 0;                    /* '(' */
}

/* 中缀转后缀（简化版：操作数为单字母/单数字，结果写入 postfix） */
void InfixToPostfix(const char infix[], char postfix[]) {
    char op[MaxSize];            /* 运算符栈 */
    int top = -1;
    int i, k = 0;

    for (i = 0; infix[i] != '\0'; i++) {
        char c = infix[i];
        if ((c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z')) {
            postfix[k++] = c;                    /* ① 操作数直接输出 */
        } else if (c == '(') {
            op[++top] = c;                       /* ② 左括号压栈 */
        } else if (c == ')') {
            while (op[top] != '(')               /* ③ 弹到左括号为止 */
                postfix[k++] = op[top--];
            top--;                               /* 丢弃左括号，不输出 */
        } else {
            while (top != -1 && op[top] != '(' &&
                   Priority(op[top]) >= Priority(c))
                postfix[k++] = op[top--];        /* ④ 栈顶高优先级先输出 */
            op[++top] = c;
        }
    }
    while (top != -1)                            /* ⑤ 弹出剩余运算符 */
        postfix[k++] = op[top--];
    postfix[k] = '\0';
}
```

### 3.3 递归

递归（Recursion）是函数直接或间接调用自身。每发生一次函数调用，系统就在**递归工作栈**（运行栈）上压入一个**栈帧（活动记录）**，其中保存：返回地址、实参、局部变量等；函数返回时栈帧弹出，恢复调用现场。递归深度为 n 时，递归工作栈占用 O(n) 空间——这正是"递归的空间复杂度往往等于递归深度"的原因。

递归必须具备：① 递归出口（base case）；② 规模更小的自调用。任何递归都可以改写成迭代：尾递归可直接改为循环；非尾递归可用**显式栈**模拟递归工作栈。

```c
/* 递归求阶乘 */
long Fact(int n) {
    if (n == 0 || n == 1) return 1;      /* 递归出口 */
    return n * Fact(n - 1);
}

/* 迭代版阶乘：用循环消除递归（Fact(4) 的展开为 4·3·2·1） */
long FactIter(int n) {
    long result = 1;
    for (int i = 2; i <= n; i++)
        result *= i;
    return result;
}
```

经典递归：阶乘、斐波那契数列、汉诺塔（移动次数 2ⁿ−1）、树的递归遍历、快速排序/归并排序。

**例题 9**：用栈算法判断括号串 `([{}])` 与 `([)]` 是否匹配，给出关键步骤。
**答案**：`([{}])` 匹配：`(`、`[`、`{` 依次压栈；遇 `}` 弹出 `{` 同类；遇 `]` 弹出 `[`；遇 `)` 弹出 `(`，结束时栈空。`([)]` 不匹配：`(`、`[` 压栈后遇 `)`，栈顶是 `[`，与 `)` 不同类，立即判定失败——**括号允许嵌套但不允许交叉**。

**例题 10（后缀式手算）**：求后缀表达式 `5 3 + 8 2 - *` 的值。
**答案：48**。栈变化过程：

| 扫描项 | 动作 | 栈（左为栈底） |
|---|---|---|
| 5、3 | 依次压栈 | 5, 3 |
| + | 弹 3、5，算 5+3=8 压入 | 8 |
| 8、2 | 依次压栈 | 8, 8, 2 |
| - | 弹 2、8，算 **8−2=6**（后弹的 8 是左操作数） | 8, 6 |
| * | 弹 6、8，算 8×6=48 | 48 |

即中缀式 (5+3)×(8−2)=48。

**例题 11（中缀转后缀手算）**：把中缀表达式 `A + B * ( C - D ) - E / F` 转换为后缀表达式，写出完整过程。
**答案：`A B C D - * + E F / -`**（连写为 `ABCD-*+EF/-`）。逐步过程：

| 扫描 | 输出序列 | 运算符栈（右为栈顶） | 说明 |
|---|---|---|---|
| A, +, B | AB | + | 操作数直接输出；+ 栈空直接压 |
| * | AB | + * | * 级2 高于栈顶 +（级1），直接压 |
| (, C, -, D | ABCD | + * ( - | ( 直接压；栈顶为 ( 时 - 直接压 |
| ) | ABCD- | + * | 弹出 -，再弹出并丢弃 ( |
| - | ABCD-*+ | - | 栈顶 *、+ 优先级均 ≥ -，依次弹出，再压 - |
| E, /, F | ABCD-*+EF | - / | / 级2 高于栈顶 -，直接压 |
| 结束 | ABCD-*+EF/- | 空 | 依次弹出 /、- |

**例题 12**：已知斐波那契函数 fib(0)=0，fib(1)=1，fib(n)=fib(n−1)+fib(n−2)。调用 fib(4) 共发生多少次函数调用（含 fib(4) 自身）？递归工作栈最深时有几层栈帧？
**答案**：共 **9 次**调用：fib(4) 1 次、fib(3) 1 次、fib(2) 2 次、fib(1) 3 次、fib(0) 2 次（调用总数公式 2·fib(n+1)−1 = 2×fib(5)−1 = 9）。最深调用链 fib(4)→fib(3)→fib(2)→fib(1)→fib(0)，共 **5 层**栈帧；fib 递归版时间复杂度 O(2ⁿ)、空间复杂度 O(n)，大量重复计算正是它常被改为迭代或记忆化的原因。

---

## 四、队列的应用

| 应用场景 | 对队列的利用 |
|---|---|
| 树的层次遍历（层序遍历/广度优先遍历） | 根结点入队；每出队一个结点就访问它并把其孩子入队，保证按层访问 |
| 图的广度优先搜索 BFS | 与层次遍历同理：出队一个顶点，将其所有未访问邻接点入队（详见 04 章） |
| 操作系统进程就绪队列 | 就绪进程按 FIFO 排队等待分配 CPU（实际系统可采用优先队列等变体） |
| 打印数据缓冲区 / 消息队列 | 多个打印任务、消息按到达先后排队处理，削峰填谷 |
| 主机与打印机、键盘缓冲区 | 速度不匹配的设备之间用队列暂存数据 |

树的层次遍历代码（队列元素为二叉树结点指针，用定长数组模拟队列）：

```c
#include <stdio.h>

typedef struct BiTNode {
    int data;
    struct BiTNode *lchild, *rchild;
} BiTNode, *BiTree;

/* 层序遍历：借助（非循环）队列，假设结点总数不超过 MaxSize-1 */
void LevelOrder(BiTree root) {
    BiTNode *q[MaxSize];
    int front = 0, rear = 0;
    if (root != NULL) q[rear++] = root;       /* 根结点入队 */
    while (front != rear) {
        BiTNode *p = q[front++];              /* 队头结点出队 */
        printf("%d ", p->data);               /* 访问 */
        if (p->lchild != NULL) q[rear++] = p->lchild;  /* 左孩子入队 */
        if (p->rchild != NULL) q[rear++] = p->rchild;  /* 右孩子入队 */
    }
}
```

**栈与函数调用**：函数调用的现场保护天然需要"后调用、先返回"的 LIFO 次序，因此由编译系统的**运行栈**完成（每次调用压栈帧、返回弹栈帧）；递归只是"函数自己调用自己"的特殊情形，递归深度过深会导致栈溢出。可以说：**没有栈就没有函数调用与递归**；而需要"按先来后到、逐层扩散"语义的层次遍历与 BFS 则离不开队列。

---

## 五、数组与特殊矩阵的压缩存储

### 5.1 多维数组的地址计算

数组采用顺序存储，二维数组有**行优先**（C/C++、Java 采用，先存完一行再存下一行）和**列优先**（FORTRAN、MATLAB 采用）两种次序。设每个元素占 L 个字节，LOC 为起始地址：

| 情形 | 地址公式 |
|---|---|
| 一维数组 a[0..n−1]，求 a[i] | LOC(a[i]) = LOC(a[0]) + **i·L** |
| 一维数组 a[1..n]，求 a[i] | LOC(a[i]) = LOC(a[1]) + **(i−1)·L** |
| m 行 n 列，行优先，下标从 0 起 | LOC(A[i][j]) = LOC(A[0][0]) + **(i·n + j)·L** |
| m 行 n 列，行优先，下标从 1 起 | LOC(A[i][j]) = LOC(A[1][1]) + **((i−1)·n + (j−1))·L** |
| m 行 n 列，列优先，下标从 1 起 | LOC(A[i][j]) = LOC(A[1][1]) + **((j−1)·m + (i−1))·L** |

记忆要点：行优先时"前面有 i−1 个**整行**（每行 n 个）"，列优先时"前面有 j−1 个**整列**（每列 m 个）"；**千万别忘乘元素大小 L**。

### 5.2 对称矩阵的压缩存储

n 阶对称矩阵满足 a(i,j)=a(j,i)，只需存储**下三角（含主对角线）**的元素，共 n(n+1)/2 个，压入一维数组 B[k]（B 下标从 0 开始，矩阵下标 i、j 从 1 开始）：

```text
当 i ≥ j（下三角）：k = i(i−1)/2 + j − 1
当 i < j（上三角）：k = j(j−1)/2 + i − 1     （利用对称性取 a(j,i)）
```

推导：第 i 行的下三角元素 a(i,j) 之前，已有第 1~i−1 行的 1+2+…+(i−1)=i(i−1)/2 个元素，本行再排 j−1 个，故 B 下标（0 起）为 i(i−1)/2+j−1。

### 5.3 三角矩阵

- **下三角矩阵**：上三角（不含对角线）元素全部为同一常数 c。存储下三角 n(n+1)/2 个元素，**再增设一个位置存常数 c**，共 n(n+1)/2+1 个：
  - i ≥ j：k = i(i−1)/2 + j − 1；
  - i < j：k = n(n+1)/2（所有上三角元素共用 c 的位置）。
- **上三角矩阵**：下三角元素全为 c，同理只存上三角 + c，下三角元素换算到上三角位置或统一映射到 c。

### 5.4 三对角矩阵（带状矩阵）

三对角矩阵中仅当 |i−j| ≤ 1 时元素非零，共 **3n−2** 个非零元素，按行优先压入 B[k]（i、j 从 1 起，k 从 0 起）：

```text
k = 2i + j − 3
```

验证：a(1,1)→k=0，a(1,2)→k=1，a(2,1)→k=2，a(2,2)→k=3，a(2,3)→k=4，连续无空位。逆运算：`i = ⌊(k+1)/3⌋ + 1`，`j = k − 2i + 3`。

### 5.5 稀疏矩阵

非零元素个数远少于矩阵元素总数（通常还分布无规律）时称为稀疏矩阵，只存非零元：

- **三元组表（顺序存储）**：每个非零元存 `(行号 row, 列号 col, 值 value)`，按行序（行相同按列序）排列，附矩阵行数、列数、非零元个数；失去随机存取特性，且**矩阵转置后三元组要重新按行排序**（列序递增转置法 / 一次定位的快速转置法）。
- **十字链表（链式存储）**：每个非零元结点含行号、列号、值，以及 **right（同行右邻）和 down（同列下邻）**两个指针，同时挂在行链表和列链表上，便于频繁增删非零元。

```c
/* 三元组与三元组顺序表 */
typedef struct {
    int row, col;
    ElemType value;
} Triple;

typedef struct {
    Triple data[MaxSize];   /* data[0] 可弃用或存矩阵信息，下标约定题中会说明 */
    int rows, cols, nums;   /* 行数、列数、非零元个数 */
} TSMatrix;

/* 十字链表结点 */
typedef struct OLNode {
    int row, col;
    ElemType value;
    struct OLNode *right;   /* 同一行的下一个非零元 */
    struct OLNode *down;    /* 同一列的下一个非零元 */
} OLNode;
```

**例题 13（数组地址计算）**：二维数组 A[1..5][1..6]（5 行 6 列）按行优先存储，LOC(A[1][1])=1000，每个元素占 4 字节。求 LOC(A[4][5])；若改为列优先呢？
**答案**：行优先：LOC = 1000 + ((4−1)×6 + (5−1))×4 = 1000 + (18+4)×4 = **1088**。列优先：前面有 (5−1) 个整列、每列 5 个元素，LOC = 1000 + ((5−1)×5 + (4−1))×4 = 1000 + 23×4 = **1092**。行、列优先公式中行数 m、列数 n 不要代反。

**例题 14（特殊矩阵压缩）**：(1) 5 阶对称矩阵以行优先只存下三角到一维数组 B（B 下标从 0 开始，矩阵下标从 1 开始），求 a(3,2) 与 a(2,4) 对应的 k；(2) 三对角矩阵中 a(4,5) 与 B[5] 分别对应什么？
**答案**：
(1) a(3,2) 在下三角（i≥j）：k = 3×2/2 + 2 − 1 = **4**；a(2,4) 在上三角，利用对称性等于 a(4,2)：k = 4×3/2 + 2 − 1 = **7**。
(2) 三对角矩阵 a(4,5)：k = 2×4 + 5 − 3 = **10**；B[5] 逆算：i = ⌊(5+1)/3⌋+1 = 3，j = 5 − 2×3 + 3 = 2，即对应 **a(3,2)**（可正算 k=2×3+2−3=5 验证）。

---

## 六、本章易错点汇总

1. **卡特兰数的前提**：C(2n,n)/(n+1) 只适用于"n 个**互不相同**元素、按固定次序各进栈一次、进栈间可随时出栈"；n=1,2,3,4,5 对应 1,2,5,14,42。元素可重复或入栈次序不固定时不能套用。
2. **栈顶指针两种约定**：top 指向栈顶元素（初值 −1，入栈先 ++top，栈满 top==MaxSize−1）与 top 指向待放位置（初值 0，入栈后 top++，栈满 top==MaxSize），判空判满语句不同，做题先看约定。
3. **共享栈栈满**：条件是 `top0+1 == top1`（两指针相邻），不是 top0==top1；初始 top0=−1、top1=MaxSize；空位数 = top1−top0−1。
4. **循环队列取模**：入队出队指针移动都要 `%MaxSize`；元素个数 `(rear−front+MaxSize)%MaxSize` 必须加 MaxSize 防负数；rear、front 相遇只表示"空或满"，不能单凭相等判满。
5. **三种判满方案容量**：牺牲单元法满条件 (rear+1)%MaxSize==front、最多存 MaxSize−1 个；size 法 size==MaxSize；tag 法 front==rear 且 tag==1 为满、tag==0 为空。后两者可存满 MaxSize 个。
6. **链队删最后结点**：出队结点恰为尾结点时，必须把 rear 拉回头结点（`Q.rear=Q.front`），否则 rear 成为野指针；链队判空条件是 front==rear。
7. **双端队列判定**：用模拟法，被取元素必须正处在允许删除的端点上，夹在中间取不到即非法；注意区分输入受限（一端插、两端删）与输出受限（两端插、一端删）。
8. **后缀求值操作数次序**：先弹出的是**右**操作数 b、后弹出的是**左**操作数 a，计算 a op b；减法、除法次序反了结果全错。
9. **中缀转后缀**：操作数直接输出；左括号直接压栈；遇右括号弹到左括号为止，**括号本身都不输出**；比较规则是栈顶优先级 **≥** 当前运算符才弹出（左结合），扫描完要清空运算符栈。
10. **递归**：递归工作栈每帧保存返回地址、实参、局部变量；空间复杂度 = 递归深度 O(n)；递归必须有出口，深递归可能栈溢出；递归转迭代时尾递归改循环、非尾递归用显式栈。
11. **数组地址**：行优先按"整行数×列数 n"计算、列优先按"整列数×行数 m"计算，m 与 n 不要代反；下标从 0 还是从 1 起决定是否减 1；最终都要乘元素大小 L。
12. **压缩矩阵下标**：公式 k=i(i−1)/2+j−1（i≥j）建立在"矩阵下标从 1 开始、一维数组下标从 0 开始"之上；上三角元素要先借对称性换 (j,i)；三角矩阵的常数 c 独占最后位置；三对角用 k=2i+j−3，前提 |i−j|≤1；稀疏矩阵三元组转置后需重排，十字链表靠 right/down 双指针组织。
