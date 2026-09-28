#!/usr/bin/env python3
"""通过截图验证每个页面的代码面板——滚动到目标位置后截图"""
import subprocess
import time
import os

def chrome_scroll_to(tab_index, selector):
    """滚动到指定元素位置"""
    # 先用键盘快捷键切换tab，然后用JS滚动（通过地址栏方式不可行）
    # 改用：发送按键滚动
    pass

def switch_tab(idx):
    """切换到第idx个tab（1-based）"""
    script = f'''
    tell application "Google Chrome"
        set active tab index of front window to {idx}
    end tell
    '''
    subprocess.run(['osascript', '-e', script], capture_output=True)
    time.sleep(0.8)

def scroll_down_pixels(pixels):
    """通过发送按键向下滚动"""
    # 用AppleScript System Events发送Page Down
    script = '''
    tell application "Google Chrome" to activate
    delay 0.2
    tell application "System Events"
        repeat ''' + str(pixels // 40) + ''' times
            key down 125 -- down arrow
            key up 125
            delay 0.05
        end repeat
    end tell
    '''
    subprocess.run(['osascript', '-e', script], capture_output=True)
    time.sleep(0.5)

def scroll_to_bottom():
    """滚动到页面底部"""
    script = '''
    tell application "Google Chrome" to activate
    delay 0.2
    tell application "System Events"
        key down 125
        delay 3.0
        key up 125
    end tell
    '''
    subprocess.run(['osascript', '-e', script], capture_output=True)
    time.sleep(0.5)

def screenshot(path):
    """截取当前屏幕"""
    subprocess.run(['screencapture', '-x', path], capture_output=True)
    return os.path.exists(path)

TABS = {
    1: "11",
    2: "18", 
    3: "24",
    4: "26",
}

OUT_DIR = "/tmp/verify_shots"
os.makedirs(OUT_DIR, exist_ok=True)

for idx, name in TABS.items():
    print(f"处理 Tab {idx}: {name}...")
    switch_tab(idx)
    # 先滚到顶部
    subprocess.run(['osascript', '-e', 'tell application "Google Chrome" to activate', '-e', 'delay 0.2', '-e', 'tell application "System Events" to key code 115 using command down'], capture_output=True)
    time.sleep(0.5)
    
    # 滚到代码面板区域（大约页面中下部）
    # 按多次Page Down
    for _ in range(8):
        subprocess.run(['osascript', '-e', 'tell application "System Events" to key code 121'], capture_output=True)  # Page Down
        time.sleep(0.15)
    time.sleep(0.5)
    
    # 截图
    shot_path = os.path.join(OUT_DIR, f"{name}_codepanel.png")
    screenshot(shot_path)
    print(f"  截图: {shot_path}")

print("\n全部截图完成！")
