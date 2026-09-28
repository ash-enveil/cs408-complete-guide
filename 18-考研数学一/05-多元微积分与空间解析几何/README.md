# 05-多元微积分与空间解析几何

> 数一的"压轴板块":多元微分重概念辨析,重积分重坐标选择与对称性,曲线曲面积分重公式使用前提。每年至少一道解答大题出自本板块。

- [x] 章节主体完成(概念 + 公式表 + 方法表 + 例题)
- [ ] 错题整理

## 目录

1. [多元函数的极限、连续与偏导](#一多元函数的极限连续与偏导)
2. [方向导数、梯度与多元极值](#二方向导数梯度与多元极值)
3. [二重积分](#三二重积分)
4. [三重积分](#四三重积分)
5. [曲线与曲面积分(数一)](#五曲线与曲面积分数一)
6. [空间解析几何要点](#六空间解析几何要点)
7. [题型方法映射表](#七题型方法映射表)
8. [易错点汇总](#八易错点汇总)

---

## 一、多元函数的极限、连续与偏导

- 二元极限:沿任意路径趋于同值才存在;**不同路径极限不同 ⇒ 极限不存在**(常用 $y=kx$、$y=x^2$ 路径法);
- **偏导定义**:$f_x(x_0,y_0)=\lim\limits_{\Delta x\to0}\dfrac{f(x_0+\Delta x,y_0)-f(x_0,y_0)}{\Delta x}$——偏导存在只保证"沿坐标轴方向"的变化,与连续互不推出(多元与一元的重大差别);
- **可微**:$\Delta z=A\Delta x+B\Delta y+o(\rho)$,此时 $A=f_x,B=f_y$。关系链:$\underbrace{\text{偏导连续}}_{\text{最强}}\Rightarrow\text{可微}\Rightarrow\left\{\text{连续、偏导存在}\right\}$,箭头均不可逆;
- 混合偏导相等(克莱罗):$f_{xy}=f_{yx}$ 需两者连续。

**复合与隐函数求导**:链式法则"沿线相乘、分线相加";$F(x,y,z)=0$ 隐函数 $\dfrac{\partial z}{\partial x}=-\dfrac{F_x}{F_z}$;方程组确定的隐函数用"两边求导 + 解线性方程组"。

## 二、方向导数、梯度与多元极值

- **方向导数**:$\dfrac{\partial f}{\partial l}=f_x\cos\alpha+f_y\cos\beta$(可微时对任意方向存在);
- **梯度**:$\operatorname{grad}f=(f_x,f_y)$,方向导数最大方向 = 梯度方向,最大值 = $|\operatorname{grad}f|$;
- **无条件极值**:驻点 $f_x=f_y=0$;判别 $AC-B^2$($A=f_{xx},B=f_{xy},C=f_{yy}$):$>0$ 且 $A<0$ 极大、$>0$ 且 $A>0$ 极小、$<0$ 非极值、$=0$ 失效需另判;
- **条件极值(拉格朗日乘数法)**:求 $f$ 在 $g=0$ 下的极值,解 $L=f+\lambda g$ 的驻点方程组;最远/最近点问题常配合"距离平方"简化。

**例题 1**:求 $f(x,y)=x^3+y^3-3xy$ 的极值。

**答案**:$f_x=3x^2-3y=0,f_y=3y^2-3x=0$ ⇒ $(0,0)$ 与 $(1,1)$。$A=6x,B=-3,C=6y$:$(1,1)$ 处 $AC-B^2=36-9>0$ 且 $A>0$ ⇒ 极小值 $f(1,1)=-2$;$(0,0)$ 处 $AC-B^2=-9<0$ 非极值。

## 三、二重积分

- **直角坐标**:$X$ 型 $\int_a^bdx\int_{y_1(x)}^{y_2(x)}f\,dy$;**交换次序**先画域、重写上下限(高频考点);
- **极坐标**($x=r\cos\theta,y=r\sin\theta$,$dxdy=r\,drd\theta$):域为圆/环/扇形,或被积函数含 $x^2+y^2$、$\frac yx$ 时首选;
- **对称性**:域关于 $y$ 轴对称 + $f$ 关于 $x$ 奇 ⇒ 0;偶 ⇒ 半域两倍(轮换同理);**轮换对称性**:$\iint_D f(x,y)=\iint_D f(y,x)$ 当 $D$ 关于 $y=x$ 对称。

**例题 2**:$\displaystyle\iint_D e^{x^2+y^2}d\sigma$,$D:x^2+y^2\le4$。

**答案**:极坐标 $\int_0^{2\pi}d\theta\int_0^2e^{r^2}r\,dr=2\pi\cdot\frac12(e^4-1)=\pi(e^4-1)$。直角坐标下 $e^{x^2}$ 无初等原函数——**被积函数决定坐标选择**。

## 四、三重积分

| 方法 | 适用 | 公式要点 |
|---|---|---|
| 投影法(先一后二) | 一般域 | $\iiint=\iint_{D_{xy}}dxdy\int_{z_1}^{z_2}f\,dz$ |
| 截面法(先二后一) | $f$ 只含 $z$、截面面积易求 | $\int_{c_1}^{c_2}dz\iint_{D(z)}f\,dxdy$ |
| 柱面坐标 | 含 $x^2+y^2$、域为柱 | $dV=r\,drd\theta dz$ |
| 球面坐标 | 域为球/锥,含 $\sqrt{x^2+y^2+z^2}$ | $dV=r^2\sin\varphi\,drd\varphi d\theta$ |

对称性与"形心公式反用"($\iiint_D x\,dV=\bar x\cdot V$)是填空提速利器。

## 五、曲线与曲面积分(数一)

**第一类(对弧长)**:$\int_L f\,ds$,曲线 $ds=\sqrt{1+y'^2}dx$;$f\ge0$ 时是"曲线的质量"。化为参数定积分,下限小于上限。

**第二类(对坐标)**:$\int_LP\,dx+Q\,dy$,与方向有关。核心工具:

- **格林公式**(闭曲线、正向逆时针):$\oint_LPdx+Qdy=\iint_D\left(\dfrac{\partial Q}{\partial x}-\dfrac{\partial P}{\partial y}\right)dxdy$;非闭曲线**补线**再用;内部有奇点(如 $\frac1{x^2+y^2}$)时**挖洞**;
- **平面曲线积分与路径无关** ⇔ $\dfrac{\partial P}{\partial y}=\dfrac{\partial Q}{\partial x}$(单连通域)⇔ 存在 $u$ 使 $du=Pdx+Qdy$;
- **高斯公式**(闭曲面外侧):$\oiint_{\Sigma}Pdydz+Qdzdx+Rdxdy=\iiint_\Omega\left(\dfrac{\partial P}{\partial x}+\dfrac{\partial Q}{\partial y}+\dfrac{\partial R}{\partial z}\right)dV$;非闭补面、方向内侧要变号;
- **斯托克斯公式**:$\oint_L Pdx+Qdy+Rdz=\iint_\Sigma(\operatorname{rot}\vec F)\cdot d\vec S$,空间闭曲线用。

**例题 3**:计算 $\oint_L\dfrac{xdy-ydx}{x^2+y^2}$,$L$ 为 $x^2+y^2=1$ 正向。

**答案**:$P=\frac{-y}{x^2+y^2},Q=\frac{x}{x^2+y^2}$,在圆内处处有定义,代入格林:$\frac{\partial Q}{\partial x}-\frac{\partial P}{\partial y}=\frac{y^2-x^2}{(x^2+y^2)^2}+\frac{x^2-y^2}{(x^2+y^2)^2}=0$?**不能直接得 0**——先化简:在单位圆上 $x^2+y^2=1$,积分 $=\oint xdy-ydx=2\iint dxdy=2\pi$。注意:挖洞法中"奇点在内部"时格林结论 $\oint=\oint$(小圆)$=2\pi$ 才是通用论证。

## 六、空间解析几何要点

| 对象 | 方程 |
|---|---|
| 平面 | $A(x-x_0)+B(y-y_0)+C(z-z_0)=0$,$\vec n=(A,B,C)$ |
| 直线 | $\dfrac{x-x_0}{m}=\dfrac{y-y_0}{n}=\dfrac{z-z_0}{p}$,$\vec s=(m,n,p)$ |
| 点到平面距离 | $\dfrac{\lvert Ax_0+By_0+Cz_0+D\rvert}{\sqrt{A^2+B^2+C^2}}$ |
| 夹角 | $\cos\theta=\dfrac{\lvert\vec n_1\cdot\vec n_2\rvert}{\lvert\vec n_1\rvert\,\lvert\vec n_2\rvert}$;线面 $\sin\theta=\dfrac{\lvert\vec s\cdot\vec n\rvert}{\lvert\vec s\rvert\,\lvert\vec n\rvert}$ |
| 旋转曲面 | $f(x,z)=0$ 绕 $z$ 轴:$f(\pm\sqrt{x^2+y^2},z)=0$ |

## 七、题型方法映射表

| 题型特征 | 首选方法 |
|---|---|
| 二重积分交换次序 | 画域重写上下限 |
| 圆域 + $e^{x^2+y^2}$ | 极坐标 |
| 三重积分 $f(z)$ 型 | 先二后一 |
| 球域 + $x^2+y^2+z^2$ | 球面坐标 |
| 闭曲线第二类曲线积分 | 格林公式 |
| 非闭曲线 | 补线成闭 + 格林,减去补线段 |
| 闭曲面第二类曲面积分 | 高斯公式(注意外侧) |
| 条件极值 | 拉格朗日乘数法 |

## 八、易错点汇总

1. 偏导存在、连续、可微的推出链**只有一个方向**,判断题年年设坑。
2. 二重积分极坐标**别丢 $r$**;三重积分柱面 $r$、球面 $r^2\sin\varphi$ 同理。
3. 格林公式要求**闭曲线取正向**(逆时针),方向错要变号;奇点在内部必须挖洞。
4. 高斯公式取**外侧**,内侧结果变号;非闭曲面要补面且减去补面积分。
5. $AC-B^2=0$ 时判别法失效,不能下"非极值"结论(如 $z=x^3y$ 在原点)。
6. 空间解析几何中两向量夹角公式取绝对值(二面角/线面角范围为 $[0,\frac\pi2]$)。
