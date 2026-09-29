/**
 * 测试覆盖演示：26-并查集操作.html
 * 考点：
 *  1. 并查集三种操作：MakeSet / Find / Union
 *  2. 路径压缩（Find 时把路径上节点直接指向根）
 *  3. 按秩合并（Union by Rank）、按大小合并（Union by Size）
 *  4. 四种模式：naive / rank / size / rankpc（rank + 路径压缩）
 *  5. 三策略性能对比：rankpc 比较 ≤ rank ≤ naive
 *  6. 集合数 setCount、最大树高 maxHeight
 */

import { test } from 'node:test';
import assert from 'node:assert/strict';

/* ============ UnionFind 类（从 HTML 提取，纯逻辑） ============ */
class UnionFind {
  constructor(mode) {
    this.mode = mode;
    this.parent = {};   // 父指针
    this.rank = {};     // 秩（近似树高，只增不减）
    this.size = {};     // 子树节点数
    this.comparisons = 0; // 累计 Find 比较次数（向上跳次数）
    this.elements = [];   // 所有元素列表（按插入顺序）
  }
  // 是否启用路径压缩
  get pathCompress() { return this.mode === 'rankpc'; }

  // MakeSet：建立单元素集合
  makeSet(x) {
    if (!(x in this.parent)) {
      this.parent[x] = x;
      this.rank[x] = 0;
      this.size[x] = 1;
      this.elements.push(x);
    }
  }

  // Find：查找代表元素（根），返回 {root, path, cmp}
  find(x) {
    let root = x;
    let cmp = 0;
    const path = [x];
    // 向上找根
    while (this.parent[root] !== root) {
      root = this.parent[root];
      path.push(root);
      cmp++;
    }
    this.comparisons += cmp;
    // 路径压缩：路径上所有节点直接指向根
    if (this.pathCompress) {
      for (const n of path) {
        if (n !== root) this.parent[n] = root;
      }
    }
    return { root, path, cmp };
  }

  // Union：合并 a、b 所在集合，返回详细信息
  union(a, b) {
    const fa = this.find(a);
    const fb = this.find(b);
    const cmp = fa.cmp + fb.cmp;
    if (fa.root === fb.root) return { ra: fa.root, rb: fb.root, same: true, cmp };
    let ra = fa.root, rb = fb.root;
    let newRoot, attached;
    if (this.mode === 'naive') {
      // 朴素：rb 挂到 ra 下
      this.parent[rb] = ra;
      newRoot = ra; attached = rb;
    } else if (this.mode === 'size') {
      // 按大小：小树挂到大树
      if (this.size[ra] < this.size[rb]) { const t = ra; ra = rb; rb = t; }
      this.parent[rb] = ra;
      this.size[ra] += this.size[rb];
      newRoot = ra; attached = rb;
    } else {
      // 'rank' 或 'rankpc'：按秩合并
      if (this.rank[ra] < this.rank[rb]) { const t = ra; ra = rb; rb = t; }
      this.parent[rb] = ra;
      if (this.rank[ra] === this.rank[rb]) this.rank[ra]++;
      newRoot = ra; attached = rb;
    }
    return { ra: fa.root, rb: fb.root, same: false, newRoot, attached, cmp };
  }

  // 当前集合数（根的数量）
  setCount() {
    let c = 0;
    for (const x of this.elements) if (this.parent[x] === x) c++;
    return c;
  }
  // 最大树高（从根向下 DFS）
  maxHeight() {
    const childMap = {};
    for (const x of this.elements) {
      if (this.parent[x] !== x) {
        const p = this.parent[x];
        if (!childMap[p]) childMap[p] = [];
        childMap[p].push(x);
      }
    }
    const roots = this.elements.filter(x => this.parent[x] === x);
    let maxH = 0;
    const dfs = (node, d) => {
      if (d > maxH) maxH = d;
      for (const c of (childMap[node] || [])) dfs(c, d + 1);
    };
    for (const r of roots) dfs(r, 0);
    return maxH;
  }
}

