// 演示 2:map 词频统计 + set 去重 —— 关联容器最常用的两个套路
// 编译:g++ -std=c++17 -O2 02-map-set统计与去重.cpp -o demo && ./demo
#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <set>
using namespace std;

int main() {
    vector<string> words = {"apple", "banana", "apple", "cherry",
                            "banana", "apple", "date", "cherry"};

    /* map 统计词频:遍历时自动按 key 字典序升序 */
    map<string, int> cnt;
    for (auto &w : words) cnt[w]++;          // 不存在时自动创建并置 0
    cout << "词频统计(map 按 key 升序):\n";
    for (auto &[w, c] : cnt)                  // C++17 结构化绑定
        cout << "  " << w << " 出现 " << c << " 次\n";

    /* set 去重:构造时迭代器区间直接建集合 */
    set<string> uniq(words.begin(), words.end());
    cout << "去重后共 " << uniq.size() << " 种单词\n";

    /* 查找:count 返回 0/1;find 返回迭代器 */
    cout << "count(apple) = " << cnt.count("apple")
         << ",count(pear) = " << cnt.count("pear") << "\n";
    return 0;
}
