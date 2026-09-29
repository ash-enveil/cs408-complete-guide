# 01 HTTPS与TLS握手流程

> HTTPS = HTTP + TLS：在 TCP 之上加一层安全握手，再走 HTTP（`04` 题 1）。

## 一、HTTP vs HTTPS

| 维度 | HTTP | HTTPS |
|---|---|---|
| 端口 | **80** | **443** |
| 加密 | 明文 | TLS 加密（机密性+完整性+认证） |
| 握手 | TCP 三次握手 | TCP 三次握手 + **TLS 握手** |
| 性能 | 快 | 多 1–2 个 RTT |

**易错点**：
1. HTTPS 端口是 **443**——「HTTPS 用 80」错；
2. HTTPS 在**传输层 TCP 之上、应用层 HTTP 之下**——「HTTPS 替代 TCP」错；
3. HTTPS 默认走 TLS **1.2/1.3**——「HTTPS=HTTP+SSL 且永不更新」错。

## 二、TLS 握手流程（完整握手，TLS 1.2）

```
① ClientHello          （客户端：支持的版本/加密套件/随机数）
② ServerHello + 证书    （服务器：选定套件/随机数 + 证书）
③ 客户端验证证书 + 生成预主密钥
   用服务器公钥加密预主密钥 → ClientKeyExchange
④ 双方各自计算会话密钥（预主密钥+两随机数）
⑤ ChangeCipherSpec + Finished（互相确认，之后数据用会话密钥对称加密）
```

RTT 开销（程序复核 ✓）：TLS 1.2 完整握手 ≈ **2 RTT**；TLS 1.3 ≈ **1 RTT**（0-RTT 恢复可省）。

**易错点**：
1. 证书在**第②步**随 ServerHello 发——「证书在第④步」错；
2. 预主密钥用**服务器公钥**加密——「用服务器私钥」错；
3. 数据加密用**会话密钥（对称）**——「数据用 RSA 逐块加密」错（慢）。

## 三、RTT 计算（`04` 题 1）

4 对象（HTML+3 图）、RTT=100ms（程序复核 ✓）：
```
HTTP/1.1 持久非流水线：TCP 握手 1 + 每对象 1 = 5 RTT = 500ms
HTTPS TLS1.2：TCP 1 + TLS 2 + 每对象 1 = 7 RTT = 700ms（1.4 倍）
HTTPS TLS1.3：TCP 1 + TLS 1 + 每对象 1 = 6 RTT = 600ms（1.2 倍）
```

**易错点**：TLS 握手在 **TCP 已建立后**进行——「TLS 与 TCP 握手并行省 RTT」错。

> 一句话总结：**HTTPS=443 端口、TLS 在 TCP 之上握手（1.2 完整 2 RTT/1.3 约 1 RTT）；HTTP 5 RTT 场景 HTTPS 增至 7 RTT（1.4 倍）——安全代价是时延**。
