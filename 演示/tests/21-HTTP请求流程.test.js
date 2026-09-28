/**
 * 测试覆盖演示：21-HTTP请求完整流程.html
 * 考点：
 *  1. 完整 8 阶段：URL解析 → DNS → TCP握手 → 发送请求 → 服务器处理 → 返回响应 → TCP挥手 → 浏览器渲染
 *  2. 阶段顺序固定
 *  3. URL 拆分（协议/主机/端口/路径/查询）
 *  4. TCP 三次握手状态机：SYN_SENT / SYN_RCVD / ESTABLISHED
 *  5. TCP 四次挥手状态机：FIN_WAIT_1 / CLOSE_WAIT / FIN_WAIT_2 / LAST_ACK / TIME_WAIT
 *  6. 进度推进 0 到 8
 */

import { test } from 'node:test';
import assert from 'node:assert/strict';

/* ============ 阶段定义数据（从 HTML 提取，去除 Vue 响应式） ============ */
const stages = [
  {
    name: 'URL 解析',
    shortName: 'URL解析',
    desc: '浏览器将用户输入的 URL 拆解为协议、主机、端口、路径、查询参数等组成部分。',
    points: ['协议决定后续是否走 TLS 加密通道', '主机名是域名，需要 DNS 解析为 IP'],
    protocols: ['HTTP', 'HTTPS', 'URI']
  },
  {
    name: 'DNS 解析',
    shortName: 'DNS解析',
    desc: '将域名解析为 IP 地址。查询顺序：浏览器缓存 → OS 缓存 → hosts → 本地 DNS → 根 → 顶级 → 权威。',
    points: ['DNS 默认使用 UDP 53 端口', '递归 vs 迭代'],
    protocols: ['DNS', 'UDP', 'TCP（区域传送）']
  },
  {
    name: '建立连接',
    shortName: '三次握手',
    desc: 'TCP 三次握手建立可靠连接，HTTPS 还需在 TCP 之上完成 TLS 握手。',
    points: ['SYN 同步位', '三次握手目的：同步双方序列号'],
    protocols: ['TCP', 'TLS/SSL', 'IP', 'ARP']
  },
  {
    name: '发送请求',
    shortName: '发送请求',
    desc: '浏览器构造 HTTP 请求报文：请求行 + 请求头 + 空行 + 请求体。',
    points: ['请求行：方法 + URI + HTTP 版本', 'Host 头是 HTTP/1.1 必填项'],
    protocols: ['HTTP', 'HTTPS', 'TCP']
  },
  {
    name: '服务器处理',
    shortName: '服务器处理',
    desc: '请求经反向代理转发到应用服务器，执行业务逻辑、查询数据库。',
    points: ['反向代理：负载均衡、静态缓存', '数据库访问 ORM'],
    protocols: ['HTTP', 'FastCGI', 'MySQL', 'Redis']
  },
  {
    name: '返回响应',
    shortName: '返回响应',
    desc: '服务器返回 HTTP 响应：状态行 + 响应头 + 空行 + 响应体。',
    points: ['状态行：HTTP/1.1 200 OK', 'Content-Type 决定浏览器如何解析'],
    protocols: ['HTTP', 'HTTPS']
  },
  {
    name: '断开连接',
    shortName: '四次挥手',
    desc: 'TCP 四次挥手释放连接。HTTP/1.1 默认 keep-alive 可复用连接。',
    points: ['FIN 释放位', '四次原因：TCP 全双工'],
    protocols: ['TCP', 'HTTP']
  },
  {
    name: '浏览器渲染',
    shortName: '浏览器渲染',
    desc: 'DOM 树 → CSSOM 树 → 渲染树 → 布局 → 绘制 → 合成。',
    points: ['DOM 树', 'CSSOM 树', '渲染树'],
    protocols: ['HTML', 'CSS', 'JS', 'DOM']
  }
];

