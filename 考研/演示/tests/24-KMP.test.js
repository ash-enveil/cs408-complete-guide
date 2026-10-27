/**
 * KMP 字符串匹配算法单元测试
 *
 * 测试覆盖演示：24-KMP字符串匹配.html
 * 考点覆盖：
 *   1. next 数组构建（1-indexed，王道约定 next[1]=0）
 *   2. nextval 改进版数组（P[j]==P[next[j]] 时继承）
 *   3. KMP 匹配算法（主串指针不回退）
 *   4. 暴力匹配对比（验证结果一致性 + 比较次数优化）
 *
 * 算法从 HTML 中提取并剥离 Vue/DOM 依赖，保留纯算法逻辑。
 * 运行：node --test 24-KMP.test.js
 */

import { describe, it } from 'node:test';
import assert from 'node:assert/strict';

/* ============================================================
 * 核心算法（从 24-KMP字符串匹配.html 提取，去掉 Vue 依赖）
 * ============================================================ */

/**
 * 构建 next 数组（1-indexed，王道约定 next[1]=0）
 * next[j] 表示 T[1..j-1] 的最长相等前后缀长度 + 1
 * @param {string} pattern 模式串
 * @returns {number[]} next 数组，长度 m+1，next[0] 为占位
 */
function buildNext(pattern) {
  const m = pattern.length;
  const P = ' ' + pattern;          // P[1..m]，前置空格使下标从 1 开始
  const next = new Array(m + 1).fill(0);
  let i = 1, k = 0;
  while (i < m) {
    if (k === 0 || P[i] === P[k]) {
      // k=0 起点扩展 或 字符匹配，扩展前后缀
      i++; k++;
      next[i] = k;
    } else {
      // 失配，k 回退到 next[k]
      k = next[k];
    }
  }
  return next;
}

/**
 * 构建 nextval 改进版数组
 * 规则：若 P[j] == P[next[j]] 则 nextval[j] = nextval[next[j]]（同字符继承）
 *       否则 nextval[j] = next[j]
 * @param {string} pattern 模式串
 * @param {number[]} next 已构建的 next 数组
 * @returns {number[]} nextval 数组，长度 m+1
 */
function buildNextval(pattern, next) {
  const m = pattern.length;
  const P = ' ' + pattern;
  const nextval = new Array(m + 1).fill(0);
  nextval[1] = 0;  // 首字符恒为 0
  for (let j = 2; j <= m; j++) {
    if (P[j] === P[next[j]]) {
      // 同字符：回退后仍会失配，直接继承
      nextval[j] = nextval[next[j]];
    } else {
      nextval[j] = next[j];
    }
  }
  return nextval;
}

/**
 * KMP 匹配算法（主串指针 i 不回退，模式串指针 j 借 next 滑动）
 * @param {string} mainStr 主串
 * @param {string} pattern 模式串
 * @param {number[]} next next 数组
 * @returns {{matchPos:number, comparisons:number}} matchPos 为 1-indexed 匹配位置，-1 表示无匹配
 */
function buildKMPMatch(mainStr, pattern, next) {
  const n = mainStr.length, m = pattern.length;
  const S = ' ' + mainStr, P = ' ' + pattern;
  let i = 1, j = 1, comparisons = 0, matchPos = -1;
  while (i <= n && j <= m) {
    if (j === 0 || S[i] === P[j]) {
      // j=0 表示模式串已滑过，整体右移一位；或字符匹配
      if (j !== 0) comparisons++;  // 只有真实比较才计数
      i++; j++;
    } else {
      // 失配，j 按 next 滑动
      comparisons++;
      j = next[j];
    }
  }
  // j > m 表示模式串完整匹配
  if (j > m) matchPos = i - m;
  return { matchPos, comparisons };
}

