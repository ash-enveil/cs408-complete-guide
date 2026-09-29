#!/usr/bin/env python3
"""给06和07添加跨页链接和相关演示导航区"""
import os

BASE = "/Users/haojian/Documents/trae_projects/github/cs408-complete-guide/演示"

# 相关演示导航区HTML（通用样式）
RELATED_HTML = '''<!-- 相关演示导航 -->
<div class="panel" style="margin-top:12px;">
  <div class="panel-title">🔗 相关演示</div>
  <div style="display:flex; gap:16px; flex-wrap:wrap; padding:8px 0;">
    {links}
  </div>
</div>
'''

def make_link(href, text):
    return f'<a href="{href}" style="color:#60a5fa; text-decoration:none;">{text}</a>'

# ========== 06 页面置换 ==========
f06 = os.path.join(BASE, "06-页面置换算法.html")
with open(f06, 'r', encoding='utf-8') as f:
    content = f.read()

# 在</body>前插入相关演示区（在</script>之后）
links06 = (
    make_link("05-Cache三种映射方式.html", "05 Cache三种映射方式") +
    make_link("18-磁盘调度算法.html", "18 磁盘调度算法") +
    make_link("11-处理机调度算法.html", "11 处理机调度算法")
)
related06 = RELATED_HTML.format(links=links06)
# 插入到 </script>\n</body> 之间
old06 = '</script>\n</body>'
new06 = '</script>\n' + related06 + '\n</body>'
if old06 in content:
    content = content.replace(old06, new06, 1)
    print("06: 已插入相关演示导航区")
else:
    print("06: 未找到插入点 </script>\\n</body>")

# 在LRU原理说明中加Cache链接
old_lru = "缺点：实现开销大，需维护访问时间戳。"
new_lru = '缺点：实现开销大，需维护访问时间戳。<br>💡 与 <a href="05-Cache三种映射方式.html" style="color:#60a5fa;">Cache映射</a> 中的替换策略密切相关。'
if old_lru in content:
    content = content.replace(old_lru, new_lru, 1)
    print("06: LRU说明已加Cache链接")
else:
    print("06: 未找到LRU说明文本")

with open(f06, 'w', encoding='utf-8') as f:
    f.write(content)
print("06: 写入完成")

# ========== 07 Dijkstra ==========
f07 = os.path.join(BASE, "07-Dijkstra最短路径.html")
with open(f07, 'r', encoding='utf-8') as f:
    content = f.read()

# 在算法原理中加链接
# 1. "优先队列（小顶堆）可优化到" 加堆排序链接
old_heap = "邻接表 + 优先队列（小顶堆）可优化到"
new_heap = '邻接表 + 优先队列（小顶堆，参见<a href="01-排序算法可视化.html" style="color:#60a5fa;">堆排序</a>）可优化到'
if old_heap in content:
    content = content.replace(old_heap, new_heap, 1)
    print("07: 已加堆排序链接")
else:
    print("07: 未找到堆优化文本")

# 2. 在footer前插入相关演示区
links07 = (
    make_link("13-拓扑排序与关键路径.html", "13 拓扑排序与关键路径") +
    make_link("01-排序算法可视化.html", "01 排序算法（堆排序）") +
    make_link("26-并查集操作.html", "26 并查集操作")
)
related07 = RELATED_HTML.format(links=links07)
old_footer = '  <footer>CS408 计算机考研复习 · Dijkstra 最短路径算法可视化演示</footer>'
new_footer = related07 + '\n  <footer>CS408 计算机考研复习 · Dijkstra 最短路径算法可视化演示</footer>'
if old_footer in content:
    content = content.replace(old_footer, new_footer, 1)
    print("07: 已插入相关演示导航区")
else:
    print("07: 未找到footer插入点")

with open(f07, 'w', encoding='utf-8') as f:
    f.write(content)
print("07: 写入完成")

print("\n全部完成！")
