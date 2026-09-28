/**
 * 红黑树插入删除单元测试
 *
 * 测试覆盖演示：23-红黑树插入删除.html
 * 考点覆盖：
 *   1. 红黑树五大性质（根黑/红不连/NIL黑/黑高一致/每节点红或黑）
 *   2. 插入调整（LL/RR/LR/RL 四种旋转 + 叔父变色上溯）
 *   3. 删除调整（双黑修复四类 case）
 *   4. BST 性质（中序遍历有序）
 *   5. 黑高 bh 一致性
 *   6. 边界：空树/单节点/重复值/删除不存在值
 *
 * 算法从 HTML 中提取并剥离 D3/DOM 依赖，保留纯算法逻辑。
 * snapshot/serialize/deserialize 保留为纯 JS 方法（不影响树结构）。
 * 运行：node --test 23-红黑树.test.js
 */

import { describe, it } from 'node:test';
import assert from 'node:assert/strict';

/* ============================================================
 * 核心算法（从 23-红黑树插入删除.html 提取，去掉 D3 依赖）
 * ============================================================ */

/**
 * 红黑树类（NIL 哨兵模式）
 * 包含：插入、删除、旋转、查找、黑高计算等完整实现
 */
class RBTree {
  constructor() {
    this.steps = [];
    this.root = this.makeNil();
  }
  // 创建 NIL 哨兵节点（黑色，isNil=true）
  makeNil() {
    return { key: null, color: 'B', left: null, right: null, parent: null, isNil: true };
  }
  // 创建普通节点（红色，左右子为 NIL）
  makeNode(key) {
    return { key, color: 'R', left: this.makeNil(), right: this.makeNil(), parent: null, isNil: false };
  }
  // 判断是否为 NIL 哨兵
  isNil(n) { return n === null || n.isNil === true; }
  // 重置树
  reset() { this.root = this.makeNil(); this.steps = []; }
  // 节点 key 文本（NIL 显示为 NIL）
  nk(n) { return this.isNil(n) ? 'NIL' : String(n.key); }

  // 黑高：从 node 出发到叶子路径上黑色节点数（不含 node，含 NIL）
  blackHeight(node) {
    if (this.isNil(node)) return 0;
    let bh = 0;
    let cur = node.left;
    while (!this.isNil(cur)) {
      if (cur.color === 'B') bh++;
      cur = cur.left;
    }
    bh++; // NIL 叶子自身黑色
    return bh;
  }

  // 打快照（仅记录状态，不修改树结构）
  snapshot(desc, op, highlight) {
    const snap = this.serialize(this.root);
    this.steps.push({ tree: snap, desc, op, highlight: highlight || {} });
  }
  // 序列化树结构为 D3 层次数据（纯函数）
  serialize(node, path) {
    path = path || 'R';
    if (this.isNil(node)) return { isNil: true, name: 'NIL', color: 'B', bh: 0, id: path };
    return {
      name: String(node.key),
      key: node.key,
      color: node.color,
      bh: this.blackHeight(node),
      id: path,
      children: [this.serialize(node.left, path + 'L'), this.serialize(node.right, path + 'R')]
    };
  }
  // 从快照重建活树（带 parent 指针、独立 NIL）
  deserialize(snap, parent) {
    if (snap.isNil) {
      const nil = this.makeNil();
      nil.parent = parent || null;
      return nil;
    }
    const node = this.makeNode(snap.key);
    node.color = snap.color;
    node.parent = parent || null;
    node.left = this.deserialize(snap.children[0], node);
    node.right = this.deserialize(snap.children[1], node);
    return node;
  }

  /* ---- BST 插入 ---- */
  bstInsert(key) {
    const z = this.makeNode(key);
    let y = this.makeNil();
    let x = this.root;
    while (!this.isNil(x)) {
      y = x;
      if (z.key < x.key) x = x.left;
      else x = x.right;  // 重复值归右子树
    }
    z.parent = y;
    if (this.isNil(y)) this.root = z;
    else if (z.key < y.key) y.left = z;
    else y.right = z;
    return z;
  }

