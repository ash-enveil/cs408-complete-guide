#!/usr/bin/env python3
"""检查HTML文件的div标签平衡和JS括号平衡"""
import sys
import re
import os

def check_div_balance(content):
    """检查div标签开闭平衡"""
    # 匹配<div ...>和</div>，忽略自闭合（div不会自闭合）
    opens = re.findall(r'<div[\s>]', content)
    closes = re.findall(r'</div>', content)
    return len(opens), len(closes)

def check_js_brackets(content):
    """粗略检查JS括号平衡（提取<script>标签内容）"""
    # 提取所有script标签内容
    scripts = re.findall(r'<script[^>]*>(.*?)</script>', content, re.DOTALL)
    all_js = '\n'.join(scripts)
    
    # 移除字符串和注释（简单处理）
    # 移除单行注释
    lines = all_js.split('\n')
    cleaned = []
    for line in lines:
        # 移除 // 注释（简单处理，不考虑URL中的//）
        idx = line.find('//')
        if idx >= 0:
            # 检查是否在字符串内（简单启发式）
            before = line[:idx]
            if before.count('"') % 2 == 0 and before.count("'") % 2 == 0:
                line = before
        cleaned.append(line)
    all_js = '\n'.join(cleaned)
    
    # 移除模板字符串（`...`）- 简单处理
    all_js = re.sub(r'`[^`]*`', '""', all_js, flags=re.DOTALL)
    # 移除双引号字符串
    all_js = re.sub(r'"[^"]*"', '""', all_js)
    # 移除单引号字符串
    all_js = re.sub(r"'[^']*'", "''", all_js)
    
    # 统计括号
    counts = {'(': 0, ')': 0, '{': 0, '}': 0, '[': 0, ']': 0}
    for ch in all_js:
        if ch in counts:
            counts[ch] += 1
    
    return counts

def check_file(filepath):
    print(f"\n{'='*60}")
    print(f"检查: {filepath}")
    print(f"{'='*60}")
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # div平衡
    opens, closes = check_div_balance(content)
    status = "✓" if opens == closes else "✗"
    print(f"div标签: 开={opens}, 闭={closes} {status}")
    
    # JS括号
    counts = check_js_brackets(content)
    p_ok = counts['('] == counts[')']
    b_ok = counts['{'] == counts['}']
    sq_ok = counts['['] == counts[']']
    print(f"圆括号(): {counts['(']}/{counts[')']} {'✓' if p_ok else '✗'}")
    print(f"花括号{{}}: {counts['{']}/{counts['}']} {'✓' if b_ok else '✗'}")
    print(f"方括号[]: {counts['[']}/{counts[']']} {'✓' if sq_ok else '✗'}")
    
    all_ok = (opens == closes) and p_ok and b_ok and sq_ok
    print(f"总体: {'✓ 通过' if all_ok else '✗ 有问题（注意：正则字面量可能误报）'}")
    return all_ok

if __name__ == '__main__':
    files = sys.argv[1:] if len(sys.argv) > 1 else [
        "11-处理机调度算法.html",
        "18-磁盘调度算法.html",
        "24-KMP字符串匹配.html",
        "26-并查集操作.html",
        "06-页面置换算法.html",
        "07-Dijkstra最短路径.html",
    ]
    base = "/Users/haojian/Documents/trae_projects/github/cs408-complete-guide/演示"
    results = []
    for f in files:
        path = f if os.path.isabs(f) else os.path.join(base, f)
        if os.path.exists(path):
            results.append(check_file(path))
        else:
            print(f"\n文件不存在: {path}")
    print(f"\n{'='*60}")
    print(f"汇总: {sum(results)}/{len(results)} 个文件通过")
