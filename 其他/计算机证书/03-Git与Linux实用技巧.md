# Git 与 Linux 实用技巧速查

> 程序员每天用得最多的两套命令：Git 管代码版本，Linux 管服务器和开发环境。本文把高频命令、对照表、救场流程一次性讲清，看完就能上手。

## 本文目录

- 一、Git 入门：建仓、提交、查看历史
- 二、分支与合并：branch / merge / rebase
- 三、merge conflict 怎么解决
- 四、reset vs revert：撤销的两种思路
- 五、远程协作：clone / fetch / pull / push
- 六、PR / MR 与 fork 工作流
- 七、常见救场场景
- 八、`.gitignore` 模板
- 九、Linux 常用命令总表
- 十、文本三剑客：grep / sed / awk 入门
- 十一、Shell 脚本入门：写一个备份脚本
- 十二、环境变量与配置文件
- 十三、必知快捷键

---

## 一、Git 入门：建仓、提交、查看历史

### 1.1 初次配置（只做一次）

```bash
git config --global user.name  "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main   # 默认分支名改成 main
git config --global core.editor vim
git config --list                            # 查看所有配置
```

### 1.2 建仓与提交流程

```bash
git init my-project && cd my-project
echo "hello" > README.md
git status                 # 看哪些文件新增/修改/暂存
git add README.md          # 放到暂存区（git add . 全部暂存，先看 status）
git commit -m "docs: add readme"
git log --oneline --graph --all   # 一行式历史 + 分支图
```

### 1.3 四个工作区域

| 区域 | 含义 | 怎么进去 |
|---|---|---|
| 工作区 working tree | 你正在编辑的文件 | 直接改 |
| 暂存区 staging | 下一次要提交的快照 | `git add` |
| 本地仓库 repository | 已提交的历史 | `git commit` |
| 远程仓库 remote | 团队共享的服务器 | `git push` / `git pull` |

### 1.4 查看改动

```bash
git diff                  # 工作区 vs 暂存区
git diff --cached         # 暂存区 vs 最新提交
git show <commit-hash>    # 看某次提交改了什么
git log -p -2             # 最近 2 次提交的完整 diff
```

---

## 二、分支与合并：branch / merge / rebase

### 2.1 基本操作

```bash
git branch                  # 本地分支列表，* 是当前分支
git branch feature/login    # 新建分支
git switch feature/login    # 切换（新命令，推荐）
git checkout feature/login   # 老命令，等价
git switch -c feature/login  # 新建并切换（等价 checkout -b）
git branch -d feature/login  # 删已合并的分支
git branch -D feature/login  # 强制删
```

### 2.2 merge vs rebase 对照表

| 维度 | merge | rebase |
|---|---|---|
| 命令 | `git merge main` | `git rebase main` |
| 历史形状 | 保留分叉，有 merge commit | 把分支"搬"到 main 顶端，线性 |
| 是否改写历史 | 否 | **是**（已推送的分支别随便 rebase） |
| 冲突处理 | 一次解决所有冲突 | 按 commit 逐个解决 |
| 适用场景 | 合并别人的代码、保留真实历史 | 整理自己的 feature 分支再提 PR |

口诀：**公共分支用 merge，私人分支用 rebase**。

```bash
# 在 feature 分支上：把 main 的最新代码合进来
git switch feature
git fetch origin
git rebase origin/main     # 线性整理
# 或者
git merge origin/main      # 保留分叉
```

### 2.3 cherry-pick：拣一个 commit 到当前分支

```bash
git cherry-pick a1b2c3d     # 把某条分支上的一个提交"摘"过来
git cherry-pick a1b2c3d^..e4f5g6h   # 一段连续提交
```

---

## 三、merge conflict 怎么解决

合并时如果同一行被两边改了，Git 会停下并在文件里插入冲突标记：

```text
<<<<<<< HEAD
当前分支写的内容
=======
对方分支写的内容
>>>>>>> feature/login
```

解决步骤：

1. `git status` 看哪些文件 both modified。
2. 打开文件，**手动删掉标记**，保留最终想要的版本（三组符号都要删）。
3. `git add 文件名`（注意：冲突改完要重新 add）。
4. merge：`git commit`；rebase：`git rebase --continue`。
5. 中途想放弃：
   - merge：`git merge --abort`
   - rebase：`git rebase --abort`

常用辅助命令：

```bash
git diff --diff-filter=U          # 只看冲突文件
git checkout --ours  file         # 冲突时全部用"我们这边"
git checkout --theirs file         # 冲突时全部用"对方"
git mergetool                     # 调可视化工具（可选）
```

---

## 四、reset vs revert：撤销的两种思路

### 4.1 reset 的三档

