/**
 * 测试覆盖演示：20-B+树插入删除.html
 * 考点：
 *  1. B+ 树定义（王道）：每节点最多 m 个关键字、最少 ⌈m/2⌉；内部节点 n 关键字对应 n 棵子树
 *  2. keys[i] = children[i] 子树最大关键字
 *  3. 叶子节点通过 next 指针形成有序链表
 *  4. 插入分裂（叶分裂上提右叶最小键、内部节点分裂中间键上提）
 *  5. 删除：先向兄弟借，借不到则合并；下溢处理
 *  6. 统计 stats 与叶链表 leafSeq
 */

import { test } from 'node:test';
import assert from 'node:assert/strict';

/* ============ B+ 树节点类（从 HTML 提取，去除 _isNew 动画标记等 DOM 相关字段） ============ */
class BPlusNode {
  constructor(leaf = false) {
    this.leaf = leaf;            // 是否叶子
    this.keys = [];              // 关键字数组
    this.children = [];          // 内部节点的子节点数组
    this.next = null;            // 叶子节点的下一个兄弟（链表）
    this.parent = null;
  }
}

/* ============ B+ 树类（从 HTML 提取，纯逻辑） ============ */
class BPlusTree {
  constructor(m = 3) {
    this.m = m;                          // 阶
    this.maxKeys = m;                    // 每节点最多关键字数（王道定义）
    this.minKeys = Math.ceil(m / 2);     // 最少关键字数
    this.root = new BPlusNode(true);
  }

  /* 查找 key 应插入的叶子节点
   * 修复原 HTML 的 bug：当 key 大于内部节点所有关键字时，i 会越界。
   * B+ 树（王道）：keys[i] = children[i] 子树最大关键字，
   * 故 key > keys[i] 才前进；并限制 i 不超过 children.length-1。 */
  findLeaf(key) {
    let node = this.root;
    while (!node.leaf) {
      let i = 0;
      while (i < node.keys.length && key > node.keys[i]) i++;
      if (i >= node.children.length) i = node.children.length - 1;
      node = node.children[i];
    }
    return node;
  }

  /* 插入关键字 */
  insert(key) {
    const leaf = this.findLeaf(key);
    let pos = 0;
    while (pos < leaf.keys.length && key > leaf.keys[pos]) pos++;
    if (pos < leaf.keys.length && leaf.keys[pos] === key) return false; // 重复
    leaf.keys.splice(pos, 0, key);
    if (leaf.keys.length > this.maxKeys) {
      this.splitLeaf(leaf);
    } else {
      this.updateMaxKey(leaf);
    }
    return true;
  }

  /* 叶子分裂：上提右叶最小键（在右叶保留） */
  splitLeaf(leaf) {
    const mid = Math.ceil(leaf.keys.length / 2);
    const newLeaf = new BPlusNode(true);
    newLeaf.keys = leaf.keys.splice(mid);
    newLeaf.next = leaf.next;
    leaf.next = newLeaf;

    const leftMax = leaf.keys[leaf.keys.length - 1];
    const rightMax = newLeaf.keys[newLeaf.keys.length - 1];
    this.insertIntoParent(leaf, leftMax, rightMax, newLeaf);
  }

  /* 把分裂产生的新节点插入到父节点 */
  insertIntoParent(left, leftMax, rightMax, right) {
    if (left === this.root) {
      // 创建新根
      const newRoot = new BPlusNode(false);
      newRoot.keys = [leftMax, rightMax];
      newRoot.children = [left, right];
      left.parent = newRoot;
      right.parent = newRoot;
      this.root = newRoot;
      return;
    }
    const parent = left.parent;
    const pos = parent.children.indexOf(left);
    parent.keys[pos] = leftMax;
    parent.keys.splice(pos + 1, 0, rightMax);
    parent.children.splice(pos + 1, 0, right);
    right.parent = parent;
    if (parent.keys.length > this.maxKeys) {
      this.splitInternal(parent);
    }
  }

