// 演示 1:二分答案 —— "最大值最小化/最小值最大化"套路,打印每轮判断过程
// 编译:g++ -std=c++17 -O2 01-二分答案.cpp -o demo && ./demo
#include <iostream>
#include <vector>
using namespace std;

/* 问题:把 K 根木头锯成若干段,每段长度为整数,至少要得到总长 >= L 的木材,
   求"单段长度上限"——不,经典化:每根只能锯成若干"长度不超过 cap"的段,
   问最小的 cap 使能凑出总长 >= L 的段总长。此处演示更直观的版本:
   n 根木头长度 a[i],最多锯 k 次(成 k+1 段),最小化最大段长。 */
bool check(const vector<long long> &a, int k, long long cap) {
    long long need = 0;
    for (long long x : a) need += (x - 1) / cap;   // 长 x 的木头锯成 <=cap 的段需切 (x-1)/cap 次
    return need <= k;
}

int main() {
    vector<long long> a = {9, 8, 15, 22};
    int k = 4;                       // 最多切 4 刀
    long long lo = 1, hi = 22, ans = -1;
    cout << "木头:{9, 8, 15, 22},最多切 " << k << " 刀,最小化最大段长\n";
    while (lo <= hi) {
        long long mid = (lo + hi) / 2;
        bool ok = check(a, k, mid);
        cout << "  尝试 cap = " << mid << " → " << (ok ? "可行" : "不可行");
        if (ok) { ans = mid; hi = mid - 1; cout << ",答案候选,继续向左\n"; }
        else    { lo = mid + 1; cout << ",向右\n"; }
    }
    cout << "最小可能的最大段长 = " << ans << "\n";
    return 0;
}
