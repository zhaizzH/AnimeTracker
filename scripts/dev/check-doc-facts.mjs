#!/usr/bin/env node
/**
 * 文档事实检查：文档里能被仓库证伪的断言，必须与仓库一致。
 *
 * 只查五类机械事实，判断类内容仍留给审查：
 * 1. 「某个目录未入库 / 不入版本控制」——该目录若已被 git 跟踪，断言就是假的。
 * 2. 索引门禁阈值——`gate.py` 的常量必须出现在 `backend/agent/README.md` 的同一行。
 * 3. 「仓库没有 <script>」「没有 pre-commit hook」——仓库里有，断言就是假的。
 *    这类假事实最贵：实现阶段的 agent 读到「没有 lint」「没有 hook」会直接跳过检查。
 *    判据只看**仓库里有什么**（package.json 的 scripts、`scripts/hooks/*` 是否入库），
 *    不看本机是否安装，否则 CI 与本地跑出不同结论。
 *    句子里的「…」按引用处理，不算断言（用来记录「此前曾写…」）。
 * 4. 手抄的测试数量——`N 个测试文件` / `N 个用例` 会随实现漂移，本仓已手抄错过三次。
 *    要数字就现场跑命令，文档只记口径。
 * 5. 「钩子安装靠 cp」——`git config core.hooksPath` 已把这个步骤消掉了，
 *    文档里再写 cp 会把换机重装的做法教错。
 *
 * 退出码：全部一致 0，有漂移 1。
 * 自查：往任一文档里写一句「项目没有 lint script」，应退出 1 并指出 file:line。
 * 用法：node scripts/dev/check-doc-facts.mjs
 */
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const repo = execFileSync('git', ['rev-parse', '--show-toplevel'], { encoding: 'utf8' }).trim();
const git = (...args) => execFileSync('git', args, { cwd: repo, encoding: 'utf8' });

const tracked = git('ls-files').split('\n').filter(Boolean);
const trackedSet = new Set(tracked);
const trackedDirs = new Set();
for (const file of tracked) {
  const parts = file.split('/');
  for (let i = 1; i < parts.length; i += 1) trackedDirs.add(parts.slice(0, i).join('/'));
}

const violations = [];

