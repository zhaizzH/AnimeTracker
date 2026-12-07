/**
 * 输出 TypeScript/TSX 源文件的 AST 级变异候选（JSON 到 stdout）。
 *
 * 用编译器 API 而不是正则：正则会把类型参数、导入路径当成代码，产出的变异
 * 要么编译不过、要么根本没改行为，测出来的「拦截率」是噪声。
 *
 * 每个候选携带 UTF-8 字节偏移，调用方（test-contribution.py）直接按字节切片
 * 应用与还原，避免 Windows 换行与中文编码带来的字符/字节错位。
 *
 * 由 scripts/dev/test-contribution.py 调用，工作目录是仓库根；typescript
 * 从 frontend/node_modules 解析。
 */
const path = require('node:path');
const fs = require('node:fs');

const repo = path.resolve(__dirname, '..', '..');
const ts = require(path.join(repo, 'frontend', 'node_modules', 'typescript'));

const file = process.argv[2];
const src = fs.readFileSync(file, 'utf8');
const kind = file.endsWith('.tsx') ? ts.ScriptKind.TSX : ts.ScriptKind.TS;
const sf = ts.createSourceFile(file, src, ts.ScriptTarget.Latest, true, kind);

const BINARY = {
  '===': '!==',
  '!==': '===',
  '==': '!=',
  '!=': '==',
  '<': '>=',
  '<=': '>',
  '>': '<=',
  '>=': '<',
  '+': '-',
  '-': '+',
  '&&': '||',
  '||': '&&',
};

const out = [];
const byteOffset = (pos) => Buffer.byteLength(src.slice(0, pos), 'utf8');

function add(op, start, end, replacement) {
  const line = sf.getLineAndCharacterOfPosition(start).line + 1;
  out.push({
    op,
    startByte: byteOffset(start),
    endByte: byteOffset(end),
    replacement,
    line,
    text: src.slice(start, end),
  });
}

function visit(node) {
  if (ts.isBinaryExpression(node)) {
    const token = node.operatorToken.getText(sf);
    const replacement = BINARY[token];
    if (replacement) {
      add(
        `bin:${token}->${replacement}`,
        node.operatorToken.getStart(sf),
        node.operatorToken.getEnd(),
        replacement,
      );
    }
  }
  if (ts.isPrefixUnaryExpression(node) && node.operator === ts.SyntaxKind.ExclamationToken) {
    add('not:remove', node.getStart(sf), node.getStart(sf) + 1, '');
  }
  if (node.kind === ts.SyntaxKind.TrueKeyword) {
    add('bool:true->false', node.getStart(sf), node.getEnd(), 'false');
  }
  if (node.kind === ts.SyntaxKind.FalseKeyword) {
    add('bool:false->true', node.getStart(sf), node.getEnd(), 'true');
  }
  ts.forEachChild(node, visit);
}

visit(sf);
process.stdout.write(JSON.stringify(out));
