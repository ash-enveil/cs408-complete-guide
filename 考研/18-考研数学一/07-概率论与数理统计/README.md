# 07-概率论与数理统计

> 概率统计约 33 分:选择填空考概念辨析,解答大题固定在"二维随机变量+数字特征"与"参数估计"。公式密度全书最高,务必以"公式表+典型模型"方式记忆。

- [x] 章节主体完成(概念 + 公式表 + 方法表 + 例题)
- [ ] 错题整理

## 目录

1. [随机事件与概率](#一随机事件与概率)
2. [一维随机变量](#二一维随机变量)
3. [二维随机变量](#三二维随机变量)
4. [数字特征](#四数字特征)
5. [大数定律与中心极限定理](#五大数定律与中心极限定理)
6. [数理统计基础](#六数理统计基础)
7. [参数估计](#七参数估计)
8. [题型方法映射表](#八题型方法映射表)
9. [易错点汇总](#九易错点汇总)

---

## 一、随机事件与概率

- 加法 $P(A\cup B)=P(A)+P(B)-P(AB)$;减法 $P(A-B)=P(A)-P(AB)$;对偶 $\overline{A\cup B}=\bar A\bar B$;
- **条件概率** $P(B|A)=\dfrac{P(AB)}{P(A)}$;乘法公式 $P(AB)=P(A)P(B|A)$;
- **全概率公式**:$P(B)=\sum P(A_i)P(B|A_i)$(完备事件组);**贝叶斯公式**(逆概率):$P(A_j|B)=\dfrac{P(A_j)P(B|A_j)}{\sum P(A_i)P(B|A_i)}$;
- 独立:$P(AB)=P(A)P(B)$;$A,B$ 独立则 $\bar A,\bar B$ 等对也独立。

**例题 1**:某厂甲乙两流水线产量比 2:1,次品率分别为 3% 与 6%。任取一件为次品,它来自甲线的概率?

**答案**:$P(甲次)=\frac23\cdot\frac3{100}=\frac2{100}$,$P(乙次)=\frac13\cdot\frac6{100}=\frac2{100}$,$P(次)=\frac4{100}$;贝叶斯 $P(甲|次)=\dfrac{2/100}{4/100}=\dfrac12$。

## 二、一维随机变量

$F(x)=P(X\le x)$:右连续、单调不减、$F(-\infty)=0,F(+\infty)=1$;连续型 $P(a<X\le b)=F(b)-F(a)$,单点概率为 0。

**八大分布表**:

| 分布 | 记号 | 分布律/密度 | $E$ | $D$ |
|---|---|---|---|---|
| 0-1 | — | $p^x(1-p)^{1-x}$ | $p$ | $p(1-p)$ |
| 二项 | $B(n,p)$ | $C_n^kp^k(1-p)^{n-k}$ | $np$ | $np(1-p)$ |
| 泊松 | $P(\lambda)$ | $\dfrac{\lambda^k}{k!}e^{-\lambda}$ | $\lambda$ | $\lambda$ |
| 几何 | — | $q^{k-1}p$ | $\dfrac1p$ | $\dfrac{1-p}{p^2}$ |
| 均匀 | $U(a,b)$ | $\dfrac1{b-a}$ | $\dfrac{a+b}2$ | $\dfrac{(b-a)^2}{12}$ |
| 指数 | $E(\lambda)$ | $\lambda e^{-\lambda x}(x>0)$ | $\dfrac1\lambda$ | $\dfrac1{\lambda^2}$ |
| 正态 | $N(\mu,\sigma^2)$ | $\dfrac1{\sqrt{2\pi}\sigma}e^{-\frac{(x-\mu)^2}{2\sigma^2}}$ | $\mu$ | $\sigma^2$ |

- 指数分布**无记忆性**:$P(X>s+t|X>s)=P(X>t)$;
- 正态标准化 $X\sim N(\mu,\sigma^2)\Rightarrow\dfrac{X-\mu}{\sigma}\sim N(0,1)$;对称性 $P(|X|<a)=2\Phi(a)-1$;
- 随机变量函数 $Y=g(X)$ 的分布:离散直接列表;连续型用**分布函数法**,单调时公式法 $f_Y(y)=f_X(h(y))|h'(y)|$。

## 三、二维随机变量

- 联合分布函数 $F(x,y)=P(X\le x,Y\le y)$;边缘 = 联合"求和/积分";
- 条件分布 $P(X=x|Y=y)=\dfrac{P(X=x,Y=y)}{P(Y=y)}$;
- **独立** ⇔ 联合 = 边缘乘积(所有点验证);
- 二维正态 $N(\mu_1,\mu_2;\sigma_1^2,\sigma_2^2;\rho)$:边缘均为正态、$\rho=0$ ⇔ 独立(仅二维正态有此等价!);
- 二维连续函数 $Z=g(X,Y)$:分布函数法 $F_Z(z)=P(g\le z)$;和的密度卷积 $f_Z(z)=\int f_X(x)f_Y(z-x)dx$;$\max/\min$:$F_{\max}=F_XF_Y$(独立),$F_{\min}=1-(1-F_X)(1-F_Y)$。

**例题 2**:$X,Y$ 独立且同服从 $U(0,1)$,求 $Z=X+Y$ 的密度。

**答案**:卷积得 $f_Z(z)=\begin{cases}z,&0<z<1\\2-z,&1\le z<2\\0,&\text{其他}\end{cases}$(三角形分布)。

## 四、数字特征

$$E(X),\quad D(X)=E(X^2)-E^2(X),\quad E(XY)=E(X)E(Y)\ (\text{独立}),\quad \operatorname{Cov}(X,Y)=E(XY)-E(X)E(Y)$$

$$\rho_{XY}=\frac{\operatorname{Cov}(X,Y)}{\sqrt{DX}\sqrt{DY}},\qquad D(X\pm Y)=DX+DY\pm2\operatorname{Cov}(X,Y)$$

- Cov 运算:$\operatorname{Cov}(X,a)=0$、$\operatorname{Cov}(aX,bY)=ab\operatorname{Cov}(X,Y)$、双线性;
- $|\rho|=1$ ⇔ 存在线性关系;$\rho=0$ 不相关,**不相关 ⇏ 独立**(二维正态除外);
- 常用:$E(\sum X_i)=\sum EX_i$ 恒成立;$D(\sum X_i)$ 只在独立时才有方差相加。

**例题 3**:$X\sim B(4,\frac12)$,求 $E(X^2)$。

**答案**:$E=2$,$D=4\cdot\frac12\cdot\frac12=1$ ⇒ $E(X^2)=D+E^2=5$。

## 五、大数定律与中心极限定理

- 切比雪夫不等式:$P(|X-E X|\ge\varepsilon)\le\dfrac{DX}{\varepsilon^2}$;
- 大数定律(依概率收敛 $\frac{\bar X_n}{n}\to\mu$):切比雪夫 / 辛钦(独立同分布 + $EX$ 存在)/ 伯努利(频率 → 概率);
- **列维–林德伯格 CLT**:$X_i$ 独立同分布,$EX=\mu,DX=\sigma^2$,则 $\dfrac{\sum X_i-n\mu}{\sqrt n\,\sigma}\xrightarrow{近似}N(0,1)$;棣莫弗–拉普拉斯:二项的正态近似。

**例题 4**:某系统需 100 个元件同时正常,每个可靠率 0.9 且独立,求系统正常(全部正常)的概率近似值。

**答案**:$X\sim B(100,0.9)$,$EX=90,DX=9$;CLT:$P(X=100)=P\left(\dfrac{X-90}{3}\ge\dfrac{10}{3}\right)\approx1-\Phi(3.33)\approx0.0004$。

## 六、数理统计基础

- 总体 $X$ 样本 $X_1,\dots,X_n$:独立同总体分布;**样本均值** $\bar X=\frac1n\sum X_i$,**样本方差** $S^2=\dfrac1{n-1}\sum(X_i-\bar X)^2$(分母 $n-1$!);
- 正态总体核心结论:$\bar X\sim N\left(\mu,\dfrac{\sigma^2}n\right)$,$\dfrac{(n-1)S^2}{\sigma^2}\sim\chi^2(n-1)$,且 $\bar X$ 与 $S^2$ **独立**;
- 三大分布:$\chi^2(n)$、$t(n)=\dfrac{N(0,1)}{\sqrt{\chi^2(n)/n}}$、$F(n_1,n_2)=\dfrac{\chi^2(n_1)/n_1}{\chi^2(n_2)/n_2}$;$t^2\sim F(1,n)$;$1/F(n_1,n_2)\sim F(n_2,n_1)$。

## 七、参数估计

- **矩估计**:样本矩 = 总体矩,解出参数(一个参数用 $E X=\bar X$);
- **最大似然估计**:似然 $L(\theta)=\prod f(x_i;\theta)$,取对数、求导、解驻点;单调参数在边界取(如均匀分布 $U(0,\theta)$ 的 $\hat\theta=\max X_i$);
- 估计量评选:无偏性 $E\hat\theta=\theta$(注意 $E(S^2)=\sigma^2$ 而 $E\left(\frac1n\sum(X_i-\bar X)^2\right)=\frac{n-1}{n}\sigma^2$)、有效性(方差更小)、一致性;
- 置信区间(数一):$\sigma^2$ 已知时 $\mu$ 的 $1-\alpha$ 置信区间 $\bar X\pm\dfrac{\sigma}{\sqrt n}z_{\alpha/2}$;$\sigma^2$ 未知用 $t$ 分布。

**例题 5**:$X\sim E(\lambda)$,$x_1,\dots,x_n$ 为样本,求 $\lambda$ 的最大似然估计。

**答案**:$L=\prod\lambda e^{-\lambda x_i}=\lambda^ne^{-\lambda\sum x_i}$,$\ln L=n\ln\lambda-\lambda\sum x_i$,令导数 $\frac n\lambda-\sum x_i=0$ ⇒ $\hat\lambda=\dfrac{1}{\bar X}$。

## 八、题型方法映射表

| 题型特征 | 首选方法 |
|---|---|
| "任取一件…来自哪条线" | 全概率 + 贝叶斯 |
| $n$ 重伯努利求概率 | 二项分布;大 n 用泊松/正态近似 |
| 求 $Y=g(X)$ 的密度 | 分布函数法(万能) |
| 求 $\max/\min$ 分布 | 独立时 $F_XF_Y$ / $1-(1-F_X)(1-F_Y)$ |
| 已知独立求 $D(X±Y)$ | 方差公式 + Cov=0 |
| 证不相关但非独立 | 算 $\rho=0$ + 联合≠边缘乘积 |
| 正态总体样本函数 | 三大分布标准化套路 |
| 离散型参数估计 | 矩估计(总体均值=样本均值) |

## 九、易错点汇总

1. 连续型单点概率 $P(X=a)=0$,但 $\{X=a\}$ 不是不可能事件;分布函数是**右**连续。
2. 二维正态"不相关 ⇔ 独立"是特例;一般分布不相关推不出独立。
3. $D(X\pm Y)=DX+DY$ 仅在**独立**(或不相关)时成立;"独立"二字写进过程。
4. 样本方差分母是 $n-1$;正态总体 $\bar X$ 与 $S^2$ 独立这一结论在构造 $t$ 分布时必需。
5. 最大似然函数别忘**连乘**;取对数后再求导;边界型参数(均匀分布)导数为零解不出,取最值点。
6. 估计量 $E(S^2)=\sigma^2$ 无偏,而 $E(S)=\sigma$ 未必成立(有偏)——概念题常考。
