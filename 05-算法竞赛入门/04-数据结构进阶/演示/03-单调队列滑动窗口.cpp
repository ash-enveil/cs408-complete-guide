// 演示 3:单调队列 —— 滑动窗口最大值,打印每一步窗口与队列状态
// 编译:g++ -std=c++17 -O2 03-单调队列滑动窗口.cpp -o demo && ./demo
#include <iostream>
#include <vector>
#include <deque>
using namespace std;

int main() {
    vector<int> a = {4, 3, 5, 4, 3, 3, 6, 7};
    int k = 3, n = a.size();
    deque<int> dq;                            // 存下标,队列内值单调递减(求最大值)
    cout << "数组:";
    for (int x : a) cout << x << " ";
    cout << "\n窗口大小 k = " << k << "\n\n";

    for (int i = 0; i < n; i++) {
        /* 1. 队头出界(下标 <= i-k)则弹出 */
        if (!dq.empty() && dq.front() <= i - k) dq.pop_front();
        /* 2. 队尾比当前元素小或等 → 永远当不了最大值,弹出 */
        while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
        dq.push_back(i);
        /* 3. 窗口形成后输出 */
        if (i >= k - 1) {
            cout << "窗口 [" << a[i - k + 1];
            for (int j = i - k + 2; j <= i; j++) cout << "," << a[j];
            cout << "] 最大值 = " << a[dq.front()]
                 << "(队内下标:";
            for (int j : dq) cout << j << " ";
            cout << ")\n";
        }
    }
    cout << "\n每个元素最多进出队一次,总时间 O(n)。\n";
    return 0;
}
