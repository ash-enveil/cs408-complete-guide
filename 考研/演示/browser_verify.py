#!/usr/bin/env python3
"""通过Chrome AppleScript JS接口验证每个页面的代码面板功能"""
import subprocess
import json

def chrome_js(tab_index, js):
    """在Chrome指定tab执行JS并返回结果"""
    # 转义AppleScript字符串中的特殊字符
    js_escaped = js.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
    script = f'''
    tell application "Google Chrome"
        set active tab index of front window to {tab_index}
        delay 0.3
        execute active tab of front window javascript "{js_escaped}"
    end tell
    '''
    try:
        r = subprocess.run(['osascript', '-e', script], capture_output=True, text=True, timeout=15)
        return r.stdout.strip()
    except Exception as e:
        return f"ERROR: {e}"

# 验证脚本：检查代码面板元素、ALGO_CODE结构、Tab切换
VERIFY_JS = r'''
(function() {
    var result = {};
    // 1. 元素存在性
    result.langTabs = !!document.getElementById('langTabs');
    result.codePanel = !!document.getElementById('codePanel');
    result.panelHasContent = result.codePanel && document.getElementById('codePanel').innerHTML.length > 10;
    
    // 2. ALGO_CODE结构
    if (typeof ALGO_CODE !== 'undefined') {
        result.algoKeys = Object.keys(ALGO_CODE);
        result.langsPerAlgo = {};
        for (var k in ALGO_CODE) {
            result.langsPerAlgo[k] = Object.keys(ALGO_CODE[k]);
        }
    } else {
        result.algoKeys = 'ALGO_CODE not found (may use different naming)';
    }
    
    // 3. 语言Tab切换测试
    if (result.langTabs) {
        var tabs = document.querySelectorAll('#langTabs .lang-tab');
        result.langTabCount = tabs.length;
        // 点击Python
        var pyTab = document.querySelector('#langTabs .lang-tab[data-lang="py"]');
        if (pyTab) {
            pyTab.click();
            result.afterPyClick_lang = typeof curLang !== 'undefined' ? curLang : 'curLang not accessible';
            result.panelAfterPy = document.getElementById('codePanel').innerHTML.substring(0, 80);
        }
        // 切回C++
        var cppTab = document.querySelector('#langTabs .lang-tab[data-lang="cpp"]');
        if (cppTab) cppTab.click();
    }
    
    // 4. 算法子Tab（如果有）
    var algoTabs = document.getElementById('algoCodeTabs');
    if (algoTabs) {
        var aTabs = algoTabs.querySelectorAll('.algo-code-tab');
        result.algoCodeTabCount = aTabs.length;
        // 点击第二个算法tab
        if (aTabs.length > 1) {
            aTabs[1].click();
            result.afterAlgoClick = typeof curCodeAlgo !== 'undefined' ? curCodeAlgo : 'curCodeAlgo not accessible';
            // 切回第一个
            aTabs[0].click();
        }
    }
    
    // 5. 相关演示链接
    var related = document.querySelector('a[href$=".html"]');
    result.hasRelatedLinks = !!related;
    
    return JSON.stringify(result);
})();
'''

TABS = {
    1: "11-处理机调度",
    2: "18-磁盘调度",
    3: "24-KMP",
    4: "26-并查集",
}

for idx, name in TABS.items():
    print(f"\n{'='*60}")
    print(f"📄 Tab {idx}: {name}")
    print(f"{'='*60}")
    out = chrome_js(idx, VERIFY_JS)
    try:
        data = json.loads(out)
        for k, v in data.items():
            if isinstance(v, str) and len(v) > 100:
                v = v[:100] + "..."
            print(f"  {k}: {v}")
    except:
        print(f"  原始输出: {out[:500]}")
