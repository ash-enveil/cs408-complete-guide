/**
 * 测试覆盖演示：22-DNS解析过程.html
 * 考点：
 *  1. DNS 层次结构：客户端 → 本地DNS → 根 → 顶级 → 权威
 *  2. 递归 vs 迭代两种查询模式
 *  3. 域名解析：TLD/SLD/子域拆分
 *  4. 缓存层次：4 层（浏览器/OS/hosts/本地DNS）
 *  5. DNS 记录类型：A/AAAA/CNAME/MX/NS/PTR/TXT/SOA
 *  6. 步骤生成：对给定域名生成正确的查询步骤序列
 */

import { test } from 'node:test';
import assert from 'node:assert/strict';

/* ============ DNS 树形结构数据（从 HTML 提取） ============ */
const treeData = {
  name: '客户端',
  type: 'client',
  ip: '192.168.1.10',
  children: [
    {
      name: '本地 DNS 服务器',
      type: 'local',
      ip: '8.8.8.8',
      children: [
        {
          name: '根域名服务器 (.)',
          type: 'root',
          ip: 'a.root-servers.net',
          children: [
            {
              name: '顶级域 .com',
              type: 'tld',
              ip: 'a.gtld-servers.net',
              children: [
                {
                  name: '权威 example.com',
                  type: 'authoritative',
                  ip: 'ns.example.com',
                  children: [
                    { name: 'IP: 1.2.3.4', type: 'ip', ip: '1.2.3.4' }
                  ]
                }
              ]
            },
            {
              name: '顶级域 .cn',
              type: 'tld',
              ip: 'a.dns.cn',
              children: [
                { name: '权威 example.cn', type: 'authoritative', ip: 'ns.example.cn' }
              ]
            },
            {
              name: '顶级域 .org',
              type: 'tld',
              ip: 'a0.org.afilias-nst.info',
              children: [
                { name: '权威 example.org', type: 'authoritative', ip: 'ns.example.org' }
              ]
            }
          ]
        }
      ]
    }
  ]
};

/* ============ 解析步骤生成函数（从 HTML buildSteps 提取） ============ */
function buildSteps(domain, mode) {
  const parts = domain.split('.').filter(Boolean);
  const tld = parts.length >= 2 ? parts[parts.length - 1] : 'com';
  const sld = parts.length >= 2 ? parts[parts.length - 2] : 'example';
  const rootName = '根域名服务器 (.)';
  const tldName = `顶级域 .${tld}`;
  const authName = `权威 ${sld}.${tld}`;
  const ip = '1.2.3.4';

  if (mode === 'recursive') {
    return [
      { from: '客户端', to: '本地 DNS 服务器', label: `查询 ${domain}`, query: domain, ns: '→ 委托本地DNS递归查询', cache: 'miss', cacheLayer: 'local' },
      { from: '本地 DNS 服务器', to: rootName, label: '查询根 NS', query: domain, ns: `返回 .${tld} 顶级 NS`, cache: 'miss' },
      { from: '本地 DNS 服务器', to: tldName, label: '查询顶级', query: domain, ns: `返回 ${sld}.${tld} 权威 NS`, cache: 'miss' },
      { from: '本地 DNS 服务器', to: authName, label: '查询权威', query: domain, ns: `返回 IP: ${ip}`, cache: 'miss', isAnswer: true },
      { from: authName, to: '本地 DNS 服务器', label: 'IP 返回', query: domain, ns: ip, cache: 'miss' },
      { from: '本地 DNS 服务器', to: '客户端', label: 'IP 返回', query: domain, ns: ip, cache: 'miss', isAnswer: true }
    ];
  } else {
    return [
      { from: '客户端', to: '本地 DNS 服务器', label: `查询 ${domain}`, query: domain, ns: '→ 委托本地DNS迭代查询', cache: 'miss', cacheLayer: 'local' },
      { from: '本地 DNS 服务器', to: rootName, label: '迭代查询根', query: domain, ns: `返回 .${tld} 顶级 NS 地址`, cache: 'miss', isIterative: true },
      { from: '本地 DNS 服务器', to: tldName, label: '迭代查询顶级', query: domain, ns: `返回 ${sld}.${tld} 权威 NS 地址`, cache: 'miss', isIterative: true },
      { from: '本地 DNS 服务器', to: authName, label: '迭代查询权威', query: domain, ns: `返回 IP: ${ip}`, cache: 'miss', isIterative: true, isAnswer: true },
      { from: '本地 DNS 服务器', to: '客户端', label: 'IP 返回', query: domain, ns: ip, cache: 'miss', isAnswer: true }
    ];
  }
}