| 参数 | 暂存区 | 工作区 | 通俗解释 |
|---|---|---|---|
| `--soft` | 撤销 | 不动 | commit 撤了，改动还在暂存区，直接重新 commit |
| `--mixed`（默认） | 撤销 | 不动 | commit 撤了，改动回到工作区，要重新 add |
| `--hard` | 撤销 | **丢弃** | 彻底回到某次提交，**未提交改动全没了** |

```bash
git reset --soft HEAD~1     # 撤销上一次 commit，改动留着
git reset --mixed HEAD~1    # 撤销 commit + 取消暂存
git reset --hard  HEAD~1    # 危险！彻底回到上一次提交
```

### 4.2 reset vs revert 对比

| | reset | revert |
|---|---|---|
| 做法 | 移动分支指针，把旧 commit 删掉 | 新建一个"反向" commit |
| 历史 | 被改写 | 保留 |
| 适用 | **自己的本地分支** | **已经推到远程、别人在用的分支** |

```bash
git revert HEAD             # 生成一个抵消上一次提交的新提交
git revert a1b2c3d
```

---

## 五、远程协作：clone / fetch / pull / push

### 5.1 命令对照表

| 命令 | 作用 | 是否改工作区 |
|---|---|---|
| `git clone URL` | 把远程仓库完整拉到本地 | 是（首次） |
| `git fetch origin` | 下载远程最新提交，但**不合并** | 否 |
| `git pull` | fetch + merge（等于 `git fetch && git merge`） | 是 |
| `git pull --rebase` | fetch + rebase，历史更干净 | 是 |
| `git push origin main` | 把本地提交推上去 | 否 |
| `git push -u origin feature` | 首次推送并绑定上游分支 | 否 |

```bash
# 推荐日常流程
git pull --rebase origin main   # 干活前先同步
# ... 写代码、commit ...
git push origin feature
```

### 5.2 force-with-lease：强制推送但更安全

```bash
git push --force              # 危险：覆盖远程别人的提交
git push --force-with-lease   # 安全：如果远程有别人新提交会拒绝
```

口诀：**force 只在自己的 feature 分支用，且永远加 --with-lease**。

---

## 六、PR / MR 与 fork 工作流

### 6.1 PR（Pull Request，GitHub 叫法）/ MR（GitLab 叫法）流程

1. Fork 上游仓库到自己账号。
2. 克隆自己的 fork：`git clone git@github.com:你/项目.git`。
3. 添加上游远程：

```bash
git remote add upstream git@github.com:原作者/项目.git
git remote -v        # 应看到 origin（自己）和 upstream（原作者）
```

4. 建分支开发：`git switch -c fix/bug-123`。
5. 提交并推送：`git push origin fix/bug-123`。
6. 在网页上点 New Pull Request，选上游 `main` 作为目标分支。
7. 等 review，按意见继续 commit + push（同一个分支会自动更新 PR）。
8. 合并后同步本地 main：

```bash
git switch main
git pull upstream main
git push origin main
```

### 6.2 提 PR 的好习惯

- 一个 PR 只做一件事，标题写清：`fix: 修复登录超时问题`。
- commit message 用约定式：`feat / fix / docs / refactor / test / chore`。
- PR 描述里写：改了什么、为什么、怎么测。

---

## 七、常见救场场景

### 7.1 上一次 commit 写错了，想改

```bash
git commit --amend                 # 改 commit message
git commit --amend -m "新信息"
# 或者：漏了一个文件
git add forgot_file.py
git commit --amend --no-edit       # 把漏的文件并进上一次提交
```

> 注意：amend 会改写历史，已经 push 过的分支要 force-with-lease。

### 7.2 commit 信息写错了（已经 push）

```bash
git rebase -i HEAD~3               # 交互式变基，把要改的 commit 前 pick 改成 reword
# 保存后逐个改 message，最后 git push --force-with-lease
```

### 7.3 误删分支找回来（reflog 救命）

```bash
git reflog                        # HEAD 移动的每一步都有记录
git switch -c recovered a1b2c3d   # 从那个点建分支
```

reflog 本地保留约 90 天，**只要 commit 还在 reflog 里就能找回**。

### 7.4 把一个大 commit 拆成多个

```bash
git reset --soft HEAD~1   # 撤销 commit，改动留在暂存区
git reset                 # 取消暂存
git add part_a.py && git commit -m "feat: A 部分"
git add part_b.py && git commit -m "feat: B 部分"
```

### 7.5 合并多个 commit（squash）

```bash
git rebase -i HEAD~3
# 编辑器里：第一条 pick，后续改成 squash，保存后一起写一个新 message
```

### 7.6 临时藏一下现场（stash）

