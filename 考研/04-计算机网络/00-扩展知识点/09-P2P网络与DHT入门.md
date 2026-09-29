# P2P 网络与 DHT 入门（扩展知识点）

> P2P（对等网络）是 408 应用层明确要求的考点，但多数教材只停在"人人既是客户又是服务器"。本篇补齐三件事：**C/S 与 P2P 的文件分发时间下界对比**（大题可考的计算）、**DHT/Chord 环的查找原理**（与 [一致性哈希](../../01-数据结构/00-扩展知识点/12-一致性哈希.md) 同源的拓展），并用 C 程序实测查找路径，对齐 [06-应用层](../06-应用层/README.md)。

**目录**

1. [C/S 与 P2P：两种体系结构](#一cs-与-p2p两种体系结构)
2. [文件分发时间下界：可考的计算](#二文件分发时间下界可考的计算)
3. [DHT 与 Chord 环](#三dht-与-chord-环)
4. [C 程序：Chord 查找实测](#四c-程序chord-查找实测)
5. [易错点总结](#五易错点总结)

---

## 一、C/S 与 P2P：两种体系结构

| 维度 | C/S 模式 | P2P 模式 |
|---|---|---|
| 角色 | 服务器常开、客户请求 | 每个节点（peer）既是客户又是服务器 |
| 扩展性 | 服务器带宽成为瓶颈 | **自扩展**：用户越多，总上传能力越强 |
| 单点故障 | 服务器宕机全停 | 无单点，节点随意加入/退出 |
| 典型应用 | Web、DNS、邮件 | BT 下载、文件共享、区块链 |

P2P 三代演进：**集中目录**（Napster，仍有中心索引服务器）→ **全分布无结构**（Gnutella，泛洪查询）→ **全分布结构化**（DHT，按哈希定位）。

## 二、文件分发时间下界：可考的计算

文件大小 F，服务器上传带宽 us，N 个对等体各自下载带宽 dᵢ、上传带宽 uᵢ，取 dmin = min dᵢ：

```text
C/S：T ≥ max( NF/us ,  F/dmin )           服务器必须串行发 N 份
P2P：T ≥ max( F/us ,  F/dmin ,  NF/(us+Σuᵢ) )   上传能力 = 服务器 + 全体对等体
```

第三项是 P2P 的精髓：副本一旦散开，**每个已下载完成的节点都变成新的服务器**，系统总上传能力从 us 膨胀到 us + Σuᵢ。

**精算例**：F = 100 Mb，us = 30 Mbps，N = 10，每个对等体 uᵢ = dᵢ = 5 Mbps：

```text
C/S：max( 10×100/30 , 100/5 ) = max(33.3, 20) = 33.3 s
P2P：max( 100/30 , 100/5 , 1000/(30+50) ) = max(3.3, 20, 12.5) = 20 s
```

P2P 下界比 C/S 低约 40%；且 N 越大 C/S 的 NF/us 线性恶化，P2P 的 NF/(us+Σuᵢ) 因 Σuᵢ 同步增长而增长缓慢——这就是"自扩展"的定量含义。

## 三、DHT 与 Chord 环

DHT（分布式哈希表）把"键 → 节点"的映射分散到所有节点。Chord 是最经典的 DHT：

- 节点与键都哈希到 **m 位标识符环**（0 ~ 2ᵐ−1）；
- 键 k 存储在 **succ(k)**——环上顺时针第一个 ≥ k 的节点（与 [一致性哈希](../../01-数据结构/00-扩展知识点/12-一致性哈希.md) 的归属规则同源）；
- 每个节点维护 **finger 表**：第 i 项 = succ(n + 2^(i−1))，指向"距离指数递增"的节点；
- 查找时优先转发**离目标最近且不超过目标**的 finger 项，期望 **O(log N)** 跳。

**手算例**：m = 3（环 0~7），节点 {0, 2, 5, 7}。节点 0 的 finger 表：

```text
finger[1] = succ(0+1) = 2    finger[2] = succ(0+2) = 2    finger[3] = succ(0+4) = 5
```

在节点 0 查 key 3：3 ∉ (0, 2]（succ(0)=2），不能本地答；finger 中离 3 最近且不超过 3 的是 2 → 转发节点 2；3 ∈ (2, 5]（succ(2)=5）→ 键 3 存于 **succ(3) = 5**。路径 **0 → 2 → 5**，2 跳。查 key 1 则 1 ∈ (0, 2]，直接答"存于节点 2"，1 跳。

## 四、C 程序：Chord 查找实测

```c
#include <stdio.h>
#include <stdbool.h>

/* Chord 环最小模拟：m=3，环 0..7；节点 {0,2,5,7} */
#define M 3
#define RING (1 << M)

bool present[RING];

int succ(int x) { x %= RING; while (!present[x]) x = (x + 1) % RING; return x; }

void lookup(int from, int id) {
    int path[16], len = 0, n = from;
    path[len++] = n;
    while (true) {
        int s = succ(n + 1);
        bool inrange = false;
        for (int x = (n + 1) % RING; ; x = (x + 1) % RING) {
            if (x == id) { inrange = true; break; }
            if (x == s) break;
        }
        if (inrange) { path[len++] = s; break; }   /* id ∈ (n, succ(n)] → succ(n) 负责 */
        int next = -1;
        for (int i = M; i >= 1; i--) {             /* 从最远 finger 找 closest preceding */
            int f = succ((n + (1 << (i - 1))) % RING);
            int d = (f - n + RING) % RING, dk = (id - n + RING) % RING;
            if (d > 0 && d < dk) { next = f; break; }
        }
        if (next < 0) next = s;
        path[len++] = next; n = next;
    }
    printf("key%d 路径: 节点%d", id, path[0]);
    for (int i = 1; i < len; i++) printf(" → 节点%d", path[i]);
    printf("（%d 跳）\n", len - 1);
}

int main(void) {
    int nodes[] = {0, 2, 5, 7};
    for (unsigned i = 0; i < sizeof nodes / sizeof nodes[0]; i++) present[nodes[i]] = true;
    lookup(0, 3);      /* 期望 0 → 2 → 5 */
    lookup(0, 1);      /* 期望 0 → 2 */
    lookup(5, 7);      /* 期望 5 → 7 */
    return 0;
}
```

实测输出（clang -std=c99）：

```text
key3 路径: 节点0 → 节点2 → 节点5（2 跳）
key1 路径: 节点0 → 节点2（1 跳）
key7 路径: 节点5 → 节点7（1 跳）
```

## 五、易错点总结

1. **P2P ≠ 没有服务器**：初始副本源、Tracker/目录服务仍可能存在；"对等"指的是数据分发阶段人人可服务。
2. **分发时间下界的第三项分母是 us + Σuᵢ**（系统总上传能力），写成 us 是最常见错误；dmin 项三方案都有。
3. **键 k 由 succ(k) 负责**——顺时针第一个不小于 k 的节点；k 恰好等于某节点 ID 时由该节点自己负责。
4. **O(log N) 靠 finger 表的指数间隔**（2^0, 2^1, …, 2^(m−1)），不是泛洪广播；无结构 P2P（Gnutella）才是泛洪查询。
5. finger 表第 i 项是 succ(n + 2^(i−1))，**下标从 1 开始**、位移从 0 开始，列错指数会导致手算转发节点全错。
6. 408 大纲内 P2P 考概念与体系结构对比；DHT/Chord 的定量细节属拓展，用于复试与面试加分。