/* ============ 缓存层次（从 HTML cacheLayers 提取） ============ */
const cacheLayers = [
  { id: 'browser', name: '浏览器 DNS 缓存', ttl: '~60s' },
  { id: 'os', name: 'OS DNS 缓存', ttl: '系统级' },
  { id: 'hosts', name: 'hosts 文件', ttl: '/etc/hosts' },
  { id: 'local', name: '本地 DNS 缓存', ttl: 'ISP/企业' }
];

/* ============ DNS 记录类型数据（从 HTML 提取） ============ */
const dnsRecordTypes = [
  { code: 'A',    desc: '域名 → IPv4 地址' },
  { code: 'AAAA', desc: '域名 → IPv6 地址（quad-A）' },
  { code: 'CNAME', desc: '别名记录，指向另一域名' },
  { code: 'MX',   desc: '邮件交换服务器，带优先级' },
  { code: 'NS',   desc: '该域的权威服务器' },
  { code: 'PTR',  desc: 'IP → 域名（反向解析）' },
  { code: 'TXT',  desc: '任意文本，SPF/DKIM 校验用' },
  { code: 'SOA',  desc: '起始授权，含管理员邮箱与序列号' }
];

/* ============ 测试用例 ============ */

// 测试1：DNS 层次结构——根节点是客户端
test('DNS 层次结构：根节点是客户端', () => {
  assert.equal(treeData.name, '客户端');
  assert.equal(treeData.type, 'client');
});

// 测试2：DNS 层次结构——客户端 → 本地DNS → 根 → 顶级 → 权威 → IP
test('层次：客户端 → 本地DNS → 根 → 顶级 → 权威 → IP', () => {
  assert.ok(treeData.children, '客户端应有子节点');
  const local = treeData.children[0];
  assert.equal(local.name, '本地 DNS 服务器');
  assert.equal(local.type, 'local');

  const root = local.children[0];
  assert.equal(root.name, '根域名服务器 (.)');
  assert.equal(root.type, 'root');

  const tld = root.children[0];
  assert.equal(tld.type, 'tld');
  assert.ok(tld.name.includes('顶级域'));

  const auth = tld.children[0];
  assert.equal(auth.type, 'authoritative');

  const ip = auth.children[0];
  assert.equal(ip.type, 'ip');
});

// 测试3：根 DNS 下有多个顶级域（.com, .cn, .org）
test('根服务器下有 3 个顶级域 (.com, .cn, .org)', () => {
  const root = treeData.children[0].children[0];
  assert.equal(root.children.length, 3);
  const tldNames = root.children.map(c => c.name);
  assert.ok(tldNames.some(n => n.includes('.com')));
  assert.ok(tldNames.some(n => n.includes('.cn')));
  assert.ok(tldNames.some(n => n.includes('.org')));
});

// 测试4：递归模式步骤数 = 6
test('递归模式：生成 6 个查询步骤', () => {
  const steps = buildSteps('www.example.com', 'recursive');
  assert.equal(steps.length, 6);
});

// 测试5：迭代模式步骤数 = 5（少一次 IP 返回给本地DNS的步骤）
test('迭代模式：生成 5 个查询步骤', () => {
  const steps = buildSteps('www.example.com', 'iterative');
  assert.equal(steps.length, 5);
});

// 测试6：递归与迭代模式步骤数不同（迭代少 1 步）
test('递归 vs 迭代：步骤数不同（迭代少 1 步）', () => {
  const rec = buildSteps('www.example.com', 'recursive');
  const iter = buildSteps('www.example.com', 'iterative');
  assert.notEqual(rec.length, iter.length);
  assert.equal(rec.length - iter.length, 1);
});

// 测试7：域名解析——www.example.com 的 TLD=com, SLD=example, 子域=www
test('域名拆分：www.example.com → TLD=com, SLD=example', () => {
  const parts = 'www.example.com'.split('.').filter(Boolean);
  assert.equal(parts[parts.length - 1], 'com');   // TLD
  assert.equal(parts[parts.length - 2], 'example');  // SLD
  assert.equal(parts[0], 'www');  // 子域
});

