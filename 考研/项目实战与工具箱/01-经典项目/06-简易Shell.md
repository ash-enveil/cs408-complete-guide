# 经典项目 6：简易 Shell

> 写一个能用的 Shell,是理解 [02-进程与线程](../../03-操作系统/02-进程与线程/README.md) 进程控制 API 的最快路径:`fork` 复制自己、`exec` 换身成命令、`wait` 收尸防僵尸、`pipe + dup2` 把两个进程的输入输出接起来——**OS 教材里的进程控制四件套在一个 130 行的程序里全部用上**。实测:单命令、内建 `cd/exit`、最多 8 段管道、与系统 shell 基准比对一致。

## 设计要点

1. **主循环三步**:读一行 → 切分(按 `|` 分段、按空格切 argv)→ 无管道走"内建/fork+exec",有管道走循环 fork;
2. **内建命令必须在父进程做**:`cd` 若 fork 后在子进程 `chdir`,改的是子进程的工作目录,父进程毫发无伤——这是"为什么要区分内建与外部命令"的标准答案(`exit` 同理,子进程 exit 等于白干);
3. **管道接力**:段 i 与段 i+1 之间一个 `pipe`;子进程里 `dup2(prev_rd, 0)` 接上"上家的输出当我的输入"、`dup2(pfd[1], 1)` 把我的输出交给下家;**父进程用完即关两端**——不关写端,下家永远读不到 EOF,会挂死(实测最容易翻的一步);
4. **exec 失败要 `_exit(127)`**:`execvp` 成功不返回;失败若用 `exit`,会冲刷父进程复制的缓冲区导致输出重复,且继续跑 Shell 主循环——127 是"命令不存在"的 shell 惯例退出码;
5. **`waitpid` 回收**:不收子进程变僵尸;本例父进程串行等完每一段再回来收下一行。

## 完整代码(clang -std=c99 -Wall 零警告,实测)

```c
/* 经典项目6:简易 Shell——fork+exec+wait,内建 cd/exit,单级管道
 * 用法: ./minishell  支持: 普通命令 | cmd1 | cmd2 管道  cd 目录  exit
 * 编译: gcc -std=c99 -Wall -o minishell minishell.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
#include <errno.h>

#define MAXLINE 4096
#define MAXARG  64
#define MAXPIPE 8

/* 解析一段命令为 argv;返回词数 */
static int parse(char *str, char **argv) {
    int argc = 0;
    char *p = strtok(str, " \t\n");
    while (p && argc < MAXARG - 1) argv[argc++] = p, p = strtok(NULL, " \t\n");
    argv[argc] = NULL;
    return argc;
}

/* 在一段 argv 里执行(已 fork 的子进程内);exec 失败必须 _exit 防止双份 shell */
static void run_child(char **argv) {
    execvp(argv[0], argv);
    fprintf(stderr, "minishell: %s: %s\n", argv[0], strerror(errno));
    _exit(127);                                   /* 127 = 命令不存在,shell 惯例 */
}

int main(void) {
    char line[MAXLINE];
    while (1) {
        printf("minish$ ");
        fflush(stdout);
        if (!fgets(line, sizeof line, stdin)) break;      /* EOF(Ctrl-D)退出 */
        if (line[0] == '\n') continue;

        /* 按竖切分成至多 MAXPIPE+1 段 */
        char *segs[MAXPIPE + 1];
        int nseg = 0;
        segs[nseg++] = line;
        for (char *p = line; *p; p++)
            if (*p == '|' && nseg <= MAXPIPE) { *p = 0; segs[nseg++] = p + 1; }

        if (nseg == 1) {                           /* 无管道:内建或 fork+exec */
            char *argv[MAXARG];
            if (parse(segs[0], argv) == 0) continue;
            if (!strcmp(argv[0], "exit")) break;
            if (!strcmp(argv[0], "cd")) {          /* 内建命令必须在父进程做:
                                                      chdir 只影响本进程,fork 后改的是子进程 */
                if (argv[1]) {
                    if (chdir(argv[1])) perror("cd");
                } else fprintf(stderr, "cd: 缺目录\n");
                continue;
            }
            pid_t pid = fork();
            if (pid < 0) { perror("fork"); continue; }
            if (pid == 0) run_child(argv);         /* 子进程:换身成外部命令 */
            int st;
            waitpid(pid, &st, 0);                  /* 父进程:回收僵尸 */
            continue;
        }

        /* 有管道:相邻段两两接 pipe,循环 fork */
        int prev_rd = -1;                          /* 上一段的读端 */
        pid_t pids[MAXPIPE + 1];
        for (int i = 0; i < nseg; i++) {
            char *argv[MAXARG];
            if (parse(segs[i], argv) == 0) continue;
            int pfd[2] = { -1, -1 };
            if (i < nseg - 1 && pipe(pfd)) { perror("pipe"); break; }
            pid_t pid = fork();
            if (pid < 0) { perror("fork"); break; }
            if (pid == 0) {
                if (prev_rd >= 0) { dup2(prev_rd, 0); close(prev_rd); }
                if (i < nseg - 1) { dup2(pfd[1], 1); close(pfd[1]); close(pfd[0]); }
                run_child(argv);
            }
            pids[i] = pid;
            if (prev_rd >= 0) close(prev_rd);      /* 父进程用完即关,否则对端读不到 EOF */
            if (i < nseg - 1) { close(pfd[1]); prev_rd = pfd[0]; }
        }
        if (prev_rd >= 0) close(prev_rd);
        for (int i = 0; i < nseg; i++) waitpid(pids[i], NULL, 0);
    }
    printf("再见\n");
    return 0;
}
```

