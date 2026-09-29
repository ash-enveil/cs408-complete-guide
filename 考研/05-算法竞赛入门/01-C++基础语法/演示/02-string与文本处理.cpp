// 演示 2:string 与文本处理 —— 拆分、查找、截取、数字提取、逐字符变换
// 编译:g++ -std=c++17 -O2 02-string与文本处理.cpp -o demo && ./demo
#include <iostream>
#include <string>
#include <vector>
#include <sstream>
#include <cctype>
using namespace std;

int main() {
    string line = "the quick brown fox jumps 42 dogs 7 times";

    // 1. 按空格拆分:stringstream 是竞赛拆分最省事的写法
    vector<string> words;
    stringstream ss(line);
    string w;
    while (ss >> w) words.push_back(w);
    cout << "单词个数:" << words.size() << "\n";

    // 2. 查找与截取:find 返回下标,找不到返回 string::npos
    cout << "fox 首次出现的下标:" << line.find("fox") << "\n";
    cout << "截取 [4,9):" << line.substr(4, 5) << "\n";

    // 3. 提取数字并求和:isdigit 判断 + stoi 转换
    int sum = 0;
    for (auto &x : words)
        if (isdigit((unsigned char)x[0])) sum += stoi(x);
    cout << "数字之和:" << sum << "\n";

    // 4. 逐字符变换:首字母大写
    for (auto &x : words) x[0] = toupper((unsigned char)x[0]);
    for (auto &x : words) cout << x << " ";
    cout << "\n";
    return 0;
}
