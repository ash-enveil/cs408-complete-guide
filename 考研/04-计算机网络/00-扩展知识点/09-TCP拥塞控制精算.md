# TCP 拥塞控制精算（扩展知识点）

> 正文 [05-传输层](../05-传输层/README.md) 讲了 TCP 可靠传输与滑动窗口，本篇专攻**拥塞控制四算法**下 cwnd（拥塞窗口）的逐轮演化——选择题排 cwnd 序列、大题画演化图，考的都是"逐 RTT 推演"的功夫。学完你会明白为什么 [05-HTTP演进与QUIC](05-HTTP演进与QUIC.md) 里 QUIC 要在用户态重做拥塞控制：内核 TCP 这套状态机对应用层是黑盒，改不动。抓包观察重传与重复 ACK 见 [08-网络排错命令与抓包入门](08-网络排错命令与抓包入门.md)。

**目录**

1. [拥塞控制与流量控制的分工](#一拥塞控制与流量控制的分工)
2. [四个算法：规则与直觉](#二四个算法规则与直觉)
3. [手算：同一轨迹的 Tahoe 与 Reno](#三手算同一轨迹的-tahoe-与-reno)
4. [C 实测：cwnd 逐轮推演](#四c-实测cwnd-逐轮推演)
5. [对比表](#五对比表)
6. [易错点总结](#六易错点总结)

---

## 一、拥塞控制与流量控制的分工

两套窗口机制管两件不同的事：

- **流量控制**：端到端问题，怕**接收方**被撑死 → 由接收方通告 rwnd；
- **拥塞控制**：全局问题，怕**网络**被堵死（路由器缓存溢出）→ 发送方自己维护 cwnd。

实际发送窗口 = **min(rwnd, cwnd)**。cwnd 的维护规则就是四个算法，口诀：**加法增大 AI（拥塞避免每轮 +1）、乘法减小 MD（判定拥塞时门限减半）**。

## 二、四个算法：规则与直觉

设 cwnd 单位为 MSS，ssthresh 为慢开始门限，"一轮"指一个 RTT 内把窗口里的报文发完：

1. **慢开始**：cwnd 从 1 起步，每轮**翻倍**（1→2→4→8），指数增长。"慢"指**起点低**，不指速度慢。cwnd 达到 ssthresh 即转拥塞避免；若翻倍越过门限，按"到达门限即止"取 ssthresh 值（本篇口径，见易错点 6）。
2. **拥塞避免**：每轮 **+1**，线性爬坡。
3. **快重传**：收到 **3 个重复 ACK**（同一确认号连到 3 次）立即重传丢失报文，不等超时计时器。
4. **快恢复**（与快重传配套）：ssthresh = cwnd/2，cwnd = 新门限，**直接进入拥塞避免**。

**乘法减小发生在判定拥塞时**：无论超时还是三重复 ACK，都是 ssthresh = cwnd/2；区别在 cwnd 置成什么——**超时置 1（重走慢开始），快恢复置新门限**。这正是 Tahoe 与 Reno 的分水岭：

- **Tahoe**（第一代）：只有"超时回 1"，三重复 ACK 也当超时处理；
- **Reno**（主流）：超时回 1；三重复 ACK 走快重传+快恢复，不回 1。

## 三、手算：同一轨迹的 Tahoe 与 Reno

设定：ssthresh 初值 = 8，cwnd = 1，前 8 轮无拥塞；第 8 轮（cwnd = 12）后发生丢包。

**前 8 轮（两算法相同）**：

| 轮次 | RTT1 | RTT2 | RTT3 | RTT4 | RTT5 | RTT6 | RTT7 | RTT8 |
|---|---|---|---|---|---|---|---|---|
| 阶段 | 慢开始 | 慢开始 | 慢开始 | 拥塞避免 | 拥塞避免 | 拥塞避免 | 拥塞避免 | 拥塞避免 |
| cwnd | 1 | 2 | 4 | **8**（=门限） | 9 | 10 | 11 | 12 |

（RTT4 时 cwnd 到 8 = ssthresh，转入拥塞避免；此后每轮 +1。）

**第 8 轮后丢包，cwnd = 12，两种分支**：

- **超时（Tahoe 行为）**：ssthresh = 12/2 = **6**，cwnd = **1**，重回慢开始：1 → 2 → 4 → 6（翻倍到 8 越过门限，截为 6）→ 7 → 8 …
- **三重复 ACK（Reno）**：ssthresh = **6**，cwnd = **6**（快恢复），继续拥塞避免：7 → 8 → 9 …

两个分支的 ssthresh 相同（乘法减小），cwnd 一差就是 6——考试就考这一格。

## 四、C 实测：cwnd 逐轮推演

实测环境 macOS + clang（`-Wall -O2` 无警告）。程序先对拍前 8 轮无拥塞轨迹，再分别模拟 Tahoe（超时）与 Reno（三重复 ACK）分支：

```c
/* TCP 拥塞控制(Reno/Tahoe)cwnd 逐轮次演化模拟 */
#include <stdio.h>
#include <assert.h>

static const int SSTHRESH0 = 8;   /* 初始门限 8 MSS */

/* 单一场景:cwnd 演化到第 8 个 RTT(cwnd=12)时发生拥塞,按 mode 处理:
   mode=0: Tahoe——超时,ssthresh=cwnd/2,cwnd=1 重回慢开始
   mode=1: Reno ——收到 3 个重复 ACK,快重传+快恢复,ssthresh=cwnd/2,cwnd=新门限 */
static void run(const char *name, int reno) {
    int cwnd = 1, ssthresh = SSTHRESH0, rtt;
    printf("== %s(ssthresh 初值 = %d MSS) ==\n", name, SSTHRESH0);
    printf("RTT   cwnd  阶段/事件\n");
    for (rtt = 1; rtt <= 13; rtt++) {
        const char *phase;
        if (cwnd < ssthresh)  phase = "慢开始(指数)";
        else                  phase = "拥塞避免(+1/RTT)";
        printf("RTT%-3d %-5d %s\n", rtt, cwnd, phase);
        if (rtt == 8) {                       /* 此时 cwnd = 12,发生丢包 */
            ssthresh = cwnd / 2;              /* 乘法减小:门限减半 */
            printf("      >>> 第8轮后发生拥塞:cwnd=12 -> ssthresh=%d%s", ssthresh,
                   reno ? ",cwnd=新门限(快恢复),继续拥塞避免\n" : ",cwnd=1(超时),重回慢开始\n");
            if (reno) cwnd = ssthresh;
            else      cwnd = 1;
            continue;
        }
        if (cwnd < ssthresh) {                /* 慢开始:翻倍,越过门限则截到门限 */
            cwnd = 2 * cwnd;
            if (cwnd > ssthresh) cwnd = ssthresh;
        } else cwnd += 1;                     /* 拥塞避免:线性 +1 */
    }
}

int main(void) {
    /* 前置校验:1,2,4,8 到门限转拥塞避免,9,10,11,12 线性增长 */
    int c = 1, ss = SSTHRESH0, i;
    int trace[8];
    for (i = 0; i < 8; i++) {
        trace[i] = c;
        if (c < ss) { c *= 2; if (c > ss) c = ss; } else c += 1;
    }
    for (i = 0; i < 8; i++) printf("无拥塞轨迹 RTT%d=%d%s", i + 1, trace[i], i < 7 ? "," : "\n");
    assert(trace[0]==1 && trace[1]==2 && trace[2]==4 && trace[3]==8);
    assert(trace[4]==9 && trace[5]==10 && trace[6]==11 && trace[7]==12);
    printf("(前 8 轮与手算一致:1,2,4,8 达门限转拥塞避免,9,10,11,12 线性)\n\n");

    run("Tahoe:第8轮超时", 0);
    printf("\n");
    run("Reno :第8轮收到3个重复ACK", 1);

    /* Reno 快恢复后轨迹:6,7,8,9... */
    c = 12; ss = c / 2; c = ss;
    for (i = 0; i < 3; i++) c += 1;
    assert(c == 9);
    printf("\n校验通过:Reno 快恢复后 6->7->8->9;Tahoe 慢开始 1,2,4,(8越过门限6截为)6,7...\n");
    return 0;
}
```

运行输出：

```text
无拥塞轨迹 RTT1=1,无拥塞轨迹 RTT2=2,无拥塞轨迹 RTT3=4,无拥塞轨迹 RTT4=8,无拥塞轨迹 RTT5=9,无拥塞轨迹 RTT6=10,无拥塞轨迹 RTT7=11,无拥塞轨迹 RTT8=12
(前 8 轮与手算一致:1,2,4,8 达门限转拥塞避免,9,10,11,12 线性)

== Tahoe:第8轮超时(ssthresh 初值 = 8 MSS) ==
RTT   cwnd  阶段/事件
RTT1   1     慢开始(指数)
RTT2   2     慢开始(指数)
RTT3   4     慢开始(指数)
RTT4   8     拥塞避免(+1/RTT)
RTT5   9     拥塞避免(+1/RTT)
RTT6   10    拥塞避免(+1/RTT)
RTT7   11    拥塞避免(+1/RTT)
RTT8   12    拥塞避免(+1/RTT)
      >>> 第8轮后发生拥塞:cwnd=12 -> ssthresh=6,cwnd=1(超时),重回慢开始
RTT9   1     慢开始(指数)
RTT10  2     慢开始(指数)
RTT11  4     慢开始(指数)
RTT12  6     拥塞避免(+1/RTT)
RTT13  7     拥塞避免(+1/RTT)

== Reno :第8轮收到3个重复ACK(ssthresh 初值 = 8 MSS) ==
RTT   cwnd  阶段/事件
RTT1   1     慢开始(指数)
RTT2   2     慢开始(指数)
RTT3   4     慢开始(指数)
RTT4   8     拥塞避免(+1/RTT)
RTT5   9     拥塞避免(+1/RTT)
RTT6   10    拥塞避免(+1/RTT)
RTT7   11    拥塞避免(+1/RTT)
RTT8   12    拥塞避免(+1/RTT)
      >>> 第8轮后发生拥塞:cwnd=12 -> ssthresh=6,cwnd=新门限(快恢复),继续拥塞避免
RTT9   6     拥塞避免(+1/RTT)
RTT10  7     拥塞避免(+1/RTT)
RTT11  8     拥塞避免(+1/RTT)
RTT12  9     拥塞避免(+1/RTT)
RTT13  10    拥塞避免(+1/RTT)

校验通过:Reno 快恢复后 6->7->8->9;Tahoe 慢开始 1,2,4,(8越过门限6截为)6,7...
```

与第三节手算逐格一致：Reno 在丢包后直接从 6 线性爬，Tahoe 回 1 重走慢开始、RTT12 因截取停在门限 6。

## 五、对比表

| 事件 | ssthresh | cwnd | 之后进入 | 一代算法 |
|---|---|---|---|---|
| **超时** | cwnd/2 | **1** | 慢开始 | Tahoe / Reno 皆然 |
| **3 个重复 ACK** | cwnd/2 | **新 ssthresh** | 拥塞避免 | 仅 Reno（Tahoe 回 1） |

| 阶段 | 增长规律 | 触发转换 |
|---|---|---|
| 慢开始 | 每 RTT 翻倍（指数） | cwnd 达 ssthresh → 拥塞避免 |
| 拥塞避免 | 每 RTT +1（线性，AI） | 超时/三重复 ACK → MD |
| 快重传+快恢复 | 瞬时动作 | 收到 3 个重复 ACK |

## 六、易错点总结

1. cwnd 单位是 **MSS**；"+1"是**每 RTT** 加 1，不是每收到一个 ACK 加 1。
2. "慢开始"不慢——**指数增长**，名字说的是起点低（cwnd = 1）。
3. **快恢复后直接进拥塞避免**，不再慢开始；只有**超时**才 cwnd = 1 重来。Reno 与 Tahoe 的差别只在这一处分支。
4. **乘法减小动的是 ssthresh（减半）**；cwnd 是"置位"（超时置 1，快恢复置新门限），不是把 cwnd 减半。
5. 快重传的触发是 **3 个重复 ACK**（同一确认号连收 3 次，即第 4 个相同 ACK），2 个不够。
6. 慢开始翻倍越过门限时取门限值（本篇口径：1,2,4,6）；有解析按继续翻倍到 8 再线性——大题在演化图上标清自己的口径即可。
7. 实际发送窗口 = **min(rwnd, cwnd)**；题目同时给接收窗口与拥塞窗口时先取小再谈增长。