// ── 1. 「未入库」断言 ────────────────────────────────────────────────────
const UNTRACKED_CLAIM = /未入库|不入版本控制|不随仓库|未跟踪|untracked/i;
const PATH_TOKEN = /`([^`\s]+)`|([\w.@-]+(?:\/[\w.@-]+)+\/?)/g;
// 归档任务与开发者日记是历史记录，不是当前事实，不参与检查。
const SKIP = /^(?:\.trellis\/tasks\/|\.trellis\/workspace\/)/;

const docs = tracked.filter((f) => f.endsWith('.md') && !SKIP.test(f));
for (const file of docs) {
  const lines = readFileSync(join(repo, file), 'utf8').split('\n');
  lines.forEach((line, index) => {
    if (!UNTRACKED_CLAIM.test(line)) return;
    // 去掉 HTML 注释行与代码块外不会出现的噪声：保持简单，全部内容参与匹配。
    for (const match of line.matchAll(PATH_TOKEN)) {
      const raw = (match[1] ?? match[2] ?? '').replace(/\/+$/, '');
      if (!raw || raw.includes('*') || raw.startsWith('http')) continue;
      // 只认目录：文件路径常出现在同一行的相邻句子里，会被误判。
      if (!trackedDirs.has(raw)) continue;
      violations.push(`${file}:${index + 1} 断言未入库，但 ${raw} 已被 git 跟踪`);
    }
  });
}

// ── 2. 门禁阈值必须写在文档里 ────────────────────────────────────────────
const gatePath = 'backend/agent/jobs/indexer/gate.py';
const gateDoc = 'backend/agent/README.md';
if (trackedSet.has(gatePath) && trackedSet.has(gateDoc)) {
  const gateSource = readFileSync(join(repo, gatePath), 'utf8');
  const docLines = readFileSync(join(repo, gateDoc), 'utf8').split('\n');
  for (const match of gateSource.matchAll(/^([A-Z][A-Z0-9_]+) = ([0-9.]+)$/gm)) {
    const [, name, value] = match;
    const documented = docLines.some((line) => line.includes(name) && line.includes(value));
    if (!documented) violations.push(`${gateDoc} 缺少门禁常量 ${name} = ${value}`);
  }
}

// ── 3.「仓库没有 X」断言 ────────────────────────────────────────────────
// 句子里的「…」是引用（记录历史表述），不参与断言。
const stripQuoted = (line) => line.replace(/「[^」]*」/g, '');
// 「没有 lint script / 没有 lint 脚本 / 不提供 test 脚本 / 未强制 npm run lint」
const ABSENT_SCRIPT = /(?:没有|不提供|未提供)\s*`?([a-z][a-z:]*)\s*`?\s*(?:script|脚本)|(?:未强制|不强制)\s*`?npm run ([a-z][a-z:]*)`?/g;
// 「没有 pre-commit hook / 未安装 pre-commit」
const ABSENT_HOOK = /(?:没有|未安装|不存在|不带)\s*`?pre-commit`?/;
// 「没有 commit-msg hook」
const ABSENT_COMMIT_MSG_HOOK = /(?:没有|未安装|不存在|不带)\s*`?commit-msg`?/;
// 「22 个测试文件」「83 个用例」——手抄会漂移的数字。
// 排除「前 20 个测试」「其余 3 个」这类排序/序数用法（数字前有「第/前/后」）。
const TEST_COUNT = /(?<![第前后续期])[0-9]+\s*个?\s*(?:测试文件|测试用例|用例|测试项)/g;
// 这句是规范本身，不是手抄事实。
const HANDCOPIED_COUNT = /不得手抄|禁止手抄|不在此记录|不要写死|口径/;
// 「cp scripts/hooks/... .git/hooks/...」——core.hooksPath 已取代这个步骤。
const HOOK_INSTALL_CP = /cp\s+scripts\/hooks\//;

const scriptNames = new Set();
for (const file of tracked) {
  if (!/(^|\/)package\.json$/.test(file)) continue;
  let pkg;
  try {
    pkg = JSON.parse(readFileSync(join(repo, file), 'utf8'));
  } catch {
    continue; // 非法 JSON 不归本检查管，报了会稀释真信号
  }
  for (const name of Object.keys(pkg.scripts ?? {})) scriptNames.add(name);
}
const hookTracked = trackedSet.has('scripts/hooks/pre-commit');
const commitMsgHookTracked = trackedSet.has('scripts/hooks/commit-msg');

for (const file of docs) {
  const lines = readFileSync(join(repo, file), 'utf8').split('\n');
  // 代码块里的内容是实现示例，不是文档对仓库的断言。
  let inFence = false;
  lines.forEach((raw, index) => {
    if (/^\s*```/.test(raw)) {
      inFence = !inFence;
      return;
    }
    if (inFence) return;
    const line = stripQuoted(raw);
    for (const match of line.matchAll(ABSENT_SCRIPT)) {
      const name = match[1] ?? match[2];
      if (scriptNames.has(name)) {
        violations.push(`${file}:${index + 1} 断言没有 ${name} script，但仓库 package.json 里存在`);
      }
    }
    if (hookTracked && ABSENT_HOOK.test(line)) {
      violations.push(`${file}:${index + 1} 断言没有 pre-commit hook，但 scripts/hooks/pre-commit 已入库`);
    }
    if (commitMsgHookTracked && ABSENT_COMMIT_MSG_HOOK.test(line)) {
      violations.push(`${file}:${index + 1} 断言没有 commit-msg 钩子，但 scripts/hooks/commit-msg 已入库`);
    }

    // ── 4. 手抄的测试数量 ──────────────────────────────────────────────
    // 「22 个测试文件」「83 个用例」这类数字会随实现漂移。本仓已手抄错过三次
    // （写 202 实测 205、写 32 文件实测 33、文件清单漏新增）。
    if (!HANDCOPIED_COUNT.test(line)) {
      for (const match of line.matchAll(TEST_COUNT)) {
        violations.push(
          `${file}:${index + 1} 手抄了测试数量（${match[0]}）；改用命令现场跑，文档只记口径`,
        );
      }
    }

    // ── 5. 钩子安装不能再教 cp ────────────────────────────────────────
    if (HOOK_INSTALL_CP.test(line)) {
      violations.push(
        `${file}:${index + 1} 钩子安装仍写 cp；用 git config core.hooksPath scripts/hooks（一次性，随仓库走）`,
      );
    }
  });
}

if (violations.length > 0) {
  process.stdout.write(`✗ 文档事实漂移 ${violations.length} 处\n`);
  for (const item of violations) process.stdout.write(`  - ${item}\n`);
  process.exit(1);
}
process.stdout.write(`✓ 文档事实一致（${docs.length} 份 Markdown，${tracked.length} 个受跟踪文件）\n`);
