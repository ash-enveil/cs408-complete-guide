#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
03-树与二叉树 · 遍历推导题库生成器(经典/真题改编/王道/创新/拓展/四门联合)
==========================================================================

生成 `题库/` 下 10 个分册、共 500 道遍历推导题:
题干 + 来源标签 + 难度星级 + 答案 + 逐步推导 + ASCII 树形图。

设计要点
--------
1. 所有题目由程序从"真实存在的树"出发计算遍历序列,答案天然正确;
2. 对重建类题型,用独立的重建函数从题干序列反建树,断言与原树各序遍历一致(双向校验);
3. 标签体系:【经典】【王道风格】【真题改编】【拓展】【创新】【四门联合】,
   配额约 30% / 25% / 20% / 15% / 7% / 3%(每册至少 1 道联合题);
4. 真题改编不虚构年份题号,解析注明"改编自 408 历年真题考点";
5. 确定性:相同 --seed 生成完全相同的题库;--types 可调整各分册题量。

用法
----
    python3 gen_traversal_500.py                     # 默认 seed=2026,写入 ../题库/
    python3 gen_traversal_500.py --seed 7            # 换一批题
    python3 gen_traversal_500.py --types 90,70,50,50,50,40,40,40,30,40
"""
import argparse
import random
import string
from pathlib import Path

CN = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"


def mark(i):
    return CN[i] if i < 20 else "(%d)" % (i + 1)


# ---------------------------------------------------------------- 基础数据结构
class Node:
    __slots__ = ("label", "left", "right")

    def __init__(self, label, left=None, right=None):
        self.label = label
        self.left = left
        self.right = right


def fmt(seq):
    return " ".join(seq)


def preorder(n):
    return [n.label] + preorder(n.left) + preorder(n.right) if n else []


def inorder(n):
    return inorder(n.left) + [n.label] + inorder(n.right) if n else []


def postorder(n):
    return postorder(n.left) + postorder(n.right) + [n.label] if n else []


def levelorder(n):
    out, q = [], [n] if n else []
    while q:
        cur = q.pop(0)
        out.append(cur.label)
        if cur.left:
            q.append(cur.left)
        if cur.right:
            q.append(cur.right)
    return out


def zigzag_levelorder(n):
    """之字形(锯齿)层序:偶数层(第 1、3、… 层)从左到右,奇数层从右到左"""
    lv = levelorder_by_level(n)
    out = []
    for i, layer in enumerate(lv):
        out.extend(layer if i % 2 == 0 else list(reversed(layer)))
    return out


def levelorder_by_level(n):
    out, q = [], [n] if n else []
    while q:
        nxt, cur_labels = [], []
        for cur in q:
            cur_labels.append(cur.label)
            if cur.left:
                nxt.append(cur.left)
            if cur.right:
                nxt.append(cur.right)
        out.append(cur_labels)
        q = nxt
    return out


def height_of(n):
    return 0 if not n else 1 + max(height_of(n.left), height_of(n.right))


def count_leaves(n):
    if not n:
        return 0
    if not n.left and not n.right:
        return 1
    return count_leaves(n.left) + count_leaves(n.right)


def count_two_branch(n):
    if not n:
        return 0
    return count_two_branch(n.left) + count_two_branch(n.right) + (1 if n.left and n.right else 0)


def count_one_branch(n):
    if not n:
        return 0
    only = (n.left is None) != (n.right is None)
    return count_one_branch(n.left) + count_one_branch(n.right) + (1 if only else 0)


def is_complete(n):
    q = [n] if n else []
    seen_null = False
    while q:
        cur = q.pop(0)
        if cur is None:
            seen_null = True
            continue
        if seen_null:
            return False
        q.append(cur.left)
        q.append(cur.right)
    return True


def is_full(n):
    if not n:
        return True
    if (n.left is None) != (n.right is None):
        return False
    return is_full(n.left) and is_full(n.right)


def mirror(t):
    return Node(t.label, mirror(t.right), mirror(t.left)) if t else None


def find_single_child_node(n):
    if not n:
        return None
    if n.left and not n.right:
        return (n, n.left, True)
    if n.right and not n.left:
        return (n, n.right, False)
    return find_single_child_node(n.left) or find_single_child_node(n.right)


def mirror_at(root, target):
    """复制整树,并把 target 的唯一孩子换到另一侧(反例构造用)"""
    if not root:
        return None
    cp = Node(root.label, mirror_at(root.left, target), mirror_at(root.right, target))
    if root is target:
        if cp.left and not cp.right:
            cp.right, cp.left = cp.left, None
        elif cp.right and not cp.left:
            cp.left, cp.right = cp.right, None
    return cp


def to_paren(t):
    """二叉树 → 括号表示法:A(B(D,E(G,H)),C(,F))"""
    if not t:
        return ""
    if not t.left and not t.right:
        return t.label
    return "%s(%s,%s)" % (t.label, to_paren(t.left), to_paren(t.right))


# ---------------------------------------------------------------- 随机树生成
def random_binary_tree(n, rng):
    labels = rng.sample(string.ascii_uppercase, n)

    def build(size):
        if size == 0:
            return None
        k = rng.randrange(size)
        node = Node(None)
        node.left = build(k)
        node.right = build(size - 1 - k)
        return node

    shape = build(n)
    it = iter(labels)

    def fill(m):
        if m:
            m.label = next(it)
            fill(m.left)
            fill(m.right)

    fill(shape)
    return shape


def random_full_tree(n, rng):
    assert n % 2 == 1
    labels = rng.sample(string.ascii_uppercase, n)

    def build(size):
        if size == 1:
            return Node(None)
        left_size = rng.randrange(1, size - 1, 2)
        node = Node(None)
        node.left = build(left_size)
        node.right = build(size - 1 - left_size)
        return node

    shape = build(n)
    it = iter(labels)

    def fill(m):
        if m:
            m.label = next(it)
            fill(m.left)
            fill(m.right)

    fill(shape)
    return shape


def random_complete_tree(n, rng):
    labels = rng.sample(string.ascii_uppercase, n)
    nodes = [Node(c) for c in labels]
    for i, nd in enumerate(nodes):
        li, ri = 2 * (i + 1), 2 * (i + 1) + 1
        nd.left = nodes[li - 1] if li <= n else None
        nd.right = nodes[ri - 1] if ri <= n else None
    return nodes[0]


def build_bst(n, rng):
    """随机插入序列建 BST,值→字母按值大小排序(中序即字母升序)"""
    order = rng.sample(range(1, 99), n)
    ranked = sorted(order)
    letter = {v: chr(ord("A") + ranked.index(v)) for v in order}
    root = None
    for v in order:
        nd = Node(letter[v])
        if root is None:
            root = nd
            continue
        cur = root
        while True:
            if v < ranked[ord(cur.label) - ord("A")]:
                if cur.left:
                    cur = cur.left
                else:
                    cur.left = nd
                    break
            else:
                if cur.right:
                    cur = cur.right
                else:
                    cur.right = nd
                    break
    return root


def bst_insert_labels(root, label):
    """按字母大小(即 BST 值序)插入"""
    if root is None:
        return Node(label)
    if label < root.label:
        root.left = bst_insert_labels(root.left, label)
    else:
        root.right = bst_insert_labels(root.right, label)
    return root


def rebuild_bst_post(post):
    """由后序序列重建 BST(BST 的后序序列可唯一确定树)"""
    if not post:
        return None
    root = Node(post[-1])
    k = 0
    while k < len(post) - 1 and post[k] < post[-1]:
        k += 1
    root.left = rebuild_bst_post(post[:k])
    root.right = rebuild_bst_post(post[k:-1])
    return root


class GeneralNode:
    __slots__ = ("label", "children")

    def __init__(self, label):
        self.label = label
        self.children = []


def random_general_tree(n, rng):
    labels = rng.sample(string.ascii_uppercase, n)
    nodes = {c: GeneralNode(c) for c in labels}
    root = nodes[labels[0]]
    pool = [root]
    rest = labels[1:]
    rng.shuffle(rest)
    for c in rest:
        while True:
            parent = rng.choice(pool)
            if len(parent.children) < 3:
                break
        parent.children.append(nodes[c])
        pool.append(nodes[c])
    for nd in pool:
        rng.shuffle(nd.children)
    return root, nodes


def general_to_binary(root):
    def conv(g):
        if g is None:
            return None
        b = Node(g.label)
        if g.children:
            b.left = conv(g.children[0])
            cur = b.left
            for sib in g.children[1:]:
                cur.right = conv(sib)
                cur = cur.right
        return b

    return conv(root)


def forest_to_binary(roots):
    first = None
    prev = None
    for r in roots:
        broot = general_to_binary(r)
        if first is None:
            first = broot
        else:
            prev.right = broot
        prev = broot
    return first


def preorder_general(root):
    out = []

    def rec(nd):
        out.append(nd.label)
        for c in nd.children:
            rec(c)

    rec(root)
    return out


def postorder_general(root):
    out = []

    def rec(nd):
        for c in nd.children:
            rec(c)
        out.append(nd.label)

    rec(root)
    return out


# ---------------------------------------------------------------- ASCII 画树
def _render(rows):
    if not rows:
        return ""
    out = []
    for r in range(max(rows) + 1):
        cells = rows.get(r, {})
        if not cells:
            out.append("")
            continue
        w = max(cells) + 1
        out.append("".join(cells.get(c, " ") for c in range(w)).rstrip())
    return "\n".join(out)


def draw_binary(root):
    pos = {}
    counter = [0]

    def assign(n):
        if not n:
            return
        assign(n.left)
        pos[id(n)] = counter[0] * 4
        counter[0] += 1
        assign(n.right)

    assign(root)
    rows = {}

    def put(r, c, ch):
        rows.setdefault(r, {})[c] = ch

    def walk(n, depth):
        if not n:
            return
        x = pos[id(n)]
        put(depth * 2, x, n.label)
        if n.left:
            put(depth * 2 + 1, (x + pos[id(n.left)]) // 2, "/")
        if n.right:
            put(depth * 2 + 1, (x + pos[id(n.right)]) // 2, "\\")
        walk(n.left, depth + 1)
        walk(n.right, depth + 1)

    walk(root, 0)
    return _render(rows)


def draw_general(root, nodes):
    xs = {}
    counter = [0]

    def assign(n):
        if not n.children:
            xs[n.label] = counter[0] * 4
            counter[0] += 1
        else:
            for c in n.children:
                assign(nodes[c.label])
            xs[n.label] = (xs[n.children[0].label] + xs[n.children[-1].label]) // 2

    assign(root)
    rows = {}

    def put(r, c, ch):
        if rows.get(r, {}).get(c, " ") == " ":
            rows.setdefault(r, {})[c] = ch

    def walk(n, depth):
        x = xs[n.label]
        put(depth * 2, x, n.label)
        for c in n.children:
            cx = xs[c.label]
            if cx == x:
                put(depth * 2 + 1, x, "|")
            else:
                put(depth * 2 + 1, (cx + x) // 2, "/" if cx < x else "\\")
        for c in n.children:
            walk(nodes[c.label], depth + 1)

    walk(root, 0)
    return _render(rows)


def draw_forest(roots, nodes):
    arts = [draw_general(r, nodes) for r in roots]
    gap = "      "
    nrow = max(len(a.split("\n")) for a in arts)
    lines = []
    for i in range(nrow):
        line = gap.join((a.split("\n")[i] if i < len(a.split("\n")) else "") for a in arts)
        lines.append(line.rstrip())
    return "\n".join(lines)


# ---------------------------------------------------------------- 独立重建与校验
def rebuild_pre_in(pre, ino):
    if not pre:
        return None
    k = ino.index(pre[0])
    return Node(pre[0], rebuild_pre_in(pre[1:1 + k], ino[:k]),
                rebuild_pre_in(pre[1 + k:], ino[k + 1:]))


def rebuild_in_post(post, ino):
    if not post:
        return None
    k = ino.index(post[-1])
    return Node(post[-1], rebuild_in_post(post[:k], ino[:k]),
                rebuild_in_post(post[k:-1], ino[k + 1:]))


def rebuild_level_in(lv, ino):
    if not lv:
        return None
    k = ino.index(lv[0])
    lset, rset = set(ino[:k]), set(ino[k + 1:])
    lin = [x for x in lv[1:] if x in lset]
    rin = [x for x in lv[1:] if x in rset]
    return Node(lv[0], rebuild_level_in(lin, ino[:k]), rebuild_level_in(rin, ino[k + 1:]))


def rebuild_pre_post_full(pre, post):
    if not pre:
        return None
    if len(pre) == 1:
        return Node(pre[0])
    k = post.index(pre[1]) + 1
    return Node(pre[0], rebuild_pre_post_full(pre[1:1 + k], post[:k]),
                rebuild_pre_post_full(pre[1 + k:], post[k:-1]))


def rebuild_complete_from_pre(pre):
    """完全二叉树仅凭先序即可重建:形态由 n 唯一决定,先序次序填标号"""
    n = len(pre)
    it = iter(pre)

    def build(i):
        if i > n:
            return None
        nd = Node(next(it))
        nd.left = build(2 * i)
        nd.right = build(2 * i + 1)
        return nd

    return build(1)


def verify(rebuilt, tree):
    assert preorder(rebuilt) == preorder(tree)
    assert inorder(rebuilt) == inorder(tree)
    assert postorder(rebuilt) == postorder(tree)
    assert levelorder(rebuilt) == levelorder(tree)


def count_pre_post(pre, post):
    """与给定先序、后序都匹配的二叉树棵数(单孩子处 ×2)"""
    if not pre or len(pre) == 1:
        return 1
    k = post.index(pre[1]) + 1
    c = count_pre_post(pre[1:1 + k], post[:k]) * count_pre_post(pre[1 + k:], post[k:-1])
    if k == len(pre) - 1:
        c *= 2
    return c


def find_contra_in_post(post, ino, depth=1):
    """检查 中序+后序 的第一个矛盾点,返回 (步, 描述) 或 None(一致)"""
    root = post[-1]
    if root not in ino:
        return (depth, "后序末字符 %s 应为根,但中序 `%s` 中不存在 %s" % (root, fmt(ino), root))
    k = ino.index(root)
    if k > 0:
        a = find_contra_in_post(post[:k], ino[:k], depth + 1)
        if a:
            return a
    if k < len(ino) - 1:
        return find_contra_in_post(post[k:-1], ino[k + 1:], depth + 1)
    return None


def find_contra_pre_post(pre, post, depth=1):
    root = pre[0]
    if root != post[-1]:
        return (depth, "先序首字符 %s 应等于后序末字符(同为根),实际为 %s vs %s" % (root, root, post[-1]))
    if len(pre) == 1:
        return None
    x = pre[1]
    if x not in post[:-1]:
        return (depth + 1, "先序第二个字符 %s(应为左子树根)在后序前 %d 个字符中不存在" % (x, len(post) - 1))
    k = post.index(x) + 1
    if k > 1:
        a = find_contra_pre_post(pre[1:1 + k], post[:k], depth + 1)
        if a:
            return a
    if k < len(pre) - 1:
        return find_contra_pre_post(pre[1 + k:], post[k:-1], depth + 1)
    return None


def solve_hole_pre_in(pre, ino):
    """先序 + 含一个 '?' 的中序 ⇒ 唯一确定完整中序"""
    if not pre:
        return []
    root = pre[0]
    if root in ino:
        k = ino.index(root)
    else:
        k = ino.index("?")          # 污损处恰为根的位置
    left = solve_hole_pre_in(pre[1:1 + k], ino[:k])
    right = solve_hole_pre_in(pre[1 + k:], ino[k + 1:])
    return left + [root] + right


def simulate_inorder_stack(tree):
    """模拟中序非递归遍历:返回 (进栈序列, 出栈序列, 最大栈深, 最大栈深时栈内容)"""
    stack, pushed, popped = [], [], []
    max_depth, max_stack = 0, []
    p = tree
    while p or stack:
        if p:
            stack.append(p)
            pushed.append(p.label)
            if len(stack) > max_depth:
                max_depth, max_stack = len(stack), [x.label for x in stack]
            p = p.left
        else:
            p = stack.pop()
            popped.append(p.label)
            p = p.right
    return pushed, popped, max_depth, max_stack


# ---------------------------------------------------------------- k 叉哈夫曼
class KNode:
    __slots__ = ("w", "children")

    def __init__(self, w, children=None):
        self.w = w
        self.children = children or []


def kary_huffman(weights, k):
    """k 叉哈夫曼:自动补权 0 虚结点;返回 (根, 补虚结点数)"""
    nodes = [KNode(w) for w in weights]
    u = 0
    if k > 2:
        rem = (len(weights) - 1) % (k - 1)
        u = 0 if rem == 0 else (k - 1) - rem
        nodes += [KNode(0) for _ in range(u)]
    while len(nodes) > 1:
        nodes.sort(key=lambda nd: nd.w)
        grp = nodes[:k]
        nodes = nodes[k:] + [KNode(sum(nd.w for nd in grp), grp)]
    return nodes[0], u


def kary_wpl(root):
    total = 0

    def rec(nd, d):
        nonlocal total
        if not nd.children:
            total += nd.w * d
            return
        for c in nd.children:
            rec(c, d + 1)

    rec(root, 0)
    return total


# ---------------------------------------------------------------- 推导文案
def steps_pre_in(pre, ino):
    out = []

    def rec(pre, ino):
        if not pre:
            return
        root = pre[0]
        if len(pre) == 1:
            out.append("`%s` 为叶结点,直接挂到其双亲下。" % root)
            return
        k = ino.index(root)
        lin, rin = ino[:k], ino[k + 1:]
        if rin:
            out.append("先序首字符 **%s** 为根;中序 `%s` 中,%s 左侧 `%s`(%d 个结点)为左子树,右侧 `%s`(%d 个结点)为右子树。"
                       % (root, fmt(ino), root, fmt(lin) if lin else "∅", len(lin), fmt(rin), len(rin)))
        else:
            out.append("先序首字符 **%s** 为根;中序 `%s` 中,%s 左侧 `%s`(%d 个结点)为左子树,%s 右侧无结点 ⇒ 无右子树。"
                       % (root, fmt(ino), root, fmt(lin) if lin else "∅", len(lin), root))
        rec(pre[1:1 + k], lin)
        rec(pre[1 + k:], rin)

    rec(pre, ino)
    return out


def steps_in_post(post, ino):
    out = []

    def rec(post, ino):
        if not post:
            return
        root = post[-1]
        if len(post) == 1:
            out.append("`%s` 为叶结点,直接挂到其双亲下。" % root)
            return
        k = ino.index(root)
        lin, rin = ino[:k], ino[k + 1:]
        if rin:
            out.append("后序末字符 **%s** 为根;中序 `%s` 中,%s 左侧 `%s`(%d 个结点)为左子树,右侧 `%s`(%d 个结点)为右子树;后序中前 %d 个 `%s` 为左子树的后序,其后 `%s` 为右子树的后序。"
                       % (root, fmt(ino), root, fmt(lin) if lin else "∅", len(lin), fmt(rin), len(rin),
                          k, fmt(post[:k]), fmt(post[k:-1])))
        else:
            out.append("后序末字符 **%s** 为根;中序 `%s` 中,%s 左侧 `%s`(%d 个结点)为左子树,%s 无右子树;后序前 %d 个 `%s` 为左子树的后序。"
                       % (root, fmt(ino), root, fmt(lin) if lin else "∅", len(lin), root, k, fmt(post[:k])))
        rec(post[:k], lin)
        rec(post[k:-1], rin)

    rec(post, ino)
    return out


def steps_level_in(lv, ino):
    out = []

    def rec(lv, ino, name):
        if not lv:
            return
        root = lv[0]
        k = ino.index(root)
        lin, rin = ino[:k], ino[k + 1:]
        lset, rset = set(lin), set(rin)
        llv = [x for x in lv[1:] if x in lset]
        rlv = [x for x in lv[1:] if x in rset]
        if name is None:
            out.append("层序首个 **%s** 为根;中序 `%s` 中,%s 左侧 `%s`(%d 个结点)为左子树,右侧 `%s`(%d 个结点)为右子树。"
                       % (root, fmt(ino), root, fmt(lin) if lin else "∅", len(lin),
                          fmt(rin) if rin else "∅", len(rin)))
        else:
            out.append("%s:层序中该子树的结点按出现次序为 %s,**最先出现的 %s** 是子树根;中序 `%s` 中,%s 左侧 `%s`(%d 个)为左子树,右侧 `%s`(%d 个)为右子树。"
                       % (name, fmt(lv), root, fmt(ino), root,
                          fmt(lin) if lin else "∅", len(lin), fmt(rin) if rin else "∅", len(rin)))
        rec(llv, lin, "继续分解 %s 的左子树" % root)
        rec(rlv, rin, "继续分解 %s 的右子树" % root)

    rec(lv, ino, None)
    return out


def numbered(steps):
    return "\n".join("%s %s" % (mark(i), s) for i, s in enumerate(steps))


def steps_pre_in_brief(pre, ino):
    parts = []

    def rec(pre, ino):
        if not pre:
            return
        root = pre[0]
        if len(pre) == 1:
            parts.append("%s(叶)" % root)
            return
        k = ino.index(root)
        parts.append("%s{%s | %s}" % (root, fmt(ino[:k]) or "∅", fmt(ino[k + 1:]) or "∅"))
        rec(pre[1:1 + k], ino[:k])
        rec(pre[1 + k:], ino[k + 1:])

    rec(pre, ino)
    return " → ".join(parts)


# ---------------------------------------------------------------- 组装工具
def stars_for(n):
    return "★" if n <= 5 else ("★★" if n <= 7 else "★★★")


def header(no, tag, stars):
    return "### 第 %d 题 【%s】%s\n" % (no, tag, stars)


def bonus_q(tree, rng):
    """王道风格追问:返回 (问题句, 答案句)"""
    kind = rng.choice(["height", "leaves", "complete", "two", "one"])
    h, lf = height_of(tree), count_leaves(tree)
    if kind == "height":
        return ("并求该树的高度。", "追问——高度:%d(沿最深路径数层数,根为第 1 层)。" % h)
    if kind == "leaves":
        return ("并求该树的叶子结点数。", "追问——叶子数:%d;亦可由 n0 = n2 + 1 验证(双分支 %d 个 ⇒ 叶子 %d 个)。"
                % (lf, count_two_branch(tree), count_two_branch(tree) + 1))
    if kind == "complete":
        return ("并判断该树是否为完全二叉树。", "追问——完全二叉树判定:按层序编号后不允许\"空洞后仍有结点\",本树%s完全二叉树。"
                % ("是" if is_complete(tree) else "不是"))
    if kind == "two":
        n2 = count_two_branch(tree)
        return ("并求度为 2 的结点数。", "追问——双分支结点数:%d(由 n0 = n2 + 1 可交叉验证 n0 = %d)。" % (n2, n2 + 1))
    n1 = count_one_branch(tree)
    return ("并求度为 1 的结点数。", "追问——单分支结点数:%d。" % n1)


def render_choice(rng, ask, correct, pool, solution, provenance):
    """真题改编选择题:4 选 1;干扰项不足时回退填空式"""
    core = ask.rstrip("。")
    if core.endswith("____"):
        core = core[:-4]
    ask = core + "(  )。"
    seen, cands = {tuple(correct)}, []
    for s in pool:
        if tuple(s) not in seen:
            seen.add(tuple(s))
            cands.append(s)
    if len(cands) < 3:
        return None
    distract = rng.sample(cands, 3)
    opts = distract + [correct]
    rng.shuffle(opts)
    letters = "ABCD"
    lines = [ask + "\n"]
    for i, o in enumerate(opts):
        lines.append("%s. `%s`" % (letters[i], fmt(o)))
    ans = letters[opts.index(correct)]
    return ("\n".join(lines) + "\n\n**答案:%s**\n\n**解析**:\n\n%s\n\n故选 **%s**。\n\n> %s"
            % (ans, solution, ans, provenance))


CATALAN = {1: 1, 2: 2, 3: 5, 4: 14, 5: 42, 6: 132, 7: 429, 8: 1430, 9: 4862}


# ---------------------------------------------------------------- 题目构造器(核心)
class Bank:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.used = set()
        self.tag_count = {}

    def fresh_tree(self, builder, n):
        for _ in range(2000):
            t = builder(n, self.rng)
            key = (tuple(preorder(t)), tuple(inorder(t)), tuple(levelorder(t)))
            if key not in self.used:
                self.used.add(key)
                return t
        raise RuntimeError("生成去重失败")

    def note(self, tag):
        self.tag_count[tag] = self.tag_count.get(tag, 0) + 1


def q_pre_in_to_post(bank, n, choice=False, bonus=False):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    pre, ino, post = preorder(t), inorder(t), postorder(t)
    verify(rebuild_pre_in(pre, ino), t)
    steps = numbered(steps_pre_in(pre, ino))
    art = draw_binary(t)
    solution = ("重建(先序首为根,中序定位切分,递归):\n\n%s\n\n```text\n%s\n```\n\n"
                "后序(左-右-根):`%s`。" % (steps, art, fmt(post)))
    ask = "已知某二叉树的**先序序列**为 `%s`,**中序序列**为 `%s`,则其后序序列为____。" % (fmt(pre), fmt(ino))
    body = None
    if choice:
        pool = [ino, levelorder(t), list(reversed(post)), inorder(mirror(t)), pre]
        body = render_choice(rng, ask, post, pool, solution,
                             "改编自 408 历年真题\"由先序+中序序列确定二叉树\"考点。")
    if body is None:
        tail = ""
        if bonus:
            bq, ba = bonus_q(t, rng)
            ask = ask[:-1] + bq[:-1] + "。" if False else ask[:-2] + ";" + bq
            tail = "\n\n" + ba
        body = ("%s\n\n**答案:`%s`**%s\n\n**解析**:\n\n%s" % (ask, fmt(post), tail, solution))
    return body, stars_for(n)


def q_in_post_to_pre(bank, n, choice=False, bonus=False):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    pre, ino, post = preorder(t), inorder(t), postorder(t)
    verify(rebuild_in_post(post, ino), t)
    steps = numbered(steps_in_post(post, ino))
    art = draw_binary(t)
    solution = ("重建(后序末为根,中序定位切分,递归):\n\n%s\n\n```text\n%s\n```\n\n"
                "先序(根-左-右):`%s`。" % (steps, art, fmt(pre)))
    ask = "已知某二叉树的**中序序列**为 `%s`,**后序序列**为 `%s`,则其先序序列为____。" % (fmt(ino), fmt(post))
    body = None
    if choice:
        pool = [ino, levelorder(t), list(reversed(pre)), preorder(mirror(t)), post]
        body = render_choice(rng, ask, pre, pool, solution,
                             "改编自 408 历年真题\"由中序+后序序列确定二叉树\"考点。")
    if body is None:
        tail = ""
        if bonus:
            bq, ba = bonus_q(t, rng)
            ask = ask[:-1] + ";" + bq
            tail = "\n\n" + ba
        body = ("%s\n\n**答案:`%s`**%s\n\n**解析**:\n\n%s" % (ask, fmt(pre), tail, solution))
    return body, stars_for(n)


def q_pre_in_to_level(bank, n, choice=False, bonus=False, zigzag=False):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    pre, ino, lv = preorder(t), inorder(t), levelorder(t)
    verify(rebuild_pre_in(pre, ino), t)
    steps = numbered(steps_pre_in(pre, ino))
    art = draw_binary(t)
    if zigzag:
        zz = zigzag_levelorder(t)
        ask = ("已知某二叉树的**先序序列**为 `%s`,**中序序列**为 `%s`,"
               "则其\"之字形(锯齿形)层序\"序列(第 1 层从左到右,第 2 层从右到左,交替)为____。" % (fmt(pre), fmt(ino)))
        solution = ("%s\n\n```text\n%s\n```\n\n普通层序为 `%s`;第 1 层 `%s`(正序)、第 2 层 `%s`(逆序)、其余层交替,得之字形层序 `%s`。"
                    % (steps, art, fmt(lv), fmt(levelorder_by_level(t)[0]),
                       fmt(list(reversed(levelorder_by_level(t)[1]))) if len(levelorder_by_level(t)) > 1 else "(无)",
                       fmt(zz)))
        return ("%s\n\n**答案:`%s`**\n\n**解析**:\n\n%s" % (ask, fmt(zz), solution)), stars_for(n)
    solution = ("%s\n\n```text\n%s\n```\n\n逐层从左到右抄写:第 1 层 → 最深层:`%s`。" % (steps, art, fmt(lv)))
    ask = "已知某二叉树的**先序序列**为 `%s`,**中序序列**为 `%s`,则其层序序列为____。" % (fmt(pre), fmt(ino))
    body = None
    if choice:
        pool = [ino, postorder(t), pre, inorder(mirror(t)), levelorder(mirror(t))]
        body = render_choice(rng, ask, lv, pool, solution,
                             "改编自 408 历年真题\"遍历序列互推\"考点。")
    if body is None:
        tail = ""
        if bonus:
            bq, ba = bonus_q(t, rng)
            ask = ask[:-1] + ";" + bq
            tail = "\n\n" + ba
        body = ("%s\n\n**答案:`%s`**%s\n\n**解析**:\n\n%s" % (ask, fmt(lv), tail, solution))
    return body, stars_for(n)


def q_in_post_to_level(bank, n, choice=False, bonus=False):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    ino, post, lv = inorder(t), postorder(t), levelorder(t)
    pre = preorder(t)
    verify(rebuild_in_post(post, ino), t)
    steps = numbered(steps_in_post(post, ino))
    art = draw_binary(t)
    solution = ("%s\n\n```text\n%s\n```\n\n逐层从左到右抄写:`%s`。" % (steps, art, fmt(lv)))
    ask = "已知某二叉树的**中序序列**为 `%s`,**后序序列**为 `%s`,则其层序序列为____。" % (fmt(ino), fmt(post))
    body = None
    if choice:
        pool = [ino, pre, post, inorder(mirror(t)), levelorder(mirror(t))]
        body = render_choice(rng, ask, lv, pool, solution,
                             "改编自 408 历年真题\"遍历序列互推\"考点。")
    if body is None:
        tail = ""
        if bonus:
            bq, ba = bonus_q(t, rng)
            ask = ask[:-1] + ";" + bq
            tail = "\n\n" + ba
        body = ("%s\n\n**答案:`%s`**%s\n\n**解析**:\n\n%s" % (ask, fmt(lv), tail, solution))
    return body, stars_for(n)


def q_level_in_to_pre_post(bank, n, choice=False, bonus=False):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    lv, ino = levelorder(t), inorder(t)
    pre, post = preorder(t), postorder(t)
    verify(rebuild_level_in(lv, ino), t)
    steps = numbered(steps_level_in(lv, ino))
    art = draw_binary(t)
    solution = ("层序+中序可唯一重建:层序首个是整树根;对任一子树,其根是\"该子树结点在层序中最先出现者\"。\n\n%s\n\n```text\n%s\n```\n\n"
                "先序 `%s`;后序 `%s`。" % (steps, art, fmt(pre), fmt(post)))
    ask = ("已知某二叉树的**层序序列**为 `%s`,**中序序列**为 `%s`,则其先序与后序序列分别为____。" % (fmt(lv), fmt(ino)))
    body = None
    if choice:
        pool = [ino, lv, list(reversed(post)), preorder(mirror(t))]
        body = render_choice(rng, ask, pre, pool, solution,
                             "改编自 408 历年真题\"由层序+中序重建二叉树\"考点。")
    if body is None:
        tail = ""
        if bonus:
            bq, ba = bonus_q(t, rng)
            ask = ask[:-1] + ";" + bq
            tail = "\n\n" + ba
        body = ("%s\n\n**答案:先序 `%s`;后序 `%s`**%s\n\n**解析**:\n\n%s"
                % (ask, fmt(pre), fmt(post), tail, solution))
    return body, stars_for(n)


def q_full_pre_post(bank, n, choice=False, bonus=False):
    rng = bank.rng
    t = bank.fresh_tree(random_full_tree, n)
    pre, ino, post = preorder(t), inorder(t), postorder(t)
    assert is_full(t)
    verify(rebuild_pre_post_full(pre, post), t)

    def rec(pre, post, out):
        if not pre:
            return
        if len(pre) == 1:
            out.append("`%s` 为叶结点。" % pre[0])
            return
        k = post.index(pre[1]) + 1
        out.append("根为 **%s**(先序首=后序末);无度 1 结点 ⇒ 先序第二个 `%s` 必为**左子树**根,在后序中定位得左子树含 %d 个结点:左(先序 `%s`|后序 `%s`)、右(先序 `%s`|后序 `%s`)。"
                   % (pre[0], pre[1], k, fmt(pre[1:1 + k]), fmt(post[:k]),
                      fmt(pre[1 + k:]), fmt(post[k:-1])))
        rec(pre[1:1 + k], post[:k], out)
        rec(pre[1 + k:], post[k:-1], out)

    out = []
    rec(pre, post, out)
    art = draw_binary(t)
    solution = ("%s\n\n```text\n%s\n```\n\n中序(左-根-右):`%s`。" % (numbered(out), art, fmt(ino)))
    ask = ("已知某**每个分支结点都有左右孩子**(无度为 1 的结点)的二叉树,先序序列为 `%s`,后序序列为 `%s`,则其中序序列为____。"
           % (fmt(pre), fmt(post)))
    body = None
    if choice:
        pool = [pre, post, list(reversed(ino)), levelorder(t)]
        body = render_choice(rng, ask, ino, pool, solution,
                             "改编自 408 历年真题\"先序+后序在满树下唯一确定\"考点。")
    if body is None:
        tail = ""
        if bonus:
            bq, ba = bonus_q(t, rng)
            ask = ask[:-1] + ";" + bq
            tail = "\n\n" + ba
        body = ("%s\n\n**答案:`%s`**%s\n\n**解析**:无度 1 结点 ⇒ 先序+后序可唯一确定二叉树(见本册辨析题)。逐步切分:\n\n%s"
                % (ask, fmt(ino), tail, solution))
    return body, stars_for(n)


def q_pre_post_not_unique(bank, n):
    rng = bank.rng
    t = None
    for _ in range(500):
        cand = random_binary_tree(n, rng)
        if not is_full(cand):
            key = (tuple(preorder(cand)), tuple(postorder(cand)))
            if key not in bank.used:
                bank.used.add(key)
                t = cand
                break
    assert t is not None
    pre, post = preorder(t), postorder(t)
    node, child, is_left = find_single_child_node(t)
    assert node is not None
    other = mirror_at(t, node)
    assert preorder(other) == pre and postorder(other) == post
    assert inorder(other) != inorder(t)
    art1, art2 = draw_binary(t), draw_binary(other)
    side, other_side = ("左", "右") if is_left else ("右", "左")
    ask = ("一棵二叉树的先序序列为 `%s`,后序序列为 `%s`。仅凭这两个序列能否唯一确定这棵二叉树?若能,画出该树;若不能,举出反例。"
           % (fmt(pre), fmt(post)))
    body = ("%s\n\n**答案:不能唯一确定。**\n\n**解析**:先序与后序只能确定\"谁先谁后\",无法区分\"只有一侧孩子\"的结点把该孩子挂在左边还是右边。"
            "本题结点 **%s** 只有唯一孩子 **%s**,它作为 %s 孩子或 %s 孩子所得的两棵树,先序、后序完全相同,中序却不同:\n\n"
            "形态一(%s 为 %s 孩子):\n\n```text\n%s\n```\n\n形态二(%s 为 %s 孩子):\n\n```text\n%s\n```\n\n"
            "两树中序分别为 `%s` 与 `%s`。只有当每个分支结点都有左右孩子(无度为 1 结点)时,先序+后序才能唯一确定二叉树。"
            % (ask, node.label, child.label, side, other_side,
               child.label, side, art1, child.label, other_side, art2,
               fmt(inorder(t)), fmt(inorder(other))))
    return body, "★★"


def q_bst(bank, n, choice=False, bonus=False, post_mode=False, insert_check=False, os_flavor=False):
    rng = bank.rng
    t = build_bst(n, rng)
    pre, ino, post = preorder(t), inorder(t), postorder(t)
    key = (tuple(pre), tuple(post))
    if key in bank.used:
        return q_bst(bank, n, choice, bonus, post_mode, insert_check, os_flavor)
    bank.used.add(key)
    art = draw_binary(t)

    if post_mode:   # 拓展:仅凭后序重建 BST
        rebuilt = rebuild_bst_post(post)
        verify(rebuilt, t)
        ask = ("一棵**二叉排序树**的**后序序列**为 `%s`。仅凭这一个序列能否确定该树?若能,给出其层序序列。" % fmt(post))
        solution = ("BST 性质:左 < 根 < 右。后序末字符 **%s** 为根;后序中比它小的前缀 `%s` 全在左子树,其余 `%s` 在右子树,递归即可唯一重建。\n\n"
                    "重建完成:\n\n```text\n%s\n```\n\n层序:`%s`。"
                    % (post[-1], fmt([x for x in post[:-1] if x < post[-1]]),
                       fmt([x for x in post[:-1] if x > post[-1]]), art, fmt(levelorder(t))))
        return ("%s\n\n**答案:能唯一确定;层序为 `%s`。**\n\n**解析**:\n\n%s"
                % (ask, fmt(levelorder(t)), solution)), stars_for(n)

    if insert_check:   # 创新:乱序插入序列能否得到同一棵 BST
        perm = pre[:]
        while True:
            rng.shuffle(perm)
            if perm != pre:
                break
        root2 = None
        for c in perm:
            root2 = bst_insert_labels(root2, c)
        ok = preorder(root2) == perm and set(inorder(root2)) == set(ino)
        ask = ("向空 BST 依次插入某序列后,得到先序为 `%s` 的 BST。有同学声称:按次序 `%s` 逐个插入(结点集相同),"
               "也能得到一棵先序恰为 `%s` 的 BST。该说法对吗?" % (fmt(pre), fmt(perm), fmt(perm)))
        if ok:
            art2 = draw_binary(root2)
            body = ("%s\n\n**答案:说法正确。**\n\n**解析**:BST 的先序序列即插入序列:按 `%s` 插入,第一个 `%s` 为根,"
                    "其后每个结点沿\"小于往左、大于往右\"下行落位,得到的树先序恰为插入序列本身。\n\n```text\n%s\n```\n\n"
                    "注意:该树与原树(先序 `%s`)是**两棵不同的 BST**——同一结点集、先序不同即树不同。"
                    % (ask, fmt(perm), perm[0], art2, fmt(pre)))
        else:
            body = ("%s\n\n**答案:说法错误。**\n\n**解析**:按 `%s` 插入所得 BST 的先序为 `%s`,与 `%s` 不一致"
                    "(BST 的先序必须等于其插入序列)。要得到先序 `%s` 的 BST,必须按 `%s` 的次序插入。"
                    % (ask, fmt(perm), fmt(preorder(root2)), fmt(perm), fmt(perm), fmt(perm)))
        return body, stars_for(n)

    steps = [
        "二叉排序树性质:任一结点左子树所有结点 < 根 < 右子树所有结点 ⇒ **中序序列必为字母升序** `%s`,中序白得。" % fmt(ino),
        "有了先序+中序,按\"先序首为根、中序定位切分\"重建:%s" % steps_pre_in_brief(pre, ino),
        "补充:\"先序序列即插入序列\"——按先序把结点依次插入空 BST,得到的正是原树。",
    ]
    solution = "%s\n\n```text\n%s\n```" % (numbered(steps), art)
    ask = ("向空的二叉排序树(BST)构造插入一批互异字符后,测得其**先序序列**为 `%s`,求该 BST 的中序与后序序列。"
           % fmt(pre))
    if os_flavor:
        ask = ("某文件系统的目录索引按**二叉排序树**组织(目录名按字典序比较,对应字母大小),"
               "依次创建目录后测得该树的**先序序列**为 `%s`。求中序遍历(字典序升序)与后序序列。"
               % fmt(pre))
    body = None
    if choice:
        pool = [ino, post, pre, list(reversed(ino)), levelorder(t)]
        ask_c = "某二叉排序树(BST)的**先序序列**为 `%s`,则其后序序列为____。" % fmt(pre)
        body = render_choice(rng, ask_c, post, pool, solution,
                             "改编自 408 历年真题\"BST 性质与遍历\"考点。")
    if body is None:
        tail = ""
        if bonus:
            bq, ba = bonus_q(t, rng)
            ask = ask[:-1] + ";" + bq
            tail = "\n\n" + ba
            h = height_of(t)
            bal = all(abs(height_of(x.left) - height_of(x.right)) <= 1
                      for x in [t])
            tail += "\n\n(平衡性:该 BST 高度 %d,理想平衡下限 ⌈log₂%d⌉ = %d,%s AVL 平衡树的要求。)" \
                    % (h, n, (n).bit_length(), "满足" if h <= n.bit_length() + 1 else "不满足")
        body = ("%s\n\n**答案:中序 `%s`;后序 `%s`**%s\n\n**解析**:\n\n%s"
                % (ask, fmt(ino), fmt(post), tail, solution))
    return body, stars_for(n)


# ---------------------------------------------------------------- 创新/拓展/联合构造器
def q_partial_infer(bank, n):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    pre, ino = preorder(t), inorder(t)
    j = rng.randrange(n)
    ino_hole = list(ino)
    hole_char = ino_hole[j]
    ino_hole[j] = "?"
    solved = solve_hole_pre_in(pre, ino_hole)
    assert solved == ino
    art = draw_binary(t)
    ask = ("【部分序列推断】已知某二叉树的**先序序列**为 `%s`,**中序序列**为 `%s`(其中第 %d 个字符被污损为 `?`)。"
           "求 `?` 处的字符,并写出完整中序序列。" % (fmt(pre), fmt(ino_hole), j + 1))
    body = ("%s\n\n**答案:`?` 处为 `%s`;完整中序为 `%s`。**\n\n**解析**:先序+中序(含一个未知位)仍可唯一确定二叉树:"
            "先序首字符为根;若根在中序中出现则按其位置切分,`?` 落入某侧子段;若根不在中序中,说明 `?` 恰在根的位置,直接填入根字符。递归求解:\n\n%s\n\n```text\n%s\n```"
            % (ask, hole_char, fmt(ino), numbered(steps_pre_in(pre, ino)), art))
    return body, stars_for(n)


def q_contradiction(bank, n, mode):
    rng = bank.rng
    for _ in range(1000):
        t = random_binary_tree(n, rng)
        pre, ino, post = preorder(t), inorder(t), postorder(t)
        if mode == "in_post":
            seq, other = post[:], ino
        else:
            seq, other = post[:], pre
        i, jx = rng.sample(range(n), 2)
        seq[i], seq[jx] = seq[jx], seq[i]
        if mode == "in_post":
            contra = find_contra_in_post(seq, other)
        else:
            contra = find_contra_pre_post(pre, seq)
        if contra:
            key = (tuple(pre), tuple(seq))
            if key not in bank.used:
                bank.used.add(key)
                break
    else:
        raise RuntimeError("contradiction 构造失败")
    depth, msg = contra
    art = draw_binary(t)
    if mode == "in_post":
        ask = ("【矛盾序列判别】某题给出二叉树的中序序列为 `%s`、后序序列为 `%s`。这一对序列是否可能来自同一棵二叉树?"
               % (fmt(ino), fmt(seq)))
        body = ("%s\n\n**答案:不可能。**\n\n**解析**:按\"后序末为根、中序定位切分\"逐层检查,第 %d 步发现矛盾:%s。"
                "序列不匹配,不存在同时满足这两个序列的二叉树。"
                "(作为对照,合法序列应能一路重建出确定的树。)" % (ask, depth, msg))
    else:
        ask = ("【矛盾序列判别】某题给出二叉树的先序序列为 `%s`、后序序列为 `%s`。这一对序列是否可能来自同一棵二叉树?"
               % (fmt(pre), fmt(seq)))
        body = ("%s\n\n**答案:不可能。**\n\n**解析**:按\"先序首=后序末=根;先序第二个字符在后序中定位以切出左子树\"逐层检查,"
                "第 %d 步发现矛盾:%s。不存在同时满足这两个序列的二叉树。" % (ask, depth, msg))
    return body, "★★"


def q_level_pre_unique(bank, n):
    rng = bank.rng
    t = None
    for _ in range(500):
        cand = random_binary_tree(n, rng)
        if not is_full(cand):
            t = cand
            break
    assert t is not None
    pre, lv = preorder(t), levelorder(t)
    node, child, is_left = find_single_child_node(t)
    other = mirror_at(t, node)
    assert preorder(other) == pre and levelorder(other) == lv
    assert inorder(other) != inorder(t)
    art1, art2 = draw_binary(t), draw_binary(other)
    side, os_ = ("左", "右") if is_left else ("右", "左")
    ask = ("【可确定性辨析】已知某二叉树的**先序序列**为 `%s`,**层序序列**为 `%s`。这两个序列能否唯一确定该二叉树?"
           % (fmt(pre), fmt(lv)))
    body = ("%s\n\n**答案:不能唯一确定。**\n\n**解析**:先序与层序都\"先根后孩子\",对\"只有一个孩子\"的结点无法区分孩子挂左还是挂右。"
            "本题结点 **%s** 只有唯一孩子 **%s**,两种挂法所得两棵树的先序、层序完全相同:\n\n"
            "形态一(%s 为 %s 孩子):\n\n```text\n%s\n```\n\n形态二(%s 为 %s 孩子):\n\n```text\n%s\n```\n\n"
            "两树中序分别为 `%s` 与 `%s`。能与中序配对才能唯一重建(先序+中序、后序+中序、层序+中序均可)。"
            % (ask, node.label, child.label, child.label, side, art1, child.label, os_, art2,
               fmt(inorder(t)), fmt(inorder(other))))
    return body, "★★"


def q_paren(bank, n, direction):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    art = draw_binary(t)
    p = to_paren(t)
    if direction == "to_seq":
        ask = ("【括号表示法】某二叉树的括号表示法为 `%s`(结点(左子树,右子树),空子树不写)。求其先序与后序序列。"
               % p)
        body = ("%s\n\n**答案:先序 `%s`;后序 `%s`。**\n\n**解析**:括号表示法直接给出树形,还原如下:\n\n```text\n%s\n```\n\n"
                "先序(根-左-右):`%s`;后序(左-右-根):`%s`。"
                % (ask, fmt(preorder(t)), fmt(postorder(t)), art, fmt(preorder(t)), fmt(postorder(t))))
    else:
        ask = ("【括号表示法】已知某二叉树的先序序列为 `%s`、中序序列为 `%s`。请写出该树的括号表示法(结点(左子树,右子树),空子树不写)。"
               % (fmt(preorder(t)), fmt(inorder(t))))
        body = ("%s\n\n**答案:`%s`**\n\n**解析**:先重建二叉树:\n\n```text\n%s\n```\n\n"
                "再按\"根(左,右)\"递归写出:叶结点直接写字母,%s。"
                % (ask, p, art, "仅右孩子存在时写成 `X(,R)`" if any(
                    (x.left is None and x.right is not None) for x in iter_nodes(t)) else "各结点左右子树均不空"))
    return body, stars_for(n)


def iter_nodes(t):
    stack = [t] if t else []
    while stack:
        x = stack.pop()
        yield x
        if x.left:
            stack.append(x.left)
        if x.right:
            stack.append(x.right)


def q_delete_leaf(bank, n):
    rng = bank.rng
    for _ in range(2000):
        t = random_binary_tree(n, rng)
        found = find_single_child_node(t)
        if found is None:
            continue
        node, child, _ = found
        if child.left or child.right:
            continue
        pre, ino = preorder(t), inorder(t)
        key = (tuple(pre), tuple(ino), child.label)
        if key not in bank.used:
            bank.used.add(key)
            leaf = child
            break
    else:
        raise RuntimeError("delete_leaf 构造失败")
    ask = ("【删点推演】已知某二叉树的先序序列为 `%s`、中序序列为 `%s`。现**删除叶结点 %s**,求删除后新树的先序与中序序列。"
           % (fmt(pre), fmt(ino), leaf.label))
    new_pre = [c for c in pre if c != leaf.label]
    new_in = [c for c in ino if c != leaf.label]
    body = ("%s\n\n**答案:先序 `%s`;中序 `%s`。**\n\n**解析**:删除**叶子**不改变任何其他结点的祖先后代关系,也不改变其余结点在各序遍历中的相对次序,"
            "因此直接从两个序列中删去 `%s` 即可:%s。"
            "\n\n注意:若删除的是**分支结点**,其余结点的相对次序可能变化,必须先重建、删点、再重新遍历——这是本题的陷阱所在。"
            % (ask, fmt(new_pre), fmt(new_in), leaf.label,
               "两者顺序中其余字符的先后完全不变" ))
    return body, "★"


def q_zigzag(bank, n):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    zz = zigzag_levelorder(t)
    layers = levelorder_by_level(t)
    art = draw_binary(t)
    layer_txt = ";\n".join("第 %d 层 `%s`(%s)" % (i + 1, fmt(l), "正序" if i % 2 == 0 else "逆序")
                           for i, l in enumerate(layers))
    ask = ("【之字形层序】已知某二叉树的层序序列为 `%s`,求其\"锯齿形(之字形)层序\":第 1 层从左到右,第 2 层从右到左,交替进行。"
           % fmt(levelorder(t)))
    body = ("%s\n\n**答案:`%s`**\n\n**解析**:先按层切开:\n\n%s。\n\n奇数层(第 2、4、… 层)整层倒置后拼接,得 `%s`。\n\n```text\n%s\n```"
            % (ask, fmt(zz), layer_txt, fmt(zz), art))
    return body, stars_for(n)


def q_morris_bridge(bank, n):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    ino = inorder(t)
    bridges = sum(1 for x in iter_nodes(t) if x.left)
    target = rng.choice([x for x in iter_nodes(t)])
    pred = None
    full = ino
    if full.index(target.label) > 0:
        pred_label = full[full.index(target.label) - 1]
    else:
        pred_label = None
    art = draw_binary(t)
    ask = ("【Morris 遍历】对图示二叉树(先序 `%s`,中序 `%s`)执行 **Morris 中序遍历**:"
           "(1) 全程共建立多少座\"桥\"(前驱结点右指针的临时赋值)?"
           "(2) 结点 %s 的中序前驱是谁, Morris 遍历中该前驱的右指针会在何时指向 %s 的祖先?"
           % (fmt(preorder(t)), fmt(ino), target.label, target.label))
    body = ("%s\n\n**答案:(1) %d 座;(2) %s 的中序前驱为 %s。**\n\n"
            "**解析**:Morris 遍历对每个**有左孩子**的结点建立一座桥(其左子树最右结点 → 该结点),无左孩子的结点不建桥。"
            "本树有左孩子的结点共 %d 个,故建桥 %d 次,时间仍 O(n)、空间 O(1),算法结束时全部拆桥恢复原树。\n\n"
            "%s 的中序前驱即\"左子树最右结点\"(或线索回指),为 **%s**:\n\n```text\n%s\n```\n\n"
            "> 拓展说明:Morris 遍历本身不在 408 考纲内,但\"利用 n+1 个空链域 + 空间 O(1)\"的思想是章节正文的自然延伸,"
            "且常作为算法设计题的加分思路出现。" % (ask, bridges, target.label,
                                              pred_label if pred_label else "(无,它是中序第一个结点)",
                                              bridges, bridges, target.label,
                                              pred_label if pred_label else "无(中序起点)", art))
    return body, "★★"


def q_stack_capacity(bank, n):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    pushed, popped, depth, stack_at = simulate_inorder_stack(t)
    assert pushed == preorder(t) and popped == inorder(t)
    art = draw_binary(t)
    ask = ("【非递归栈分析】对先序为 `%s`、中序为 `%s` 的二叉树执行**中序非递归遍历**(沿左链入栈实现)。"
           "(1) 进栈序列与出栈(访问)序列各是什么?(2) 栈中同时存在的结点数最大是多少?此刻自栈底到栈顶依次是哪些结点?"
           % (fmt(pushed), fmt(popped)))
    body = ("%s\n\n**答案:(1) 进栈 `%s`,出栈 `%s`;(2) 最大 %d 个:`%s`。**\n\n"
            "**解析**:中序非递归遍历中,**进栈序列=先序、出栈(访问)序列=中序**(章节 §4.3 结论);"
            "栈深等于\"沿左链连续下行\"的最长链,即最大栈深 = 树在该路径上的高度 = %d。此刻栈内自底向上 `%s`,"
            "恰为从根一路向左的路径。\n\n```text\n%s\n```"
            % (ask, fmt(pushed), fmt(popped), depth, fmt(stack_at), depth, fmt(stack_at), art))
    return body, "★★"


def q_complete_pre_only(bank, n):
    rng = bank.rng
    t = bank.fresh_tree(random_complete_tree, n)
    pre = preorder(t)
    rebuilt = rebuild_complete_from_pre(pre)
    verify(rebuilt, t)
    art = draw_binary(t)
    ask = ("【创新】已知一棵二叉树共有 %d 个结点且为**完全二叉树**,其先序序列为 `%s`。"
           "仅凭这一个序列能否确定整棵树?若能,给出层序与后序序列。" % (n, fmt(pre)))
    body = ("%s\n\n**答案:能;层序 `%s`,后序 `%s`。**\n\n"
            "**解析**:完全二叉树的**形态**由结点数 n 唯一决定(编号 1..n 连续)。先序给出了\"按先根次序的标号\","
            "把标号按先序次序填入唯一形态,树即唯一确定:\n\n```text\n%s\n```\n\n"
            "对比:一般二叉树仅凭先序**不能**确定(形态不唯一);\"完全性\"提供了缺失的结构信息。"
            % (ask, fmt(levelorder(t)), fmt(postorder(t)), art))
    return body, "★★"


def q_count_fillin(bank, n):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    pre, post = preorder(t), postorder(t)
    c = count_pre_post(pre, post)
    full = is_full(t)
    ask = ("【计数】与先序序列 `%s`、后序序列 `%s` **同时**匹配的二叉树共有多少棵?" % (fmt(pre), fmt(post)))
    if full:
        body = ("%s\n\n**答案:仅 1 棵。**\n\n**解析**:该树每个分支结点都有左右孩子(无度为 1 的结点),先序+后序可唯一确定二叉树。"
                "计数规则:自根向下,先序第二个字符在后序中的位置切出左右两段,两段计数相乘;某结点只有一个孩子时该孩子可挂左或挂右,计数 ×2。"
                "本题每一步都不产生 ×2,故总数为 1。" % ask)
    else:
        node, child, is_left = find_single_child_node(t)
        body = ("%s\n\n**答案:%d 棵。**\n\n**解析**:计数规则:先序首=后序末=根;先序第二个字符在后序中的位置切出左右两段,两段计数**相乘**;"
                "**每当出现\"剩余结点全归一侧\"(单孩子结点,如 %s 只有孩子 %s),该孩子可挂左或挂右,计数 ×2**。逐段相乘得 %d 棵。"
                % (ask, c, node.label, child.label, c))
    return body, "★★"


def q_thread(bank, n, variant):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    ino = inorder(t)
    art = draw_binary(t)
    n_nodes = len(ino)
    target = rng.choice(list(iter_nodes(t)))
    tl = target.label
    idx = ino.index(tl)
    pred = ino[idx - 1] if idx > 0 else None
    succ = ino[idx + 1] if idx < n_nodes - 1 else None
    ask_head = "对下图所示二叉树进行**中序线索化**:\n\n```text\n%s\n```\n\n" % art
    if variant == 0:
        ask = (ask_head + "(1) 线索化后全树共有多少条线索?(2) 结点 %s 的 ltag、rtag 各为多少?" % tl)
        ltag = 1 if target.left is None else 0
        rtag = 1 if target.right is None else 0
        body = ("%s\n\n**答案:(1) %d 条;(2) ltag=%d,rtag=%d。**\n\n"
                "**解析**:n 个结点的二叉树有 n+1 个空链域,线索化后全部成为线索,共 **%d = %d+1** 条。"
                "结点 %s%s,故 ltag=%d(%s);%s,故 rtag=%d(%s)。"
                % (ask, n_nodes + 1, ltag, rtag, n_nodes + 1, n_nodes, tl,
                   "无左孩子" if ltag else "有左孩子", ltag,
                   "左孩子为线索,指向中序前驱 %s" % pred if ltag else "lchild 指向左孩子",
                   "无右孩子" if rtag else "有右孩子", rtag,
                   "右孩子为线索,指向中序后继 %s" % succ if rtag else "rchild 指向右孩子"))
    else:
        ask = (ask_head + "求中序线索化后结点 %s 的**前驱**与**后继**,并说明各自通过\"线索\"还是\"孩子指针\"获得。" % tl)
        pred_via = "线索直接读出" if target.left is None else "沿左子树一路向右找最右下结点"
        succ_via = "线索直接读出" if target.right is None else "沿右子树一路向左找最左下结点"
        body = ("%s\n\n**答案:前驱 %s(%s);后继 %s(%s)。**\n\n"
                "**解析**:中序序列为 `%s`,%s 在其中位于 %s 之间。规则:rtag=1 时后继 = rchild 线索,否则为右子树最左下;"
                "ltag=1 时前驱 = lchild 线索,否则为左子树最右下。"
                "\n\n> 改编自 408 历年真题\"中序线索二叉树找前驱/后继\"考点。"
                % (ask, pred or "(无,中序起点)", pred_via, succ or "(无,中序终点)", succ_via,
                   fmt(ino), tl,
                   "%s 与 %s" % (pred, succ) if pred and succ else
                   ("%s 之后" % pred if pred else "%s 之前" % succ)))
    return body, "★★"


def q_huffman_kary(bank, k, weights):
    rng = bank.rng
    root, u = kary_huffman(weights, k)
    wpl = kary_wpl(root)
    assert wpl == sum(nd.w for nd in iter_kary_internal(root))
    ask = ("【%d 叉哈夫曼】用 **%d 叉哈夫曼树**对权值 %s 的 %d 个叶子编码。"
           "(1) 需要补充多少个权值为 0 的虚结点?(2) 求该树的 WPL。"
           % (k, k, fmt(map(str, weights)), len(weights)))
    body = ("%s\n\n**答案:(1) 补 %d 个;(2) WPL = %d。**\n\n"
            "**解析**:k 叉哈夫曼每次合并 k 棵树,集合每减 k−1,故需 (n−1) mod (k−1) = %d ⇒ "
            "补 u = (k−1) − ((n−1) mod (k−1)) = %d 个权 0 虚结点(补在权最小的层,不产生孤立合并)。\n\n"
            "WPL 速算恒等式:**WPL = 所有分支(非叶)结点权值之和**——每合并一次,新根权值 = 被合并叶子深度和的增量。"
            "逐次合并:%s,分支权值总和 = %d。\n\n"
            "> 改编自 408 历年真题\"m 叉哈夫曼树补虚结点\"考点。"
            % (ask, u, wpl, (len(weights) - 1) % (k - 1) if k > 2 else 0, u,
               " → ".join(str(s) for s in merge_sums(weights, k, u)), wpl))
    return body, "★★"


def iter_kary_internal(root):
    stack = [root]
    while stack:
        x = stack.pop()
        if x.children:
            yield x
            stack.extend(x.children)


def merge_sums(weights, k, u):
    import heapq
    h = list(weights) + [0] * u
    heapq.heapify(h)
    sums = []
    while len(h) > 1:
        s = sum(heapq.heappop(h) for _ in range(min(k, len(h))))
        sums.append(s)
        heapq.heappush(h, s)
    return sums


def q_uf(bank, n, variant):
    rng = bank.rng
    elems = list(range(1, n + 1))
    ops = []
    dsu = list(range(n + 1))
    size = [1] * (n + 1)

    def find(x):
        while dsu[x] != x:
            x = dsu[x]
        return x

    attempts = 0
    while len({find(x) for x in elems}) > rng.randint(1, max(1, n // 3)) and attempts < n * 3:
        attempts += 1
        a, b = rng.sample(elems, 2)
        ra, rb = find(a), find(b)
        if ra == rb:
            continue
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        dsu[rb] = ra
        size[ra] += size[rb]
        ops.append((a, b))
    final_sets = {}
    for x in elems:
        final_sets.setdefault(find(x), []).append(x)
    cnt = len(final_sets)
    if variant == 0:
        ask = ("【并查集】元素 1..%d 初始各自成集合。依次执行:%s。求最终集合的个数,并写出每个集合的成员。"
               % (n, ";".join("Union(%d,%d)" % o for o in ops)))
        sets_txt = "、".join("{%s}" % ",".join(map(str, sorted(v))) for v in final_sets.values())
        body = ("%s\n\n**答案:%d 个集合:%s。**\n\n"
                "**解析**:并查集用\"双亲表示法数组\"存储;每次 Union 前先 Find 两根,**根相同则跳过(无效合并)**,"
                "不同则合并且集合数减 1。本题 %d 次 Union 全部有效(初始 %d 个集合 − %d = %d)。\n\n"
                "应用:无向图连通分量个数 = 并查集中根的个数;Kruskal 选边时两端同集合即有环。"
                % (ask, cnt, sets_txt, len(ops), n, n - len(ops), cnt))
    else:
        x = rng.choice(elems)
        root_x = find(x)
        members = sorted(final_sets[root_x])
        ask = ("【并查集】元素 1..%d 初始各自成集合。依次执行:%s。"
               "求 Find(%d) 的返回值(集合代表元),以及与 %d 同集合的元素有哪些?"
               % (n, ";".join("Union(%d,%d)" % o for o in ops), x, x))
        body = ("%s\n\n**答案:Find(%d) = 其所在集合的根;同集合元素为 {%s},共 %d 个。**\n\n"
                "**解析**:Find 沿双亲指针上溯到根。若采用**路径压缩**(Find 途中把沿途结点直接挂到根),"
                "其后再次 Find 几乎是 O(1);配合按大小/按秩合并(小树挂大树),单次操作均摊 O(α(n)),近似常数。"
                % (ask, x, ",".join(map(str, members)), len(members)))
    return body, "★★"


def q_design(bank, n, kind):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    pre, ino = preorder(t), inorder(t)
    art = draw_binary(t)
    if kind == "width":
        ask = ("【算法设计】已知二叉树的先序序列为 `%s`、中序序列为 `%s`。"
               "设计算法求该二叉树的**宽度**(各层结点数的最大值),给出思路与复杂度。" % (fmt(pre), fmt(ino)))
        layers = levelorder_by_level(t)
        w = max(len(l) for l in layers)
        body = ("%s\n\n**答案:宽度为 %d。**\n\n"
                "**思路**:层序遍历(队列),每轮先记录当前队列长度 `cnt = rear - front`(即本层结点数),更新最大值后"
                "一次性弹出本层、孩子入队;队列天然分层。\n\n"
                "**参考实现**:\n\n```c\nint Width(BiTree T) {\n"
                "    if (!T) return 0;\n"
                "    BiTree q[MaxSize]; int front = 0, rear = 0, best = 0;\n"
                "    q[rear++] = T;\n"
                "    while (front < rear) {\n"
                "        int cnt = rear - front;          /* 本层结点数 */\n"
                "        if (cnt > best) best = cnt;\n"
                "        while (cnt--) {\n"
                "            BiTree p = q[front++];\n"
                "            if (p->lchild) q[rear++] = p->lchild;\n"
                "            if (p->rchild) q[rear++] = p->rchild;\n"
                "        }\n"
                "    }\n"
                "    return best;\n}\n```\n\n"
                "**复杂度**:时间 O(n),空间 O(队列峰值) = O(n)。\n\n```text\n%s\n```\n\n"
                "各层结点数:%s ⇒ 最大 %d。"
                % (ask, w, art,
                   "、".join("第 %d 层 %d 个" % (i + 1, len(l)) for i, l in enumerate(layers)), w))
    elif kind == "swap":
        ask = ("【算法设计】已知二叉树的先序序列为 `%s`、中序序列为 `%s`。"
               "设计算法把所有结点的左右子树**互换**,并给出互换后的先序序列。" % (fmt(pre), fmt(ino)))
        swapped = mirror(t)
        body = ("%s\n\n**答案:互换后先序为 `%s`。**\n\n"
                "**思路**:递归——先交换根的两个孩子指针,再递归交换左右子树;每个结点访问一次。\n\n"
                "**参考实现**:\n\n```c\nvoid SwapLR(BiTree T) {\n"
                "    if (T) {\n"
                "        BiTree t = T->lchild; T->lchild = T->rchild; T->rchild = t;\n"
                "        SwapLR(T->lchild);\n"
                "        SwapLR(T->rchild);\n"
                "    }\n}\n```\n\n"
                "**复杂度**:时间 O(n),空间 O(h)(递归栈)。\n\n```text\n%s\n```\n\n"
                "互换后:先序 `%s`,中序 `%s`(恰为原中序的逆序——这正是\"镜像树中序反转\"的检验点)。"
                % (ask, fmt(preorder(swapped)), art, fmt(preorder(swapped)), fmt(inorder(swapped))))
    else:
        ask = ("【算法设计】已知二叉树的先序序列为 `%s`、中序序列为 `%s`。"
               "设计算法统计其中**双分支结点**(度为 2)的个数,给出思路与复杂度。" % (fmt(pre), fmt(ino)))
        n2 = count_two_branch(t)
        body = ("%s\n\n**答案:%d 个。**\n\n"
                "**思路**:递归——空树返回 0;否则返回左子树统计 + 右子树统计 + (当前结点是否双分支)。\n\n"
                "**参考实现**:\n\n```c\nint TwoBranch(BiTree T) {\n"
                "    if (!T) return 0;\n"
                "    return TwoBranch(T->lchild) + TwoBranch(T->rchild)\n"
                "           + (T->lchild && T->rchild ? 1 : 0);\n}\n```\n\n"
                "**复杂度**:时间 O(n),空间 O(h)。交叉验证:叶子 %d 个 ⇒ n2 = n0 − 1 = %d ✓。\n\n```text\n%s\n```"
                % (ask, n2, count_leaves(t), count_leaves(t) - 1, art))
    return body, "★★"


def q_os_dir(bank, n):
    rng = bank.rng
    for _ in range(500):
        g, nodes = random_general_tree(n, rng)
        key = tuple(preorder_general(g)) + tuple(postorder_general(g))
        if key not in bank.used:
            bank.used.add(key)
            break
    b = general_to_binary(g)
    pre_g, post_g = preorder_general(g), postorder_general(g)
    art_g, art_b = draw_general(g, nodes), draw_binary(b)
    desc = desc_general(g, nodes)
    ask = ("【操作系统 × 数据结构】某 UNIX 风格文件系统的目录树如下:%s"
           "系统执行 `深度优先检索` 列出全部目录(即树的**先根遍历**),回收时按**后根遍历**逐个删除子目录后再删双亲。"
           "求:(1) 检索(先根)次序;(2) 回收(后根)次序;(3) 若把该目录树用\"左孩子·右兄弟\"转成二叉树,中序遍历对应哪种次序?"
           % desc)
    body = ("%s\n\n**答案:(1) `%s`;(2) `%s`;(3) 对应树的后根次序,即 `%s`。**\n\n"
            "**解析**:目录树是典型的**有序树**:先根遍历 = 先访问目录再依次深入各子目录;后根遍历 = 先删完所有子目录再删本目录"
            "(保证删除时目录为空)。树与二叉树转换后:**树的先根 = 二叉树先序,树的后根 = 二叉树中序**——"
            "这正是操作系统文件管理与数据结构遍历的衔接点。\n\n原树:\n\n```text\n%s\n```\n\n转换后的二叉树:\n\n```text\n%s\n```"
            % (ask, fmt(pre_g), fmt(post_g), fmt(post_g), art_g, art_b))
    return body, "★★"


def q_co_addr(bank, n):
    rng = bank.rng
    t = bank.fresh_tree(random_complete_tree, n)
    lv = levelorder(t)
    unit = rng.choice([4, 8])
    base = rng.choice([0x1000, 0x2000, 4096])
    i = rng.randint(2, n)
    parent = i // 2
    addr = base + (i - 1) * unit
    paddr = base + (parent - 1) * unit
    art = draw_binary(t)
    ask = ("【计算机组成 × 数据结构】一棵 %d 个结点的完全二叉树采用**顺序存储**(按下标 1..n 连续存放,每个结点占 %d B),"
           "首结点(编号 1)存放在主存地址 %s 处。求:(1) 编号为 %d 的结点的存放地址;(2) 其双亲(编号 %d)的地址;"
           "(3) 该结点的左右孩子与它的地址差。"
           % (n, unit, hex(base), i, parent))
    body = ("%s\n\n**答案:(1) %s;(2) %s;(3) 左孩子相差 %d×%d = %d B,右孩子相差 %d×%d = %d B。**\n\n"
            "**解析**:顺序存储按编号连续存放,编号 i 的地址 = 首地址 + (i−1)×%d = %s + %d×%d = **%s**;"
            "双亲编号 ⌊i/2⌋ = %d,地址 = %s + %d×%d = **%s**;"
            "左孩子编号 2i、右孩子编号 2i+1,由编号性质换算成地址偏移即得。"
            "\"树的逻辑关系\"在存储器中表现为**等间距的线性偏移**,这正是顺序存储可随机存取的原因。\n\n```text\n%s\n```"
            % (ask, hex(addr), hex(paddr),
               i, unit, i * unit, i + 1, unit, (i + 1) * unit,
               unit, hex(base), i - 1, unit, hex(addr),
               parent, hex(base), parent - 1, unit, hex(paddr),
               art))
    return body, "★★"


def q_net_huffman(bank):
    rng = bank.rng
    import math
    n_ch = rng.randint(4, 6)
    chars = "abcdef"[:n_ch]
    weights, used = [], set()
    for _ in chars:
        while True:
            w = rng.randint(5, 60)
            if w not in used:
                used.add(w)
                weights.append(w)
                break
    total = sum(weights)
    root, _ = kary_huffman(weights, 2)
    wpl = kary_wpl(root)
    unit_bits = math.ceil(math.log2(n_ch))
    fixed_bits = total * unit_bits
    rate = (1 - wpl / fixed_bits) * 100
    depths = {}

    def rec(nd, d):
        if not nd.children:
            depths[nd.w] = d
            return
        for c in nd.children:
            rec(c, d + 1)

    rec(root, 0)
    code_txt = "、".join("%s:%d 位" % (c, depths[w]) for c, w in zip(chars, weights))
    ask = ("【计算机网络 × 数据结构】某文本由 %d 种字符构成,统计得到各字符出现次数为 %s(合计 %d 个字符)。"
           "发送端将文本编码后传输。求:(1) 若采用**定长编码**,传输全部字符共需多少比特?"
           "(2) 若采用**哈夫曼编码**(左 0 右 1),共需多少比特?(3) 哈夫曼编码相对定长编码节省了多少比例的比特?"
           % (n_ch, "、".join("%s:%d" % (c, w) for c, w in zip(chars, weights)), total))
    body = ("%s\n\n**答案:(1) %d 比特;(2) %d 比特;(3) 节省约 %.1f%%。**\n\n"
            "**解析**:定长编码每字符需 ⌈log₂%d⌉ = %d 位,总计 %d × %d = **%d** 比特;"
            "哈夫曼编码的总长 = WPL = Σ(字符次数 × 码长) = **%d** 比特;"
            "节省比例 = 1 − %d/%d ≈ **%.1f%%**。\n\n"
            "码长分配:%s——出现次数越多码长越短。哈夫曼编码是**前缀码**(任何码字都不是其他码字的前缀),"
            "因此接收端可无歧义地边收边译,这正是网络传输采用变长压缩编码的可行性依据。"
            % (ask, fixed_bits, wpl, rate,
               n_ch, unit_bits, total, unit_bits, fixed_bits,
               wpl, wpl, fixed_bits, rate, code_txt))
    return body, "★★"


def q_forest_leaves(bank, n):
    rng = bank.rng
    for _ in range(500):
        g, nodes = random_general_tree(n, rng)
        b = general_to_binary(g)
        n0_tree = sum(1 for nd in nodes.values() if not nd.children)
        n_no_left = sum(1 for x in iter_nodes(b) if x.left is None)
        assert n0_tree == n_no_left
        key = tuple(preorder_general(g))
        if key not in bank.used and n0_tree >= 1:
            bank.used.add(key)
            break
    art = draw_general(g, nodes)
    desc = desc_general(g, nodes)
    ask = ("【真题改编】某树:%s将其转换为对应二叉树(左孩子·右兄弟)后,二叉树中**左指针为空**的结点有多少个?它与原树的叶子结点数有何关系?"
           % desc)
    n0_tree = sum(1 for nd in nodes.values() if not nd.children)
    body = ("%s\n\n**答案:%d 个,恰等于原树的叶子结点数。**\n\n"
            "**解析**:转换规则\"左孩子=第一个孩子,右孩子=右邻兄弟\"。二叉树中某结点左指针为空 ⇔ 它在原树中**没有第一个孩子** ⇔ 它是原树的叶子。"
            "故\"左指针为空的结点数 = 原树叶结点数 = %d\"(注意:不是二叉树的叶子数——右链上的结点虽无孩子身份,却可能挂着兄弟)。\n\n```text\n%s\n```\n\n"
            "> 改编自 408 历年真题\"树/森林与二叉树转换后的结点对应\"考点。" % (ask, n0_tree, n0_tree, art))
    return body, "★★"


def q_cs_storage(bank, n):
    rng = bank.rng
    g, nodes = random_general_tree(n, rng)
    ask = ("【拓展】含 %d 个结点的树采用**孩子兄弟表示法**(每个结点两个指针:第一个孩子、右邻兄弟)存储。"
           "该存储结构中共有多少个空指针?采用**双亲表示法**时,找指定结点的所有孩子需要什么代价?" % n)
    body = ("%s\n\n**答案:空指针 %d 个;找孩子需扫描整个数组,O(n)。**\n\n"
            "**解析**:孩子兄弟表示共 2n 个指针域;树有 n−1 条边,每条边恰占用一个非空指针(双亲→孩子,或兄弟链),"
            "故非空指针 n−1 个,空指针 2n−(n−1) = **n+1** 个——与同规模二叉链表的空链域数一致,"
            "因为孩子兄弟表示本质上就是\"树的二叉链表\"。双亲表示法中孩子无反链,找孩子只能扫全表比较 parent 域,O(n)。"
            % (ask, n + 1))
    return body, "★"


def q_inverse_convert(bank, n):
    rng = bank.rng
    for _ in range(500):
        g, nodes = random_general_tree(n, rng)
        b = general_to_binary(g)
        pre_b, in_b = preorder(b), inorder(b)
        key = tuple(pre_b) + tuple(in_b)
        if key not in bank.used:
            bank.used.add(key)
            break
    ask = ("【创新·逆向】已知某二叉树由一棵**树**转换而来(左孩子·右兄弟),其先序序列为 `%s`、中序序列为 `%s`。"
           "请还原**原树**,写出每个结点的孩子列表(从左到右)。" % (fmt(pre_b), fmt(in_b)))
    rec_g = binary_to_general(b)
    art_b = draw_binary(b)
    art_g = draw_general(rec_g, {nd.label: nd for nd in walk_general(rec_g)})
    body = ("%s\n\n**答案:%s**\n\n"
            "**解析**:先由先序+中序唯一重建二叉树:\n\n```text\n%s\n```\n\n"
            "再做逆变换:二叉树根的**右链**上若还有结点,说明源是森林;本题右链只有根自己,故源是单棵树。"
            "对每个结点:其**左孩子**及左孩子的**右链**依次还原为它的孩子们(从左到右),得原树:\n\n```text\n%s\n```"
            % (ask, desc_general(rec_g, {nd.label: nd for nd in walk_general(rec_g)}), art_b, art_g))
    return body, "★★★"


def walk_general(root):
    out = []
    stack = [root]
    while stack:
        x = stack.pop()
        out.append(x)
        for c in reversed(x.children):
            stack.append(c)
    return out


def binary_to_general(b):
    """二叉树 → 树(左孩子右兄弟的逆变换);要求根无右孩子,否则为森林(此处取第一棵树)"""
    if b is None:
        return None
    g = GeneralNode(b.label)
    cur = b.left
    while cur:
        g.children.append(binary_to_general_first(cur))
        cur = cur.right
    return g


def binary_to_general_first(b):
    """把二叉树结点(作为某树的根)还原:其右链属于兄弟,不属于它;只取它自己与左子树"""
    g = GeneralNode(b.label)
    cur = b.left
    while cur:
        g.children.append(binary_to_general_first(cur))
        cur = cur.right
    return g


def desc_general(root, nodes=None):
    parts = ["根为 **%s**" % root.label]
    stack = [root]
    while stack:
        nd = stack.pop()
        if nd.children:
            parts.append("%s 的孩子从左到右为 %s" % (nd.label, "、".join(c.label for c in nd.children)))
        for c in reversed(nd.children):
            stack.append(c)
    return ";" .join(parts) + "。"


# ---------------------------------------------------------------- 分册组装
DEFAULT_TYPES = [90, 70, 50, 50, 50, 40, 40, 40, 30, 40]

TITLES = [
    ("01-遍历推导-{r}-先序中序推后序.md", "先序+中序 ⇒ 后序"),
    ("02-遍历推导-{r}-中序后序推先序.md", "中序+后序 ⇒ 先序"),
    ("03-遍历推导-{r}-前序中序推层序.md", "先序+中序 ⇒ 层序"),
    ("04-遍历推导-{r}-中序后序推层序.md", "中序+后序 ⇒ 层序"),
    ("05-遍历推导-{r}-层序中序推先序后序.md", "层序+中序 ⇒ 先序+后序"),
    ("06-遍历推导-{r}-完全二叉树三序推导.md", "完全二叉树:层序 ⇒ 先序+后序"),
    ("07-遍历推导-{r}-先序后序唯一性辨析.md", "先序+后序:唯一确定与反例"),
    ("08-遍历推导-{r}-二叉搜索树序列推导.md", "二叉排序树:序列推导"),
    ("09-遍历推导-{r}-性质与计数专项.md", "性质、计数与判定条件"),
    ("10-遍历推导-{r}-树森林与二叉树转换.md", "树/森林 ⇒ 二叉树转换推导"),
]

SYLLABUS = [
    "树与二叉树 · 二叉树的定义与性质(遍历序列重建)",
    "树与二叉树 · 二叉树的遍历(序列重建)",
    "树与二叉树 · 二叉树的遍历(层序)",
    "树与二叉树 · 二叉树的遍历(层序)",
    "树与二叉树 · 二叉树的遍历(层序+重建)",
    "树与二叉树 · 完全二叉树性质与编号",
    "树与二叉树 · 遍历序列确定二叉树(唯一性)",
    "树与二叉树 · 树的应用(二叉排序树,衔接查找章节)",
    "树与二叉树 · 性质综合、哈夫曼、线索、并查集",
    "树与二叉树 · 树与森林(转换、遍历、存储)",
]


def tag_plan(c, rng):
    """按配额生成标签序列:经典30% 王道25% 真题20% 拓展15% 创新7% 联合≥1"""
    joint = max(1, int(c * 0.03 + 0.5))
    innov = max(1, int(c * 0.07 + 0.5))
    ext = int(c * 0.15 + 0.5)
    zt = int(c * 0.20 + 0.5)
    wd = int(c * 0.25 + 0.5)
    jd = c - (joint + innov + ext + zt + wd)
    tags = (["经典"] * jd + ["王道风格"] * wd + ["真题改编"] * zt +
            ["拓展"] * ext + ["创新"] * innov + ["四门联合"] * joint)
    assert len(tags) == c, (len(tags), c)
    rng.shuffle(tags)
    return tags


def main():
    ap = argparse.ArgumentParser(description="生成遍历推导题库")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--outdir", default=str(Path(__file__).resolve().parent.parent / "题库"))
    ap.add_argument("--types", default=",".join(map(str, DEFAULT_TYPES)))
    ap.add_argument("--name", default="遍历推导500题")
    args = ap.parse_args()
    global _GLOBAL_RNG
    _GLOBAL_RNG = random.Random(args.seed ^ 0x5A5A)
    counts = [int(x) for x in args.types.split(",")]
    assert len(counts) == 10
    bank = Bank(args.seed)
    rng = bank.rng
    files = [[] for _ in range(10)]

    def emit(fi, tag, body_stars):
        body, stars = body_stars
        bank.note(tag)
        files[fi].append((tag, stars, body))

    # ---- 分册 1~5:双序列互推(标签混合) ----
    core = {
        0: lambda c, b, t: q_pre_in_to_post(bank, c, choice=(t == "真题改编"), bonus=(t == "王道风格")),
        1: lambda c, b, t: q_in_post_to_pre(bank, c, choice=(t == "真题改编"), bonus=(t == "王道风格")),
        2: lambda c, b, t: q_pre_in_to_level(bank, c, choice=(t == "真题改编"), bonus=(t == "王道风格"),
                                             zigzag=(t == "拓展" and b % 2 == 0)),
        3: lambda c, b, t: q_in_post_to_level(bank, c, choice=(t == "真题改编"), bonus=(t == "王道风格")),
        4: lambda c, b, t: q_level_in_to_pre_post(bank, c, choice=(t == "真题改编"), bonus=(t == "王道风格")),
    }
    ext_pool = {
        0: [lambda: q_stack_capacity(bank, rng.randint(5, 8)), lambda: q_paren(bank, rng.randint(4, 7), "to_seq")],
        1: [lambda: q_paren(bank, rng.randint(4, 7), "to_seq"), lambda: q_morris_bridge(bank, rng.randint(5, 8))],
        2: [lambda: q_zigzag(bank, rng.randint(5, 8)), lambda: q_paren(bank, rng.randint(4, 7), "from_seq")],
        3: [lambda: q_zigzag(bank, rng.randint(5, 8)), lambda: q_stack_capacity(bank, rng.randint(5, 8))],
        4: [lambda: q_morris_bridge(bank, rng.randint(5, 8)), lambda: q_zigzag(bank, rng.randint(5, 8))],
    }
    innov_pool = {
        0: [lambda: q_partial_infer(bank, rng.randint(4, 7)), lambda: q_delete_leaf(bank, rng.randint(5, 8))],
        1: [lambda: q_contradiction(bank, rng.randint(4, 7), "in_post"), lambda: q_delete_leaf(bank, rng.randint(5, 8))],
        2: [lambda: q_paren(bank, rng.randint(4, 7), "from_seq"), lambda: q_partial_infer(bank, rng.randint(4, 7))],
        3: [lambda: q_contradiction(bank, rng.randint(4, 7), "in_post"), lambda: q_paren(bank, rng.randint(4, 7), "from_seq")],
        4: [lambda: q_level_pre_unique(bank, rng.randint(4, 7)), lambda: q_partial_infer(bank, rng.randint(4, 7))],
    }
    for fi in range(5):
        tags = tag_plan(counts[fi], rng)
        ext_i = innov_i = 0
        for b_i, tag in enumerate(tags):
            n = rng.randint(3, 9)
            if tag in ("经典", "王道风格", "真题改编"):
                emit(fi, tag, core[fi](n, b_i, tag))
            elif tag == "拓展":
                emit(fi, tag, ext_pool[fi][ext_i % len(ext_pool[fi])]())
                ext_i += 1
            elif tag == "创新":
                emit(fi, tag, innov_pool[fi][innov_i % len(innov_pool[fi])]())
                innov_i += 1
            else:  # 四门联合
                emit(fi, tag, q_os_dir(bank, rng.randint(4, 7)))

    # ---- 分册 6:完全二叉树 ----
    tags = tag_plan(counts[5], rng)
    for b_i, tag in enumerate(tags):
        n = rng.randint(5, 15)
        if tag == "真题改编":
            emit(5, tag, q_complete(n, choice=True))
        elif tag == "王道风格":
            emit(5, tag, q_complete(n, bonus=True))
        elif tag == "拓展":
            emit(5, tag, q_complete(n, choice=False, bonus=True) if b_i % 2 else q_zigzag_c(bank, n))
        elif tag == "创新":
            emit(5, tag, q_complete_pre_only(bank, n))
        elif tag == "四门联合":
            emit(5, tag, q_co_addr(bank, rng.randint(6, 14)))
        else:
            emit(5, tag, q_complete(n))

    # ---- 分册 7:先序+后序 ----
    tags = tag_plan(counts[6], rng)
    for b_i, tag in enumerate(tags):
        n = rng.choice([3, 5, 7, 9]) if tag != "创新" else rng.randint(4, 8)
        if tag in ("经典", "王道风格"):
            emit(6, tag, q_full_pre_post(bank, n, bonus=(tag == "王道风格")))
        elif tag == "真题改编":
            emit(6, tag, q_full_pre_post(bank, n, choice=True))
        elif tag == "拓展":
            emit(6, tag, q_count_fillin(bank, rng.randint(3, 7)) if b_i % 2 == 0
                 else q_pre_post_not_unique(bank, rng.randint(3, 8)))
        elif tag == "创新":
            emit(6, tag, q_contradiction_pre_post(bank, n))
        elif tag == "四门联合":
            emit(6, tag, q_os_tree_pre_post(bank, rng.randint(4, 7)))
        else:
            emit(6, tag, q_design_count_pre_post(bank, rng.randint(4, 7)))

    # ---- 分册 8:BST ----
    tags = tag_plan(counts[7], rng)
    for b_i, tag in enumerate(tags):
        n = rng.randint(6, 12)
        if tag == "真题改编":
            emit(7, tag, q_bst(bank, n, choice=True))
        elif tag == "王道风格":
            emit(7, tag, q_bst(bank, n, bonus=True))
        elif tag == "拓展":
            emit(7, tag, q_bst(bank, n, post_mode=True))
        elif tag == "创新":
            emit(7, tag, q_bst(bank, n, insert_check=True))
        elif tag == "四门联合":
            emit(7, tag, q_bst(bank, n, os_flavor=True))
        else:
            emit(7, tag, q_bst(bank, n))

    # ---- 分册 9:性质与计数(标签随题型对齐) ----
    c9 = counts[8]
    plan9 = []
    plan9 += [("catalan", None)] * max(4, c9 // 6)
    plan9 += [("numbering", "真题改编")] * max(4, c9 // 6)
    plan9 += [("thread", "真题改编")] * max(3, c9 // 8)
    plan9 += [("huffman_k", "真题改编")] * max(2, c9 // 12)
    plan9 += [("uf", "真题改编")] * max(2, c9 // 12)
    plan9 += [("stack", "拓展")] * max(2, c9 // 12)
    plan9 += [("degree", "经典")] * max(3, c9 // 9)
    plan9 += [("joint", "四门联合")] * max(1, int(c9 * 0.03 + 0.5))
    plain9 = c9 - len(plan9)
    if plain9 > 0:
        plan9 += [("plain", "经典")] * plain9
    elif plain9 < 0:
        plan9 = plan9[:c9]
    cat_i = num_i = thr_i = uf_i = jnt_i = 0
    for kind, tag in plan9:
        if kind == "catalan":
            variants = [("经典", 0), ("真题改编", 1), ("真题改编", 2), ("创新", 1), ("经典", 0), ("王道风格", 0)]
            t, v = variants[cat_i % len(variants)]
            cat_i += 1
            emit(8, t, q_catalan_v(rng.randint(4, 8), v))
        elif kind == "count":
            emit(8, tag, q_count_fillin(bank, rng.randint(3, 7)))
        elif kind == "numbering":
            emit(8, tag, q_numbering_v(bank, rng.randint(500, 1000), num_i % 2))
            num_i += 1
        elif kind == "degree":
            while True:
                n1 = rng.randint(0, 3)
                n2 = rng.randint(1, 12)
                nt = 2 * n2 + n1 + 1
                if 6 <= nt <= 30:
                    break
            emit(8, tag, q_degree_v(nt, n1))
        elif kind == "thread":
            emit(8, tag, q_thread(bank, rng.randint(5, 8), thr_i % 2))
            thr_i += 1
        elif kind == "huffman_k":
            k = rng.choice([3, 3, 4])
            ws = rng.sample(range(2, 40), rng.randint(4, 8))
            emit(8, tag, q_huffman_kary(bank, k, ws))
        elif kind == "uf":
            emit(8, tag, q_uf(bank, rng.randint(6, 10), uf_i % 2))
            uf_i += 1
        elif kind == "stack":
            emit(8, tag, q_stack_capacity(bank, rng.randint(5, 8)))
        elif kind == "joint":
            emit(8, tag, q_net_huffman(bank) if jnt_i % 2 == 0 else q_co_addr(bank, rng.randint(6, 14)))
            jnt_i += 1
        else:
            emit(8, tag, q_plain_count(bank, rng.randint(6, 30)))

    # ---- 分册 10:树/森林转换 ----
    tags = tag_plan(counts[9], rng)
    n_forest = max(2, counts[9] // 4)
    fi_idx = 0
    for b_i, tag in enumerate(tags):
        if tag == "真题改编" and fi_idx < n_forest:
            emit(9, tag, q_forest_convert_choice(bank, [rng.randint(2, 4) for _ in range(rng.choice([2, 3]))]))
            fi_idx += 1
        elif tag == "四门联合":
            emit(9, tag, q_os_dir(bank, rng.randint(4, 7)))
        elif tag == "拓展":
            emit(9, tag, q_cs_storage(bank, rng.randint(4, 8)) if b_i % 2 == 0
                 else q_forest_leaves(bank, rng.randint(4, 7)))
        elif tag == "创新":
            emit(9, tag, q_inverse_convert(bank, rng.randint(4, 7)))
        else:
            emit(9, tag, q_tree_convert(bank, rng.randint(4, 8), choice=(tag == "真题改编"),
                                        bonus=(tag == "王道风格")))

    # ---- 写文件 ----
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    no = 1
    index_rows = []
    for fi in range(10):
        fname, topic = TITLES[fi]
        lo, hi = no, no + len(files[fi]) - 1
        fname = fname.format(r="第%03d-%03d题" % (lo, hi))
        chunks = [
            "# 03-树与二叉树 · %s(%s)\n" % (args.name, topic),
            "> 题号第 %d~%d 题,共 %d 道。答案、逐步推导与 ASCII 树形图附于每题下方。" % (lo, hi, len(files[fi])),
            "> 标签说明:【经典】基础题型;【王道风格】王道习题风格(常带追问);【真题改编】改编自 408 历年真题考点(不虚构年份题号);【拓展】考纲外自然延伸;【创新】新题型;【四门联合】数据结构×计组/计网/操作系统的跨科题。",
            "> 由 `tools/gen_traversal_500.py`(seed=%d)生成;换 seed 可重新生成一整批。" % args.seed,
            "",
            "---",
            "",
        ]
        for tag, stars, body in files[fi]:
            chunks.append(header(no, tag, stars))
            chunks.append(body)
            chunks.append("")
            chunks.append("---")
            chunks.append("")
            no += 1
        (outdir / fname).write_text("\n".join(chunks), encoding="utf-8")
        index_rows.append((fname, lo, hi, len(files[fi]), topic))

    total = no - 1
    rows = "\n".join("| [%s](%s) | 第 %03d~%03d 题 | %d | %s |" % (f, f, lo, hi, n, t)
                    for (f, lo, hi, n, t) in index_rows)
    tag_rows = "\n".join("| 【%s】 | %d |" % (t, c) for t, c in sorted(bank.tag_count.items(),
                                                                      key=lambda kv: -kv[1]))
    readme = """# 03-树与二叉树 · 题库({name})

