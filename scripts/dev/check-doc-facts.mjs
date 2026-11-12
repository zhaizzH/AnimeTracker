#!/usr/bin/env node
/**
 * 文档事实检查：文档里能被仓库证伪的断言，必须与仓库一致。
 *
 * 只查两类机械事实，判断类内容仍留给审查：
 * 1. 「某个目录未入库 / 不入版本控制」——该目录若已被 git 跟踪，断言就是假的。
 * 2. 索引门禁阈值——`gate.py` 的常量必须出现在 `backend/agent/README.md` 的同一行。
 *
 * 退出码：全部一致 0，有漂移 1。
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

if (violations.length > 0) {
  process.stdout.write(`✗ 文档事实漂移 ${violations.length} 处\n`);
  for (const item of violations) process.stdout.write(`  - ${item}\n`);
  process.exit(1);
}
process.stdout.write(`✓ 文档事实一致（${docs.length} 份 Markdown，${tracked.length} 个受跟踪文件）\n`);