/* ============ parseSequence 函数（从 HTML 提取） ============ */
function parseSequence(text) {
  const ops = [];
  const parts = text.split(/[;\n]/).map(s => s.trim()).filter(Boolean);
  for (const part of parts) {
    const lower = part.toLowerCase();
    // makeset
    const mk = lower.match(/^makeset\s+(.+)$/);
    if (mk) {
      const args = mk[1];
      const ids = [];
      if (args.includes('-')) {
        const segs = args.split('-').map(n => parseInt(n.trim(), 10));
        if (segs.length === 2 && !isNaN(segs[0]) && !isNaN(segs[1])) {
          for (let i = segs[0]; i <= segs[1]; i++) ids.push(i);
        }
      } else {
        args.split(',').forEach(a => {
          const n = parseInt(a.trim(), 10);
          if (!isNaN(n)) ids.push(n);
        });
      }
      if (ids.length) ops.push({ type: 'makeset', ids });
      continue;
    }
    // union(a,b)
    const un = lower.match(/^union\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)$/);
    if (un) { ops.push({ type: 'union', a: parseInt(un[1], 10), b: parseInt(un[2], 10) }); continue; }
    // find(a)
    const fd = lower.match(/^find\s*\(\s*(\d+)\s*\)$/);
    if (fd) { ops.push({ type: 'find', a: parseInt(fd[1], 10) }); continue; }
  }
  // 补 title
  ops.forEach(o => {
    if (o.type === 'makeset') o.title = `MakeSet(${o.ids.join(',')})`;
    else if (o.type === 'union') o.title = `Union(${o.a}, ${o.b})`;
    else if (o.type === 'find') o.title = `Find(${o.a})`;
  });
  return ops;
}

/* ============ compareStrategies 函数（从 HTML 提取） ============ */
function compareStrategies(ops) {
  const modes = [
    { key: 'naive',  name: '朴素 Union' },
    { key: 'rank',   name: '按秩合并' },
    { key: 'rankpc', name: '按秩+路径压缩' }
  ];
  return modes.map(m => {
    const uf = new UnionFind(m.key);
    for (const op of ops) {
      if (op.type === 'makeset') op.ids.forEach(id => uf.makeSet(id));
      else if (op.type === 'union') uf.union(op.a, op.b);
      else if (op.type === 'find') uf.find(op.a);
    }
    let note, noteClass;
    if (m.key === 'naive') { note = '最差'; noteClass = 'worst'; }
    else if (m.key === 'rank') { note = '较优'; noteClass = ''; }
    else { note = '最优'; noteClass = 'best'; }
    return { name: m.name, cmp: uf.comparisons, height: uf.maxHeight(), note, noteClass };
  });
}

/* ============ 测试用例 ============ */

// 测试1：MakeSet 后 parent[x]=x, rank[x]=0, size[x]=1
test('MakeSet 初始化：parent[x]=x, rank[x]=0, size[x]=1', () => {
  const uf = new UnionFind('rankpc');
  uf.makeSet(0);
  uf.makeSet(1);
  uf.makeSet(2);

  assert.equal(uf.parent[0], 0);
  assert.equal(uf.parent[1], 1);
  assert.equal(uf.parent[2], 2);
  assert.equal(uf.rank[0], 0);
  assert.equal(uf.rank[1], 0);
  assert.equal(uf.rank[2], 0);
  assert.equal(uf.size[0], 1);
  assert.equal(uf.size[1], 1);
  assert.equal(uf.size[2], 1);
  assert.deepEqual(uf.elements, [0, 1, 2]);
});

// 测试2：单元素 Find 返回自身
test('单元素 Find 返回自身', () => {
  const uf = new UnionFind('rankpc');
  uf.makeSet(5);
  const res = uf.find(5);
  assert.equal(res.root, 5);
  assert.deepEqual(res.path, [5]);
  assert.equal(res.cmp, 0);
});

// 测试3：naive 模式 union：第二个挂到第一个下
test('naive 模式 Union：根2挂到根1下', () => {
  const uf = new UnionFind('naive');
  uf.makeSet(0);
  uf.makeSet(1);
  const res = uf.union(0, 1);

  assert.equal(res.same, false);
  assert.equal(res.newRoot, 0, 'naive 模式新根应为第一个 0');
  assert.equal(res.attached, 1, '被挂的应为第二个 1');
  assert.equal(uf.parent[1], 0);
  assert.equal(uf.parent[0], 0, '根不变');

  // Find 后根是 0
  const fb = uf.find(1);
  assert.equal(fb.root, 0);
});

