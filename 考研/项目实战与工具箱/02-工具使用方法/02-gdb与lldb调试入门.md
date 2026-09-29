# gdb 与 lldb 调试入门（工具篇）

> printf 调试能解决一半问题，剩下那一半——崩溃点定位、变量在循环里怎么变、调用栈怎么走——需要真调试器。Linux 用 **gdb**，macOS 自带 **lldb**（本篇所有会话在 macOS lldb 上实测），命令一一对照，学一套会两套。前置：编译时加 `-g -O0`（见 [01-gcc编译与Makefile](01-gcc编译与Makefile.md)）。

## 一、命令对照表（背这一张就够）

| 用途 | gdb | lldb |
|---|---|---|
| 启动调试 | `gdb ./app` | `lldb ./app` |
| 打断点 | `b 行号` / `b 函数名` | `b 行号` / `b 函数名`（或 `breakpoint set --file f.c --line 11`） |
| 运行 / 继续 | `r` / `c` | `run` / `c` |
| 下一条（不进函数） | `n` | `n`（next） |
| 步入函数 | `s` | `s`（step） |
| 跳出当前函数 | `finish` | `finish` |
| 打印变量 | `p 变量` | `p 变量` / `frame variable`（看全部局部变量） |
| 跟踪显示 | `display 变量` | `watchpoint set variable 变量`（变化即停） |
| 调用栈 | `bt` | `bt` |
| 选栈帧 | `frame 1` | `frame select 1` |
| 条件断点 | `b 20 if i==5` | `b 20 -c 'i==5'` |
| 退出 | `q` | `quit` |

## 二、实测会话 1：断点 + 单步 + 看变量

被调试程序 `buggy.c`（下一节它还会登场）：`char *name = NULL;` 后直接 `copy_name(name, "zhangsan")`。在 macOS lldb 里：

```text
(lldb) breakpoint set --file buggy.c --line 11
Breakpoint 1: where = buggy`main at buggy.c:11:15, address = ...
(lldb) run
Process 24720 stopped
* thread #1, stop reason = breakpoint 1.1
   frame #0: buggy`main at buggy.c:11:15
-> 11   copy_name(name, "zhangsan");
(lldb) frame variable
(char *) name = 0x000000000000        ← 一眼看穿:name 是 NULL!
(lldb) bt
* frame #0: buggy`main at buggy.c:11:15
  frame #1: dyld`start + 6688
```

**读会话**：断点停在 `copy_name` 调用行，`frame variable` 显示 `name = 0x0`——不进函数就已经知道崩溃原因了。这就是调试器 vs printf 的差距：**所有变量同时可见**，不用挨个加打印重编译。

## 三、实测会话 2：崩溃现场定位

直接跑崩溃程序，调试器停在第一现场：

```text
(lldb) run
Process 24587 stopped
* thread #1, stop reason = EXC_BAD_ACCESS (code=1, address=0x0)
    frame #0: libsystem_platform.dylib`_platform_memmove + 424
(lldb) bt
  frame #0: libsystem_platform.dylib`_platform_memmove + 424   ← 死在系统库里
  ...往上一帧就是你自己的代码(参见会话1的 bt 形态)
```

**读会话**：崩溃停在 `memmove`（strcpy 底层）——**最顶帧是系统库时，bt 往下找第一个自己的 .c 帧**，那才是现场。`address=0x0` 已经暗示空指针。gdb 对应症状是 `Program received signal SIGSEGV, Segmentation fault.`。

## 四、调试器之外：ASan 是更快的那条路

对同一个程序加 `-fsanitize=address` **不用调试器**直接跑：

```text
==24662==ERROR: AddressSanitizer: heap-buffer-overflow on address ...
WRITE of size 4 at 0x... thread T0
    #0 ... in main overflow.c:5          ← 崩溃行
    allocated by thread T0 here:
    #1 ... in main overflow.c:3          ← 内存是哪来的也告诉你
```

崩溃定位、越界、泄漏、use-after-free 全都自动报行号——日常开发先用 ASan，报告看不懂了再上调试器单步。完整玩法见 [01-调试方法论与内存错误实战](../03-高效经验/01-调试方法论与内存错误实战.md)。

## 五、易错点

1. **没加 `-g` 就调试**：断点按行打不上、bt 全是地址没行号——调试版永远 `gcc -g -O0`；
2. macOS 直接敲 `gdb` 提示命令不存在：用自带 lldb，或 `brew install gdb`（还需签名，麻烦，初学没必要）；
3. `n` 与 `s` 用反：`s` 会钻进 printf 的库源码里出不来——不确定就用 `n`，想进自己写的函数再 `s`；
4. 崩溃帧停在系统库就慌：bt 找**自己文件名的帧**再 `frame select`，系统库帧永远不是现场；
5. 调试器里程序行为和直接跑不一样：多半是忘了 `-O0`（优化版本变量被优化掉）或程序本身有未初始化读（加了 ASan 就现形）；
6. 核心转储（core dump）进阶：`ulimit -c unlimited` 后崩溃产生的 core 文件可用 `gdb ./app core` 事后验尸——比赛/服务器环境常用，本机开发用 ASan 就够。

---

*关联：编译选项与 -g 的来历见 [01-gcc编译与Makefile](01-gcc编译与Makefile.md)；崩溃案例的完整排查流程见 [01-调试方法论与内存错误实战](../03-高效经验/01-调试方法论与内存错误实战.md)；改代码别忘提交给 [03-git必会操作](03-git必会操作.md)。*
