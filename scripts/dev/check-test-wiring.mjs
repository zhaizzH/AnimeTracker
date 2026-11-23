#!/usr/bin/env node
/**
 * 测试接线守卫：根 `npm test` 必须真的跑遍每个 workspace。
 *
 * 规范来源：.trellis/spec/frontend/quality-guidelines.md「管理端守卫测试约定」——
 * 「禁止用 `vitest run --passWithNoTests` 掩盖管理端零测试；根目录 `npm test` 必须实际执行 admin 测试」。
 *
 * 为什么需要它：根脚本是 `npm run test --workspaces --if-present`。`--if-present` 在某个
 * workspace 缺 `test` 脚本时**静默跳过且 exit 0**——CI 全绿，而那个包一条用例都没跑。
 * 2026-11-23 实测：三个包的 `test` 都只是 `vitest run`，没有 `passWithNoTests`，
 * 所以现在加了规则不会红；这条守卫拦的是以后谁把它拆掉。
 *
 * 只做结构化判定（毫秒级），真跑由紧随其后的 `npm test` 负责——不在这里重复跑一遍 30 秒。
 *
 * 退出码：接线完整 0，有断点 1。
 * 用法：node scripts/dev/check-test-wiring.mjs
 * 自查（make it red）：临时删掉 frontend/admin/package.json 的 scripts.test，应 exit 1。
 */
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';

const root = process.cwd();
const violations = [];

const readJson = (path) => {
  try {
    return JSON.parse(readFileSync(join(root, path), 'utf8'));
  } catch {
    return null;
  }
};

// ── 1. 根脚本必须遍历全部 workspace ──────────────────────────────────────
const pkgRoot = readJson('frontend/package.json');
if (!pkgRoot) {
  violations.push('frontend/package.json 读不到或不是合法 JSON');
} else {
  const testScript = pkgRoot.scripts?.test ?? '';
  if (!testScript) {
    violations.push('frontend/package.json 没有 test 脚本');
  } else if (!testScript.includes('--workspaces')) {
    violations.push(`根 test 脚本没有 --workspaces，只会跑部分包：${testScript}`);
  }
  if (testScript.includes('--if-present') === false) {
    // 没有 --if-present 时缺 test 脚本会直接失败，这反而是安全的；只提示不拦。
    process.stdout.write('  ! 根 test 脚本未用 --if-present：缺 test 脚本的包会让根命令直接失败（安全）\n');
  }

  // ── 2. 每个 workspace 都要有 test 脚本，且不能靠 passWithNoTests 蒙过 ──
  const workspaces = (pkgRoot.workspaces ?? []).flatMap((entry) => {
    if (!entry.endsWith('/*')) return [entry];
    const base = entry.slice(0, -2);
    return readdirSync(join(root, 'frontend', base))
      .filter((name) => statSync(join(root, 'frontend', base, name)).isDirectory())
      .map((name) => `${base}/${name}`);
  });

  for (const ws of workspaces) {
    const pkg = readJson(`frontend/${ws}/package.json`);
    if (!pkg) {
      violations.push(`frontend/${ws}/package.json 读不到`);
      continue;
    }
    const script = pkg.scripts?.test;
    if (!script) {
      violations.push(`frontend/${ws} 没有 test 脚本：根 npm test 会静默跳过它（--if-present）`);
      continue;
    }
    if (script.includes('passWithNoTests')) {
      violations.push(`frontend/${ws} 的 test 脚本用了 passWithNoTests，零用例也会绿：${script}`);
    }
    // ── 3. 声明了 test 脚本就必须真的有测试文件 ──────────────────────────
    const count = countTests(join(root, 'frontend', ws, 'src'));
    if (count === 0) {
      violations.push(`frontend/${ws}/src 下没有任何 *.test.ts(x)：test 脚本跑的是空集`);
    } else {
      process.stdout.write(`  · ${ws}: ${count} 个测试文件\n`);
    }
  }
}

function countTests(dir) {
  let total = 0;
  let entries;
  try {
    entries = readdirSync(dir, { withFileTypes: true });
  } catch {
    return 0;
  }
  for (const entry of entries) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) {
      if (entry.name === 'node_modules' || entry.name === 'dist') continue;
      total += countTests(path);
    } else if (/\.test\.(ts|tsx)$/.test(entry.name)) {
      total += 1;
    }
  }
  return total;
}

if (violations.length > 0) {
  process.stdout.write(`✗ 测试接线有断点 ${violations.length} 处\n`);
  for (const item of violations) process.stdout.write(`  - ${item}\n`);
  process.exit(1);
}
process.stdout.write('✓ 测试接线完整：根命令遍历全部 workspace，均有用例且未禁用零用例豁免\n');