```bash
git stash push -m "登录功能改一半"   # 把工作区+暂存区藏起来
git stash list                       # 查看藏了哪些
git switch main && # 修完 bug 回来
git switch feature
git stash pop                        # 恢复并删除 stash
git stash apply stash@{0}            # 恢复但保留 stash
git stash drop stash@{0}             # 删某一条
```

---

## 八、`.gitignore` 模板

```gitignore
# ===== 系统 =====
.DS_Store
Thumbs.db

# ===== IDE =====
.idea/
.vscode/
*.swp
*.swo

# ===== 语言/项目 =====
node_modules/
__pycache__/
*.pyc
.venv/
dist/
build/
*.log

# ===== 环境与密钥（绝不能提交！）=====
.env
.env.local
*.pem
*.key

# ===== 打包产物 =====
*.zip
*.tar.gz
```

> 已经被提交过的文件，光加 `.gitignore` 不够，要先移除缓存：
> `git rm --cached 文件名`，再 commit。

---

## 九、Linux 常用命令总表

### 9.1 文件与目录

| 命令 | 作用 | 例子 |
|---|---|---|
| `ls` | 列目录 | `ls -lah`（详细+隐藏+人性化） |
| `cd` | 切换目录 | `cd -` 回上一个；`cd ~` 回家目录 |
| `pwd` | 当前路径 | |
| `mkdir` | 建目录 | `mkdir -p a/b/c`（递归） |
| `touch` | 新建空文件 / 改时间戳 | |
| `cp` | 复制 | `cp -r src dst`（递归目录） |
| `mv` | 移动 / 改名 | `mv a.md b.md` |
| `rm` | 删除 | `rm -rf dir/`（**慎用**） |
| `tree` | 树状显示 | `tree -L 2` |

### 9.2 查看文件

| 命令 | 作用 | 备注 |
|---|---|---|
| `cat` | 整个输出 | 小文件用 |
| `less` | 分页查看 | `/关键词` 搜索，`n` 下一个，`q` 退出 |
| `head` | 开头几行 | `head -20 f` |
| `tail` | 末尾几行 | `tail -20 f` |
| `tail -f` | 实时滚动 | 看日志神器，`Ctrl+C` 退出 |
| `tail -n 100 -f app.log` | | |

### 9.3 查找

```bash
find /var/log -name "*.log" -mtime +7        # 找 7 天前的日志
find . -type f -size +100M                   # 大于 100M 的文件
which python3                                 # 命令在哪
locate  nginx.conf                            # 数据库秒搜（需 updatedb）
```

### 9.4 权限

数字权限：

| 数字 | 含义 |
|---|---|
| 7 = rwx (4+2+1) | 读+写+执行 |
| 6 = rw- (4+2) | 读+写 |
| 5 = r-x (4+1) | 读+执行 |
| 4 = r-- | 只读 |

三位分别对应：**所有者 / 所属组 / 其他人**。

```bash
chmod 755 script.sh      # 所有者 rwx，其他人 r-x
chmod 644 config.yml     # 所有者 rw，其他人只读
chmod +x script.sh       # 加执行权限
chown user:group file    # 改所有者和组
chown -R user:group dir/ # 递归
```

### 9.5 进程

```bash
ps aux | grep nginx          # 找 nginx 进程
top                          # 实时任务管理器（q 退出）；htop 更好看
kill  12345                  # 优雅结束；kill -9 12345 强杀（没办法才用）
jobs                         # 当前 shell 的后台任务
sleep 10 &                   # 放后台运行
nohup python app.py &         # 退出终端也不挂，日志进 nohup.out
```

### 9.6 网络

```bash
ping baidu.com
curl -I https://baidu.com            # 只看响应头
curl -v  https://baidu.com           # 详细过程
wget https://example.com/file.tar.gz
ip addr                              # 看网卡 IP（新）；ifconfig 是老命令
ss -tlnp                             # 看监听端口（替代 netstat -tlnp）
```

### 9.7 压缩解压

| 任务 | 命令 |
|---|---|
| 打包并 gzip 压缩 | `tar -zcvf site.tar.gz site/` |
| 解压 gzip 包 | `tar -zxvf site.tar.gz` |
| 解压到指定目录 | `tar -zxvf site.tar.gz -C /tmp/` |
| 只打包不压缩 | `tar -cvf site.tar site/` |
| zip | `zip -r dist.zip dist/` |
| 解压 zip | `unzip dist.zip` |

记忆：`z`=gzip，`c`=create，`x`=extract，`v`=verbose，`f`=file。

### 9.8 磁盘

```bash
df -h          # 各分区剩余空间
du -sh dir/    # 某目录总大小
du -h --max-depth=1 | sort -h    # 当前目录下各项大小排序
```

---

## 十、文本三剑客：grep / sed / awk 入门

### 10.1 grep：按关键词搜

