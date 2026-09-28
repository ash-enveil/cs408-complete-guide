/**
 * 银行家算法单元测试
 *
 * 测试覆盖演示：19-银行家算法.html
 * 考点覆盖：
 *   1. Need 矩阵计算（Need[i][j] = Max[i][j] - Allocation[i][j]）
 *   2. Available 向量计算（Available[j] = Total[j] - Σ Allocation[i][j]）
 *   3. 安全性算法 computeSafeSteps：返回安全序列与系统是否安全
 *   4. 资源请求三步验证 validateRequest：
 *      ① Request ≤ Need ② Request ≤ Available ③ 试分配后安全性检查
 *
 * 算法从 HTML 中提取并剥离 Vue/DOM 依赖，保留纯算法逻辑。
 * 运行：node --test 19-银行家算法.test.js
 */

import { describe, it } from 'node:test';
import assert from 'node:assert/strict';

/* ============================================================
 * 核心算法（从 19-银行家算法.html 提取，去掉 Vue 依赖）
 * ============================================================ */

/**
 * 计算 Need 矩阵：Need[i][j] = Max[i][j] - Allocation[i][j]
 * @param {number[][]} max 最大需求矩阵 n×m
 * @param {number[][]} allocation 已分配矩阵 n×m
 * @returns {number[][]} Need 矩阵
 */
function computeNeed(max, allocation) {
  return max.map((row, i) =>
    row.map((v, j) => v - (allocation[i][j] || 0))
  );
}

/**
 * 计算 Available 向量：Available[j] = Total[j] - Σ Allocation[i][j]
 * 结果非负（Math.max(0, ...) 防止数据异常）
 * @param {number[]} total 各资源总数
 * @param {number[][]} allocation 已分配矩阵
 * @param {number} n 进程数
 * @returns {number[]} Available 向量
 */
function computeAvailable(total, allocation, n) {
  return total.map((t, j) => {
    let used = 0;
    for (let i = 0; i < n; i++) used += (allocation[i][j] || 0);
    return Math.max(0, t - used);
  });
}

/**
 * 安全性算法：判断系统是否处于安全状态，并给出一个安全序列
 * 算法步骤：
 *   1. 初始化 Work = Available，Finish[i] = false
 *   2. 循环查找 Need[i] ≤ Work 且 Finish[i]=false 的进程
 *   3. 找到后 Work += Allocation[i]，Finish[i] = true，加入安全序列
 *   4. 全部 Finish=true 则安全；否则不安全（可能死锁）
 *
 * @param {number[]} available 可用资源向量
 * @param {number[][]} max 最大需求矩阵
 * @param {number[][]} allocation 已分配矩阵
 * @param {number} n 进程数
 * @param {number} m 资源数
 * @returns {{isSafe:boolean, seq:number[], work:number[], finish:boolean[], need:number[][]}}
 */
function computeSafeSteps(available, max, allocation, n, m) {
  const need = max.map((row, i) =>
    row.map((v, j) => v - (allocation[i][j] || 0))
  );
  const work = [...available];
  const finish = Array(n).fill(false);
  const seq = [];
  let found = true;
  // 反复扫描，找不到任何可满足进程时退出
  while (found && seq.length < n) {
    found = false;
    for (let i = 0; i < n; i++) {
      if (finish[i]) continue;
      // Need[i] 每个分量都 ≤ Work 对应分量
      const ok = need[i].every((v, j) => v <= work[j]);
      if (ok) {
        // 进程可完成，释放其占有的资源
        for (let j = 0; j < m; j++) work[j] += allocation[i][j];
        finish[i] = true;
        seq.push(i);
        found = true;
        break; // 本轮找到一个就跳出，重新从头扫描
      }
    }
  }
  return { isSafe: finish.every(v => v), seq, work, finish, need };
}

/**
 * 资源请求三步验证
 *   步骤1: Request ≤ Need        —— 请求不能超过声明最大需求
 *   步骤2: Request ≤ Available   —— 系统必须有足够资源
 *   步骤3: 试分配后安全性检查     —— 安全则允许，否则拒绝
 *
 * @param {number[]} request 请求向量
 * @param {number} processIdx 发起请求的进程下标
 * @param {number[]} available 当前可用资源
 * @param {number[][]} max 最大需求矩阵
 * @param {number[][]} allocation 已分配矩阵
 * @param {number} n 进程数
 * @param {number} m 资源数
 * @returns {{valid:boolean, reason:string, safeSeq?:number[]}}
 */
