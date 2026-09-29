// 演示 3:对拍 —— 用"暴力解"检验"高效解",竞赛保命技能
// 编译:g++ -std=c++17 -O2 03-对拍演示.cpp -o demo && ./demo
#include <iostream>
#include <vector>
#include <algorithm>
#include <climits>
#include <random>
using namespace std;

/* 暴力 O(n^2):枚举所有子段,求最大子段和 */
long long brute(const vector<int> &a) {
    long long best = LLONG_MIN;
    for (size_t i = 0; i < a.size(); i++) {
        long long s = 0;
        for (size_t j = i; j < a.size(); j++) {
            s += a[j];
            best = max(best, s);
        }
    }
    return best;
}

/* 高效 O(n):Kadane 动态规划 */
long long fast(const vector<int> &a) {
    long long best = LLONG_MIN, cur = LLONG_MIN;
    for (int x : a) {
        cur = max(cur + (long long)x, (long long)x);
        best = max(best, cur);
    }
    return best;
}

mt19937 rng(2026);   // 固定种子:结果可复现

int main() {
    const int ROUNDS = 10000;
    for (int t = 1; t <= ROUNDS; t++) {
        int n = (int)(rng() % 8) + 1;
        vector<int> a(n);
        for (int &x : a) x = (int)(rng() % 21) - 10;   // 元素取 [-10,10]
        if (brute(a) != fast(a)) {
            cout << "第 " << t << " 组发现不一致!数据:";
            for (int x : a) cout << x << " ";
            cout << "\n暴力=" << brute(a) << " 快解=" << fast(a) << "\n";
            return 1;
        }
    }
    cout << ROUNDS << " 组随机数据对拍全部通过\n";

    vector<int> demo = {-2, 1, -3, 4, -1, 2, 1, -5, 4};
    cout << "示例 {-2,1,-3,4,-1,2,1,-5,4} 最大子段和 = " << fast(demo)
         << "(来自子段 4,-1,2,1)\n";
    return 0;
}