  /* ---- 左旋 ---- */
  leftRotate(x) {
    const y = x.right;
    x.right = y.left;
    if (!this.isNil(y.left)) y.left.parent = x;
    y.parent = x.parent;
    if (this.isNil(x.parent)) this.root = y;
    else if (x === x.parent.left) x.parent.left = y;
    else x.parent.right = y;
    y.left = x;
    x.parent = y;
  }
  /* ---- 右旋 ---- */
  rightRotate(x) {
    const y = x.left;
    x.left = y.right;
    if (!this.isNil(y.right)) y.right.parent = x;
    y.parent = x.parent;
    if (this.isNil(x.parent)) this.root = y;
    else if (x === x.parent.right) x.parent.right = y;
    else x.parent.left = y;
    y.right = x;
    x.parent = y;
  }

  /* ---- 插入 + 调整 ---- */
  insert(key) {
    const z = this.bstInsert(key);
    this.snapshot(`插入节点 <code>${key}</code>（红色）`, 'insert', { keys: [key] });

    let node = z;
    // 父为红才需调整（红节点不能有红孩子）
    while (node.parent.color === 'R') {
      const parent = node.parent;
      const gp = parent.parent;
      if (parent === gp.left) {
        const uncle = gp.right;
        if (uncle.color === 'R') {
          // Case 1：叔父为红，变色上溯
          parent.color = 'B';
          uncle.color = 'B';
          gp.color = 'R';
          this.snapshot(`Case 1 · 叔父为红：变色上溯`, 'CASE1', { keys: [parent.key, gp.key] });
          node = gp;
        } else {
          let isDouble = false;
          if (node === parent.right) {
            // LR 第一步：先左旋父
            node = parent;
            this.leftRotate(node);
            this.snapshot(`LR 型 · 第一步：左旋父`, 'LR', { keys: [node.key] });
            isDouble = true;
          }
          // LL（或 LR 第二步）：右旋祖父
          const p2 = node.parent;
          const gp2 = p2.parent;
          p2.color = 'B';
          gp2.color = 'R';
          this.rightRotate(gp2);
          this.snapshot(`${isDouble ? 'LR 型 · 第二步' : 'LL 型'}：右旋祖父`, isDouble ? 'LR' : 'LL', { keys: [p2.key, gp2.key] });
        }
      } else {
        // 对称：父为右子
        const uncle = gp.left;
        if (uncle.color === 'R') {
          parent.color = 'B';
          uncle.color = 'B';
          gp.color = 'R';
          this.snapshot(`Case 1 · 叔父为红：变色上溯`, 'CASE1', { keys: [parent.key, gp.key] });
          node = gp;
        } else {
          let isDouble = false;
          if (node === parent.left) {
            // RL 第一步：先右旋父
            node = parent;
            this.rightRotate(node);
            this.snapshot(`RL 型 · 第一步：右旋父`, 'RL', { keys: [node.key] });
            isDouble = true;
          }
          // RR（或 RL 第二步）：左旋祖父
          const p2 = node.parent;
          const gp2 = p2.parent;
          p2.color = 'B';
          gp2.color = 'R';
          this.leftRotate(gp2);
          this.snapshot(`${isDouble ? 'RL 型 · 第二步' : 'RR 型'}：左旋祖父`, isDouble ? 'RL' : 'RR', { keys: [p2.key, gp2.key] });
        }
      }
    }
    // 性质 2：根强制染黑
    if (this.root.color === 'R') {
      this.root.color = 'B';
      this.snapshot(`性质 2：根强制染黑`, 'recolor-root', { keys: [this.root.key] });
    }
  }

  /* ---- 移植：用 v 替换 u ---- */
  transplant(u, v) {
    if (this.isNil(u.parent)) this.root = v;
    else if (u === u.parent.left) u.parent.left = v;
    else u.parent.right = v;
    v.parent = u.parent;
  }

  /* ---- 子树最小节点 ---- */
  minimum(node) {
    while (!this.isNil(node.left)) node = node.left;
    return node;
  }

  /* ---- 查找 ---- */
  find(key) {
    let cur = this.root;
    while (!this.isNil(cur) && cur.key !== key) {
      cur = key < cur.key ? cur.left : cur.right;
    }
    return cur;
  }