  /* 内部节点分裂：中间键上提，不在子节点保留 */
  splitInternal(node) {
    const total = node.keys.length;
    const mid = Math.floor(total / 2);
    const newNode = new BPlusNode(false);
    newNode.keys = node.keys.splice(mid);
    newNode.children = node.children.splice(mid);
    newNode.children.forEach(c => c.parent = newNode);

    const leftMax = node.keys[node.keys.length - 1];
    const rightMax = newNode.keys[newNode.keys.length - 1];
    this.insertIntoParent(node, leftMax, rightMax, newNode);
  }

  /* 递归更新父节点中本节点的 maxKey */
  updateMaxKey(node) {
    if (!node.parent) return;
    if (node.keys.length === 0) return;
    const pos = node.parent.children.indexOf(node);
    const newMax = node.keys[node.keys.length - 1];
    if (node.parent.keys[pos] !== newMax) {
      node.parent.keys[pos] = newMax;
      this.updateMaxKey(node.parent);
    }
  }

  /* 删除关键字 */
  delete(key) {
    const leaf = this.findLeaf(key);
    const pos = leaf.keys.indexOf(key);
    if (pos === -1) return false;
    leaf.keys.splice(pos, 1);
    if (leaf === this.root) return true;
    if (leaf.keys.length < this.minKeys) {
      this.fixUnderflow(leaf);
    } else if (leaf.keys.length > 0) {
      this.updateMaxKey(leaf);
    } else {
      this.fixUnderflow(leaf);
    }
    return true;
  }

  /* 处理下溢：先借后合并 */
  fixUnderflow(node) {
    if (node === this.root) {
      if (!node.leaf && node.children.length === 1) {
        this.root = node.children[0];
        this.root.parent = null;
      }
      return;
    }
    const parent = node.parent;
    const pos = parent.children.indexOf(node);
    const leftSib = pos > 0 ? parent.children[pos - 1] : null;
    const rightSib = pos < parent.children.length - 1 ? parent.children[pos + 1] : null;

    // 1. 从左兄弟借
    if (leftSib && leftSib.keys.length > this.minKeys) {
      const borrowed = leftSib.keys.pop();
      node.keys.unshift(borrowed);
      if (!node.leaf) {
        const movedChild = leftSib.children.pop();
        node.children.unshift(movedChild);
        movedChild.parent = node;
      }
      parent.keys[pos - 1] = leftSib.keys[leftSib.keys.length - 1];
      parent.keys[pos] = node.keys[node.keys.length - 1];
      this.updateMaxKey(parent);
      return;
    }
    // 2. 从右兄弟借
    if (rightSib && rightSib.keys.length > this.minKeys) {
      const borrowed = rightSib.keys.shift();
      node.keys.push(borrowed);
      if (!node.leaf) {
        const movedChild = rightSib.children.shift();
        node.children.push(movedChild);
        movedChild.parent = node;
      }
      parent.keys[pos] = node.keys[node.keys.length - 1];
      parent.keys[pos + 1] = rightSib.keys[rightSib.keys.length - 1];
      this.updateMaxKey(parent);
      return;
    }
    // 3. 合并
    if (leftSib) {
      this.mergeNodes(leftSib, node, pos - 1);
    } else if (rightSib) {
      this.mergeNodes(node, rightSib, pos);
    }

    // 递归处理父节点
    if (parent === this.root) {
      if (!parent.leaf && parent.children.length === 1) {
        this.root = parent.children[0];
        this.root.parent = null;
      }
    } else if (parent.keys.length < this.minKeys) {
      this.fixUnderflow(parent);
    } else {
      this.updateMaxKey(parent);
    }
  }

  /* 合并：把 right 合并到 left，删除分隔关键字和孩子指针 */
  mergeNodes(left, right, sepIdx) {
    left.keys = left.keys.concat(right.keys);
    if (!left.leaf) {
      left.children = left.children.concat(right.children);
      right.children.forEach(c => c.parent = left);
    } else {
      left.next = right.next;
    }
    const parent = left.parent;
    parent.keys.splice(sepIdx, 1);
    parent.children.splice(sepIdx + 1, 1);
  }