```bash
grep -rn "TODO" src/            # 递归目录 + 行号
grep -i "Warning" app.log      # 忽略大小写
grep -v "DEBUG" app.log        # 反向：不含 DEBUG
grep -c "error" app.log         # 统计次数
```

### 10.2 sed：按行编辑

```bash
sed -n '10,20p' file.txt        # 看第 10–20 行
sed 's/old/new/g' file.txt       # 替换（输出到屏幕）
sed -i 's/old/new/g' file.txt    # 直接改文件
sed '/^$/d' file.txt             # 删除空行
```

### 10.3 awk：按列处理

```bash
ps aux | awk '{print $1, $11}'                 # 打印第 1、11 列
awk -F: '{print $1}' /etc/passwd               # 按冒号分隔
awk '$3 > 100 {print $0}' nums.txt             # 第三列大于 100 的行
```

口诀：**grep 找、sed 改、awk 切列**。

---

## 十一、Shell 脚本入门：写一个备份脚本

### 11.1 最小结构

```bash
#!/bin/bash            # shebang，告诉系统用哪个解释器
NAME="world"           # 变量（等号两边不能有空格）
echo "Hello, $NAME"
A=3; B=5; echo $((A + B))

if [ -f /etc/passwd ]; then echo "passwd exists"; else echo "no"; fi
for f in *.log; do echo "$f"; done
while read line; do echo "$line"; done < input.txt

backup() { echo "backing up $1"; }
backup /var/www
```

### 11.2 实战：按日期打包某目录

```bash
#!/bin/bash
# backup.sh —— 按日期打包某目录到 ~/backup/
set -euo pipefail
SRC="/var/www/myapp"
DST="$HOME/backup"
DATE=$(date +%Y%m%d_%H%M%S)
FILE="$DST/backup_$DATE.tar.gz"
mkdir -p "$DST"
echo ">>> 备份 $SRC -> $FILE"
tar -zcvf "$FILE" "$SRC"
ls -lh "$FILE"
```

用法：`chmod +x backup.sh && ./backup.sh`；定时跑写进 crontab：`0 3 * * * /path/to/backup.sh`。

---

## 十二、环境变量与配置文件

### 12.1 三个启动文件的区别

| 文件 | 何时加载 | 适合放什么 |
|---|---|---|
| `~/.bashrc` | 每次开**交互式终端**（bash） | alias、提示符、个性化 |
| `~/.zshrc` | zsh 用户的对应文件 | zsh 插件、alias |
| `~/.bash_profile` | 登录 shell（ssh 登录、终端首次） | PATH、环境变量 |
| `~/.profile` | 通用登录 shell | PATH |

> 常见做法：在 `~/.bash_profile` 里 `source ~/.bashrc`，两边就统一了。

### 12.2 常用操作

```bash
export PATH="$HOME/bin:$PATH"      # 把自己的 bin 加到 PATH 最前
export EDITOR=vim
env                                 # 看所有环境变量
echo $PATH

# alias 别名（写在 ~/.bashrc 里）
alias ll='ls -lah'
alias gs='git status'
alias gp='git push'
alias ..='cd ..'

# 立即生效
source ~/.zshrc
```

---

## 十三、必知快捷键

| 快捷键 | 作用 |
|---|---|
| `Ctrl + C` | 中断当前命令 |
| `Ctrl + Z` | 挂起到后台（用 `fg` 调回） |
| `Ctrl + D` | 结束输入 / 退出 shell（EOF） |
| `Ctrl + L` | 清屏（等于 clear） |
| `Tab` | 自动补全命令、文件名 |
| `Tab` 按两次 | 列出所有可能 |
| `Ctrl + R` | 搜索历史命令，再按一次跳下一个 |
| `Ctrl + A` / `Ctrl + E` | 光标跳到行首 / 行尾 |
| `Ctrl + U` / `Ctrl + K` | 删除光标前 / 后整行 |
| `!!` | 上一条命令（常配 `sudo !!`） |
| `!$` | 上一条命令的最后一个参数 |
| `cd -` | 在两个目录间来回切 |

```bash
$ apt install xxx
$ sudo !!                # 等于 sudo apt install xxx

$ mkdir -p /a/b/c/d
$ cd !$                  # 等于 cd /a/b/c/d
```

---

- Git 日常：`status → add → commit → pull --rebase → push`。
- 撤销：本地用 `reset`，远程用 `revert`，找丢失用 `reflog`。
- Linux 看日志：`tail -f`，找关键词 `grep -rn`，磁盘 `df -h / du -sh`；权限脚本 `755`、配置 `644`；后台跑 `nohup ... &`。
- 快捷键三板斧：`Tab` 补全、`Ctrl+R` 找历史、`!!` 重复上条。