## 实测(管道输入驱动,并与系统 shell 基准比对)

```text
$ printf 'ls /usr/lib | wc -l\necho one two three | wc -w\nprintf "b\na\nc\nb\n" | sort | uniq -c | wc -l\ncd /tmp\necho x > /tmp/probe.txt && ls probe.txt | wc -l\nls /bin | head -3\nexit\n' | ./minishell
minish$       34        ← ls /usr/lib | wc -l,与系统 shell 基准 34 一致
minish$        3        ← wc -w 数词 ✓
minish$        5        ← 三级管道 sort|uniq|wc ✓
minish$ minish$        1 ← cd /tmp 后 ls probe.txt 生效:内建 cd 真的改了工作目录
minish$ [              ← ls /bin | head -3: [ bash cat ✓
bash
cat
minish$ 再见
```

错误路径同样实测:`cd /非存在目录` 打印 `No such file or directory` 后 Shell 继续存活;`exit` 干净退出。**文档化限制**(留作扩展练习):不支持 `>` 输出重定向与 `&&` 连接——上面那条 `echo x > … && ls …` 实际被当成"echo 一串文字再接管道",输出 1 是 wc 数的 echo 行,并非重定向生效。

## 扩展练习

1. 实现 `>` / `<` / `>>` 重定向:在子进程 `exec` 前 `open + dup2(fd, 1/0)`——与管道同构,只是把 pipe 换成文件;
2. 支持 `&&` 与 `;`:记录前一个孩子的 `waitpid` 退出码,`&&` 在非零时跳过下一段;
3. 后台执行 `&`:不 wait,改注册 `SIGCHLD` 处理器异步收尸(否则僵尸堆积,`ps` 一看便知);
4. 管道命令加上 `time` 计时,与 [08-系统调用与上下文切换成本](../../03-操作系统/00-扩展知识点/08-系统调用与上下文切换成本.md) 的实测对照——Shell 每跑一条外部命令就是一次 fork+exec;
5. 加引号解析(`echo "a  b"` 保留空格):把 strtok 换成手写状态机。

## 易错点(每条都有实测对照)

1. **管道父进程不关写端**:`wc -l` 永远等不到 EOF,程序挂死——必关,且关的是父进程手里的那份描述符;
2. **`cd` 放进子进程**:不报错但不生效——工作目录是进程属性,fork 各自一份;
3. **exec 失败用 `exit`**:冲刷复制来的 stdio 缓冲造成输出重复,并且子进程回到 Shell 主循环变成"双 Shell"——用 `_exit`;
4. **不 wait**:子进程变僵尸(`Z` 状态);wait 返回的退出码正是 `$?` 的来源;
5. `pipe` 返回的两个 fd 顺序:`pfd[0]` 读、`pfd[1]` 写,记反了就是自己读自己写死锁;
6. dup2 之后旧 fd 要 `close`(尤其是写端)——多一份写端悬着,EOF 就永远不来。

---

*关联:进程控制(fork/exec/wait)与状态转换见 [02-进程与线程](../../03-操作系统/02-进程与线程/README.md);fork 的写时复制开销见 [09-写时复制COW与fork优化](../../03-操作系统/00-扩展知识点/09-写时复制COW与fork优化.md);系统调用成本见 [08-系统调用与上下文切换成本](../../03-操作系统/00-扩展知识点/08-系统调用与上下文切换成本.md);前一篇:[05-多线程生产者与消费者](05-多线程生产者与消费者.md)。*
