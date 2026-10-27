// 演示 1:并查集(路径压缩 + 按大小合并)—— 打印合并与压缩过程
// 编译:g++ -std=c++17 -O2 01-并查集.cpp -o demo && ./demo
#include <iostream>
#include <vector>
using namespace std;

vector<int> fa, siz;

int find(int x) {
    if (fa[x] == x) return x;
    return fa[x] = find(fa[x]);          // 路径压缩:沿途结点直接挂到根
}

bool unite(int a, int b) {
    int ra = find(a), rb = find(b);
    if (ra == rb) {
        cout << "  Union(" << a << "," << b << "):已在同一集合,跳过\n";
        return false;
    }
    if (siz[ra] < siz[rb]) swap(ra, rb);  // 按大小合并:小树挂大树
    fa[rb] = ra;
    siz[ra] += siz[rb];
    cout << "  Union(" << a << "," << b << "):根 " << rb << " 挂到根 " << ra
         << ",新集合大小 " << siz[ra] << "\n";
    return true;
}

int main() {
    int n = 8;
    fa.resize(n + 1);
    siz.assign(n + 1, 1);
    for (int i = 1; i <= n; i++) fa[i] = i;

    vector<pair<int, int>> ops = {{1, 2}, {3, 4}, {2, 4}, {5, 6}, {1, 4}, {7, 8}, {1, 7}, {3, 6}};
    cout << "依次合并:\n";
    for (auto [a, b] : ops) unite(a, b);

    cout << "\n最终每个元素所在集合的代表元:\n";
    for (int i = 1; i <= n; i++) cout << i << " → " << find(i) << "\n";
    int cnt = 0;
    for (int i = 1; i <= n; i++) cnt += (find(i) == i);
    cout << "连通分量(集合)个数:" << cnt << "\n";
    return 0;
}
