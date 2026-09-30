# WebSocket 与长连接（扩展知识点）

> 服务器怎么主动把消息推给浏览器？HTTP 的"请求—响应"模型答不了这道题，WebSocket 是当今的标准答案：**借用一次 HTTP 握手，之后在同一条 TCP 连接上换成双向帧协议**。它把 408 应用层（协议设计）、传输层（TCP 连接管理）两章串成一个真实案例，也是面试"聊天室怎么实现"的标配答案。

**目录**

1. [从轮询到 WebSocket 的演进](#一从轮询到-websocket-的演进)
2. [握手：借 HTTP 的门，换自己的协议](#二握手借-http-的门换自己的协议)
3. [帧格式与掩码](#三帧格式与掩码)
4. [帧编解码实现（可运行 C 代码）](#四帧编解码实现可运行-c-代码)
5. [常考题型与例题](#五常考题型与例题)
6. [易错点与延伸](#六易错点与延伸)

---

## 一、从轮询到 WebSocket 的演进

| 方案 | 原理 | 缺点 |
|---|---|---|
| 短轮询 | 浏览器定时发请求问"有新消息吗" | 延迟=轮询间隔；大量无效请求 |
| 长轮询 | 服务器 hold 住请求直到有消息再响应 | 每次消息仍要重建 HTTP 请求；服务器挂起连接占资源 |
| SSE | 服务器单向流式推送（HTTP 响应不结束） | 只能服务器→浏览器单向 |
| **WebSocket** | 升级为全双工帧协议，一连接终身复用 | 协议稍复杂；需处理断线重连 |

WebSocket 的本质优势：**一次握手，终身全双工**——没有每条消息的 HTTP 头部开销（短轮询每问一次都带全套几百字节头部），且服务器可以随时主动下发。

## 二、握手：借 HTTP 的门，换自己的协议

握手就是一次特殊的 HTTP 请求/响应：

```text
GET /chat HTTP/1.1                     ← 看起来是普通 HTTP
Host: server.example.com
Upgrade: websocket                     ← 请求"升级"协议
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==   ← 随机 16 字节 Base64

HTTP/1.1 101 Switching Protocols       ← 服务器同意换协议
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
```

- `Sec-WebSocket-Key` → `Accept` 的计算是固定配方：**Key 拼接魔法串 `258EAFA5-E914-47DA-95CA-C5AB0DC85B11` 后取 SHA-1 再 Base64**。作用不是加密，而是证明"对端真的懂 WebSocket"——防止普通网页缓存/代理把这个响应误当 HTTP 缓存下来。
- 101 之后，这条 TCP 连接上跑的就**不再是 HTTP**，而是一帧一帧的 WebSocket 帧；断开也由协议自己的关闭帧完成，与 HTTP 无关。

## 三、帧格式与掩码

WebSocket 帧头（最小 2 字节，对比 HTTP 头几百字节）：

```text
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-------+-+-------------+-------------------------------+
|F|R|R|R| opcode|M| Payload len |    扩展长度(可选 2/8 字节)      |
|I|S|S|S|  (4)  |K|   (7 bit)   |                               |
+N-------------+-+-------------+ - - - - - - - - - - - - - - - +
|     掩码密钥（可选 4 字节，客户端→服务器方向必有）                  |
+-------------------------------+-------------------------------+
|                     载荷数据（与掩码逐字节异或）                  |
+---------------------------------------------------------------+
```

三条规则（考点密集区）：

1. **载荷长度三级制**：≤125 直接写 7 位；126～65535 用 7 位值 126 + 后随 16 位；更大用 127 + 64 位。边界值 125/126/65535/65536 是计算题的最爱。
2. **掩码方向性**：客户端→服务器的帧**必须**掩码（载荷与 4 字节密钥循环异或）；服务器→客户端**禁止**掩码。动机：恶意客户端伪造交叉载荷污染代理缓存（缓存投毒防御）。
3. **opcode 分工**：0x1 文本、0x2 二进制、0x8 关闭、0x9/0xA 心跳（ping/pong）——心跳同时兼任 NAT 表项保活（见 [11-NAT类型与内网穿透](11-NAT类型与内网穿透.md) 题型 4）。

## 四、帧编解码实现（可运行 C 代码）

实现客户端方向的"编码一条带掩码的文本帧"与解码还原，并验证 126 字节边界触发 16 位扩展长度：

```c
#include <stdio.h>
#include <string.h>

/* 编码客户端->服务器 masked 文本帧（opcode=0x1），返回帧总长 */
static int wsEncode(const unsigned char *p, int len, const unsigned char mask[4],
                    unsigned char *out) {
    int hd = 0;
    out[hd++] = 0x81;                        /* FIN=1, opcode=1(文本) */
    if (len <= 125) out[hd++] = 0x80 | len;  /* MASK=1 + 7 位长度 */
    else { out[hd++] = 0x80 | 126; out[hd++] = len >> 8; out[hd++] = len & 0xFF; }
    memcpy(out + hd, mask, 4); hd += 4;
    for (int i = 0; i < len; i++) out[hd + i] = p[i] ^ mask[i & 3];
    return hd + len;
}
/* 解码一条 masked 帧，输出载荷，返回载荷长度 */
static int wsDecode(const unsigned char *in, unsigned char *payload) {
    int hd = 2, len = in[1] & 0x7F;
    if (len == 126) { len = (in[2] << 8) | in[3]; hd = 4; }
    const unsigned char *mask = in + hd; hd += 4;
    for (int i = 0; i < len; i++) payload[i] = in[hd + i] ^ mask[i & 3];
    payload[len] = 0;
    return len;
}
int main(void) {
    const char *msg = "408";
    unsigned char mask[4] = {0x12, 0x34, 0x56, 0x78}, frame[256], back[256];
    int n = wsEncode((const unsigned char *)msg, 3, mask, frame);
    printf("编码帧（%d 字节）: ", n);
    for (int i = 0; i < n; i++) printf("%02X ", frame[i]);
    printf("\n");
    int m = wsDecode(frame, back);
    printf("解码出 %d 字节: \"%s\"（与原文%s）\n",
           m, back, strcmp((char *)back, msg) == 0 ? "一致" : "不一致!");

    unsigned char big[130];
    memset(big, 'A', 126);
    n = wsEncode(big, 126, mask, frame);
    printf("126B 载荷的帧头: %02X %02X %02X %02X（len 位 126 触发 16 位扩展，实际长度在后 2 字节）\n",
           frame[0], frame[1], frame[2], frame[3]);
    return 0;
}
```

**运行输出**（实测）：

```text
编码帧（9 字节）: 81 83 12 34 56 78 26 04 6E 
解码出 3 字节: "408"（与原文一致）
126B 载荷的帧头: 81 FE 00 7E（len 位 126 触发 16 位扩展，实际长度在后 2 字节）
```

逐字节对账：`81` = FIN+文本；`83` = 掩码位 1 + 长度 3；载荷 `40 8` 三字节异或密钥 `12 34 56` 得 `26 04 6E`，解码再异或一次还原——**掩码就是同密钥异或两次**。126 字节时长度位写 `FE`（掩码 1 + 126 标记），真实长度 `00 7E` 放进扩展字段。

## 五、常考题型与例题

**题型 1：帧长度计算**

例 1：载荷 400 字节的帧，头部共几字节？65 000 字节呢？
解：400 落在 126～65535 → 2 字节基本头 + 2 字节扩展长度 + 4 字节掩码 = **8 字节**（客户端方向）；65000 仍在 16 位区间，同为 8 字节。若 70 000 字节 → 2+8+4 = 14 字节。

**题型 2：方案选型**

例 2：股票行情推送（服务器→浏览器、高频、单向）选 SSE 还是 WebSocket？
解：单向需求 SSE 足够——基于纯 HTTP、自动重连、实现简单；需要双向（如同时订阅/退订指令）才值得上 WebSocket。"选型合理即可"是这类题的给分点。

**题型 3：握手判断**

- 101 响应后该 TCP 连接仍可继续处理其他 HTTP 请求——错，连接已让渡给 WebSocket 协议；
- Sec-WebSocket-Key 用于加密后续数据——错，只是握手校验；加密靠 `wss://`（TLS 之上）；
- WebSocket 可以经过反向代理——对，但代理需支持 Upgrade 头透传。

**题型 4：心跳与保活**

例 4：移动网络下 WebSocket 常隔 30 秒发一次 ping，为什么？
解：两个动机：① 中间 NAT/防火墙的表项有老化时间，静默连接会被拆（NAT 表项联动）；② 尽早发现半开连接（TCP 层察觉断连可能要等很久），及时触发重连。

## 六、易错点与延伸

1. **WebSocket 不是"HTTP 长连接"**：握手借 HTTP，数据帧与 HTTP 完全两套；"基于 HTTP 的长连接"描述的是 SSE/长轮询。
2. **掩码有方向**：只有客户端→服务器方向掩码；两边都掩码或都不掩码都是错的。
3. **125/126 边界别背反**：125 用 7 位直写，126 是"扩展长度"的转义标记，不是"126 字节要扩展"——127 字节才开始真正占扩展字段？不，126～65535 都用 16 位扩展，125 是 7 位直写的上限。
4. **与 408 主线的挂钩**：握手升级体现应用层协议协商思想；一条连接全双工复用是 TCP 全双工特性的落地；帧定界（长度字段）与 TCP 粘包处理同源——自设协议时用"长度前缀"，正是本题帧头的思路（见 [13-计算机网络协议与TCP详解](../../13-计算机网络协议与TCP详解/README.md) 主线）。
5. **HTTP/2 与 HTTP/3 视角**：HTTP/2 的服务器推送 ≠ WebSocket 的双向通道；QUIC 之上 WebSocket 仍在演进（WebTransport）——与 [05-HTTP演进与QUIC](05-HTTP演进与QUIC.md) 对读可覆盖"协议演进"类全部考题。

---

*关联：TCP 连接管理与粘包见 [13-计算机网络协议与TCP详解](../../13-计算机网络协议与TCP详解/README.md)；HTTP/2·QUIC 见 [05-HTTP演进与QUIC](05-HTTP演进与QUIC.md)；NAT 保活见 [11-NAT类型与内网穿透](11-NAT类型与内网穿透.md)。*
