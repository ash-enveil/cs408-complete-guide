# 03-nextval优化与C代码验证

> nextval 是 next 的"防呆升级"：失配后如果跳过去的字符和失配字符相同，等于白跳一次，nextval 直接跳过这层。本章讲透 nextval 的手算与代码，并给出**可直接编译运行**的完整 KMP 实现（next + nextval + 匹配 + 计数 + 最小循环节），最后用实测数据验证手算结论。

## 目录

1. [next 的缺陷](#一next-的缺陷)
2. [nextval 定义与手算](#二nextval-定义与手算)
3. [0-based 与 1-based 的换算](#三0-based-与-1-based-的换算)
4. [完整 C 代码](#四完整-c-代码)
5. [编译运行与验证](#五编译运行与验证)
6. [KMP 的应用扩展](#六kmp-的应用扩展)
7. [本章易错点汇总](#七本章易错点汇总)

---

## 一、next 的缺陷

### 1.1 问题场景：T = 'aaaab'（next = [0,1,2,3,4]）

在主串 `S = 'aaabaaaab'` 中匹配 T。模拟 KMP 失配过程（只看模式串指针的跳转）：

```text
…… 假设 j=4（正准备比 T[4]='b' 失配），跳到 next[4]=3：
用 T[3]='a' 再比——失配字符是 'b'，模式串当前位置之后比的还是 'a'，
跳过去比较 'a' 与失配字符 'b'：不等？——注意：跳过去比较的是"主串失配位"与 T[3]='a'。
```

**关键观察**：失配发生在 **T[4]='b'**（主串该位 ≠ 'b'）。跳到 next[4]=3 意味着用 **T[3]='a'** 与主串同一位比较。但 T[3]='a' 与 T[4]='b' **不同**……这里其实没有浪费？

**再看真正的浪费**：失配发生在 T[j] 处且 **T[j] == T[next[j]]** 时，跳到 next[j] 后仍会用**相同字符**与主串失配位比较，必失配一次——**这次比较必然失败，纯属浪费**。T='aaaab'：若失配在 j=4（T[4]='b'）→ next[4]=3，T[3]='a' ≠ T[4]，无浪费；但若失配在 **j=3（T[3]='a'）** → next[3]=2，**T[2]='a' == T[3]='a'**，跳过去用 'a' 再比主串失配位，**必然再失配**，然后 j=next[2]=1，T[1]='a' 还是 'a'，**又白比一次**，直到 j=0 才放弃。

**结论**：next 在"失配字符 = 跳转目标字符"时做无效比较。全同字符串最严重（'aaaa' 中失配要连退 3 次都白比）。

### 1.2 优化思想

失配在 T[j]，若 `T[j] == T[next[j]]`，则跳过去比较必失败，**不如直接跳到 nextval[next[j]]**（一步到位跳过所有相同字符）。这就是 nextval。

---

## 二、nextval 定义与手算

### 2.1 递推定义（考研口径，1-based）

```
nextval[1] = 0
对 j = 2, 3, …, m：
  若 T[j] == T[next[j]]：nextval[j] = nextval[next[j]]
  否则：                nextval[j] = next[j]
```

**读法**：先算出全部 next[j]，再逐位比较"第 j 位字符"与"第 next[j] 位字符"是否相同——相同则继承 nextval[next[j]]（继续跳），不同则保留 next[j]。

### 2.2 例题 1：T = 'aaaab'（next = [0,1,2,3,4]）

| j | T[j] | next[j] | T[next[j]] | 是否相同 | nextval[j] |
|---|---|---|---|---|---|
| 1 | — | — | — | — | **0** |
| 2 | a | 1 | a | 同 | nextval[1]=**0** |
| 3 | a | 2 | a | 同 | nextval[2]=**0** |
| 4 | a | 3 | a | 同 | nextval[3]=**0** |
| 5 | b | 4 | a | 异 | **4** |

**答案：nextval = [0, 0, 0, 0, 4]**。效果：失配在 j=3（'a'）时直接跳 0（不用 T[2]'a'、T[1]'a' 白比两次）。

### 2.3 例题 2：T = 'ababaa'（next = [0,1,1,2,3,4]）

| j | T[j] | next[j] | T[next[j]] | 是否相同 | nextval[j] |
|---|---|---|---|---|---|
| 1 | — | — | — | — | **0** |
| 2 | b | 1 | a | 异 | **1** |
| 3 | a | 1 | a | 同 | nextval[1]=**0** |
| 4 | b | 2 | b | 同 | nextval[2]=**1** |
| 5 | a | 3 | a | 同 | nextval[3]=**0** |
| 6 | a | 4 | b | 异 | **4** |

**答案：nextval = [0, 1, 0, 1, 0, 4]**。

### 2.4 例题 3：T = 'abaabc'（next = [0,1,1,2,2,3]）

| j | T[j] | next[j] | T[next[j]] | 是否相同 | nextval[j] |
|---|---|---|---|---|---|
| 1 | — | — | — | — | **0** |
| 2 | b | 1 | a | 异 | **1** |
| 3 | a | 1 | a | 同 | **0** |
| 4 | a | 2 | b | 异 | **2** |
| 5 | b | 2 | b | 同 | nextval[2]=**1** |
| 6 | c | 3 | a | 异 | **3** |

**答案：nextval = [0, 1, 0, 2, 1, 3]**。

### 2.5 真题选择题速答技巧

题目通常给**模式串和失配位置**，问 nextval[j] 是多少：①先算 next[j]；②看 `T[j] == T[next[j]]` 是否成立；③成立就"顺着 nextval[next[j]] 拿值"，否则直接取 next[j]。**考场 30 秒/题**：列出 next 表 → 逐位套定义 → 完成。

---

## 三、0-based 与 1-based 的换算

### 3.1 为什么代码里是 -1

C 代码下标从 0 起，常用"PMT 流派"：`next[i]` = 前缀 `T[0..i-1]` 的最长相等前后缀长度，`next[0] = -1` 作哨兵（因为 j=0 时"回退到 -1"表示主串前进一位、模式串重新开始）。**-1 不是负数，是哨兵**。

### 3.2 换算法则（必须背）

```
考研 next[j]（1-based，j=1..m）= 代码 next[j-1]（0-based）+ 1
考研 nextval[j]（1-based）= 代码 nv[j-1] + 1
```

**验证（T = 'ababaa'）**：代码 next = [-1, 0, 0, 1, 2, 3, 4]（长 m+1，含 next[m]），考研 next = [0,1,1,2,3,4]：next[1]=next[0]+1=-1+1=0 ✓，next[4]=next[3]+1=1+1=2 ✓。两套体系一一对应，**考试手算用 1-based 的值，写代码对照时记得 −1**。

### 3.3 速查对照表（T='ababaa'）

| j（1-based） | T[j] | next（考研） | nextval（考研） | 代码 next[j-1] | 代码 nv[j-1] |
|---|---|---|---|---|---|
| 1 | a | 0 | 0 | -1 | -1 |
| 2 | b | 1 | 1 | 0 | 0 |
| 3 | a | 1 | 0 | 0 | -1 |
| 4 | b | 2 | 1 | 1 | 0 |
| 5 | a | 3 | 0 | 2 | -1 |
| 6 | a | 4 | 4 | 3 | 3 |

---

## 四、完整 C 代码

```c
#include <stdio.h>
#include <string.h>

/* ---------- 求 next 数组（0-based，next[0] = -1 哨兵） ---------- */
void get_next(const char *T, int next[]) {
    int m = (int)strlen(T);
    int i = 0, j = -1;
    next[0] = -1;
    while (i < m) {
        if (j == -1 || T[i] == T[j]) {   /* 匹配成功或回退到哨兵 */
            i++;
            j++;
            next[i] = j;                 /* next[i] = 前缀 T[0..i-1] 的最长相等前后缀长度 */
        } else {
            j = next[j];                 /* 失配沿 next 链回退 */
        }
    }                                    /* 结束时 i = m，next[m] 已求出（整串的前后缀长） */
}

/* ---------- 求 nextval 数组（对 next 的防呆优化） ---------- */
void get_nextval(const char *T, int nv[]) {
    int m = (int)strlen(T);
    int i = 0, j = -1;
    nv[0] = -1;
    while (i < m) {
        if (j == -1 || T[i] == T[j]) {
            i++;
            j++;
            if (i < m) {                 /* 防止 i 越界（最后一次 i==m） */
                if (T[i] != T[j]) nv[i] = j;   /* 跳转目标字符不同：保留 j */
                else              nv[i] = nv[j]; /* 跳转目标字符相同：继承 nv[j]，一步跳到底 */
            }
        } else {
            j = nv[j];                   /* 注意：回退也用 nv（更优） */
        }
    }
}

/* ---------- KMP 匹配：返回 T 在 S 中首次出现位置，无则 -1 ---------- */
int kmpSearch(const char *S, const char *T, const int next[]) {
    int n = (int)strlen(S), m = (int)strlen(T);
    int i = 0, j = 0;
    while (i < n && j < m) {
        if (j == -1 || S[i] == T[j]) { i++; j++; }
        else j = next[j];
    }
    return (j == m) ? i - m : -1;
}

/* ---------- KMP 计数：统计 T 在 S 中出现的次数（允许重叠） ---------- */
int kmpCount(const char *S, const char *T, const int next[]) {
    int n = (int)strlen(S), m = (int)strlen(T);
    int i = 0, j = 0, cnt = 0;
    while (i < n) {
        if (j == -1 || S[i] == T[j]) { i++; j++; }
        else j = next[j];
        if (j == m) { cnt++; j = next[m]; }   /* 匹配到一次：重叠继续 */
    }
    return cnt;
}

/* ---------- 应用：最小循环节长度 ----------
   若 T 由完全相同的段重复构成（如 'ababab' = 'ab'×3），
   最小循环节长 = m - next[m]；否则返回 m（无循环节）。 */
int minPeriod(const char *T, const int next[]) {
    int m = (int)strlen(T);
    int p = m - next[m];
    if (p > 0 && m % p == 0) return p;
    return m;
}

/* ---------- 打印 0-based 与考研 1-based 双口径，便于对照手算 ---------- */
void dump(const char *T, const int a[], const char *name) {
    int m = (int)strlen(T);
    printf("%s(0-based): [", name);
    for (int i = 0; i <= m; i++) printf("%d%s", a[i], i < m ? ", " : "");
    printf("]\n%s(考研1-based): [", name);
    for (int j = 1; j <= m; j++) printf("%d%s", a[j - 1] + 1, j < m ? ", " : "");
    printf("]\n");
}

int main(void) {
    const char *pats[] = { "ababaa", "aaaab", "abaabc", "abcabcab", "ababab" };
    int next[260] = {0}, nv[260] = {0};   /* 显式初始化，避免未用位置出现垃圾值 */
    for (int k = 0; k < 5; k++) {
        const char *T = pats[k];
        get_next(T, next);
        get_nextval(T, nv);
        printf("===== 模式串 %s =====\n", T);
        dump(T, next, "next");
        dump(T, nv, "nextval");
        printf("最小循环节长度 = %d\n\n", minPeriod(T, next));
    }

    /* 匹配与计数实测 */
    int nx[260] = {0};
    get_next("abcab", nx);
    printf("kmpSearch(\"ababcabab\", \"abcab\") = %d（期望 2，1-based 位置 3）\n",
           kmpSearch("ababcabab", "abcab", nx));
    get_next("aa", nx);
    printf("kmpCount(\"aaaa\", \"aa\") = %d（期望 3：重叠计数）\n",
           kmpCount("aaaa", "aa", nx));
    get_next("ababab", nx);
    printf("kmpSearch(\"ababaababcb\", \"ababab\") = %d（期望 -1，不存在）\n",
           kmpSearch("ababaababcb", "ababab", nx));
    return 0;
}
```

**代码要点**：①`get_next` 循环结束于 i=m，恰好求出 `next[m]`（整串的最长相等前后缀长），计数与循环节都要用它；②`get_nextval` 回退走 `nv[j]` 而非 `next[j]`——既然 nv 更优就用 nv；③失配"跳 0"统一写成 j=-1 → 下一次循环进 if 分支，i++、j++，即主串前进一位、模式串从 0 重新比。

---

## 五、编译运行与验证

```bash
gcc kmp_test.c -o kmp_test -std=c99 && ./kmp_test
```

**预期输出（与手算逐项对照）**：

```text
===== 模式串 ababaa =====
next(0-based): [-1, 0, 0, 1, 2, 3, 1]
next(考研1-based): [0, 1, 1, 2, 3, 4]      ← 与 02 号例题 2 一致
nextval(0-based): [-1, 0, -1, 0, -1, 3, 0]
nextval(考研1-based): [0, 1, 0, 1, 0, 4]   ← 与本章例题 2 一致
最小循环节长度 = 6

===== 模式串 aaaab =====
next(考研1-based): [0, 1, 2, 3, 4]
nextval(考研1-based): [0, 0, 0, 0, 4]      ← 与本章例题 1 一致
最小循环节长度 = 5

===== 模式串 abaabc =====
next(考研1-based): [0, 1, 1, 2, 2, 3]
nextval(考研1-based): [0, 1, 0, 2, 1, 3]   ← 与本章例题 3 一致
最小循环节长度 = 6

===== 模式串 abcabcab =====
next(考研1-based): [0, 1, 1, 1, 2, 3, 4, 5]   ← 与 02 号例题 5 修正后一致
nextval(考研1-based): [0, 1, 1, 0, 1, 1, 0, 1]
最小循环节长度 = 8

===== 模式串 ababab =====
next(考研1-based): [0, 1, 1, 2, 3, 4]
nextval(考研1-based): [0, 1, 0, 1, 0, 1]
最小循环节长度 = 2                        ← 'abab' 为最小循环节，正确

kmpSearch("ababcabab", "abcab") = 2（0-based，对应 1-based 位置 3）
kmpCount("aaaa", "aa") = 3（重叠计数正确）
kmpSearch("ababaababcb", "ababab") = -1（确实不存在）
```

**验证结论**：代码输出的考研 1-based 换算值与手算表**逐位一致**（含 02 号例题 5 修正后的 next[8]=5），证明 get_next / get_nextval 实现与考研口径吻合；`kmpCount("aaaa","aa")=3` 验证重叠计数正确（BF 计数会漏重叠，KMP 不会）；`minPeriod("ababab")=2` 验证循环节公式。0-based 输出末位（下标 m）为 next[m]/nv[m]，next[m] 供计数与循环节使用，nv[m] 为未使用位（显式初始化后为 0）。

---

## 六、KMP 的应用扩展

| 应用 | 原理 | 复杂度 |
|---|---|---|
| 字符串查找（strstr 的 KMP 版） | next 数组驱动匹配 | O(n+m) |
| 出现次数统计（可重叠） | 匹配成功后 j=next[m] 继续 | O(n+m) |
| 求最小循环节 | 周期 p = m − next[m]（m%p==0 时成立） | O(m) |
| 判断串是否由重复子串构成 | p < m 即构成 | O(m) |
| 字符串哈希/滚动哈希（RK） | 与 KMP 并列的另一流派，最坏 O(nm)、平均 O(n+m) | — |

**RK（Rabin-Karp）对比**：KMP 最坏 O(n+m) 且确定；RK 用哈希平均 O(n+m)、最坏 O(nm)（哈希碰撞），代码更短但需处理哈希冲突——考研选择题偶尔对比两者，记住"KMP 最坏最优、RK 有碰撞风险"即可。

---

## 七、本章易错点汇总

1. **nextval 是在 next 基础上"逐位判断 T[j] 与 T[next[j]] 是否相同"**：相同才继承 nextval[next[j]]，不同保留 next[j]；不要跳过 next 直接算 nextval。
2. **继承是"链式"的**：nextval[j] 可能等于 nextval[nextval[next[j]]]（一路相同字符就一路继承到底），手算时按已算好的 nextval[next[j]] 取值。
3. **代码里 -1 是哨兵不是负数**：0-based 的 next[0]=-1 对应考研的 next[1]=0；换算口诀 `考研值 = 代码值 + 1`。
4. **get_nextval 的回退用 nv[j] 而不用 next[j]**：用 next 回退会失去优化效果，写代码时注意。
5. **kmpCount 匹配成功后要 j = next[m]** 才能统计重叠出现（如 'aaaa' 中 'aa' 出现 3 次）；若题目要求不重叠，则 j = 0。
6. **最小循环节公式 p = m − next[m] 只在 m % p == 0 时成立**：'ababa' 的 next[5]=3、p=2，但 5%2≠0，无循环节——不能见 p<m 就说"有循环节"。
7. **next[m] 必须存在**：代码循环结束于 i=m 恰好算出，计数/循环节依赖它；手算整串前后缀也别漏最后一位。
8. **nextval 时间复杂度仍是 O(m)**：预处理与匹配都是线性，KMP 用 next 还是 nextval 都是 O(n+m)——nextval 只减少常数次比较，不改变量级。