> 「树与二叉树」章节配套习题库,当前批次:**{name} 共 {total} 道**(程序生成,全部答案经"重建反推"双向校验)。
> 每题下方直接附**答案、逐步推导与 ASCII 树形图**;先自己手推,再对照解析。

## 分册目录

| 分册 | 题号 | 题数 | 题型 |
|---|---|---|---|
{rows}

## 考纲符合性(2028 考纲 · 数据结构「树与二叉树」)

| 分册 | 对应考纲考点 |
|---|---|
{syll_rows}

> 标注【拓展】的题目(Morris 遍历、之字形层序、k 叉哈夫曼等)是考纲内知识点的自然延伸(其中 m 叉哈夫曼补虚结点等真题直接考过),不影响考纲符合性;正式冲刺请以考纲内题型为主。

## 来源标签统计

| 标签 | 题数 |
|---|---|
{tag_rows}

- 【经典】基础必会题型;【王道风格】仿王道习题(常带追问);【真题改编】改编自 408 历年真题考点,数据全部重构、不虚构年份题号;
- 【拓展】考纲外延伸;【创新】新题型;【四门联合】数据结构 × 计组 / 计网 / 操作系统的跨科综合题。

## 刷题路线建议

1. **第 1~160 题(双序列互推)**:基本功,先在草稿上画树再写答案,目标 90% 正确率;
2. **第 161~310 题(引入层序)**:重建不变、抄写次序变化,重点防"层序=逐层"与"先序=根左右"混淆;
3. **第 311~350 题(完全二叉树)**:用编号性质(2i / 2i+1 / ⌊i/2⌋)直接推导,"编号法"比"画树法"更快;
4. **第 351~390 题(先序+后序)**:核心是辨析——**无度为 1 的结点才唯一**,一般情形会举例反驳;
5. **第 391~430 题(BST)**:两个秒杀结论——BST 中序必递增;先序序列即插入序列;
6. **第 431~460 题(计数与判定)**:卡特兰数 C(2n,n)/(n+1);先序+后序匹配数在"单孩子处 ×2";
7. **第 461~500 题(树/森林转换)**:口诀"左孩子、右兄弟",树后根=二叉树中序,森林根的右链=其余各树。

