# gcc 编译与 Makefile（工具篇）

> 目标：弄懂 `gcc hello.c -o hello` 背后发生了什么，会写一个 10 行的 Makefile，从此把"改代码→重新编译→跑"变成一条命令。所有命令都在 macOS clang 上实测（gcc/clang 命令行参数兼容）。

## 一、编译四阶段

一个 `.c` 文件到可执行文件要过四道工序，gcc 把它们串起来了，但每一步都能单独调用：

| 阶段 | 命令 | 输入→输出 | 干什么 |
|---|---|---|---|
| 1 预处理 | `gcc -E main.c`（输出到 stdout） | `.c` → `.i` | 展开 `#include`/`#define`，删注释 |
| 2 编译 | `gcc -S main.c` | `.i/.c` → `.s` | 生成汇编 |
| 3 汇编 | `gcc -c main.c` | `.s` → `.o` | 生成目标文件（机器码，地址未定） |
| 4 链接 | `gcc a.o b.o -o app` | `.o`+库 → 可执行 | 合并目标文件、填地址、接上库函数 |

**实测**（对下面三文件小项目逐阶段执行，全部通过）：

```text
1 预处理 ✓        (clang -E main.c -o /dev/null)
2 编译 ✓          main.s 开头可见 .globl _main 等汇编标记
3 汇编 ✓          (clang -c main.c -o main.o)
4 链接 ✓          (make 完成后 ./app 输出 square_sum(3,4) = 25)
```

为什么在乎这个：**"undefined symbol"是链接期错误**（第 4 步），**"missing header"是预处理/编译期错误**（第 1/2 步）——报错能对号入座，排查快一倍。

## 二、必会编译选项

| 选项 | 作用 | 建议 |
|---|---|---|
| `-std=c99` | 指定 C 标准 | 统一用 c99，避免各平台默认标准不同 |
| `-Wall` | 打开常用警告 | **永远开**。警告=潜在 bug，不是噪音 |
| `-g` | 生成调试信息 | 调试版必加，gdb/lldb/ASan 都靠它定位到行号 |
| `-O2` | 优化等级 | 发布版用；调试时用 `-O0`（优化会重排行号、变量进寄存器） |
| `-fsanitize=address` | 开启 ASan 内存检查 | 开发期强烈推荐，见[调试实战](../03-高效经验/01-调试方法论与内存错误实战.md) |
| `-I目录 -L目录 -l库名` | 头文件/库搜索路径与链接库 | 报 "file not found" 时先看这里 |
| `-Werror` | 警告升级为错误 | 适合强迫自己零警告 |

实测推荐组合：开发期 `gcc -std=c99 -Wall -g -O0`，提交前跑一次 `-fsanitize=address`，发布用 `-O2`。

## 三、为什么需要 Makefile

三个文件的小项目，每次手敲 `gcc -std=c99 -Wall -c main.c && gcc -std=c99 -Wall -c util.c && gcc ...` 会烦死；更糟的是**改了一个文件却忘了重编另一个**。Makefile 干两件事：声明依赖关系，只重编受影响的文件。

## 四、10 行 Makefile 模板（实测可用）

项目三个文件：`main.c`（含 main）、`util.c`、`util.h`：

```make
CC     = gcc
CFLAGS = -std=c99 -Wall -O2
OBJS   = main.o util.o

app: $(OBJS)
	$(CC) $(CFLAGS) -o $@ $(OBJS)
%.o: %.c util.h
	$(CC) $(CFLAGS) -c -o $@ $<
clean:
	rm -f app $(OBJS)
.PHONY: clean
```

实测记录（`make clean && make && ./app`）：

```text
rm -f app main.o util.o
gcc -std=c99 -Wall -O2 -c -o main.o main.c
gcc -std=c99 -Wall -O2 -c -o util.o util.c
gcc -std=c99 -Wall -O2 -o app main.o util.o
square_sum(3,4) = 25
```

**读懂这 10 行**：

- `app: $(OBJS)`：目标 app 依赖所有 .o；下一行（**必须是 TAB 缩进，空格不行**）是链接命令；`$@` 是目标名；
- `%.o: %.c util.h`：模式规则——任何 .o 由同名 .c 编出来，额外依赖 util.h（头文件一改，所有 .o 重编，治"忘了重编"）；
- `.PHONY: clean`：声明 clean 是伪目标（目录里没有叫 clean 的文件），否则 `make clean` 可能因同名文件存在而拒绝执行；
- 增量构建：再跑一次 `make` 会输出 `Nothing to be done`（依赖没变）；只改 `util.c` 则只重编 util.o——这就是 Make 的价值。

## 五、易错点

1. **规则命令行必须 TAB 缩进**：用空格会报 `missing separator`——从编辑器复制 Makefile 的第一大坑；
2. 头文件改了但没写进依赖行 → 该重编的没重编，链接期症状诡异；模板里 `util.h` 写在 `%.o` 规则的依赖里；
3. `-O2` 下调试"行号乱跳、变量看不到"：不是 gdb 坏了，是优化动了代码——调试版切 `-O0 -g`；
4. 多文件项目只编忘了加新 `.c` → 链接报 `undefined symbol`；对照报错里的符号名找漏掉的文件；
5. Windows 下请用 MinGW-w64 的 gcc 或 WSL，命令行参数一致；macOS 自带 clang，`gcc` 实际指向 clang，本篇所有命令通用。

---

*关联：调试版编译之后去 [02-gdb与lldb调试入门](02-gdb与lldb调试入门.md)；内存检查见 [01-调试方法论与内存错误实战](../03-高效经验/01-调试方法论与内存错误实战.md)；代码改动交给 [03-git必会操作](03-git必会操作.md) 管理。*
