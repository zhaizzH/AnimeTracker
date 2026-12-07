# 执行计划：删除全仓注释

## 前置门禁（未通过不得开始）

- [ ] 0.1 记录基线：`mvn -B test` / `pytest` / `npm test` / `typecheck` / `lint` 全绿，行数快照。
- [ ] 0.2 写删除工具：Java 状态机、Python `ast`+`tokenize`、TS 状态机。三个脚本都先干跑（`--dry-run` 只报告不写）。
- [ ] 0.3 干跑验证：全仓括号失衡 0 个；Python docstring 与数据字符串正确区分；TS 无模板字符串误伤。

## 切片 1：pojo/entity（最大风险点，单独提交）

- [ ] 1.1 删 `backend/business/pojo/src/main/java/top/zhaizz/pojo/entity/` 下全部注释（5,532 行）。
- [ ] 1.2 `mvn -B test -f backend/business/pom.xml` BUILD SUCCESS。
- [ ] 1.3 人工抽 5 处确认只删了注释，代码与字符串原样。
- [ ] 提交 1：`refactor(business): 删除 pojo entity 注释`

## 切片 2：pojo 其余子包

- [ ] 2.1 删 `pojo` 其余 10 个子包注释（2,272 行）。
- [ ] 2.2 同 1.2、1.3。
- [ ] 提交 2：`refactor(business): 删除 pojo 其余子包注释`

## 切片 3：Java 其余 8 个模块

- [ ] 3.1 删 `client`(2,535)、`admin`(518)、`agent`(421)、`app`(375)、`infrastructure`(323)、`auth`(250)、`common`(209)、`log`(129) 的注释。
- [ ] 3.2 `mvn -B test` BUILD SUCCESS。
- [ ] 提交 3：`refactor(business): 删除其余 8 个模块注释`

## 切片 4：Python

- [ ] 4.1 删 Python docstring（排除 `@tool` 函数）与 `#` 注释（保留 `# noqa`）。
- [ ] 4.2 `uv run python -m pytest` 1187 passed。
- [ ] 4.3 `uv run ruff check .` 干净。
- [ ] 4.4 两个 CLI 的 `--help` 仍输出非空 description。
- [ ] 4.5 实证 18 个 `@tool` 的 description 未变：`build_subject_detail_tool(...).description` 与基线一致。
- [ ] 提交 4：`refactor(agent): 删除 Python 注释与 docstring`

## 切片 5：TS/TSX

- [ ] 5.1 删 `client/src`、`admin/src`、`packages/shared/src` 的注释（保留 3 处 `eslint-disable`）。
- [ ] 5.2 `npm test` 281 passed；`typecheck`、`lint` 干净。
- [ ] 提交 5：`refactor(前端): 删除 TS 注释`

## 切片 6：规范反转 + 守卫

- [ ] 6.1 删 `quality-guidelines.md` 的「Java 后端 Javadoc 规范」整节。
- [ ] 6.2 清理 `backend/index.md`(2)、`guides/cross-layer-thinking-guide.md`(1)、`backend/business/README.md`(1) 的 Javadoc 引用。
- [ ] 6.3 改写两处悬空引用：`adr/0011`、`backend/agent-ui-actions.md`。
- [ ] 6.4 写 ADR 0023 记录本决策。
- [ ] 6.5 pre-commit 加守卫：暂存 `.java` 含 `/**` 则拒绝。
- [ ] 6.6 守卫自查：造一个含 `/** */` 的临时 `.java` 暂存，`git hook run pre-commit` 应 exit 1；撤掉后 exit 0。
- [ ] 6.7 `node scripts/dev/check-doc-facts.mjs` exit 0。
- [ ] 提交 6：`docs(spec): 反转 Javadoc 规范并加注释守卫`

## 最终验收

- [ ] AC1 `grep -rn '/\*\*' backend/business --include='*.java'` 空
- [ ] AC2 18 个 `@tool` docstring 保留
- [ ] AC3 59 `# noqa` + 3 eslint 指令保留
- [ ] AC4 两个 CLI `--help` 非空
- [ ] AC5 `mvn test` SUCCESS
- [ ] AC6 `pytest` / `npm test` / `typecheck` / `lint` 全绿
- [ ] AC7 `quality-guidelines.md` 无 `Javadoc`
- [ ] AC8 两处悬空引用已改写
- [ ] AC9 pre-commit 守卫实测拦得住

## 回滚点

- 每个切片独立提交，可单独 `git revert`。
- 切片 1 是最大风险点，先做先验。
- Python 切片若 `@tool` 判据出错，`pytest tests/agent` 会立刻红。

## 不做

- 不重写 `@tool` 为 `description=` 参数。
- 不建 AST 删除器。
- 不用 `--no-verify`。
- 不改任何程序行为。