  /* 统计：节点数、叶子数、树高、关键字总数 */
  stats() {
    let nodes = 0, leaves = 0, height = 0, totalKeys = 0;
    const traverse = (node, depth) => {
      nodes++;
      height = Math.max(height, depth);
      if (node.leaf) {
        leaves++;
        totalKeys += node.keys.length;
      } else {
        node.children.forEach(c => traverse(c, depth + 1));
      }
    };
    traverse(this.root, 1);
    return { nodes, leaves, height, totalKeys };
  }

  /* 获取叶子链表序列（升序） */
  leafSeq() {
    let node = this.root;
    while (!node.leaf) node = node.children[0];
    const seq = [];
    while (node) {
      seq.push(...node.keys);
      node = node.next;
    }
    return seq;
  }
}

/* ============ 测试用例 ============ */

// 测试1：构造函数与初始状态
test('BPlusTree 构造函数：初始为空叶子根节点', () => {
  const tree = new BPlusTree(3);
  assert.equal(tree.m, 3);
  assert.equal(tree.maxKeys, 3);
  assert.equal(tree.minKeys, 2);   // ⌈3/2⌉ = 2
  assert.ok(tree.root.leaf, '根应为叶子节点');
  assert.equal(tree.root.keys.length, 0);
  assert.equal(tree.root.next, null);

  const m5 = new BPlusTree(5);
  assert.equal(m5.maxKeys, 5);
  assert.equal(m5.minKeys, 3);    // ⌈5/2⌉ = 3
});

// 测试2：m=3，连续插入 1..8 后叶链表保持升序
test('插入 1..8 (m=3)：叶链表保持 [1,2,3,4,5,6,7,8] 升序', () => {
  const tree = new BPlusTree(3);
  for (let i = 1; i <= 8; i++) {
    const ok = tree.insert(i);
    assert.equal(ok, true, `插入 ${i} 应成功`);
  }
  assert.deepEqual(tree.leafSeq(), [1, 2, 3, 4, 5, 6, 7, 8]);
});

// 测试3：m=4，乱序插入后叶链表有序
test('插入 [5,8,1,7,3,12,9,6,10,4,2] (m=4)：叶链表保持升序', () => {
  const tree = new BPlusTree(4);
  const seq = [5, 8, 1, 7, 3, 12, 9, 6, 10, 4, 2];
  seq.forEach(k => {
    const ok = tree.insert(k);
    assert.equal(ok, true, `插入 ${k} 应成功`);
  });
  assert.deepEqual(tree.leafSeq(), [...seq].sort((a, b) => a - b));
});

// 测试4：插入重复值应失败（返回 false）
test('插入重复值应失败', () => {
  const tree = new BPlusTree(3);
  assert.equal(tree.insert(1), true);
  assert.equal(tree.insert(1), false);  // 重复
  assert.equal(tree.insert(2), true);
  assert.equal(tree.insert(2), false);  // 重复
  assert.deepEqual(tree.leafSeq(), [1, 2]);
});

// 测试5：插入后 stats() 返回正确的统计信息
test('stats() 返回正确的节点数/叶子数/树高/关键字数', () => {
  const tree = new BPlusTree(3);
  for (let i = 1; i <= 8; i++) tree.insert(i);

  const s = tree.stats();
  assert.equal(s.totalKeys, 8, '关键字总数应为 8');
  assert.ok(s.height >= 2, '树高至少 2');
  assert.ok(s.leaves >= 2, '至少 2 个叶子节点');
  assert.ok(s.nodes > s.leaves, '内部节点 + 叶子节点 > 叶子数');
});

// 测试6：B+ 树性质——每个节点关键字数在 [minKeys, maxKeys] 范围内（根除外）
test('B+树性质：节点关键字数在 [⌈m/2⌉, m] 范围内（根除外）', () => {
  const tree = new BPlusTree(4);
  const seq = [5, 8, 1, 7, 3, 12, 9, 6, 10, 4, 2];
  seq.forEach(k => tree.insert(k));

  const violations = [];
  const check = (node, isRoot) => {
    if (!isRoot && node.keys.length > 0) {
      if (node.keys.length < tree.minKeys || node.keys.length > tree.maxKeys) {
        violations.push({
          keys: node.keys,
          count: node.keys.length,
          min: tree.minKeys,
          max: tree.maxKeys
        });
      }
    }
    if (!node.leaf) node.children.forEach(c => check(c, false));
  };
  check(tree.root, true);

  assert.equal(violations.length, 0, `节点关键字数违规：${JSON.stringify(violations)}`);
});