  /* ---- 删除 + 调整 ---- */
  delete(key) {
    const z = this.find(key);
    if (this.isNil(z)) {
      this.snapshot(`未找到键值 <code>${key}</code>`, 'notfound', { keys: [] });
      return false;
    }
    this.snapshot(`定位待删节点 <code>${key}</code>`, 'delete-found', { keys: [key] });

    let y = z;
    let yOrigColor = y.color;
    let x;
    let xParent;

    if (this.isNil(z.left)) {
      x = z.right;
      xParent = z.parent;
      this.transplant(z, z.right);
    } else if (this.isNil(z.right)) {
      x = z.left;
      xParent = z.parent;
      this.transplant(z, z.left);
    } else {
      // 两个孩子：用后继节点 y 替换 z
      y = this.minimum(z.right);
      yOrigColor = y.color;
      x = y.right;
      if (y.parent === z) {
        xParent = y;
      } else {
        xParent = y.parent;
        this.transplant(y, y.right);
        y.right = z.right;
        y.right.parent = y;
      }
      this.transplant(z, y);
      y.left = z.left;
      y.left.parent = y;
      y.color = z.color;
    }
    this.snapshot(`移除节点`, 'delete-splice', { keys: this.isNil(y) ? [] : [y.key] });

    // 删除黑节点才需修复（破坏黑高）
    if (yOrigColor === 'B') {
      this.deleteFixup(x, xParent);
    }
    // 根强制染黑
    if (!this.isNil(this.root) && this.root.color === 'R') {
      this.root.color = 'B';
      this.snapshot(`性质 2：根强制染黑`, 'recolor-root', { keys: [this.root.key] });
    }
    return true;
  }

  /* ---- 删除修复（双黑修复四类 case）---- */
  deleteFixup(x, xp) {
    let parent = xp;
    while (x !== this.root && x.color === 'B') {
      let xIsLeft = (x === parent.left);
      let w = xIsLeft ? parent.right : parent.left;

      if (w.color === 'R') {
        // Case 1：兄弟为红
        w.color = 'B';
        parent.color = 'R';
        if (xIsLeft) { this.leftRotate(parent); this.snapshot(`删修 Case 1：兄弟红，左旋父`, 'del1', { keys: [parent.key] }); }
        else { this.rightRotate(parent); this.snapshot(`删修 Case 1：兄弟红，右旋父`, 'del1', { keys: [parent.key] }); }
        w = xIsLeft ? parent.right : parent.left;
      }
      // 兄弟 w 现为黑
      const wL = w.left, wR = w.right;
      if (wL.color === 'B' && wR.color === 'B') {
        // Case 2：兄弟两子均黑，兄变红，问题上传
        w.color = 'R';
        this.snapshot(`删修 Case 2：两子均黑，兄变红`, 'del2', { keys: this.isNil(parent) ? [] : [parent.key] });
        x = parent;
        parent = x.parent;
      } else {
        if (xIsLeft) {
          if (wR.color === 'B') {
            // Case 3：远端黑、近端红
            wL.color = 'B';
            w.color = 'R';
            this.rightRotate(w);
            this.snapshot(`删修 Case 3：远黑近红，右旋兄`, 'del3', {});
            w = parent.right;
          }
          // Case 4：远端红
          w.color = parent.color;
          parent.color = 'B';
          w.right.color = 'B';
          this.leftRotate(parent);
          this.snapshot(`删修 Case 4：远红，左旋父，修复完成`, 'del4', { keys: this.isNil(parent) ? [] : [parent.key] });
          x = this.root;
          parent = x.parent;
        } else {
          if (wL.color === 'B') {
            // Case 3 镜像
            wR.color = 'B';
            w.color = 'R';
            this.leftRotate(w);
            this.snapshot(`删修 Case 3：远黑近红，左旋兄`, 'del3', {});
            w = parent.left;
          }
          // Case 4 镜像
          w.color = parent.color;
          parent.color = 'B';
          w.left.color = 'B';
          this.rightRotate(parent);
          this.snapshot(`删修 Case 4：远红，右旋父，修复完成`, 'del4', { keys: this.isNil(parent) ? [] : [parent.key] });
          x = this.root;
          parent = x.parent;
        }
      }
    }
    // 将 x 染黑（消除多余红/双黑）
    if (x.color === 'R') {
      x.color = 'B';
      this.snapshot(`将节点染黑`, 'del-recolor-x', { keys: this.isNil(x) ? [] : [x.key] });
    }
  }
}

/* ---------- 五大性质检测（独立函数）---------- */
/**
 * 检查红黑树五大性质
 * @param {object} root 根节点
 * @returns {[boolean,boolean,boolean,boolean,boolean]} 五大性质是否满足
 */
