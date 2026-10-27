// 演示 1:结构体 + 多关键字排序 —— 竞赛中最常用的自定义排序
// 编译:g++ -std=c++17 -O2 01-结构体与多关键字排序.cpp -o demo && ./demo
#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <iomanip>
using namespace std;

struct Student {
    string name;
    int chinese, math;
    int total() const { return chinese + math; }   // const 成员函数:不修改自身
};

/* 多关键字:总分降序;总分相同按姓名字典序升序 */
bool cmp(const Student &a, const Student &b) {
    if (a.total() != b.total()) return a.total() > b.total();
    return a.name < b.name;
}

int main() {
    vector<Student> v = {
        {"zhang", 90, 85}, {"li", 95, 80}, {"wang", 88, 87},
        {"zhao", 95, 80},  {"qian", 70, 60},
    };
    sort(v.begin(), v.end(), cmp);
    cout << "姓名    语文  数学  总分\n";
    for (auto &s : v)
        cout << left << setw(8) << s.name << setw(6) << s.chinese
             << setw(6) << s.math << s.total() << "\n";
    return 0;
}