function validateRequest(request, processIdx, available, max, allocation, n, m) {
  const need = max.map((row, i) =>
    row.map((v, j) => v - (allocation[i][j] || 0))
  );
  // 步骤1: Request ≤ Need
  const step1 = request.every((v, j) => v <= need[processIdx][j]);
  if (!step1) return { valid: false, reason: 'Request > Need' };
  // 步骤2: Request ≤ Available
  const step2 = request.every((v, j) => v <= available[j]);
  if (!step2) return { valid: false, reason: 'Request > Available' };
  // 步骤3: 试分配后安全性检查
  const newAvail = available.map((v, j) => v - request[j]);
  const newAlloc = allocation.map((row, k) =>
    k === processIdx ? row.map((v, j) => v + request[j]) : [...row]
  );
  const result = computeSafeSteps(newAvail, max, newAlloc, n, m);
  return {
    valid: result.isSafe,
    reason: result.isSafe ? '安全' : '不安全',
    safeSeq: result.seq
  };
}

/* ============================================================
 * 单元测试
 * ============================================================ */

describe('银行家算法', () => {

  describe('Need 矩阵计算', () => {
    it('王道经典例题：Need = Max - Allocation', () => {
      // 王道教材经典例题数据
      const max = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]];
      const allocation = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]];
      const need = computeNeed(max, allocation);
      // 逐行校验：Need[i] = Max[i] - Allocation[i]
      assert.deepEqual(need[0], [7, 4, 3]); // 7-0, 5-1, 3-0
      assert.deepEqual(need[1], [1, 2, 2]); // 3-2, 2-0, 2-0
      assert.deepEqual(need[2], [6, 0, 0]); // 9-3, 0-0, 2-2
      assert.deepEqual(need[3], [0, 1, 1]); // 2-2, 2-1, 2-1
      assert.deepEqual(need[4], [4, 3, 1]); // 4-0, 3-0, 3-2
    });

    it('零分配时 Need 等于 Max', () => {
      // 边界情况：尚未分配任何资源，Need 即为 Max
      const max = [[5, 5], [3, 4]];
      const allocation = [[0, 0], [0, 0]];
      const need = computeNeed(max, allocation);
      assert.deepEqual(need, [[5, 5], [3, 4]]);
    });

    it('Max 等于 Allocation 时 Need 全零', () => {
      // 边界情况：已分配全部声明需求，Need 全为 0
      const max = [[2, 3], [4, 1]];
      const allocation = [[2, 3], [4, 1]];
      const need = computeNeed(max, allocation);
      assert.deepEqual(need, [[0, 0], [0, 0]]);
    });
  });

  describe('Available 向量计算', () => {
    it('王道经典例题：Available = Total - Σ Allocation', () => {
      // 总资源 A=10, B=5, C=7；已分配合计 [7, 2, 5]
      // 期望 Available = [3, 3, 2]
      const total = [10, 5, 7];
      const allocation = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]];
      const available = computeAvailable(total, allocation, 5);
      assert.deepEqual(available, [3, 3, 2]);
    });

    it('无分配时 Available 等于 Total', () => {
      const total = [8, 6, 4];
      const allocation = [[0, 0, 0], [0, 0, 0]];
      const available = computeAvailable(total, allocation, 2);
      assert.deepEqual(available, [8, 6, 4]);
    });
  });

  describe('安全性算法 computeSafeSteps', () => {
    // 王道经典例题的标准数据
    const max = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]];
    const allocation = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]];
    const available = [3, 3, 2];
    const n = 5, m = 3;

    it('王道经典例题：系统安全，安全序列为 P1→P3→P0→P2→P4', () => {
      const result = computeSafeSteps(available, max, allocation, n, m);
      // 系统处于安全状态
      assert.equal(result.isSafe, true);
      // 安全序列应为 [1, 3, 0, 2, 4]，即 P1→P3→P0→P2→P4
      assert.deepEqual(result.seq, [1, 3, 0, 2, 4]);
      // 所有进程 Finish 均为 true
      assert.deepEqual(result.finish, [true, true, true, true, true]);
      // 最终 Work 应等于 Total（资源全部回收）
      // Total = Available + Σ Allocation = [3,3,2] + [7,2,5] = [10,5,7]... 不对
      // 实际 ΣAllocation = [7,2,5]，所以 Final Work = [3+7, 3+2, 2+5] = [10,5,7]
      assert.deepEqual(result.work, [10, 5, 7]);
    });

    it('Need 矩阵计算正确（嵌入安全性算法内部）', () => {
      // 安全性算法返回的 need 应与单独计算一致
      const result = computeSafeSteps(available, max, allocation, n, m);
      const expectedNeed = computeNeed(max, allocation);
      assert.deepEqual(result.need, expectedNeed);
    });

    it('不安全场景：所有进程的 Need 均大于 Available', () => {
      // 构造 2 进程 2 资源场景：Available 不足以满足任一进程
      // P0 Need=[5,5], P1 Need=[4,4]，Available=[2,2]
      // 两者均无法满足，系统不安全
      const unsafeMax = [[5, 5], [4, 4]];
      const unsafeAlloc = [[0, 0], [0, 0]];
      const unsafeAvail = [2, 2];
      const result = computeSafeSteps(unsafeAvail, unsafeMax, unsafeAlloc, 2, 2);
      assert.equal(result.isSafe, false);
      assert.equal(result.seq.length, 0);
      assert.deepEqual(result.finish, [false, false]);
    });

    it('不安全场景：能部分推进但最终无法满足所有进程', () => {
      // P0 Need=[3,0] Alloc=[0,0]，P1 Need=[5,5] Alloc=[3,3]
      // Available=[3,0]
      // P0 可完成 → Work=[3,0]，但 P1 Need=[5,5] 仍无法满足（5>3, 5>0）
      const max = [[3, 0], [8, 8]];
      const alloc = [[0, 0], [3, 3]];
      const avail = [3, 0];
      const result = computeSafeSteps(avail, max, alloc, 2, 2);
      assert.equal(result.isSafe, false);
      // P0 能完成但 P1 不能
      assert.deepEqual(result.finish, [true, false]);
      assert.deepEqual(result.seq, [0]);
    });

    it('边界：所有进程 Need 全 0，立即全部完成', () => {
      // Max == Allocation，所有 Need 均为 0，按顺序立即完成
      const max = [[2, 2], [3, 3]];
      const alloc = [[2, 2], [3, 3]];
      const avail = [1, 1];
      const result = computeSafeSteps(avail, max, alloc, 2, 2);
      assert.equal(result.isSafe, true);
      assert.deepEqual(result.seq, [0, 1]);
    });

    it('单进程场景：Need ≤ Available 即安全', () => {
      const max = [[5]];
      const alloc = [[1]];
      const avail = [4];
      const result = computeSafeSteps(avail, max, alloc, 1, 1);
      assert.equal(result.isSafe, true);
      assert.deepEqual(result.seq, [0]);
    });

    it('单进程场景：Need > Available 不安全', () => {
      const max = [[10]];
      const alloc = [[1]];
      const avail = [4];
      const result = computeSafeSteps(avail, max, alloc, 1, 1);
      assert.equal(result.isSafe, false);
      assert.deepEqual(result.seq, []);
    });
  });

  describe('资源请求验证 validateRequest', () => {
    // 王道经典例题基础状态
    const max = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]];
    const allocation = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]];
    const available = [3, 3, 2];
    const n = 5, m = 3;

    it('步骤1失败：Request > Need 应被拒绝', () => {
      // P1 的 Need = [1,2,2]，请求 [2,2,2] 第一个分量超过 Need
      const request = [2, 2, 2];
      const result = validateRequest(request, 1, available, max, allocation, n, m);
      assert.equal(result.valid, false);
      assert.equal(result.reason, 'Request > Need');
    });

    it('步骤2失败：Request ≤ Need 但 Request > Available', () => {
      // P0 的 Need=[7,4,3]，请求 [7,3,2]：≤ Need ✓，但 7 > Available[0]=3
      const request = [7, 3, 2];
      const result = validateRequest(request, 0, available, max, allocation, n, m);
      assert.equal(result.valid, false);
      assert.equal(result.reason, 'Request > Available');
    });

    it('步骤3通过：P1 申请 [1,0,2] 试分配后仍安全（王道经典请求例）', () => {
      // 王道经典资源请求例：P1 申请 Request=[1,0,2]
      // Need[1]=[1,2,2] ✓；Available=[3,3,2] ✓
      // 试分配后 Available=[2,3,0], Allocation[P1]=[3,0,2], Need[P1]=[0,2,0]
      // 安全序列应为 P1→P3→P0→P2→P4
      const request = [1, 0, 2];
      const result = validateRequest(request, 1, available, max, allocation, n, m);
      assert.equal(result.valid, true);
      assert.equal(result.reason, '安全');
      // 验证返回的安全序列
      assert.deepEqual(result.safeSeq, [1, 3, 0, 2, 4]);
    });

    it('请求 0 向量：无变化，应通过且安全', () => {
      // 空请求不会改变系统状态，自然仍安全
      const request = [0, 0, 0];
      const result = validateRequest(request, 0, available, max, allocation, n, m);
      assert.equal(result.valid, true);
    });

    it('试分配后不安全：应拒绝请求', () => {
      // 构造真正不安全场景：P0 申请全部 Available [3,3,2]
      // P0 Need=[7,4,3]，Request=[3,3,2]：≤Need ✓，≤Available ✓
      // 试分配后 Available=[0,0,0], Allocation[P0]=[3,4,2], Need[P0]=[4,1,1]
      //   所有进程 Need 均大于 [0,0,0]，无法满足任何进程 → 不安全
      const tinyAvail = [3, 3, 2];
      const tinyMax = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]];
      const tinyAlloc = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]];
      const request = [3, 3, 2];
      const result = validateRequest(request, 0, tinyAvail, tinyMax, tinyAlloc, 5, 3);
      assert.equal(result.valid, false);
      assert.equal(result.reason, '不安全');
    });

    it('请求恰好等于 Need 且试分配后安全', () => {
      // P3 Need=[0,1,1]，申请 [0,1,1]：≤Need ✓，≤Available ✓
      // 试分配后 Available=[3,2,1], Allocation[P3]=[2,2,2], Need[P3]=[0,0,0]
      //   P3 立即可完成 Work→[5,4,3]
      //   然后按原序列推进，应仍安全
      const request = [0, 1, 1];
      const result = validateRequest(request, 3, available, max, allocation, n, m);
      assert.equal(result.valid, true);
      assert.equal(result.reason, '安全');
    });
  });

  describe('综合场景验证', () => {
    it('王道经典例题：初始状态安全 + P1 请求 [1,0,2] 通过', () => {
      // 综合验证：初始安全 + 一次合法请求后仍安全
      const max = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]];
      const allocation = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]];
      const available = [3, 3, 2];
      const n = 5, m = 3;

      // 初始安全检查
      const init = computeSafeSteps(available, max, allocation, n, m);
      assert.equal(init.isSafe, true);

      // P1 请求 [1,0,2]
      const reqResult = validateRequest([1, 0, 2], 1, available, max, allocation, n, m);
      assert.equal(reqResult.valid, true);

      // 真分配后的新状态
      const newAvail = available.map((v, j) => v - [1, 0, 2][j]);
      const newAlloc = allocation.map((row, k) =>
        k === 1 ? row.map((v, j) => v + [1, 0, 2][j]) : [...row]
      );

      // 再次安全检查
      const after = computeSafeSteps(newAvail, max, newAlloc, n, m);
      assert.equal(after.isSafe, true);
      assert.deepEqual(after.seq, [1, 3, 0, 2, 4]);
    });

    it('连续合法请求后系统仍保持安全', () => {
      // 模拟两次合法请求，验证系统始终安全
      const max = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]];
      let allocation = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]];
      let available = [3, 3, 2];
      const n = 5, m = 3;

      // 第一次：P1 申请 [1,0,2]（王道经典，安全）
      let req = [1, 0, 2];
      let r1 = validateRequest(req, 1, available, max, allocation, n, m);
      assert.equal(r1.valid, true);
      available = available.map((v, j) => v - req[j]);
      allocation = allocation.map((row, k) =>
        k === 1 ? row.map((v, j) => v + req[j]) : [...row]
      );
      // 此时 Available=[2,3,0]

      // 第二次：P4 申请 [1,0,0]（Need[4]=[4,3,1]，满足 Need 和 Available）
      // 试分配后 Available=[1,3,0]，安全序列 [1,3,4,2,0] 存在
      req = [1, 0, 0];
      let r2 = validateRequest(req, 4, available, max, allocation, n, m);
      assert.equal(r2.valid, true);
    });
  });
});
