// 演示 3:algorithm 高频函数一屏速演 —— 每个都是赛场常客
// 编译:g++ -std=c++17 -O2 03-algorithm函数速演.cpp -o demo && ./demo
#include <iostream>
#include <vector>
#include <algorithm>
#include <numeric>
using namespace std;

void show(const char *tag, const vector<int> &v) {
    cout << tag << ":";
    for (int x : v) cout << " " << x;
    cout << "\n";
}

int main() {
    vector<int> v = {5, 2, 8, 2, 9, 1, 5, 5};
    show("原始      ", v);

    sort(v.begin(), v.end());
    show("sort 后   ", v);

    /* 有序序列上的二分:lower_bound 第一个 >= x,upper_bound 第一个 > x */
    cout << "lower_bound(5) 下标 = " << lower_bound(v.begin(), v.end(), 5) - v.begin()
         << ",upper_bound(5) 下标 = " << upper_bound(v.begin(), v.end(), 5) - v.begin() << "\n";
    cout << "5 的个数 = upper − lower = "
         << upper_bound(v.begin(), v.end(), 5) - lower_bound(v.begin(), v.end(), 5) << "\n";

    /* unique 只把重复元素挪到尾部并返回新逻辑尾,需先有序;配合 erase/resize 收缩 */
    int n = (int)(unique(v.begin(), v.end()) - v.begin());
    v.resize(n);
    show("unique 后 ", v);

    vector<int> w = v;
    reverse(w.begin(), w.end());
    show("reverse 后", w);

    cout << "max = " << *max_element(v.begin(), v.end())
         << ",min = " << *min_element(v.begin(), v.end())
         << ",sum = " << accumulate(v.begin(), v.end(), 0) << "\n";
    return 0;
}