/* ============ URL 解析逻辑（从 HTML 模板提取为纯函数） ============ */
function parseUrl(url) {
  // 简化版 URL 解析：协议://主机:端口/路径?查询
  const result = { protocol: '', host: '', port: '', path: '', query: '' };
  const protoMatch = url.match(/^([a-z]+):\/\//i);
  if (protoMatch) {
    result.protocol = protoMatch[1];
    url = url.slice(protoMatch[0].length);
  }
  // 主机+端口
  const hostMatch = url.match(/^([^:/]+)/i);
  if (hostMatch) {
    result.host = hostMatch[1];
    url = url.slice(hostMatch[0].length);
  }
  // 端口
  const portMatch = url.match(/^:(\d+)/);
  if (portMatch) {
    result.port = portMatch[1];
    url = url.slice(portMatch[0].length);
  }
  // 路径
  const pathMatch = url.match(/^([^?]*)/);
  if (pathMatch) {
    result.path = pathMatch[1];
    url = url.slice(pathMatch[0].length);
  }
  // 查询
  if (url.startsWith('?')) {
    result.query = url;
  }
  return result;
}

/* ============ TCP 三次握手状态机（从 HTML drawTcpHandshake 提取） ============ */
const tcpHandshakeStates = [
  { y: 70,  from: 'client', to: 'server',  label: 'SYN seq=x',             clientState: 'SYN_SENT',  serverState: 'SYN_RCVD' },
  { y: 130, from: 'server', to: 'client',  label: 'SYN+ACK seq=y ack=x+1', clientState: 'ESTABLISHED', serverState: 'SYN_RCVD' },
  { y: 190, from: 'client', to: 'server',  label: 'ACK ack=y+1',           clientState: 'ESTABLISHED', serverState: 'ESTABLISHED' }
];

/* ============ TCP 四次挥手状态机（从 HTML drawTcpFin 提取） ============ */
const tcpFinStates = [
  { y: 70,  from: 'active', to: 'passive', label: 'FIN seq=u',     activeState: 'FIN_WAIT_1', passiveState: 'CLOSE_WAIT' },
  { y: 120, from: 'passive', to: 'active', label: 'ACK ack=u+1',   activeState: 'FIN_WAIT_2', passiveState: 'CLOSE_WAIT' },
  { y: 170, from: 'passive', to: 'active', label: 'FIN seq=v',     activeState: 'FIN_WAIT_2', passiveState: 'LAST_ACK' },
  { y: 220, from: 'active', to: 'passive', label: 'ACK ack=v+1',   activeState: 'TIME_WAIT 2MSL', passiveState: 'CLOSED' }
];

/* ============ 进度推进逻辑（从 HTML progressPercent 提取） ============ */
function progressPercent(currentStage, total) {
  return (currentStage + 1) / total * 100;
}

/* ============ 测试用例 ============ */

// 测试1：阶段总数为 8
test('阶段总数为 8', () => {
  assert.equal(stages.length, 8);
});

// 测试2：阶段顺序必须固定
test('阶段顺序：URL解析→DNS→TCP握手→发送请求→服务器处理→返回响应→TCP挥手→浏览器渲染', () => {
  const expected = [
    'URL 解析', 'DNS 解析', '建立连接', '发送请求',
    '服务器处理', '返回响应', '断开连接', '浏览器渲染'
  ];
  const actual = stages.map(s => s.name);
  assert.deepEqual(actual, expected);
});

// 测试3：每个阶段都有 name/shortName/desc/points/protocols 字段
test('每个阶段包含 name/shortName/desc/points/protocols', () => {
  stages.forEach((s, i) => {
    assert.ok(typeof s.name === 'string' && s.name.length > 0, `阶段 ${i} 缺少 name`);
    assert.ok(typeof s.shortName === 'string', `阶段 ${i} 缺少 shortName`);
    assert.ok(typeof s.desc === 'string', `阶段 ${i} 缺少 desc`);
    assert.ok(Array.isArray(s.points) && s.points.length > 0, `阶段 ${i} 缺少 points`);
    assert.ok(Array.isArray(s.protocols) && s.protocols.length > 0, `阶段 ${i} 缺少 protocols`);
  });
});

// 测试4：URL 解析——协议、主机、端口、路径、查询拆分
test('URL 解析：协议、主机、端口、路径、查询拆分正确', () => {
  const u = parseUrl('https://www.example.com:443/index.html?q=408');
  assert.equal(u.protocol, 'https');
  assert.equal(u.host, 'www.example.com');
  assert.equal(u.port, '443');
  assert.equal(u.path, '/index.html');
  assert.equal(u.query, '?q=408');
});

// 测试5：URL 解析——无端口的 URL
test('URL 解析：无端口时 port 为空', () => {
  const u = parseUrl('http://example.com/path');
  assert.equal(u.protocol, 'http');
  assert.equal(u.host, 'example.com');
  assert.equal(u.port, '');
  assert.equal(u.path, '/path');
  assert.equal(u.query, '');
});

// 测试6：URL 解析——无查询字符串
test('URL 解析：无查询时 query 为空', () => {
  const u = parseUrl('https://www.example.com/path');
  assert.equal(u.query, '');
});

// 测试7：TCP 三次握手状态机：3 个报文
test('TCP 三次握手有 3 个报文', () => {
  assert.equal(tcpHandshakeStates.length, 3);
});

// 测试8：TCP 三次握手状态：SYN_SENT → SYN_RCVD → ESTABLISHED
test('TCP 三次握手状态：SYN_SENT, SYN_RCVD, ESTABLISHED', () => {
  assert.equal(tcpHandshakeStates[0].clientState, 'SYN_SENT');
  assert.equal(tcpHandshakeStates[0].serverState, 'SYN_RCVD');
  assert.equal(tcpHandshakeStates[2].clientState, 'ESTABLISHED');
  assert.equal(tcpHandshakeStates[2].serverState, 'ESTABLISHED');
});

// 测试9：TCP 三次握手：第1报文 SYN 来自客户端
test('TCP 三次握手：第1报文 SYN 来自客户端到服务端', () => {
  assert.equal(tcpHandshakeStates[0].from, 'client');
  assert.equal(tcpHandshakeStates[0].to, 'server');
  assert.ok(tcpHandshakeStates[0].label.includes('SYN'));
});

// 测试10：TCP 四次挥手状态机：4 个报文
test('TCP 四次挥手有 4 个报文', () => {
  assert.equal(tcpFinStates.length, 4);
});

// 测试11：TCP 四次挥手状态：FIN_WAIT_1 → FIN_WAIT_2 → TIME_WAIT
test('TCP 四次挥手状态：FIN_WAIT_1, FIN_WAIT_2, TIME_WAIT', () => {
  assert.equal(tcpFinStates[0].activeState, 'FIN_WAIT_1');
  assert.equal(tcpFinStates[1].activeState, 'FIN_WAIT_2');
  assert.equal(tcpFinStates[3].activeState, 'TIME_WAIT 2MSL');
  assert.equal(tcpFinStates[0].passiveState, 'CLOSE_WAIT');
  assert.equal(tcpFinStates[2].passiveState, 'LAST_ACK');
});

// 测试12：TCP 四次挥手：被动方先 ACK 再 FIN
test('TCP 四次挥手：被动方先 ACK（第2报文）再 FIN（第3报文）', () => {
  assert.equal(tcpFinStates[1].label, 'ACK ack=u+1');
  assert.equal(tcpFinStates[2].label, 'FIN seq=v');
});

// 测试13：进度推进——从 0 到 8 逐步推进
test('进度推进：progressPercent 从 12.5% 递增到 100%', () => {
  assert.equal(progressPercent(0, 8), 12.5);
  assert.equal(progressPercent(3, 8), 50);
  assert.equal(progressPercent(7, 8), 100);
});

// 测试14：阶段 shortName 与 name 对应正确
test('shortName 与 name 对应', () => {
  assert.equal(stages[0].shortName, 'URL解析');
  assert.equal(stages[1].shortName, 'DNS解析');
  assert.equal(stages[2].shortName, '三次握手');
  assert.equal(stages[6].shortName, '四次挥手');
  assert.equal(stages[7].shortName, '浏览器渲染');
});

// 测试15：阶段 7（浏览器渲染）涉及 DOM/CSSOM/渲染树三步
test('阶段7 浏览器渲染：包含 DOM/CSSOM/渲染树 三步', () => {
  const points = stages[7].points.join(',');
  assert.ok(points.includes('DOM'));
  assert.ok(points.includes('CSSOM'));
  assert.ok(points.includes('渲染树'));
});