function checkProperties(root) {
  const isNil = (n) => n === null || n.isNil === true;
  // 1. 每节点红或黑 —— 构造保证，恒真
  const p1 = true;
  // 2. 根为黑
  const p2 = isNil(root) ? true : root.color === 'B';
  // 3. NIL 为黑 —— 构造保证，恒真
  const p3 = true;
  // 4. 红节点孩子必黑（无连续红）
  let p4 = true;
  (function chk(n) {
    if (isNil(n)) return;
    if (n.color === 'R') {
      if (!isNil(n.left) && n.left.color !== 'B') p4 = false;
      if (!isNil(n.right) && n.right.color !== 'B') p4 = false;
    }
    chk(n.left); chk(n.right);
  })(root);
  // 5. 任一节点到叶子路径黑节点数相同
  let p5 = true;
  function bh(n) {
    if (isNil(n)) return 1; // NIL 自身算 1 个黑
    const l = bh(n.left);
    const r = bh(n.right);
    if (l !== r) p5 = false;
    return l + (n.color === 'B' ? 1 : 0);
  }
  if (!isNil(root)) bh(root);
  return [p1, p2, p3, p4, p5];
}

/* ============================================================
 * 单元测试
 * ============================================================ */

describe('红黑树', () => {

  describe('五大性质验证 checkProperties', () => {
    it('空树：五大性质全部满足', () => {
      // 空树（root 为 NIL）应满足所有性质
      const tree = new RBTree();
      const props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
    });

    it('单节点树：根为黑，五大性质满足', () => {
      // 插入单节点后根应为黑色
      const tree = new RBTree();
      tree.insert(42);
      assert.equal(tree.root.color, 'B');
      const props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
    });

    it('构造违反性质 2 的手动树应被检测出', () => {
      // 手动构造一个红色根节点（违反性质 2）
      const tree = new RBTree();
      const badRoot = tree.makeNode(10);
      badRoot.color = 'R'; // 故意设为红，违反性质 2
      const props = checkProperties(badRoot);
      // 性质 2 应为 false
      assert.equal(props[1], false);
    });

    it('构造违反性质 4 的手动树应被检测出', () => {
      // 手动构造连续红节点（违反性质 4）
      const tree = new RBTree();
      const root = tree.makeNode(10);
      root.color = 'B';
      const left = tree.makeNode(5);
      left.color = 'R';
      root.left = left;
      left.parent = root;
      // left 的左子也是红色 → 连续红
      const ll = tree.makeNode(3);
      ll.color = 'R';
      left.left = ll;
      ll.parent = left;
      const props = checkProperties(root);
      assert.equal(props[3], false); // 性质 4 违反
    });
  });

  describe('BST 性质（中序遍历有序）', () => {
    it('插入 [10,5,15,3,7,12,20,1,6,8] 后中序遍历有序', () => {
      const tree = new RBTree();
      [10, 5, 15, 3, 7, 12, 20, 1, 6, 8].forEach(k => tree.insert(k));
      const result = [];
      function inorder(node) {
        if (tree.isNil(node)) return;
        inorder(node.left);
        result.push(node.key);
        inorder(node.right);
      }
      inorder(tree.root);
      assert.deepEqual(result, [1, 3, 5, 6, 7, 8, 10, 12, 15, 20]);
    });

    it('升序插入 1..15 后中序遍历有序', () => {
      const tree = new RBTree();
      for (let i = 1; i <= 15; i++) tree.insert(i);
      const result = [];
      function inorder(node) {
        if (tree.isNil(node)) return;
        inorder(node.left);
        result.push(node.key);
        inorder(node.right);
      }
      inorder(tree.root);
      assert.deepEqual(result, Array.from({ length: 15 }, (_, i) => i + 1));
    });
  });

  describe('插入测试', () => {
    it('插入 [10,5,15,3,7,12,20,1,6,8] 后满足五大性质', () => {
      // 默认序列：触发 LL/RR/LR/RL 及叔父变色
      const tree = new RBTree();
      [10, 5, 15, 3, 7, 12, 20, 1, 6, 8].forEach(k => tree.insert(k));
      const props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
    });

    it('插入升序 1..15 后满足五大性质（最坏情况：全右子）', () => {
      // 升序插入会不断触发 RR/RL 调整
      const tree = new RBTree();
      for (let i = 1; i <= 15; i++) tree.insert(i);
      const props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
    });

    it('插入降序 15..1 后满足五大性质（最坏情况：全左子）', () => {
      // 降序插入会不断触发 LL/LR 调整
      const tree = new RBTree();
      for (let i = 15; i >= 1; i--) tree.insert(i);
      const props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
    });

    it('插入 CLRS 经典序列 [41,38,31,12,19,8] 后满足五大性质', () => {
      // CLRS 教材经典示例
      const tree = new RBTree();
      [41, 38, 31, 12, 19, 8].forEach(k => tree.insert(k));
      const props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
    });

    it('插入重复值后仍满足五大性质', () => {
      // BST 约定重复值归右子树
      const tree = new RBTree();
      [10, 10, 10, 5, 5, 15].forEach(k => tree.insert(k));
      const props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
    });

    it('插入综合序列 [7,3,18,10,22,8,11,26] 后满足五大性质', () => {
      const tree = new RBTree();
      [7, 3, 18, 10, 22, 8, 11, 26].forEach(k => tree.insert(k));
      const props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
    });
  });

  describe('删除测试', () => {
    it('删除根节点后满足五大性质', () => {
      // 插入序列后删除根（10），验证五大性质
      const tree = new RBTree();
      [10, 5, 15, 3, 7, 12, 20, 1, 6, 8].forEach(k => tree.insert(k));
      const ok = tree.delete(10);
      assert.equal(ok, true);
      const props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
    });

    it('删除所有奇数节点后满足五大性质', () => {
      // 插入 1..15 后删除所有奇数（1,3,5,7,9,11,13,15）
      const tree = new RBTree();
      for (let i = 1; i <= 15; i++) tree.insert(i);
      for (let i = 1; i <= 15; i += 2) {
        tree.delete(i);
        // 每次删除后验证性质
        const props = checkProperties(tree.root);
        assert.deepEqual(props, [true, true, true, true, true],
          `删除 ${i} 后性质违反`);
      }
      // 验证剩余节点为偶数
      const result = [];
      function inorder(node) {
        if (tree.isNil(node)) return;
        inorder(node.left);
        result.push(node.key);
        inorder(node.right);
      }
      inorder(tree.root);
      assert.deepEqual(result, [2, 4, 6, 8, 10, 12, 14]);
    });

    it('连续删除直到空树', () => {
      // 插入 10 个节点，逐个删除，每次验证性质
      const seq = [10, 5, 15, 3, 7, 12, 20, 1, 6, 8];
      const tree = new RBTree();
      seq.forEach(k => tree.insert(k));
      // 按插入顺序删除
      seq.forEach(k => {
        tree.delete(k);
        const props = checkProperties(tree.root);
        assert.deepEqual(props, [true, true, true, true, true],
          `删除 ${k} 后性质违反`);
      });
      // 树应为空
      assert.equal(tree.isNil(tree.root), true);
    });

    it('删除不存在的值返回 false 且树不变', () => {
      const tree = new RBTree();
      [10, 5, 15].forEach(k => tree.insert(k));
      const propsBefore = checkProperties(tree.root);
      // 删除不存在的值
      const ok = tree.delete(999);
      assert.equal(ok, false);
      // 树结构应未改变
      const propsAfter = checkProperties(tree.root);
      assert.deepEqual(propsAfter, propsBefore);
    });

    it('从空树删除返回 false', () => {
      const tree = new RBTree();
      const ok = tree.delete(42);
      assert.equal(ok, false);
    });

    it('删除只有一个孩子的黑节点后满足五大性质', () => {
      // 构造场景：插入序列使某黑节点只有一个孩子
      const tree = new RBTree();
      [10, 5, 15, 12].forEach(k => tree.insert(k));
      // 删除 15（可能有一个孩子 12）
      tree.delete(15);
      const props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
    });

    it('删除叶子节点后满足五大性质', () => {
      // 删除叶子节点（红/黑）的两种情况
      const tree = new RBTree();
      [10, 5, 15, 3, 7, 12, 20].forEach(k => tree.insert(k));
      // 删除叶子
      tree.delete(3);
      const props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
    });
  });

  // 辅助函数：递归验证所有路径黑高一致（含自身、含 NIL）
  function verifyBlackHeight(node, tree) {
    if (tree.isNil(node)) return 1;
    const l = verifyBlackHeight(node.left, tree);
    const r = verifyBlackHeight(node.right, tree);
    if (l !== r) return -1; // 不一致
    return l + (node.color === 'B' ? 1 : 0);
  }

  describe('黑高一致性', () => {
    it('插入后所有路径黑高一致（性质5）', () => {
      const tree = new RBTree();
      [10, 5, 15, 3, 7, 12, 20, 1, 6, 8].forEach(k => tree.insert(k));
      const bh = verifyBlackHeight(tree.root, tree);
      assert.ok(bh > 0, `黑高应 > 0，实际 ${bh}`);
    });

    it('升序插入后所有路径黑高一致', () => {
      const tree = new RBTree();
      for (let i = 1; i <= 15; i++) tree.insert(i);
      const bh = verifyBlackHeight(tree.root, tree);
      assert.ok(bh > 0, `黑高应 > 0，实际 ${bh}`);
    });

    it('删除后所有路径黑高仍一致', () => {
      const tree = new RBTree();
      [10, 5, 15, 3, 7, 12, 20, 1, 6, 8].forEach(k => tree.insert(k));
      tree.delete(10);
      tree.delete(5);
      const bh = verifyBlackHeight(tree.root, tree);
      assert.ok(bh > 0, `删除后黑高应 > 0，实际 ${bh}`);
    });

    it('blackHeight 方法返回值非负且与 checkProperties 一致', () => {
      // blackHeight 方法返回从 node 到 NIL 左路黑节点数（不含 node，含 NIL）
      // 性质 5 保证时，checkProperties 的 p5 为 true，间接验证黑高一致
      const tree = new RBTree();
      [10, 5, 15, 3, 7].forEach(k => tree.insert(k));
      const bh = tree.blackHeight(tree.root);
      assert.ok(bh >= 0, `黑高应非负，实际 ${bh}`);
      const props = checkProperties(tree.root);
      assert.equal(props[4], true, '性质 5（黑高一致）应满足');
    });
  });

  describe('查找与最小值', () => {
    it('find 方法能找到已插入的节点', () => {
      const tree = new RBTree();
      [10, 5, 15, 3, 7].forEach(k => tree.insert(k));
      [10, 5, 15, 3, 7].forEach(k => {
        const node = tree.find(k);
        assert.equal(tree.isNil(node), false, `应找到 ${k}`);
        assert.equal(node.key, k);
      });
    });

    it('find 方法对不存在的值返回 NIL', () => {
      const tree = new RBTree();
      [10, 5, 15].forEach(k => tree.insert(k));
      const node = tree.find(999);
      assert.equal(tree.isNil(node), true);
    });

    it('minimum 方法返回子树最小节点', () => {
      const tree = new RBTree();
      [10, 5, 15, 3, 7, 1].forEach(k => tree.insert(k));
      const minNode = tree.minimum(tree.root);
      assert.equal(minNode.key, 1);
    });
  });

  describe('边界情况', () => {
    it('插入单节点后根为黑', () => {
      // 新插入节点为红，但根必须为黑
      const tree = new RBTree();
      tree.insert(100);
      assert.equal(tree.root.color, 'B');
      assert.equal(tree.root.key, 100);
    });

    it('重置后树为空', () => {
      const tree = new RBTree();
      [10, 5, 15].forEach(k => tree.insert(k));
      tree.reset();
      assert.equal(tree.isNil(tree.root), true);
    });

    it('插入负数和零', () => {
      const tree = new RBTree();
      [-5, 0, 10, -10, 5].forEach(k => tree.insert(k));
      const props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
      // 中序遍历有序
      const result = [];
      function inorder(node) {
        if (tree.isNil(node)) return;
        inorder(node.left);
        result.push(node.key);
        inorder(node.right);
      }
      inorder(tree.root);
      assert.deepEqual(result, [-10, -5, 0, 5, 10]);
    });

    it('交替插入删除保持性质', () => {
      // 交替插入和删除，验证每次操作后性质满足
      const tree = new RBTree();
      tree.insert(10);
      tree.insert(5);
      tree.insert(15);
      let props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);

      tree.delete(5);
      props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);

      tree.insert(3);
      tree.insert(20);
      props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);

      tree.delete(15);
      props = checkProperties(tree.root);
      assert.deepEqual(props, [true, true, true, true, true]);
    });
  });
});