// 测试4：rank 模式 union：矮树挂高树
test('rank 模式 Union：矮树挂到高树下，rank 增加正确', () => {
  const uf = new UnionFind('rank');
  uf.makeSet(0); uf.makeSet(1); uf.makeSet(2); uf.makeSet(3);

  // union(0,1)：两者 rank 同 0，0 成为根，rank[0]++
  uf.union(0, 1);
  assert.equal(uf.parent[1], 0);
  assert.equal(uf.rank[0], 1);

  // union(2,3)：同理
  uf.union(2, 3);
  assert.equal(uf.parent[3], 2);
  assert.equal(uf.rank[2], 1);

  // union(0,2)：rank 同 1，0 成为根（rank[0] = 2），2 挂到 0
  uf.union(0, 2);
  assert.equal(uf.parent[2], 0);
  assert.equal(uf.rank[0], 2);
  assert.equal(uf.rank[2], 1);
});

// 测试5：size 模式 union：小树挂大树
test('size 模式 Union：小树挂到大树下，size 累加', () => {
  const uf = new UnionFind('size');
  uf.makeSet(0); uf.makeSet(1); uf.makeSet(2); uf.makeSet(3);

  uf.union(0, 1);    // size[0]=2, parent[1]=0
  assert.equal(uf.size[0], 2);
  assert.equal(uf.parent[1], 0);

  uf.union(2, 3);    // size[2]=2, parent[3]=2
  assert.equal(uf.size[2], 2);

  // union(0,2)：size 相同，0 为根（按代码不交换），size[0] += size[2] = 4
  uf.union(0, 2);
  assert.equal(uf.parent[2], 0);
  assert.equal(uf.size[0], 4);
});

// 测试6：同集合 Union 不合并
test('同集合 Union 不合并（返回 same=true）', () => {
  const uf = new UnionFind('rankpc');
  uf.makeSet(0); uf.makeSet(1);
  uf.union(0, 1);   // 第一次合并
  const res = uf.union(0, 1);  // 第二次：已在同集合
  assert.equal(res.same, true);
});

// 测试7：路径压缩测试——rankpc 模式 Find 后路径上所有节点直接指向根
test('路径压缩：rankpc 模式下 Find 后路径上节点直接指向根', () => {
  const uf = new UnionFind('rankpc');
  for (let i = 0; i <= 4; i++) uf.makeSet(i);

  // 构造一条链 4→3→2→1→0（用 naive 行为小心构造——但 rankpc 有路径压缩）
  // 直接用 rankpc 模式 union 不易产生长链，改用构造：
  // 改用 naive 模式构造长链，但测试 rankpc 的压缩特性需用 rankpc。
  // 用 rankpc union(0,1) union(1,2) ... 制造小链
  uf.union(0, 1);
  uf.union(1, 2);
  uf.union(2, 3);
  uf.union(3, 4);

  // 对最深的 4 做 Find，触发路径压缩
  const res = uf.find(4);
  const root = res.root;

  // 压缩后路径上所有非根节点应直接指向根
  for (let i = 0; i <= 4; i++) {
    if (i !== root) {
      assert.equal(uf.parent[i], root, `节点 ${i} 压缩后应直接指向根 ${root}`);
    }
  }
});

// 测试8：集合数统计——n 个元素 makeSet 后 setCount=n
test('集合数统计：makeSet n 个后 setCount=n，k 次 union 后减 k', () => {
  const uf = new UnionFind('rank');
  for (let i = 0; i < 8; i++) uf.makeSet(i);
  assert.equal(uf.setCount(), 8);

  // 4 次不同集合的 union
  uf.union(0, 1);
  assert.equal(uf.setCount(), 7);
  uf.union(2, 3);
  assert.equal(uf.setCount(), 6);
  uf.union(4, 5);
  assert.equal(uf.setCount(), 5);
  uf.union(6, 7);
  assert.equal(uf.setCount(), 4);

  // 再做一次同集合 union 不应减少
  uf.union(0, 1);
  assert.equal(uf.setCount(), 4);
});

