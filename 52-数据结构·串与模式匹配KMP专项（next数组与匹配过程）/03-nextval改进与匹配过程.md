# 03 nextval改进与匹配过程

> nextval 是 next 的**优化版**；匹配过程模拟与比较次数是**必考计算**（`04` 题 3/4/5）。

## 一、nextval 数组求法

```
nextval[1] = 0
对 j≥2：k = next[j]
  若 P[j] == P[k] → nextval[j] = nextval[k]
  否则           → nextval[j] = k
（避免 P[j] 与 P[k] 相同时无意义的再次失配）
```

**手工法**（P=ABABABB，next=[0,1,1,2,3,4,5]）：
```
j=1：nextval=0
j=2：k=1，P[2]=B≠P[1]=A → nextval=1
j=3：k=1，P[3]=A=P[1]=A → nextval=nextval[1]=0
j=4：k=2，P[4]=B=P[2]=B → nextval=nextval[2]=1
j=5：k=3，P[5]=A=P[3]=A → nextval=nextval[3]=0
j=6：k=4，P[6]=B=P[4]=B → nextval=nextval[4]=1
j=7：k=5，P[7]=B≠P[5]=A → nextval=5
nextval = [0,1,0,1,0,1,5]（程序复核 ✓）
```

**易错点**：nextval 判断的是 **P[j] 与 P[next[j]] 是否相同**——「与 P[j−1] 比」错（`04` 题 3）。

## 二、KMP 匹配过程（`04` 题 4/5）

```
主串 T=ABABABABB，模式 P=ABABABB（next=[0,1,1,2,3,4,5]）
① i=1..6 与 j=1..6 全匹配（6 次）
② i=7：T[7]=A vs P[7]=B 失配（第 7 次）→ j=next[6]=4
③ i=7：A vs P[4]=A 匹配（第 8 次）→ i=8,j=5
④ i=8：B vs P[5]=B 匹配（第 9 次）→ i=9,j=6
⑤ i=9：B vs P[6]=B 匹配（第 10 次）→ i=10,j=7=j 长 → 匹配成功
比较次数 = 10（朴素匹配同场景 = 15 次；程序复核 ✓）
```

**易错点**：
1. 失配后 **j 跳到 next[j]**，i 不动再比较——「失配后 i 也后移」错；
2. 比较次数**逐次累加**（含失配与重比）——「只数成功匹配的字符」错。

## 三、next vs nextval

| 项 | next | nextval |
|---|---|---|
| 含义 | 最长相等真前后缀+1 | next 的改进（去无意义回退） |
| 匹配次数 | 可能多 | **≤ next 版**（更少） |
| 复杂度 | O(n+m) | O(n+m)（常数更优） |

**易错点**：nextval **不改变算法复杂度**（仍 O(n+m)），只是减少常数——「nextval 复杂度更低」错（`04` 题 5）。

> 一句话总结：**nextval[j]= P[j]==P[next[j]] ? nextval[next[j]] : next[j]；KMP 失配 j→next[j]、i 不动；比较次数逐次累加（例 10 次 vs 朴素 15 次）；复杂度恒为 O(n+m)**。
