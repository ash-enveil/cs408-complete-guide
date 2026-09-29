/**
 * 测试覆盖演示：25-HTTPS_TLS握手过程.html
 * 考点：
 *  1. TLS 1.2 握手完整流程（9 步）
 *  2. 密钥派生链：Client Random + Server Random + Pre-Master → Master Secret → Session Keys
 *  3. RTT 计数：步骤 1-5 为第 1 RTT，步骤 6-9 为第 2 RTT
 *  4. 消息方向 c2s / s2c / both
 *  5. 加密类型：握手阶段明文/非对称，应用阶段对称
 */

import { test } from 'node:test';
import assert from 'node:assert/strict';

/* ============ 握手步骤数据（从 HTML 提取，去除 Vue 响应式包装） ============ */
const steps = [
  {
    id: 1, name: 'Client Hello', dir: 'c2s', type: 'hello', crypto: '明文', icon: '📄',
    short: 'Client Hello',
    stateFrom: '发起连接', stateTo: '等待',
    detail: '客户端 → 服务端：发送 Client Random、支持的加密套件列表、TLS 版本（1.2）。',
    keys: ['clientRandom']
  },
  {
    id: 2, name: 'Server Hello', dir: 's2c', type: 'hello', crypto: '明文', icon: '📄',
    short: 'Server Hello',
    stateFrom: '处理中', stateTo: '选择算法',
    detail: '服务端 → 客户端：返回 Server Random、选定的加密套件、TLS 版本。',
    keys: ['serverRandom']
  },
  {
    id: 3, name: 'Certificate', dir: 's2c', type: 'cert', crypto: '签名验证', icon: '📜',
    short: 'Certificate',
    stateFrom: '处理中', stateTo: '发证书',
    detail: '服务端 → 客户端：发送证书链。客户端验证 CA 签名链是否可信。',
    keys: []
  },
  {
    id: 4, name: 'Server Key Exchange', dir: 's2c', type: 'key', crypto: '非对称+签名', icon: '🔑',
    short: 'Server Key Ex',
    stateFrom: '处理中', stateTo: 'ECDHE参数',
    detail: '服务端 → 客户端：发送 ECDHE 参数 + 服务端临时公钥，并用 RSA 私钥签名。',
    keys: []
  },
  {
    id: 5, name: 'Server Hello Done', dir: 's2c', type: 'done', crypto: '明文', icon: '📄',
    short: 'Server Hello Done',
    stateFrom: '处理中', stateTo: '结束Hello',
    detail: '服务端 → 客户端：通知 Server Hello 阶段结束。',
    keys: []
  },
  {
    id: 6, name: 'Client Key Exchange', dir: 'c2s', type: 'key', crypto: '非对称', icon: '🔑',
    short: 'Client Key Ex',
    stateFrom: '密钥交换', stateTo: '收公钥',
    detail: '客户端 → 服务端：发送客户端 ECDHE 临时公钥，双方各自计算 Pre-Master Secret。',
    keys: ['preMaster']
  },
  {
    id: 7, name: '双方计算 Master Secret', dir: 'both', type: 'compute', crypto: '本地派生', icon: '⚙️',
    short: '计算 Master Secret',
    stateFrom: '派生密钥', stateTo: '派生密钥',
    detail: '双方本地计算 Master Secret = PRF(PMS, "master secret", CR ‖ SR)。',
    keys: ['masterSecret', 'sessionKeys']
  },
  {
    id: 8, name: 'Change Cipher Spec + Finished', dir: 'c2s', type: 'finished', crypto: '对称加密', icon: '🔒',
    short: 'CCS+Finished (C→S)',
    stateFrom: '切换加密', stateTo: '收摘要',
    detail: '客户端 → 服务端：CCS + Finished（用会话密钥加密的握手摘要）。',
    keys: []
  },
  {
    id: 9, name: 'Change Cipher Spec + Finished', dir: 's2c', type: 'finished', crypto: '对称加密', icon: '🔒',
    short: 'CCS+Finished (S→C)',
    stateFrom: '已加密', stateTo: '切换加密',
    detail: '服务端 → 客户端：CCS + Finished，握手完成。',
    keys: []
  }
];

/* ============ 密钥派生链激活逻辑 keyOn（从 HTML computed 提取） ============ */
function computeKeyOn(current) {
  const on = {
    clientRandom: false,
    serverRandom: false,
    preMaster: false,
    masterSecret: false,
    sessionKeys: false
  };
  // current 表示已执行步骤数
  for (let i = 0; i < current; i++) {
    (steps[i].keys || []).forEach(k => { on[k] = true; });
  }
  return on;
}

/* ============ RTT 计算：1-5 为第 1 RTT，6-9 为第 2 RTT ============ */
function getRTT(stepId) {
  if (stepId >= 1 && stepId <= 5) return 1;
  if (stepId >= 6 && stepId <= 9) return 2;
  return 0;
}

/* ============ 测试用例 ============ */

// 测试1：步骤总数为 9
test('握手步骤总数为 9', () => {
  assert.equal(steps.length, 9);
});

