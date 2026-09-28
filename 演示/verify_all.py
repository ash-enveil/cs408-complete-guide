#!/usr/bin/env python3
"""全面验证：div平衡 + node --check JS语法 + 关键元素存在性"""
import os
import re
import subprocess
import tempfile

BASE = "/Users/haojian/Documents/trae_projects/github/cs408-complete-guide/演示"

FILES = [
    "11-处理机调度算法.html",
    "18-磁盘调度算法.html",
    "24-KMP字符串匹配.html",
    "26-并查集操作.html",
    "06-页面置换算法.html",
    "07-Dijkstra最短路径.html",
]

def check_div(content):
    opens = len(re.findall(r'<div[\s>]', content))
    closes = len(re.findall(r'</div>', content))
    return opens, closes

def extract_and_check_js(content, filepath):
    """提取所有<script>内容，用node --check验证"""
    scripts = re.findall(r'<script[^>]*>(.*?)</script>', content, re.DOTALL)
    results = []
    for i, js in enumerate(scripts):
        if not js.strip():
            continue
        # 写临时文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False, encoding='utf-8') as f:
            f.write(js)
            tmp = f.name
        try:
            r = subprocess.run(['node', '--check', tmp], capture_output=True, text=True, timeout=10)
            if r.returncode == 0:
                results.append((i, True, "OK"))
            else:
                results.append((i, False, r.stderr[:300]))
        except Exception as e:
            results.append((i, False, str(e)))
        finally:
            os.unlink(tmp)
    return results

def check_elements(content, filename):
    """检查关键元素是否存在"""
    checks = {}
    checks['langTabs'] = 'id="langTabs"' in content or 'id="lang-tabs"' in content
    checks['codePanel'] = 'id="codePanel"' in content or 'id="code-panel"' in content
    checks['ALGO_CODE'] = 'ALGO_CODE' in content
    checks['renderCode'] = 'renderCode' in content
    checks['highlightCode'] = 'highlightCode' in content
    checks['related_links'] = '相关演示' in content
    checks['C_lang'] = 'data-lang="c"' in content
    checks['cpp_lang'] = 'data-lang="cpp"' in content
    checks['java_lang'] = 'data-lang="java"' in content
    checks['py_lang'] = 'data-lang="py"' in content
    return checks

all_pass = True
for fname in FILES:
    fpath = os.path.join(BASE, fname)
    print(f"\n{'='*65}")
    print(f"📄 {fname}")
    print(f"{'='*65}")
    
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # div平衡
    o, c = check_div(content)
    div_ok = o == c
    print(f"  div平衡: {o}/{c} {'✅' if div_ok else '❌'}")
    
    # JS语法
    js_results = extract_and_check_js(content, fpath)
    js_all_ok = all(r[1] for r in js_results)
    for idx, ok, msg in js_results:
        print(f"  JS块{idx}: {'✅ OK' if ok else '❌ ' + msg}")
    
    # 关键元素
    elems = check_elements(content, fname)
    elem_all_ok = all(elems.values())
    for k, v in elems.items():
        print(f"  {k}: {'✅' if v else '❌'}")
    
    file_ok = div_ok and js_all_ok and elem_all_ok
    print(f"  ➤ 总体: {'✅ 通过' if file_ok else '❌ 有问题'}")
    if not file_ok:
        all_pass = False

print(f"\n{'='*65}")
print(f"最终汇总: {'✅ 全部通过' if all_pass else '❌ 存在问题'}")
print(f"{'='*65}")
