# 容器与 Namespace/Cgroup（扩展知识点）

> 容器（Docker/K8s 时代的基础设施）常被误称为"轻量级虚拟机"，但从操作系统看，**容器本质是一组被隔离了视图、限制了资源的普通进程**。它把 408 进程管理（进程=资源分配的基本单位）和文件管理（文件系统挂载）两个考点拼成了现代工程里最重要的应用。与上一篇[虚拟化](../../02-计算机组成原理/00-扩展知识点/13-虚拟化与硬件辅助虚拟化.md)对比着学，"容器 vs 虚拟机"是高频辨析题。

**目录**

1. [容器是什么：共享内核的进程隔离](#一容器是什么共享内核的进程隔离)
2. [Namespace：六种视图隔离](#二namespace六种视图隔离)
3. [Cgroup：资源限额](#三cgroup资源限额)
4. [路径重映射模拟（可运行 C 代码）](#四路径重映射模拟可运行-c-代码)
5. [常考题型与例题](#五常考题型与例题)
6. [易错点与延伸](#六易错点与延伸)

---

## 一、容器是什么：共享内核的进程隔离

| 维度 | 虚拟机 | 容器 |
|---|---|---|
| 隔离层级 | 硬件级（Hypervisor + Guest 内核） | OS 级（共享宿主内核，只隔"视图"） |
| 每实例开销 | 完整 OS，GB 级 | 只含应用与依赖，MB 级 |
| 启动速度 | 数十秒～分钟 | 亚秒级（本质是 fork + 设置隔离） |
| 隔离强度 | 强（内核都不同，漏洞难跨 VM） | 较弱（共享内核，内核漏洞可能越狱） |
| 性能损失 | 地址二级翻译等开销 | 接近原生 |

一句话对比：**虚拟机给每个租户一台假机器，容器给每个应用一间假机房里的独立办公室**——大楼（内核）是共用的，门禁（namespace）和用电限额（cgroup）是各自的。

## 二、Namespace：六种视图隔离

Namespace 让进程"看到的世界"不同——每个 namespace 是内核数据结构的一套独立视图：

| Namespace | 隔离的内容 | 效果 |
|---|---|---|
| **PID** | 进程编号空间 | 容器内自己的 1 号进程（init），看不到宿主其他进程 |
| **NET** | 网络栈 | 独立的网卡、IP、路由表、端口空间（容器内 80 端口≠宿主 80） |
| **MNT** | 挂载点 | 独立的文件系统视图（根目录、挂载表各自一套） |
| **UTS** | 主机名与域名 | 每个容器可有自己的 hostname |
| **IPC** | System V IPC | 信号量/共享内存/消息队列互相不可见 |
| **USER** | 用户 ID 映射 | 容器内 root（uid 0）可映射为宿主普通用户 |

组合使用：`clone()` 建进程时带上 `CLONE_NEWPID | CLONE_NEWNET | ...` 标志，新进程就落在一整套新视图里——**这就是"启动一个容器"在系统调用层面发生的事**。

## 三、Cgroup：资源限额

Namespace 管"能看见什么"，cgroup（control groups）管"能用多少"：

- **cpu**：按权重/配额分配 CPU 时间（如 `cpu.max = 200000 100000` 即限 2 核）；
- **memory**：内存上限，超限触发 OOM killer 杀容器内进程（而非宿主）；
- **io**（blkio）：磁盘带宽/IOPS 限制；
- 层级树结构：cgroup 组成树，进程挂到叶结点，限制逐级向下生效。

容器 = **namespace（隔离视图）+ cgroup（限制配额）+ 联合文件系统（打包镜像）**，三件套缺一不可——简答题按这个骨架答。

## 四、路径重映射模拟（可运行 C 代码）

MNT namespace 的核心是**挂载表匹配**：容器内每个路径都要经"最长前缀匹配"的挂载表翻译到宿主真实路径。下面模拟这张表（真实内核用 vfsmount 树，思想相同）：

```c
#include <stdio.h>
#include <string.h>

/* 容器内挂载表：容器路径 -> 宿主路径（bind mount / 根挂载） */
struct Mount { const char *cpath, *hpath; };
static struct Mount mounts[] = {
    {"/",           "/var/lib/container/rootfs"},  /* 根：镜像层展开 */
    {"/data",       "/srv/appdata"},               /* 挂宿主数据目录 */
    {"/etc/config", "/etc/myapp/config"},          /* 注入配置文件 */
};

/* 最长前缀匹配解析：命中返回挂载点序号并写出宿主路径，否则返回 -1 */
static int resolve(const char *inner, char *out) {
    int best = -1, blen = 0;
    for (int i = 0; i < 3; i++) {
        int len = (int)strlen(mounts[i].cpath);
        int covered = (len == 1) || (inner[len] == '/' || inner[len] == '\0');
        if (strncmp(inner, mounts[i].cpath, len) == 0 && covered && len >= blen) {
            best = i; blen = len;          /* 记录更长的命中前缀 */
        }
    }
    if (best < 0) return -1;
    if (blen == 1) sprintf(out, "%s%s", mounts[best].hpath, inner);      /* 根挂载：整条路径接在 rootfs 后 */
    else           sprintf(out, "%s%s", mounts[best].hpath, inner + blen); /* 去掉挂载点前缀再拼 */
    return best;
}
int main(void) {
    char out[256];
    const char *tests[] = {"/data/logs/a.log", "/datax/evil",
                           "/etc/config/db.conf", "/usr/bin/ls"};
    for (int k = 0; k < 4; k++) {
        int m = resolve(tests[k], out);
        if (m >= 0) printf("%-20s -> %-42s（挂载点 %s）\n", tests[k], out, mounts[m].cpath);
        else        printf("%-20s -> 拒绝：容器内不存在该路径\n", tests[k]);
    }
    return 0;
}
```

**运行输出**（实测）：

```text
/data/logs/a.log     -> /srv/appdata/logs/a.log                 （挂载点 /data）
/datax/evil          -> /var/lib/container/rootfs/datax/evil    （挂载点 /）
/etc/config/db.conf  -> /etc/myapp/config/db.conf               （挂载点 /etc/config）
/usr/bin/ls          -> /var/lib/container/rootfs/usr/bin/ls    （挂载点 /）
```

三个要点与真实内核一致：① `/data/logs` 命中 `/data` 而不是 `/`——**最长前缀优先**；② `/datax` 不能命中 `/data`——前缀匹配必须落在 `/` 或结尾的**路径边界**上（这也是防路径穿越的关键）；③ 未挂载的路径落到容器根 `rootfs` 下——镜像分层内容就在这里。

## 五、常考题型与例题

**题型 1：容器 vs 虚拟机辨析**（高频简答）

答题主线：隔离对象（进程视图 vs 整机）、开销来源（无 Guest 内核 vs Hypervisor+GuestOS）、启动速度（fork+设置 vs 引导 OS）、安全边界（共享内核，弱 vs 硬件级，强）。补一句"容器靠 namespace+cgroup+联合文件系统"即满分骨架。

**题型 2：镜像分层空间计算**

例 1：基础镜像 200MB，应用 A 叠加 50MB 层，应用 B 叠加 30MB 层。磁盘上共占多少？
解：层只存一份：200+50+30 = **280MB**（若各打一个 VM 镜像则 2×250+230 = 730MB）。分层共享是"镜像小"的根本原因。

**题型 3：cgroup 判断**

- 容器内存超限时内核先回收页缓存，仍不足则 **OOM 杀容器内进程**，宿主不受影响——对；
- 容器内 `ps` 看不到宿主进程，因为 **PID namespace** 隔离——对；
- 容器内改 hostname 会影响宿主——错，UTS namespace 隔离。

**题型 4：端口映射原理**

例 4：宿主 8080 转发到容器 80，用到了什么机制？
解：容器 NET namespace 内进程绑定自己的 80；宿主侧由 NAT/代理规则把 :8080 的流量 DNAT 到容器 IP:80——就是网络层 NAT 的应用（见 [网络扩展 11-NAT](../../04-计算机网络/00-扩展知识点/11-NAT类型与内网穿透.md)）。

## 六、易错点与延伸

1. **容器 ≠ 更小的虚拟机**：没有 Guest 内核。判断"容器运行自己的内核"——错，一票否决点。
2. **容器内 root ≠ 宿主 root**：USER namespace 的 uid 映射可把容器内 uid 0 映射到宿主普通用户；未开启 user ns 时二者才是同一个 uid——安全题细节。
3. **PID 1 的特殊性**：容器内 1 号进程收到信号默认可能不转发/不退出（没有 init 的信号处理），僵尸进程也因此堆积——工程题爱考"容器里为什么有僵尸进程"。
4. **cgroup 限额的是"用量"不是"权限"**：namespace 管权限与视图、cgroup 算量——两个机制的功能别互换。
5. **与 408 主线的挂钩**：进程控制块、地址空间、打开文件表等内核资源在 namespace 下变成"每套视图一份"，本质是 408 进程管理"资源分配单位"概念的精细化；文件系统挂载见 [04-混合索引与文件系统进阶](04-混合索引与文件系统进阶.md)。

---

*关联：虚拟机对比见 [计组扩展 13-虚拟化与硬件辅助虚拟化](../../02-计算机组成原理/00-扩展知识点/13-虚拟化与硬件辅助虚拟化.md)；进程管理主线见 [03-操作系统/02-进程与线程](../02-进程与线程/README.md)；零拷贝等 IO 优化见 [10-零拷贝与IO优化](10-零拷贝与IO优化.md)。*