// 测试2：每步包含必需字段 id, name, dir, type, crypto, keys
test('每步包含必需字段：id/name/dir/type/crypto/keys', () => {
  steps.forEach((s, i) => {
    assert.ok(typeof s.id === 'number', `步骤 ${i} 缺少 id`);
    assert.ok(typeof s.name === 'string' && s.name.length > 0, `步骤 ${i} 缺少 name`);
    assert.ok(['c2s', 's2c', 'both'].includes(s.dir), `步骤 ${i} dir 非法`);
    assert.ok(typeof s.type === 'string', `步骤 ${i} 缺少 type`);
    assert.ok(typeof s.crypto === 'string', `步骤 ${i} 缺少 crypto`);
    assert.ok(Array.isArray(s.keys), `步骤 ${i} 缺少 keys`);
  });
});

// 测试3：步骤1后 clientRandom=true，其余 false
test('步骤1后：只有 clientRandom 激活', () => {
  const on = computeKeyOn(1);
  assert.equal(on.clientRandom, true);
  assert.equal(on.serverRandom, false);
  assert.equal(on.preMaster, false);
  assert.equal(on.masterSecret, false);
  assert.equal(on.sessionKeys, false);
});

// 测试4：步骤2后 clientRandom + serverRandom=true
test('步骤2后：clientRandom 和 serverRandom 激活', () => {
  const on = computeKeyOn(2);
  assert.equal(on.clientRandom, true);
  assert.equal(on.serverRandom, true);
  assert.equal(on.preMaster, false);
  assert.equal(on.masterSecret, false);
});

// 测试5：步骤6后 preMaster=true
test('步骤6后：preMaster 激活', () => {
  const on = computeKeyOn(6);
  assert.equal(on.clientRandom, true);
  assert.equal(on.serverRandom, true);
  assert.equal(on.preMaster, true);
  assert.equal(on.masterSecret, false);
  assert.equal(on.sessionKeys, false);
});

// 测试6：步骤7后 masterSecret + sessionKeys=true
test('步骤7后：masterSecret 和 sessionKeys 激活', () => {
  const on = computeKeyOn(7);
  assert.equal(on.clientRandom, true);
  assert.equal(on.serverRandom, true);
  assert.equal(on.preMaster, true);
  assert.equal(on.masterSecret, true);
  assert.equal(on.sessionKeys, true);
});

// 测试7：RTT 计数——步骤 1-5 为第 1 RTT，步骤 6-9 为第 2 RTT
test('RTT 计数：1-5 为第1 RTT，6-9 为第2 RTT', () => {
  for (let i = 1; i <= 5; i++) {
    assert.equal(getRTT(i), 1, `步骤 ${i} 应为第 1 RTT`);
  }
  for (let i = 6; i <= 9; i++) {
    assert.equal(getRTT(i), 2, `步骤 ${i} 应为第 2 RTT`);
  }
});

// 测试8：消息方向——c2s 步骤有 1, 6, 8
test('c2s 方向：步骤 1, 6, 8', () => {
  const c2s = steps.filter(s => s.dir === 'c2s').map(s => s.id);
  assert.deepEqual(c2s.sort((a, b) => a - b), [1, 6, 8]);
});

// 测试9：s2c 方向步骤——2, 3, 4, 5, 9
test('s2c 方向：步骤 2, 3, 4, 5, 9', () => {
  const s2c = steps.filter(s => s.dir === 's2c').map(s => s.id);
  assert.deepEqual(s2c.sort((a, b) => a - b), [2, 3, 4, 5, 9]);
});

// 测试10：both 方向步骤——只有步骤 7
test('both 方向：只有步骤 7', () => {
  const both = steps.filter(s => s.dir === 'both').map(s => s.id);
  assert.deepEqual(both, [7]);
});

// 测试11：加密类型——握手阶段用明文/非对称/签名，应用阶段用对称
test('加密类型：步骤 8、9 使用对称加密（Finished 阶段）', () => {
  // 注意：'非对称' 也包含 '对称' 子串，需精确匹配 '对称加密'
  const symSteps = steps.filter(s => s.crypto.includes('对称加密')).map(s => s.id);
  assert.deepEqual(symSteps.sort((a, b) => a - b), [8, 9]);
});

// 测试12：步骤1、2 为明文
test('步骤1、2 为明文（Client/Server Hello）', () => {
  assert.equal(steps[0].crypto, '明文');
  assert.equal(steps[1].crypto, '明文');
});

// 测试13：密钥派生链激活顺序正确（逐步激活，单调不减）
test('密钥派生激活单调不减', () => {
  let prevActive = 0;
  for (let cur = 0; cur <= 9; cur++) {
    const on = computeKeyOn(cur);
    const active = Object.values(on).filter(Boolean).length;
    assert.ok(active >= prevActive, `步骤 ${cur} 后激活数 ${active} 小于上一步 ${prevActive}`);
    prevActive = active;
  }
});

// 测试14：所有步骤 id 从 1 连续递增到 9
test('步骤 id 从 1 连续递增到 9', () => {
  for (let i = 0; i < steps.length; i++) {
    assert.equal(steps[i].id, i + 1, `步骤 ${i} 的 id 应为 ${i + 1}`);
  }
});

// 测试15：步骤 3 涉及签名验证（证书）
test('步骤 3 Certificate 涉及签名验证', () => {
  assert.equal(steps[2].crypto, '签名验证');
  assert.equal(steps[2].type, 'cert');
});

// 测试16：步骤 4 ECDHE 使用非对称+签名
test('步骤 4 Server Key Exchange 使用非对称+签名', () => {
  assert.ok(steps[3].crypto.includes('非对称'));
  assert.ok(steps[3].crypto.includes('签名'));
});