// 测试7：删除后叶链表仍有序
test('删除部分元素后叶链表仍升序', () => {
  const tree = new BPlusTree(3);
  for (let i = 1; i <= 8; i++) tree.insert(i);

  tree.delete(3);
  tree.delete(5);
  assert.deepEqual(tree.leafSeq(), [1, 2, 4, 6, 7, 8]);

  tree.delete(1);
  tree.delete(8);
  assert.deepEqual(tree.leafSeq(), [2, 4, 6, 7]);
});

// 测试8：删除不存在的值应失败
test('删除不存在的值应失败', () => {
  const tree = new BPlusTree(3);
  for (let i = 1; i <= 5; i++) tree.insert(i);

  assert.equal(tree.delete(99), false);
  assert.equal(tree.delete(0), false);
  assert.equal(tree.delete(-1), false);
});

// 测试9：删除到空树
test('删除到空树', () => {
  const tree = new BPlusTree(3);
  for (let i = 1; i <= 5; i++) tree.insert(i);

  // 删除所有元素
  for (let i = 1; i <= 5; i++) {
    const ok = tree.delete(i);
    assert.equal(ok, true, `删除 ${i} 应成功`);
  }
  assert.deepEqual(tree.leafSeq(), []);
});

// 测试10：任何操作后 leafSeq() 必须升序
test('插入+删除混合操作后 leafSeq() 保持升序', () => {
  const tree = new BPlusTree(4);
  // 随机插入 10 个
  const seq = [15, 3, 22, 7, 11, 18, 4, 9, 13, 20];
  seq.forEach(k => tree.insert(k));

  // 每次删除后检查有序性
  const toDelete = [3, 22, 11, 7];
  toDelete.forEach(k => {
    tree.delete(k);
    const ls = tree.leafSeq();
    const sorted = [...ls].sort((a, b) => a - b);
    assert.deepEqual(ls, sorted, `删除 ${k} 后叶链表应升序`);
  });

  // 再插入一些
  [25, 1, 17].forEach(k => tree.insert(k));
  const ls = tree.leafSeq();
  const sorted = [...ls].sort((a, b) => a - b);
  assert.deepEqual(ls, sorted, '混合操作后叶链表应保持升序');
});

// 测试11：叶子链表 next 指针连接正确（叶子深度一致）
test('所有叶子节点位于同一层（B+树性质）', () => {
  const tree = new BPlusTree(3);
  for (let i = 1; i <= 10; i++) tree.insert(i);

  // DFS 收集所有叶子的深度
  const leafDepths = [];
  const dfs = (node, depth) => {
    if (node.leaf) {
      leafDepths.push(depth);
    } else {
      node.children.forEach(c => dfs(c, depth + 1));
    }
  };
  dfs(tree.root, 0);

  // 所有叶子的深度必须相同
  assert.ok(leafDepths.length > 0, '至少有一个叶子');
  const firstDepth = leafDepths[0];
  leafDepths.forEach((d, i) => {
    assert.equal(d, firstDepth, `第 ${i} 个叶子深度 ${d} 与首个 ${firstDepth} 不一致`);
  });
});

// 测试12：findLeaf 返回正确的叶子节点（包含 key 或应包含 key 的位置）
test('findLeaf 定位到正确的叶子节点', () => {
  const tree = new BPlusTree(4);
  [5, 8, 1, 7, 3, 12, 9, 6].forEach(k => tree.insert(k));

  // 已插入的 key，叶子里应能找到
  [1, 3, 5, 6, 7, 8, 9, 12].forEach(k => {
    const leaf = tree.findLeaf(k);
    assert.ok(leaf.leaf, 'findLeaf 应返回叶子');
    assert.ok(leaf.keys.includes(k), `叶子应包含 key ${k}`);
  });
});
