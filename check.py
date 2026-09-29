#!/usr/bin/env python3
"""CS408 仓库全库检查脚本。
用法：python3 check.py [--code]
  --code  额外对数据结构章节正文中的 C 代码块做编译冒烟测试：
          含 main 的完整程序必须编译通过（否则计为问题）；
          依赖上文定义的片段尽力而为，失败仅提示不计为问题。
兼容两种题库格式：答案行 `**答案：X**`（全角冒号）/ `**答案:X**`（半角）/ `【答案】X`；
标签可为独立 `**标签**：…` 行或标题内 `【真题改编】` 等标记。
退出码：0 = 无问题；1 = 存在问题。
"""
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SUBJECTS = ["01-数据结构", "02-计算机组成原理", "03-操作系统", "04-计算机网络"]
issues = []
notes = []
rows = []

ANSWER_RE = r"^(?:\*\*答案[：:]|【答案】)"
TAG_RE = r"^(?:\*\*标签\*\*[：:]|\s*【(?:真题|经典|王道|拓展|创新|四科))"


def n(path, pattern, flags=re.M):
    try:
        return len(re.findall(pattern, open(path, encoding="utf-8").read(), flags))
    except OSError:
        return -1


def check_links(md_path, text):
    base = os.path.dirname(md_path)
    for m in re.finditer(r"\]\(([^)#]+?\.md)\)", text):
        target = os.path.normpath(os.path.join(base, m.group(1)))
        if not os.path.exists(target):
            issues.append(f"[悬空链接] {os.path.relpath(md_path, ROOT)} → {m.group(1)}")


PRELUDES = (
    "",
    "#include <stdio.h>\n#include <stdlib.h>\n#include <stdbool.h>\n#define MaxSize 50\ntypedef int ElemType;\n",
    "#include <stdio.h>\n#include <stdlib.h>\n#include <stdbool.h>\n#define MaxSize 50\ntypedef int ElemType;\n"
    "typedef struct { ElemType data[50]; int length; } SqList;\n"
    "typedef struct LNode { ElemType data; struct LNode *next; } LNode, *LinkList;\n"
    "typedef struct DNode { ElemType data; struct DNode *prior, *next; } DNode, *DLinkList;\n",
)


def compile_check(chapter_dir):
    main = os.path.join(chapter_dir, "README.md")
    if not os.path.exists(main):
        return
    blocks = re.findall(r"```c\n(.*?)```", open(main, encoding="utf-8").read(), re.S)
    prog_ok = frag_ok = prog_bad = 0
    for i, b in enumerate(blocks):
        is_prog = "int main(" in b
        src = f"/tmp/check_{abs(hash(chapter_dir)) % 10000}_{i}.c"
        compiled = False
        err = ""
        for pre in PRELUDES:
            open(src, "w", encoding="utf-8").write(pre + b)
            r = subprocess.run(
                ["clang", "-std=c99", "-Wall", "-c", "-o", "/dev/null", src],
                capture_output=True, text=True,
            )
            if r.returncode == 0:
                compiled = True
                break
            err = (r.stderr.splitlines() or [""])[0]
        if compiled:
            prog_ok += 1 if is_prog else 0
            frag_ok += 0 if is_prog else 1
        elif is_prog:
            prog_bad += 1
            issues.append(f"[完整程序编译失败] {os.path.relpath(main, ROOT)} 代码块#{i}: {err}")
        else:
            notes.append(f"[片段跳过] {os.path.relpath(main, ROOT)} 代码块#{i} 依赖上文定义")
    total = len(blocks)
    if total:
        print(f"    C代码: 共{total}块 | 完整程序{prog_ok}块编译通过{'（失败' + str(prog_bad) + '块）' if prog_bad else ''} | 片段{total - prog_ok - prog_bad}块")


def main():
    do_code = "--code" in sys.argv
    for subj in SUBJECTS:
        sdir = os.path.join(ROOT, "考研", subj)
        if not os.path.isdir(sdir):
            continue
        for ch in sorted(os.listdir(sdir)):
            cdir = os.path.join(sdir, ch)
            if not os.path.isdir(cdir):
                continue
            if ch.startswith("00-"):  # 资源目录（如 00-扩展知识点），非章节，不检查
                continue
            if ch == "18-组成原理指令系统与流水线":  # 合并迁入的遗留专题目录（索引+3篇），非章节
                continue
            label = f"{subj}/{ch}"
            main = os.path.join(cdir, "README.md")
            if not os.path.exists(main):
                mds = [f for f in glob.glob(cdir + "/*.md")]
                main = max(mds, key=os.path.getsize) if mds else None
            if main:
                text = open(main, encoding="utf-8").read()
                lines = len(text.splitlines())
                check_links(main, text)
                doc = f"{os.path.basename(main)} {lines}行"
                if lines < 300:
                    issues.append(f"[正文偏薄] {label}: {lines} 行 (<300)")
            else:
                doc = "✗ 无正文"
                issues.append(f"[缺正文] {label}")
            tdir = os.path.join(cdir, "题库")
            vols = []
            if os.path.isdir(tdir):
                for f in sorted(glob.glob(tdir + "*.md") + glob.glob(tdir + "/*.md")):
                    name = os.path.basename(f)
                    if name == "README.md":
                        check_links(f, open(f, encoding="utf-8").read())
                        continue
                    q = n(f, r"^### ")
                    a = n(f, ANSWER_RE)
                    tag = n(f, TAG_RE)
                    m = re.search(r"第(\d+)-(\d+)题", name)
                    expect = int(m.group(2)) - int(m.group(1)) + 1 if m else 100
                    raw = open(f, encoding="utf-8").read()
                    if q != expect:
                        issues.append(f"[题库异常] {label}/题库/{name}: 题{q}≠应有{expect}")
                    if a != expect and ("答案" not in raw):
                        issues.append(f"[题库异常] {label}/题库/{name}: 可识别答案{a}/{expect} 且全文无'答案'字样")
                    vols.append(f"{name.split('-')[0]}:{q}题")
                tiku = f"{len(vols)}卷 [{' '.join(vols)}]" if vols else "仅索引"
            else:
                tiku = "—"
            rows.append((label, doc, tiku))
            if do_code and subj == "01-数据结构" and os.path.isdir(cdir):
                compile_check(cdir)

    print("=" * 76)
    print(f"{'章节':<26}{'正文':<24}题库")
    print("-" * 76)
    for label, doc, tiku in rows:
        print(f"{label:<28}{doc:<26}{tiku}")
    print("=" * 76)
    if notes:
        print(f"提示 {len(notes)} 条（不计为问题）：")
        for x in notes[:6]:
            print("  " + x)
        if len(notes) > 6:
            print(f"  … 其余 {len(notes) - 6} 条略")
    if issues:
        print(f"发现 {len(issues)} 个问题：")
        for i in issues:
            print("  " + i)
        sys.exit(1)
    print("全部检查通过 ✓")


if __name__ == "__main__":
    main()