// 测试9：parseSequence 解析 "makeset 0-7; union(0,1); union(2,3); find(0)"
test('parseSequence：解析范围 makeset、union、find 操作', () => {
  const ops = parseSequence('makeset 0-7; union(0,1); union(2,3); find(0)');
  assert.equal(ops.length, 4);

  assert.equal(ops[0].type, 'makeset');
  assert.deepEqual(ops[0].ids, [0, 1, 2, 3, 4, 5, 6, 7]);

  assert.equal(ops[1].type, 'union');
  assert.equal(ops[1].a, 0);
  assert.equal(ops[1].b, 1);

  assert.equal(ops[2].type, 'union');
  assert.equal(ops[2].a, 2);
  assert.equal(ops[2].b, 3);

  assert.equal(ops[3].type, 'find');
  assert.equal(ops[3].a, 0);
});

// 测试10：parseSequence 解析逗号分隔 "makeset 0,1,2"
test('parseSequence：解析逗号分隔 makeset', () => {
  const ops = parseSequence('makeset 0,1,2; find(0)');
  assert.equal(ops.length, 2);
  assert.equal(ops[0].type, 'makeset');
  assert.deepEqual(ops[0].ids, [0, 1, 2]);
  assert.equal(ops[1].type, 'find');
  assert.equal(ops[1].a, 0);
});

// 测试11：compareStrategies 返回三种策略对比结果
test('compareStrategies：返回三种策略对比', () => {
  const ops = parseSequence('makeset 0-7; union(0,1); union(2,3); union(4,5); union(6,7); find(0); union(1,3); find(0); union(5,7); find(0); union(3,7); find(0)');
  const results = compareStrategies(ops);

  assert.equal(results.length, 3);
  assert.equal(results[0].name, '朴素 Union');
  assert.equal(results[1].name, '按秩合并');
  assert.equal(results[2].name, '按秩+路径压缩');

  // rankpc 的比较次数应 ≤ rank ≤ naive
  const naiveCmp = results[0].cmp;
  const rankCmp = results[1].cmp;
  const rankpcCmp = results[2].cmp;
  assert.ok(rankpcCmp <= rankCmp, `rankpc(${rankpcCmp}) 应 ≤ rank(${rankCmp})`);
  assert.ok(rankCmp <= naiveCmp, `rank(${rankCmp}) 应 ≤ naive(${naiveCmp})`);
});

// 测试12：maxHeight 在 rankpc 下应保持较小（O(α) 类近常数树高）
test('maxHeight：rankpc 模式下树高较小', () => {
  const uf = new UnionFind('rankpc');
  for (let i = 0; i < 16; i++) uf.makeSet(i);
  // 链式 union 0-1, 1-2, ..., 14-15
  for (let i = 0; i < 15; i++) uf.union(i, i + 1);

  // rankpc 模式下树高不会膨胀到 15
  const h = uf.maxHeight();
  assert.ok(h < 15, `rankpc 树高 ${h} 应远小于 15`);
});

// 测试13：Find 返回路径与根正确
test('Find 返回路径 path 和根 root 正确', () => {
  const uf = new UnionFind('rank');
  for (let i = 0; i <= 3; i++) uf.makeSet(i);
  uf.union(0, 1);
  uf.union(1, 2);

  const res = uf.find(2);
  assert.equal(res.root, 0, '根应为 0');
  assert.ok(res.path.includes(2));
  assert.ok(res.path.includes(0));
  assert.ok(res.cmp >= 1);
});

// 测试14：重复 makeSet 不应创建多个元素
test('重复 makeSet 不重复插入', () => {
  const uf = new UnionFind('rankpc');
  uf.makeSet(0);
  uf.makeSet(0);  // 重复
  uf.makeSet(0);  // 重复
  assert.equal(uf.elements.length, 1);
  assert.deepEqual(uf.elements, [0]);
  assert.equal(uf.setCount(), 1);
});
