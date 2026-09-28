// 演示 2:BFS 迷宫最短路 —— 队列逐层扩散,打印距离场
// 编译:g++ -std=c++17 -O2 02-BFS迷宫最短路.cpp -o demo && ./demo
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

int main() {
    /* '.' 可走,'#' 墙,S 起点,E 终点 */
    vector<string> g = {
        "S..#.",
        ".#...",
        ".#.#.",
        "...#E",
        ".....",
    };
    int n = g.size(), m = g[0].size();
    pair<int, int> S = {0, 0}, E = {3, 4};
    vector<vector<int>> dist(n, vector<int>(m, -1));
    vector<vector<pair<int, int>>> pre(n, vector<pair<int, int>>(m, {-1, -1}));
    queue<pair<int, int>> q;
    dist[S.first][S.second] = 0;
    q.push(S);
    int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};
    while (!q.empty()) {
        auto [x, y] = q.front(); q.pop();       // C++17 结构化绑定
        for (int d = 0; d < 4; d++) {
            int nx = x + dx[d], ny = y + dy[d];
            if (nx < 0 || nx >= n || ny < 0 || ny >= m) continue;
            if (g[nx][ny] == '#' || dist[nx][ny] != -1) continue;
            dist[nx][ny] = dist[x][y] + 1;
            pre[nx][ny] = {x, y};
            q.push({nx, ny});
        }
    }
    cout << "距离场(-1 表示墙或不可达):\n";
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < m; j++) cout << dist[i][j] << "\t";
        cout << "\n";
    }
    cout << "最短步数 = " << dist[E.first][E.second] << "\n";

    /* 回溯路径 */
    vector<pair<int, int>> path;
    for (auto cur = E; cur.first != -1; cur = pre[cur.first][cur.second])
        path.push_back(cur);
    cout << "路径(倒序):";
    for (int i = path.size() - 1; i >= 0; i--)
        cout << "(" << path[i].first << "," << path[i].second << ") ";
    cout << "\n";
    return 0;
}