// 测试8：缓存层次——4 层
test('缓存层次：4 层（浏览器/OS/hosts/本地DNS）', () => {
  assert.equal(cacheLayers.length, 4);
  assert.equal(cacheLayers[0].id, 'browser');
  assert.equal(cacheLayers[1].id, 'os');
  assert.equal(cacheLayers[2].id, 'hosts');
  assert.equal(cacheLayers[3].id, 'local');
});

// 测试9：DNS 记录类型——8 种
test('DNS 记录类型：8 种 (A/AAAA/CNAME/MX/NS/PTR/TXT/SOA)', () => {
  assert.equal(dnsRecordTypes.length, 8);
  const codes = dnsRecordTypes.map(r => r.code);
  assert.ok(codes.includes('A'));
  assert.ok(codes.includes('AAAA'));
  assert.ok(codes.includes('CNAME'));
  assert.ok(codes.includes('MX'));
  assert.ok(codes.includes('NS'));
  assert.ok(codes.includes('PTR'));
  assert.ok(codes.includes('TXT'));
  assert.ok(codes.includes('SOA'));
});

// 测试10：A 记录——域名 → IPv4
test('A 记录：域名 → IPv4 地址', () => {
  const a = dnsRecordTypes.find(r => r.code === 'A');
  assert.ok(a.desc.includes('IPv4'));
});

// 测试11：AAAA 记录——域名 → IPv6
test('AAAA 记录：域名 → IPv6 地址', () => {
  const aaaa = dnsRecordTypes.find(r => r.code === 'AAAA');
  assert.ok(aaaa.desc.includes('IPv6'));
});

// 测试12：CNAME 记录——别名指向另一域名
test('CNAME 记录：别名指向另一域名', () => {
  const cname = dnsRecordTypes.find(r => r.code === 'CNAME');
  assert.ok(cname.desc.includes('别名'));
});

// 测试13：PTR 记录——IP → 域名（反向解析）
test('PTR 记录：反向解析 IP → 域名', () => {
  const ptr = dnsRecordTypes.find(r => r.code === 'PTR');
  assert.ok(ptr.desc.includes('反向'));
});

// 测试14：递归模式第一个步骤：客户端 → 本地DNS
test('递归模式第1步：客户端 → 本地 DNS 服务器', () => {
  const steps = buildSteps('www.example.com', 'recursive');
  assert.equal(steps[0].from, '客户端');
  assert.equal(steps[0].to, '本地 DNS 服务器');
  assert.ok(steps[0].label.includes('查询'));
});

// 测试15：迭代模式步骤带 isIterative=true 标记
test('迭代模式：根/顶级/权威查询步骤带 isIterative 标记', () => {
  const steps = buildSteps('www.example.com', 'iterative');
  // 第2-4步应为迭代查询
  assert.equal(steps[1].isIterative, true);
  assert.equal(steps[2].isIterative, true);
  assert.equal(steps[3].isIterative, true);
  // 第1步（客户端→本地DNS）和最后一步无 isIterative
  assert.equal(steps[0].isIterative, undefined);
});

// 测试16：解析答案包含 IP 1.2.3.4
test('解析答案：返回 IP 1.2.3.4', () => {
  const rec = buildSteps('www.example.com', 'recursive');
  const iter = buildSteps('www.example.com', 'iterative');
  // 找到 isAnswer=true 的步骤
  const recAns = rec.find(s => s.isAnswer);
  assert.ok(recAns.ns.includes('1.2.3.4'));
  const iterAns = iter.find(s => s.isAnswer);
  assert.ok(iterAns.ns.includes('1.2.3.4'));
});

// 测试17：对不同域名生成正确 TLD（如 example.cn 的 TLD=cn）
test('不同域名 TLD 不同：example.cn → TLD=cn', () => {
  const steps = buildSteps('www.example.cn', 'recursive');
  // 步骤中应包含 .cn 顶级域
  const tldStep = steps.find(s => s.to.includes('.cn'));
  assert.ok(tldStep, '应包含 .cn 顶级域查询步骤');
});

// 测试18：迭代模式第2步：本地DNS → 根服务器
test('迭代模式第2步：本地 DNS → 根服务器', () => {
  const steps = buildSteps('www.example.com', 'iterative');
  assert.equal(steps[1].from, '本地 DNS 服务器');
  assert.equal(steps[1].to, '根域名服务器 (.)');
});
