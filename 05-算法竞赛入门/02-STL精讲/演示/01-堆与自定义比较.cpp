// 演示 1:priority_queue 大小根堆 + 合并果子(哈夫曼思想)
// 编译:g++ -std=c++17 -O2 01-堆与自定义比较.cpp -o demo && ./demo
#include <iostream>
#include <queue>
#include <vector>
#include <functional>
using namespace std;

/* 自定义比较:让 Fruit 按 w 升序(小根堆)。口诀:与 sort 相反,"a 优先级低于 b"返回 true */
struct Fruit { int w; };
struct CmpFruit {
    bool operator()(const Fruit &a, const Fruit &b) const { return a.w > b.w; }
};

int main() {
    priority_queue<int> maxHeap;                              // 大根堆(默认)
    priority_queue<int, vector<int>, greater<int>> minHeap;   // 小根堆(三参数模板)
    for (int x : {3, 1, 4, 1, 5}) { maxHeap.push(x); minHeap.push(x); }
    cout << "大根堆依次弹出:";
    while (!maxHeap.empty()) { cout << maxHeap.top() << " "; maxHeap.pop(); }
    cout << "\n小根堆依次弹出:";
    while (!minHeap.empty()) { cout << minHeap.top() << " "; minHeap.pop(); }

    /* 应用:合并果子 —— 每次合并两堆代价为两堆之和,求最小总代价 */
    priority_queue<int, vector<int>, greater<int>> q;
    priority_queue<Fruit, vector<Fruit>, CmpFruit> fq;        // 结构体小根堆写法演示
    for (int x : {1, 2, 3, 4, 8}) { q.push(x); fq.push({x}); }
    cout << "\n结构体小根堆堆顶:" << fq.top().w << "\n";
    cout << "合并果子过程:\n";
    long long cost = 0;
    while (q.size() > 1) {
        int a = q.top(); q.pop();
        int b = q.top(); q.pop();
        cost += a + b;
        cout << "  合并 " << a << " + " << b << " = " << a + b
             << ",累计代价 " << cost << "\n";
        q.push(a + b);
    }
    cout << "最小总代价:" << cost << "\n";
    return 0;
}
