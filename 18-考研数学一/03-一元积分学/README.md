# 03-一元积分学

> 不定积分重"凑"的技巧,定积分重"性质与应用",反常积分重"敛散与计算"。综合题常与变限积分、中值定理结合,是填空+解答的稳定分仓。

- [x] 章节主体完成(概念 + 公式表 + 方法表 + 例题)
- [ ] 错题整理

## 目录

1. [不定积分三大方法](#一不定积分三大方法)
2. [基本积分表](#二基本积分表必背)
3. [定积分的定义与性质](#三定积分的定义与性质)
4. [变限积分与积分中值](#四变限积分与积分中值)
5. [反常积分](#五反常积分)
6. [定积分的应用](#六定积分的应用)
7. [题型方法映射表](#七题型方法映射表)
8. [易错点汇总](#八易错点汇总)

---

## 一、不定积分三大方法

1. **第一换元(凑微分)**:把被积函数的一部分与 $dx$ 凑成 $d(\varphi(x))$;
2. **第二换元**:三角代换、根式代换——
   | 被积函数含 | 代换 | 前提 |
   |---|---|---|
   | $\sqrt{a^2-x^2}$ | $x=a\sin t$ | $t\in(-\frac\pi2,\frac\pi2)$ |
   | $\sqrt{a^2+x^2}$ | $x=a\tan t$ | $t\in(-\frac\pi2,\frac\pi2)$ |
   | $\sqrt{x^2-a^2}$ | $x=a\sec t$ | 取单调支 |
   | $\sqrt[n]{\dfrac{ax+b}{cx+d}}$ | 令整个根式 = $t$ | 一般根式代换 |
3. **分部积分**:$\int u\,dv=uv-\int v\,du$,选 $u$ 的优先序"**反对幂指三**"(反三角、对数优先留作 $u$;指数、三角优先进微分);出现"循环"($e^x\sin x$ 型)移项解方程。

## 二、基本积分表(必背)

$$\int x^\alpha dx=\frac{x^{\alpha+1}}{\alpha+1}+C(\alpha\ne-1),\quad \int\frac{dx}{x}=\ln|x|+C,\quad \int e^xdx=e^x+C$$

$$\int\frac{dx}{1+x^2}=\arctan x+C,\quad \int\frac{dx}{\sqrt{1-x^2}}=\arcsin x+C,\quad \int\tan x\,dx=-\ln|\cos x|+C$$

$$\int\sec x\,dx=\ln|\sec x+\tan x|+C,\quad \int\frac{dx}{a^2+x^2}=\frac1a\arctan\frac xa+C,\quad \int\frac{dx}{\sqrt{a^2-x^2}}=\arcsin\frac xa+C$$

**有理函数**:真分式部分分式分解 $\dfrac{px+q}{(x-a)(x^2+bx+c)}=\dfrac{A}{x-a}+\dfrac{Bx+C}{x^2+bx+c}$,逐一积分。

**例题 1**:$\displaystyle\int\frac{dx}{x(1+\ln^2 x)}$。

**答案:$\arctan\ln x+C$**。$d(\ln x)=\frac{dx}{x}$,凑元后即 $\int\frac{d\ln x}{1+\ln^2x}$。

**例题 2**:$\displaystyle\int e^x\cos x\,dx$。

**答案:$\dfrac{e^x(\sin x+\cos x)}{2}+C$**。两次分部出现循环:$I=e^x\sin x-\int e^x\sin x\,dx$,对后者再分部得 $I=e^x\sin x+e^x\cos x-I$,移项 $2I=e^x(\sin x+\cos x)$。

## 三、定积分的定义与性质

- 定义式 $\int_a^bf(x)dx=\lim\limits_{\lambda\to0}\sum f(\xi_i)\Delta x_i$——常用于"**求 $n$ 项和的极限**":$\lim\frac1n\sum f\!\left(\frac in\right)=\int_0^1f(x)dx$;
- 性质:线性、区间可加、**保序性**($f\le g \Rightarrow \int f\le\int g$)、估值定理、**积分中值定理** $\int_a^bf=f(\xi)(b-a)$;
- 两个重要公式:**奇偶对称** $\int_{-a}^a f=0$(奇)/ $2\int_0^a f$(偶);**周期** $\int_a^{a+T}f=\int_0^Tf$;
- **华里士(Wallis)公式**:$\int_0^{\pi/2}\sin^nx\,dx=\int_0^{\pi/2}\cos^nx\,dx=$ 偶数幂 $\frac{n-1}{n}\cdot\frac{n-3}{n-2}\cdots\frac12\cdot\frac{\pi}{2}$,奇数幂 $\cdots\frac23\cdot1$。

**例题 3**:$\displaystyle\lim_{n\to\infty}\sum_{i=1}^{n}\frac{i}{n^2+i^2}$。

**答案:$\frac12\ln2$**。原式 $=\lim\frac1n\sum\frac{i/n}{1+(i/n)^2}=\int_0^1\frac{x}{1+x^2}dx=\frac12\ln(1+x^2)\Big|_0^1$。

## 四、变限积分与积分中值

- **变限求导**:若 $f$ 连续,则 $\dfrac{d}{dx}\int_a^xf(t)dt=f(x)$;一般链式 $\dfrac{d}{dx}\int_{\varphi(x)}^{\psi(x)}f(t)dt=f(\psi)\psi'-f(\varphi)\varphi'$;
- 被积函数含 $x$ 时先把 $x$ 提出或换元移出积分号再求导(高频陷阱);
- $\lim\dfrac{\int_0^x f}{x^k}$ 类极限:洛必达 + 变限求导,或用积分中值估阶。

**例题 4**:$F(x)=\displaystyle\int_0^{x^2}e^{-t^2}dt$,求 $F'(x)$。

**答案:$2xe^{-x^4}$**。$f(\psi(x))\psi'(x)$:$e^{-(x^2)^2}\cdot 2x$。

## 五、反常积分

- **无穷区间** $\int_a^{+\infty}f=\lim\limits_{b\to+\infty}\int_a^b f$;**瑕点** $x=c$:$\int_a^bf=\lim\limits_{\varepsilon\to0^+}\int_a^{c-\varepsilon}f+\lim\limits_{\delta\to0^+}\int_{c+\delta}^bf$,任一侧发散即发散;
- 常用结论:$\displaystyle\int_1^{+\infty}\frac{dx}{x^p}$ 在 $p>1$ 收敛;$\displaystyle\int_0^1\frac{dx}{x^p}$ 在 $p<1$ 收敛;$\int_0^{+\infty}e^{-x^2}dx=\dfrac{\sqrt\pi}{2}$(概率论正态分布用到);
- 判敛:与 $p$ 积分比较、比值判别法;对称区间奇偶性对反常积分(收敛前提下)仍适用。

## 六、定积分的应用

| 应用 | 公式 |
|---|---|
| 平面面积 | $S=\int_a^b\lvert f-g\rvert\,dx$;极坐标 $S=\frac12\int_\alpha^\beta r^2(\theta)d\theta$ |
| 旋转体体积 | 绕 $x$ 轴 $V=\pi\int f^2dx$;绕 $y$ 轴 $V=2\pi\int xf(x)dx$(柱壳) |
| 弧长 | 直角 $ds=\sqrt{1+y'^2}dx$;参数 $ds=\sqrt{x'^2+y'^2}dt$;极坐标 $ds=\sqrt{r^2+r'^2}d\theta$ |
| 物理应用 | 变力做功 $\int F(x)dx$、水压力 $\int\rho gh\,dS$、引力/平均值 |

**例题 5**:曲线 $y=x^2$ 与 $y=2x$ 围成图形的面积及绕 $x$ 轴旋转体体积。

**答案**:交点 $x=0,2$;$S=\int_0^2(2x-x^2)dx=\dfrac43$;$V=\pi\int_0^2[(2x)^2-x^4]dx=\pi\left(\frac{16}{3}\cdot2-\frac{32}{5}\right)=\dfrac{64\pi}{15}$。

## 七、题型方法映射表

| 题型特征 | 首选方法 |
|---|---|
| 含 $\sqrt{a^2-x^2}$ | 三角代换 $x=a\sin t$ |
| 多因子含 $\ln,\arctan$ | 分部积分(留作 $u$) |
| 分母 $x^2+a^2$、$a^2-x^2$ | 基本表 + 凑微分 |
| 对称区间定积分 | 先用奇偶性简化再算 |
| $\sin^nx$($0$ 到 $\frac\pi2$) | 华里士公式直接写 |
| 变限积分函数的性态讨论 | 求导还原为 $f$ 的性态 |
| $n$ 项和极限 | 定积分定义 / 夹逼 |

## 八、易错点汇总

1. 分部积分选 $u$ 顺序"反对幂指三"记反——$e^x\cdot x^n$ 中 $x^n$ 留作 $u$ 才能降次。
2. 变限积分求导前,若被积函数含 $x$(如 $\int_0^x xf(t)dt$),必须先拆出积分号。
3. 换元**必换限**:定积分换元后上、下限同步改,算的是新变量的积分(不必回代)。
4. 瑕点积分逐侧讨论;瑕点在区间内部时必须拆成两段。
5. 应用题先画图定交点;旋转体绕 $y$ 轴用柱壳法 $2\pi\int xf\,dx$ 常比反解函数快。
6. 不定积分别丢 $+C$;分部/换元后最终结果要回代原变量。
