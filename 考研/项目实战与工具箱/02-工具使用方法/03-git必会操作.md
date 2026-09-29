# git 必会操作（工具篇）

> 课程设计、机试代码、简历项目都该住在 git 里。目标不是背命令，是建立**小步提交**的工作流：代码永远可回退、每步改动可追溯。本文命令在真实仓库上完整跑通（实测记录在文内），覆盖 95% 的学生场景。

## 一、第一次：从零建仓（实测）

```bash
mkdir myproj && cd myproj
git init                          # 当前目录变成 git 仓库
git config user.name "你的名字"    # --global 则对本机所有仓库生效
git config user.email "you@example.com"
```

接着建骨架并首次提交（实测会话）：

```bash
echo '# 我的课程设计' > README.md
mkdir src
echo 'int main(void){return 0;}' > src/main.c
printf 'app\n*.o\n' > .gitignore      # 编译产物不入库!
git add .
git commit -m "init: 项目骨架"
```

**`.gitignore` 第一天就写**：`app`（可执行文件）、`*.o`（目标文件）、`*.dSYM/`（调试目录）这些生成物一旦提交，仓库会越来越臭。

## 二、日常循环：改→add→commit（90% 的时间在干这个）

```bash
git status                 # 改了什么、暂存了什么(改完代码先看它)
git diff                   # 未暂存的改动详情
git add src/util.c         # 暂存某文件;git add . 是全暂存
git commit -m "feat: 平方和函数"
git log --oneline          # 历史一行一条
```

**提交信息格式建议**（本仓库实测采用的风格）：`类型: 一句话说清改动`，类型用 init/feat/fix/docs/refactor——逼自己想清楚"这次到底改了什么"。

## 三、分支与合并（实测会话）

```bash
git checkout -b dev        # 建 dev 并切换过去
echo 'int test(void){return 1;}' > src/test.c
git add src/test.c && git commit -m "test: 冒烟用例"
git checkout main          # 回主线
git merge dev              # 把 dev 合进来(此处是快进合并)
```

实测结果：

```text
$ git log --oneline --graph
* d5cd85f test: 冒烟用例
* 1776ceb feat: 平方和函数
* ceb4169 init: 项目骨架
$ git status --short
(干净)
$ git branch
  dev
* main
```

工作流建议：**main 保持能跑，实验性改动开分支**——分支是免费的，后悔成本是零。

## 四、远程：推上去才算备份

```bash
git clone https://github.com/用户名/仓库.git     # 从远程取
git remote add origin https://github.com/用户名/仓库.git   # 给本地仓库配远程
git push -u origin main      # 首推并建立跟踪;此后 git push 即可
git pull                     # 拉取并合并远程更新(多人协作前先 pull)
```

学生场景提醒：仓库建 **private** 一样能用，但**简历项目要 public**；想给别人看代码，README 值得花时间写。

## 五、救命的几条（背下来）

| 场景 | 命令 |
|---|---|
| 改乱了，想丢掉工作区改动 | `git restore 文件`（整个仓库：`git restore .`，**不可恢复，慎用**） |
| add 错了文件，撤出暂存区 | `git restore --staged 文件` |
| 刚才的 commit 信息写错/漏文件 | `git commit --amend`（修改最近一次提交） |
| 想回到某个历史版本看看 | `git checkout 提交号`（看完 `git checkout main` 回来） |
| 临时插活，当前半成品想存一下 | `git stash` → 干完活 `git stash pop` |
| 想撤销某次已推送的提交 | `git revert 提交号`（生成反向提交，安全） |

**红线**：已经推送的提交**不要**用 `git reset` + `git push --force` 抹掉——revert 是可追溯的正确姿势。

## 六、易错点

1. **`git add .` 一把梭**会把编译产物、临时文件全带进来——先 `.gitignore`，再养成 `git status` 后精确 add 的习惯；
2. `commit` 时第一次运行会要求配置 user.name/email（见第一节），报错信息照抄提示配好即可；
3. `checkout 旧提交号` 后处于"分离头指针"状态，此时提交的改动不留神会丢——看完就切回分支，要在旧版本上开发就先开分支；
4. push 被拒 `non-fast-forward`：远程有你没有的提交，先 `git pull`（或 `git pull --rebase`）再推，**别急着重试或强推**；
5. 合并冲突不可怕：冲突文件里 `<<<<<<<`/`=======`/`>>>>>>>` 标出两版内容，手工编辑成想要的版本后 `git add` + `git commit` 即完成合并；
6. 大文件（数据集/视频）别进 git——仓库会膨胀到无法推送，用网盘/Release 附件。

---

*关联：提交信息风格与本仓库惯例一致；构建环节见 [01-gcc编译与Makefile](01-gcc编译与Makefile.md)；调试阶段的工作流见 [02-gdb与lldb调试入门](02-gdb与lldb调试入门.md)；团队协作习惯见 [02-项目组织与高效习惯](../03-高效经验/02-项目组织与高效习惯.md)。*