错题建议按章节 README「十一、易错点总结」的条目归类。

## 生成与拓展

- 生成器:`../tools/gen_traversal_500.py`(纯 Python 标准库,无第三方依赖);
- 重新生成一批全新题目:`python3 tools/gen_traversal_500.py --seed 7`;
- 调整各分册题量:`python3 tools/gen_traversal_500.py --types 90,70,50,50,50,40,40,40,30,40`;
- 相同 `--seed` 总是生成完全相同的题目,便于复现与 diff。
""".format(name=args.name, total=total, rows=rows,
           syll_rows="\n".join("| 分册 %d | %s |" % (i + 1, s) for i, s in enumerate(SYLLABUS)),
           tag_rows=tag_rows)
    (outdir / "README.md").write_text(readme, encoding="utf-8")
    print("生成完成:共 %d 题,输出到 %s" % (total, outdir))
    print("标签统计:", dict(sorted(bank.tag_count.items(), key=lambda kv: -kv[1])))


# ---- 分册 6/9 的辅助构造器 ----
def q_complete(n, choice=False, bonus=False):
    """适配包装:完全二叉树题(无 Bank 去重,由调用方保证 n 随机)"""
    rng = _GLOBAL_RNG
    labels = rng.sample(string.ascii_uppercase, n)
    nodes = [Node(c) for c in labels]
    for i, nd in enumerate(nodes):
        li, ri = 2 * (i + 1), 2 * (i + 1) + 1
        nd.left = nodes[li - 1] if li <= n else None
        nd.right = nodes[ri - 1] if ri <= n else None
    t = nodes[0]
    lv, pre, post = levelorder(t), preorder(t), postorder(t)
    idx_pre, idx_post = [], []

    def rec(i, which):
        if i > n:
            return
        if which == "pre":
            idx_pre.append(i)
            rec(2 * i, which)
            rec(2 * i + 1, which)
        else:
            rec(2 * i, which)
            rec(2 * i + 1, which)
            idx_post.append(i)

    rec(1, "pre")
    rec(1, "post")
    assert [lv[i - 1] for i in idx_pre] == pre
    assert [lv[i - 1] for i in idx_post] == post
    steps = [
        "完全二叉树按层序编号 1..%d:结点 i 的左孩子为 2i、右孩子为 2i+1(若 ≤ n),双亲为 ⌊i/2⌋;层序序列就是编号 1..n 的标签。" % n,
        "先序按 `1 → 2i → 2i+1` 递归访问,编号次序 `%s`,对应标签 `%s`。" % (fmt(map(str, idx_pre)), fmt(pre)),
        "后序先左、再右、最后根,编号次序 `%s`,对应标签 `%s`。" % (fmt(map(str, idx_post)), fmt(post)),
    ]
    art = draw_binary(t)
    solution = "%s\n\n```text\n%s\n```" % (numbered(steps), art)
    ask = ("已知一棵**完全二叉树**共有 %d 个结点,层序序列(自上而下、自左而右)为 `%s`,求其先序与后序序列。" % (n, fmt(lv)))
    body = None
    if choice:
        pool = [lv, inorder(t), list(reversed(post)), levelorder(mirror(t))]
        body = render_choice(rng, ask, pre, pool, solution,
                             "改编自 408 历年真题\"完全二叉树编号性质\"考点。")
    if body is None:
        tail = ""
        if bonus:
            bq, ba = bonus_q(t, rng)
            ask = ask[:-1] + ";" + bq
            tail = "\n\n" + ba
        body = ("%s\n\n**答案:先序 `%s`;后序 `%s`**%s\n\n**解析**:\n\n%s"
                % (ask, fmt(pre), fmt(post), tail, solution))
    return body, stars_for(n)


def q_zigzag_c(bank, n):
    return q_zigzag(bank, n)


def q_catalan_v(n, variant):
    c = CATALAN[n]
    if variant == 0:
        ask = "含 %d 个结点的**不同形态**的二叉树共有多少棵?" % n
        body = ("%s\n\n**答案:%d 棵。**\n\n"
                "**解析**:n 个结点的二叉树形态数是卡特兰数 Cₙ = C(2n, n)/(n+1)。"
                "本题 C(%d, %d)/(%d+1) = **%d**。递推理解:固定根后左子树取 i 个结点(0 ≤ i ≤ n−1)、"
                "右子树 n−1−i 个,总数 Σ Cᵢ·Cₙ₋₁₋ᵢ,正是卡特兰递推。" % (ask, c, 2 * n, n, n, c))
    elif variant == 1:
        ask = ("已知某二叉树的**先序序列**恰为 `%s`。满足该先序序列的二叉树共有多少棵(即中序序列有多少种可能)?"
               % fmt(string.ascii_uppercase[:n]))
        body = ("%s\n\n**答案:%d 种。**\n\n"
                "**解析**:先序固定时,每种二叉树形态(共 Cₙ 种)按先序次序填入这 %d 个标号,得到的中序互不相同"
                "(否则先序+中序唯一确定二叉树,与形态不同矛盾),故可能的中序共 **%d** 种,即 C(%d, %d)/(%d+1)。"
                "\n\n> 改编自 408 历年真题\"先序序列固定的二叉树计数\"考点。"
                % (ask, c, n, c, 2 * n, n, n))
    else:
        ask = ("某非空二叉树的中序遍历借助栈完成:进栈次序固定为 `%s`(即先序次序)。可能的出栈(访问)序列共有多少种?"
               % fmt(string.ascii_uppercase[:n]))
        body = ("%s\n\n**答案:%d 种。**\n\n"
                "**解析**:\"进栈序列固定,求合法出栈序列数\"是经典栈混洗计数 = 卡特兰数 C(2n,n)/(n+1) = **%d**;"
                "而中序非递归遍历中\"进栈=先序、出栈=中序\",且每个栈混洗唯一对应一棵确定形态的二叉树,两者一一对应。"
                % (ask, c, c))
    return body, "★★"


def q_numbering_v(bank, n, kind):
    rng = bank.rng
    h = n.bit_length()
    leaves = n - (n // 2)
    n1 = 0 if n % 2 == 1 else 1
    if kind == 0:
        ask = ("一棵完全二叉树共有 %d 个结点,求其**高度**与**叶子结点数**。" % n)
        body = ("%s\n\n**答案:高度 %d;叶子 %d 个。**\n\n"
                "**解析**:高度 = ⌊log₂n⌋ + 1 = **%d**(因 2^%d ≤ %d < 2^%d)。"
                "叶子:编号 > ⌊n/2⌋ = %d 的结点全是叶子,共 %d − %d = **%d** 个;"
                "亦可用 n0 = n2 + 1、n 为%s ⇒ n1 = %d 交叉验证。"
                "\n\n> 改编自 408 历年真题\"完全二叉树结点计算\"考点。"
                % (ask, h, leaves, h, h - 1, n, h, n // 2, n, n // 2, leaves,
                   "奇数" if n % 2 == 1 else "偶数", n1))
    else:
        i = rng.randint(2, n - 1)
        parent = i // 2
        has_left = 2 * i <= n
        has_right = 2 * i + 1 <= n
        ask = ("一棵完全二叉树共有 %d 个结点。编号为 %d 的结点:(1) 双亲编号?(2) 是否有左/右孩子?(3) 是否叶子?"
               % (n, i))
        body = ("%s\n\n**答案:双亲编号 %d;左孩子:%s;右孩子:%s;%s叶子。**\n\n"
                "**解析**:双亲 = ⌊i/2⌋ = **%d**;左孩子编号 2i = %d,%s n;右孩子编号 2i+1 = %d,%s n;"
                "编号 > ⌊n/2⌋ = %d 的结点全为叶子。"
                "\n\n> 改编自 408 历年真题\"完全二叉树编号性质\"考点。"
                % (ask, parent,
                   "有(2i=%d ≤ n)" % (2 * i) if has_left else "无(2i=%d > n)" % (2 * i),
                   "有(2i+1=%d ≤ n)" % (2 * i + 1) if has_right else "无(2i+1=%d > n)" % (2 * i + 1),
                   "是" if not has_left else "不是",
                   parent, 2 * i, "≤" if has_left else ">",
                   2 * i + 1, "≤" if has_right else ">", n // 2))
    return body, "★★"


def q_degree_v(n_total, n1):
    n0 = (n_total - n1 + 1) // 2
    n2 = n0 - 1
    assert n0 + n1 + n2 == n_total and n0 >= 1
    ask = ("某二叉树共有 %d 个结点,其中有 %d 个度为 1 的结点。求叶子结点数与度为 2 的结点数。" % (n_total, n1))
    body = ("%s\n\n**答案:叶子 n0 = %d 个;度 2 结点 n2 = %d 个。**\n\n"
            "**解析**:由 n = n0 + n1 + n2 与 n0 = n2 + 1 联立:n0 = (n − n1 + 1)/2 = (%d − %d + 1)/2 = **%d**,"
            "n2 = n0 − 1 = **%d**。核对:%d + %d + %d = %d ✓。"
            % (ask, n0, n2, n_total, n1, n0, n2, n0, n1, n2, n_total))
    return body, "★"


def q_plain_count(bank, n_total):
    rng = bank.rng
    n2 = rng.randint(1, n_total - 1)
    n0 = n2 + 1
    n1 = n_total - n0 - n2
    if n1 < 0:
        n1 = 0
        n2 = (n_total - 1) // 2
        n0 = n2 + 1
    ask = ("某二叉树共有 %d 个结点,其中有 %d 个度为 1 的结点、%d 个度为 2 的结点,其余为叶子。求叶子结点数。"
           % (n_total, n1, n2))
    body = ("%s\n\n**答案:%d 个。**\n\n**解析**:由 n0 = n2 + 1 直接得 n0 = %d + 1 = **%d**"
            "(与 n1、结点总数均无关,这正是该公式的妙处)。核对:%d + %d + %d = %d ✓。"
            % (ask, n0, n2, n0, n0, n1, n2, n_total))
    return body, "★"


def q_contradiction_pre_post(bank, n):
    rng = bank.rng
    for _ in range(1000):
        t = random_binary_tree(n, rng)
        pre, post = preorder(t), postorder(t)
        seq = post[:]
        i, jx = rng.sample(range(n), 2)
        seq[i], seq[jx] = seq[jx], seq[i]
        contra = find_contra_pre_post(pre, seq)
        if contra:
            key = (tuple(pre), tuple(seq))
            if key not in bank.used:
                bank.used.add(key)
                break
    else:
        raise RuntimeError("pre+post contradiction 构造失败")
    depth, msg = contra
    ask = ("【矛盾序列判别】某题给出二叉树的先序序列为 `%s`、后序序列为 `%s`。这一对序列是否可能来自同一棵二叉树?"
           % (fmt(pre), fmt(seq)))
    body = ("%s\n\n**答案:不可能。**\n\n**解析**:按\"先序首=后序末=根;先序第二个字符在后序中定位以切出左子树\"逐层检查,"
            "第 %d 步发现矛盾:%s。不存在同时满足这两个序列的二叉树。" % (ask, depth, msg))
    return body, "★★"


def q_os_tree_pre_post(bank, n):
    rng = bank.rng
    for _ in range(500):
        g, nodes = random_general_tree(n, rng)
        key = tuple(preorder_general(g)) + tuple(postorder_general(g))
        if key not in bank.used:
            bank.used.add(key)
            break
    pre_g, post_g = preorder_general(g), postorder_general(g)
    b = general_to_binary(g)
    art_g, art_b = draw_general(g, nodes), draw_binary(b)
    desc = desc_general(g, nodes)
    ask = ("【操作系统 × 数据结构】某文件系统的目录树:%s"
           "系统深度优先检索目录得到**先根次序** `%s`,回收目录得到**后根次序** `%s`。"
           "问:与二叉树的先序+后序不同,这两个序列能否唯一确定目录树?说明理由并画出该树。"
           % (desc, fmt(pre_g), fmt(post_g)))
    body = ("%s\n\n**答案:能唯一确定。**\n\n"
            "**解析**:这是高频陷阱——对**树**而言结论恰好反转。转换成二叉树后:树的**先根遍历 = 二叉树先序**,"
            "树的**后根遍历 = 二叉树中序**;而\"先序+中序\"可唯一重建二叉树,再由\"左孩子·右兄弟\"逆变换即唯一还原目录树。"
            "(对比:二叉树自己的先序+后序一般**不能**唯一确定,因为缺的正是\"中序\"这个切分信息。)\n\n"
            "还原出的目录树:\n\n```text\n%s\n```\n\n其对应的二叉树:\n\n```text\n%s\n```"
            % (ask, art_g, art_b))
    return body, "★★"


def q_design_count_pre_post(bank, n):
    rng = bank.rng
    t = bank.fresh_tree(random_binary_tree, n)
    pre, post = preorder(t), postorder(t)
    c = count_pre_post(pre, post)
    ask = ("【算法设计】给定二叉树的先序序列 `%s` 与后序序列 `%s`。"
           "设计一个算法:**判断**这两个序列能否唯一确定二叉树,若不唯一,计算共有多少棵二叉树与它们匹配,并分析复杂度。"
           % (fmt(pre), fmt(post)))
    full = is_full(t)
    body = ("%s\n\n**答案:本题数据共匹配 %d 棵二叉树,%s唯一确定。**\n\n"
            "**思路**(递归计数):先序首 = 后序末 = 根;若只剩 1 个结点返回 1;"
            "否则取先序第二个字符 x,在后序(去掉末尾根)中定位 x,位置 + 1 即左子树规模 k,左侧、右侧两段递归计数**相乘**;"
            "**当 k = n−1(剩余结点全归一侧,即该根只有一个孩子)时,孩子可挂左或挂右,计数再 ×2**。"
            "结果 > 1 即不能唯一确定。\n\n"
            "**复杂度**:定位用顺序查找时为 O(n²) 最坏(与重建算法同阶);每层计数相乘不增加量级。"
            "本题%s度为 1 的结点,%s产生 ×2 因子,故计数为 %d。\n\n"
            "> 该算法同时是\"先序+后序唯一性\"的严格判定:唯一 ⇔ 树中无度为 1 的结点 ⇔ 计数结果为 1。"
            % (ask, c, "能" if c == 1 else "不能",
               "不含" if full else "含", "不会" if full else "会", c))
    return body, "★★★"


def q_tree_convert(bank, n, choice=False, bonus=False):
    rng = bank.rng
    for _ in range(500):
        g, nodes = random_general_tree(n, rng)
        key = tuple(preorder_general(g)) + tuple(postorder_general(g))
        if key not in bank.used:
            bank.used.add(key)
            break
    b = general_to_binary(g)
    pre_b, in_b = preorder(b), inorder(b)
    art_g, art_b = draw_general(g, nodes), draw_binary(b)
    desc = desc_general(g, nodes)
    solution = ("转换口诀\"左孩子、右兄弟\":双亲与**第一个孩子**的连线保留为左孩子,兄弟间从左到右连成右链;旋转 45° 即得二叉树。\n\n"
                "原树:\n\n```text\n%s\n```\n\n转换后的二叉树(根无右子树):\n\n```text\n%s\n```\n\n"
                "对应关系:树的**先根遍历** = 二叉树**先序** = `%s`;树的**后根遍历** = 二叉树**中序** = `%s`。"
                % (art_g, art_b, fmt(pre_b), fmt(in_b)))
    ask = ("已知一棵树:%s将其转换为对应的**二叉树**(左孩子·右兄弟)后,该二叉树的先序序列与中序序列分别是____。" % desc)
    body = None
    if choice:
        pool = [pre_b, list(reversed(in_b)), postorder(b), levelorder(b)]
        ask_c = "已知一棵树转换为对应二叉树(左孩子·右兄弟)后,二叉树的**中序序列**为 `%s`,其**先序序列**为____。" % fmt(in_b)
        body = render_choice(rng, ask_c, pre_b, pool, solution,
                             "改编自 408 历年真题\"树转二叉树后求遍历\"考点。")
    if body is None:
        tail = ""
        if bonus:
            leaves_g = sum(1 for nd in nodes.values() if not nd.children)
            tail = ("\n\n追问——原树的叶子结点共 %d 个,对应二叉树中**左指针为空**的结点 %d 个,两者相等(左孩子=第一个孩子)。"
                    % (leaves_g, leaves_g))
        body = ("%s\n\n**答案:先序 `%s`;中序 `%s`**%s\n\n**解析**:\n\n%s"
                % (ask, fmt(pre_b), fmt(in_b), tail, solution))
    return body, stars_for(n)


def q_forest_convert_choice(bank, sizes):
    rng = bank.rng
    roots, all_nodes, used = [], {}, set()
    for n in sizes:
        for _ in range(500):
            g, nodes = random_general_tree(n, rng)
            if not (set(nodes) & used):
                used |= set(nodes)
                roots.append(g)
                all_nodes.update(nodes)
                break
    b = forest_to_binary(roots)
    pre_b, in_b = preorder(b), inorder(b)
    art_f, art_b = draw_forest(roots, all_nodes), draw_binary(b)
    desc = "森林由 %d 棵树组成:" % len(roots) + ";".join(desc_general(r).rstrip("。") for r in roots) + "。"
    ask = ("%s将其转换为对应的**二叉树**后,该二叉树的先序序列与中序序列分别是____。" % desc)
    solution = ("森林 → 二叉树:各树先各自\"左孩子右兄弟\"转换,再把第 i+1 棵的根作为第 i 棵根的**右孩子**"
                "(各树根互为兄弟),转换后二叉树根的**右链**上依次挂着其余各树。\n\n森林:\n\n```text\n%s\n```\n\n"
                "转换后的二叉树:\n\n```text\n%s\n```\n\n森林的先序遍历 = 各树先根依次 = 二叉树先序 `%s`;"
                "森林的中序(后根)遍历 = 二叉树中序 `%s`。" % (art_f, art_b, fmt(pre_b), fmt(in_b)))
    body = ("%s\n\n**答案:先序 `%s`;中序 `%s`**\n\n**解析**:\n\n%s" % (ask, fmt(pre_b), fmt(in_b), solution))
    return body, "★★"


_GLOBAL_RNG = random.Random(0)

if __name__ == "__main__":
    main()