/**
 * 暴力（朴素）匹配算法
 * @param {string} mainStr 主串
 * @param {string} pattern 模式串
 * @returns {{matchPos:number, comparisons:number}} matchPos 为 1-indexed 匹配位置，-1 表示无匹配
 */
function buildBruteMatch(mainStr, pattern) {
  const n = mainStr.length, m = pattern.length;
  const S = ' ' + mainStr, P = ' ' + pattern;
  let comparisons = 0, matchPos = -1;
  // 主串指针回退，逐个起点尝试
  for (let base = 1; base <= n - m + 1; base++) {
    let j = 1;
    while (j <= m) {
      comparisons++;
      if (S[base + j - 1] !== P[j]) break;
      j++;
    }
    if (j > m) { matchPos = base; break; }
  }
  return { matchPos, comparisons };
}

/* ============================================================
 * 单元测试
 * ============================================================ */

describe('KMP 字符串匹配', () => {

  describe('next 数组构建 buildNext', () => {
    it('王道经典：pattern="abcac" 的 next 数组', () => {
      // P = "abcac"，P[1..5]
      // next[1]=0（约定）；T[1..1]="a" 无相等前后缀 → next[2]=1
      // T[1..2]="ab" 无相等前后缀 → next[3]=1
      // T[1..3]="abc" 无相等前后缀 → next[4]=1
      // T[1..4]="abca" 前后缀 "a" 相等（长度1）→ next[5]=2
      const next = buildNext('abcac');
      // 完整数组（含占位 next[0]）
      assert.deepEqual(next, [0, 0, 1, 1, 1, 2]);
    });

    it('pattern="ababaaabab" 的 next 数组（10 字符综合例）', () => {
      // 王道综合例：next[1..10] = [0,1,1,2,3,4,2,2,3,4]
      const next = buildNext('ababaaabab');
      assert.deepEqual(next, [0, 0, 1, 1, 2, 3, 4, 2, 2, 3, 4]);
    });

    it('pattern="aaaab" 的 next 数组（重复字符）', () => {
      // 全 a 前缀：T[1..1]="a" 长1 → next[2]=1
      // T[1..2]="aa" 前后缀 "a" 长1 → next[3]=2
      // T[1..3]="aaa" 前后缀 "aa" 长2 → next[4]=3
      // T[1..4]="aaaa" 前后缀 "aaa" 长3 → next[5]=4
      const next = buildNext('aaaab');
      assert.deepEqual(next, [0, 0, 1, 2, 3, 4]);
    });

    it('pattern="a" 的 next 数组（单字符边界）', () => {
      // 单字符模式串，next[1]=0
      const next = buildNext('a');
      assert.deepEqual(next, [0, 0]);
    });

    it('pattern="ab" 的 next 数组（两字符边界）', () => {
      // next[1]=0, next[2]=1（T[1..1]="a" 无相等前后缀）
      const next = buildNext('ab');
      assert.deepEqual(next, [0, 0, 1]);
    });

    it('next[1] 恒为 0、next[2] 恒为 1（长度≥2 时）', () => {
      // 王道易错点：next[1]=0, next[2]=1 是约定值
      const patterns = ['ab', 'abc', 'abcd', 'ababaaabab', 'aaaab'];
      for (const p of patterns) {
        const next = buildNext(p);
        assert.equal(next[1], 0, `pattern=${p} 的 next[1] 应为 0`);
        assert.equal(next[2], 1, `pattern=${p} 的 next[2] 应为 1`);
      }
    });

    it('pattern="abc" 短模式 next 数组', () => {
      // T[1..1]="a" 无 → next[2]=1；T[1..2]="ab" 无 → next[3]=1
      const next = buildNext('abc');
      assert.deepEqual(next, [0, 0, 1, 1]);
    });
  });

  describe('nextval 数组构建 buildNextval', () => {
    it('pattern="abcac" 的 nextval 数组', () => {
      // next = [0, 0, 1, 1, 1, 2]
      // nextval[1]=0
      // j=2: P[2]='b' vs P[next[2]=1]='a'，不等 → nextval[2]=next[2]=1
      // j=3: P[3]='c' vs P[next[3]=1]='a'，不等 → nextval[3]=next[3]=1
      // j=4: P[4]='a' vs P[next[4]=1]='a'，相等 → nextval[4]=nextval[1]=0
      // j=5: P[5]='c' vs P[next[5]=2]='b'，不等 → nextval[5]=next[5]=2
      const next = buildNext('abcac');
      const nextval = buildNextval('abcac', next);
      assert.deepEqual(nextval, [0, 0, 1, 1, 0, 2]);
    });

    it('pattern="ababaaabab" 的 nextval 数组', () => {
      // nextval[1..10] = [0,1,0,1,0,4,2,1,0,1]
      const next = buildNext('ababaaabab');
      const nextval = buildNextval('ababaaabab', next);
      assert.deepEqual(nextval, [0, 0, 1, 0, 1, 0, 4, 2, 1, 0, 1]);
    });

    it('pattern="aaaab" 的 nextval 数组（重复字符优化明显）', () => {
      // next = [0, 0, 1, 2, 3, 4]
      // nextval[1]=0
      // j=2: P[2]='a' == P[next[2]=1]='a' → nextval[2]=nextval[1]=0
      // j=3: P[3]='a' == P[next[3]=2]='a' → nextval[3]=nextval[2]=0
      // j=4: P[4]='a' == P[next[4]=3]='a' → nextval[4]=nextval[3]=0
      // j=5: P[5]='b' != P[next[5]=4]='a' → nextval[5]=next[5]=4
      const next = buildNext('aaaab');
      const nextval = buildNextval('aaaab', next);
      assert.deepEqual(nextval, [0, 0, 0, 0, 0, 4]);
    });

    it('单字符 pattern="a" 的 nextval', () => {
      const next = buildNext('a');
      const nextval = buildNextval('a', next);
      assert.deepEqual(nextval, [0, 0]);
    });
  });

  describe('KMP 匹配 buildKMPMatch', () => {
    it('王道经典：S="ababcabcacbab", T="abcac" 匹配位置=6', () => {
      // 王道教材经典例：匹配位置 6（1-indexed）
      const next = buildNext('abcac');
      const result = buildKMPMatch('ababcabcacbab', 'abcac', next);
      assert.equal(result.matchPos, 6);
      // 比较次数应为 12
      assert.equal(result.comparisons, 12);
    });

    it('主串等于模式串：S=T="ababaaabab" 匹配位置=1', () => {
      const next = buildNext('ababaaabab');
      const result = buildKMPMatch('ababaaabab', 'ababaaabab', next);
      assert.equal(result.matchPos, 1);
    });

    it('无匹配：S="aaaaa", T="b" 匹配位置=-1', () => {
      const next = buildNext('b');
      const result = buildKMPMatch('aaaaa', 'b', next);
      assert.equal(result.matchPos, -1);
    });

    it('S="abcdefg", T="def" 匹配位置=4', () => {
      const next = buildNext('def');
      const result = buildKMPMatch('abcdefg', 'def', next);
      assert.equal(result.matchPos, 4);
    });

    it('模式串长于主串：应无匹配', () => {
      // 边界：m > n 时无法匹配
      const next = buildNext('abcdef');
      const result = buildKMPMatch('abc', 'abcdef', next);
      assert.equal(result.matchPos, -1);
    });

    it('主串开头即匹配：S="abcxyz", T="abc" 匹配位置=1', () => {
      const next = buildNext('abc');
      const result = buildKMPMatch('abcxyz', 'abc', next);
      assert.equal(result.matchPos, 1);
    });

    it('主串末尾匹配：S="xyzabc", T="abc" 匹配位置=4', () => {
      const next = buildNext('abc');
      const result = buildKMPMatch('xyzabc', 'abc', next);
      assert.equal(result.matchPos, 4);
    });
  });

  describe('暴力匹配 buildBruteMatch', () => {
    it('王道经典：S="ababcabcacbab", T="abcac" 匹配位置=6', () => {
      const result = buildBruteMatch('ababcabcacbab', 'abcac');
      assert.equal(result.matchPos, 6);
      // 暴力比较次数应为 16（比 KMP 的 12 多）
      assert.equal(result.comparisons, 16);
    });

    it('无匹配：S="aaaaa", T="b" 匹配位置=-1', () => {
      const result = buildBruteMatch('aaaaa', 'b');
      assert.equal(result.matchPos, -1);
    });

    it('模式串长于主串：应无匹配', () => {
      const result = buildBruteMatch('abc', 'abcdef');
      assert.equal(result.matchPos, -1);
    });
  });

  describe('KMP 与暴力匹配一致性', () => {
    // 多组测试数据，验证 KMP 和暴力匹配结果一致
    const testCases = [
      { s: 'ababcabcacbab', p: 'abcac' },     // 王道经典
      { s: 'ababaaabab', p: 'ababaaabab' },   // 主串等于模式串
      { s: 'aaaaa', p: 'b' },                 // 无匹配
      { s: 'abcdefg', p: 'def' },             // 末尾匹配
      { s: 'abcxyz', p: 'abc' },              // 开头匹配
      { s: 'xyzabc', p: 'abc' },              // 末尾匹配
      { s: 'aababcabca', p: 'abc' },          // 多次部分匹配
      { s: 'aaaaaaaab', p: 'aaaab' },         // 重复字符
      { s: 'abcdefg', p: 'xyz' },             // 完全无匹配
      { s: 'ababaababaaababaa', p: 'ababaaabab' } // 综合例
    ];

    testCases.forEach(({ s, p }, idx) => {
      it(`用例 ${idx + 1}：S="${s}", T="${p}" KMP 与暴力结果一致`, () => {
        const next = buildNext(p);
        const kmp = buildKMPMatch(s, p, next);
        const brute = buildBruteMatch(s, p);
        // 匹配位置必须相同
        assert.equal(kmp.matchPos, brute.matchPos,
          `KMP(${kmp.matchPos}) 与暴力(${brute.matchPos}) 匹配位置不一致`);
        // KMP 比较次数通常 ≤ 暴力，但无部分匹配时可能略多（主串不回退的代价）
        // 此处仅验证匹配位置一致，不强制比较次数关系
        if (kmp.matchPos > 0) {
          assert.ok(kmp.comparisons <= brute.comparisons,
            `匹配成功时 KMP 比较次数 ${kmp.comparisons} 应 ≤ 暴力 ${brute.comparisons}`);
        }
      });
    });
  });

  describe('KMP 性能优势验证', () => {
    it('王道经典例：KMP 比较次数 < 暴力比较次数', () => {
      // 王道经典例：KMP 12 次，暴力 16 次，节省 4 次
      const s = 'ababcabcacbab', p = 'abcac';
      const next = buildNext(p);
      const kmp = buildKMPMatch(s, p, next);
      const brute = buildBruteMatch(s, p);
      assert.ok(kmp.comparisons < brute.comparisons,
        `KMP(${kmp.comparisons}) 应少于暴力(${brute.comparisons})`);
    });

    it('重复字符场景：KMP 优势明显', () => {
      // S="aaaaaaaab", T="aaaab"：KMP 借 next 滑动避免重复比较
      const s = 'aaaaaaaab', p = 'aaaab';
      const next = buildNext(p);
      const kmp = buildKMPMatch(s, p, next);
      const brute = buildBruteMatch(s, p);
      assert.equal(kmp.matchPos, brute.matchPos);
      // 重复字符下 KMP 的优化最明显
      assert.ok(kmp.comparisons <= brute.comparisons);
    });
  });
});
