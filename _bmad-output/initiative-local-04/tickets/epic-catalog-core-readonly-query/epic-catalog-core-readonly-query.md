---
type: epic
title: "E01 目录内核与只读查询"
parent: initiative-local-04
covers: [CAP-1, CAP-2, CAP-3, CAP-14]
okrs: [OKR-1, OKR-2, OKR-3]
invariants: [INV-1, INV-2, INV-3, INV-4, INV-5, INV-6, INV-7, INV-8, INV-9, INV-10, INV-11, INV-13, INV-16]
sources:
  - _bmad-output/initiative-local-04/initiative-local-04.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - local-04-knowledge-prd-v0.1.md
companions:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
after: []
refined: true
risk: high
---

# E01 目录内核与只读查询

## Description

建立 `kb/` 树、`local-kb.*.v1` 契约族、不可变快照与只读读取器 `kb/tool/local_kb.py`（附 `local-kb.cmd`），以及维护入口 `kb/tool/local_kb_admin.py` 的脚手架（基础 `validate`、`snapshot`、`stats`）。其他 epic 的条目、别名与夹具都建在本 epic 的契约上。来源见 [initiative-local-04.md](../../initiative-local-04.md) 与 PRD 的 E01 段，规范性细节见 [arch-spine-local-04.md](../../arch-spine-local-04/arch-spine-local-04.md) 与 ADR-0033、ADR-0034。

## Outcome

独立开发者、Local 01 与 Local 02 只取得 `kb/` 即可离线按 `id@version` 重开固定条目并做确定性查询，结果封闭枚举的 10 个状态各有夹具，同快照 100 次重复输出逐字节一致（OKR-3 Good）。

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | ④侧验收覆盖（本 epic 承担 UAC-01、04、16、17、19 的④侧） | 0 | 100% 的“④完整”行 | + 100% 的“④部分”行的④侧 | + ①或②一端以真实集成测试消费一致性夹具 | epic 关闭时汇总 `logs/` 与测试证据 | S1、S3 |
| OKR-2 | 首轮目录规模（本 epic 提供 `stats` 统计口径） | 0 | 统计口径可用并排除夹具、缺失与退役 | 同左 | 同左 | `local_kb_admin.py stats` | S2 |
| OKR-3 | 结果状态可区分 | 0 | 每个状态至少一条夹具 | + 同快照 100 次输出逐字节一致 | + ①、②两端各一条集成测试读同一夹具 | 单元测试与确定性重复测试，每次 CI | S1、S2、S3 |

## Invariants

- **INV-1 — 查询只读:** `local-kb` 查询入口 shall 不写入目标游戏项目的任何文件。
- **INV-2 — 精确版本:** IF 请求的 `id@version` 在所选快照中未登记，THEN `local-kb open` shall 返回 `id_missing` 或 `version_missing` 并附已查范围，不返回近似版本。
- **INV-3 — 原件缺失可辨:** IF 该版本已登记但归档缺失、校验失败或固定依赖缺失，THEN `local-kb open` shall 返回 `unavailable` 并列出缺失项。
- **INV-4 — 结果确定:** `local-kb` shall 对相同快照与相同输入返回相同候选及相同顺序，并在结果中回显所用快照 ID。
- **INV-5 — 零命中回显:** IF 查询零命中，THEN `local-kb query` shall 返回目录版本、来源范围与筛选条件。
- **INV-6 — 无目录可辨:** IF 本机无可用快照，THEN `local-kb` shall 返回与零命中不同的无目录状态。
- **INV-7 — 发布权:** IF 一次 `published` 或 `retired` 状态变更缺少管理员决定记录，THEN 维护入口 shall 拒绝该变更。
- **INV-8 — 退役出默认:** IF 条目已退役，THEN `local-kb query` shall 把该条目排除出默认候选。
- **INV-9 — 退役可重开:** WHEN 按 `id@version` 打开已退役条目，`local-kb open` shall 返回原内容并附退役标记。
- **INV-10 — 离线可用:** `local-kb` shall 只用本机快照与固定归档完成查询与重开。
- **INV-11 — 出处固定:** 每个条目 shall 携带来源仓库或数据集、固定修订与许可/署名信息。
- **INV-13 — 无模型决定:** `local-kb` shall 以确定性规则产生候选，不调用模型。
- **INV-16 — 夹具隔离:** IF 条目属于一致性夹具快照，THEN 该条目 shall 带 `fixture` 标记且不进入正式目录快照。

带字母后缀的父级规则同样约束本 epic：INV-1a（默认零写入）随 INV-1，INV-3a（不回退快照）随 INV-3，INV-7a（合法转移）与 INV-7b（版本不可变）随 INV-7；故事以父 ID 登记并在正文点名后缀规则。

## Requirements

- **E01-REQ-01 — 条目信封校验:** IF 条目缺少出处、固定修订或许可字段，THEN 维护入口 `validate` shall 拒绝该条目。
- **E01-REQ-02 — 快照生成:** WHEN 管理员运行 `snapshot`，维护入口 shall 写入内容寻址的新快照目录并原子替换 `current.json`。
- **E01-REQ-03 (UAC-01) — 重开命中:** WHEN `open` 命中完整版本，`local-kb` shall 返回 `ok` 与原内容相对路径、出处、逐文件摘要及 `lifecycle`。
- **E01-REQ-04 — 未登记:** IF `id@version` 未在所选快照登记，THEN `local-kb open` shall 返回 `id_missing` 或 `version_missing` 及已查范围。
- **E01-REQ-05 (UAC-19) — 原件缺失:** IF 已登记版本的归档、摘要或固定依赖校验失败，THEN `local-kb open` shall 返回 `unavailable` 并逐项列出缺失。
- **E01-REQ-06 — 快照缺失:** IF 请求指定的快照不存在或校验失败，THEN `local-kb` shall 返回 `snapshot_missing` 且不读取其他快照。
- **E01-REQ-07 — 无目录:** IF 未指定快照且 kb 根、`current.json` 或目标目录缺失或损坏，THEN `local-kb` shall 返回 `no_catalog`。
- **E01-REQ-08 — 非法请求:** IF `query` 缺 `kind`、`kind` 未知或不符、引用格式错误或参数冲突，THEN `local-kb` shall 返回 `invalid_request` 与 `reason`。
- **E01-REQ-09 (UAC-19) — 退役重开:** WHEN `open` 命中已退役的完整版本，`local-kb` shall 返回 `ok` 并附 `lifecycle: retired`。
- **E01-REQ-10 (UAC-17) — 查询状态:** WHEN `query` 完成筛选与评分，`local-kb` shall 按截断前命中数返回 `zero_hit`、`hit` 或 `multiple` 及匹配理由。
- **E01-REQ-11 (UAC-04) — 零命中回显:** IF 查询零命中，THEN `local-kb query` shall 回显 `catalog_version`、来源范围与筛选条件。
- **E01-REQ-12 (UAC-19) — 默认排除退役:** IF 请求未带 `--include-retired`，THEN `local-kb query` shall 排除已退役条目。
- **E01-REQ-13 — 空可见集合:** IF 可见集合为空，THEN `local-kb query` shall 返回 `zero_hit` 与空候选列表且不含计数。
- **E01-REQ-14 (OKR-3) — 逐字节确定:** `local-kb` shall 对同一快照同一输入在 100 次重复运行中输出逐字节相同的结果。
- **E01-REQ-15 (UAC-17) — 环境软评估:** WHEN 候选带环境条件，`local-kb query` shall 标注适用性状态而不过滤该候选。
- **E01-REQ-16 — 默认零写入:** IF 调用未给 `--log`，THEN `local-kb` shall 不创建、修改或删除任何文件。
- **E01-REQ-17 — 离线无模型:** `local-kb` shall 不发起网络连接或模型调用。
- **E01-REQ-18 — 输出编码:** `local-kb` shall 向 stdout 输出单个 UTF-8 编码的 `local-kb.result.v1` JSON 对象。
- **E01-REQ-19 — 退出码:** `local-kb` shall 按 0 正常结果、2 非法请求、3 无目录或快照缺失、4 条目不可得映射退出码。
- **E01-REQ-20 — 运行环境不可用:** IF Python 低于 3.11 或无可用解释器，THEN `local-kb` 入口 shall 以退出码 5 结束。
- **E01-REQ-21 (UAC-04) — ①契约夹具:** `kb/fixtures/contract-l01` shall 为结果枚举每个状态各提供至少一组输入与期望输出。
- **E01-REQ-22 — 薄壳一致:** WHEN 同一输入分别经 `local_kb.py` 与 `local-kb.cmd` 调用，`local-kb` shall 返回相同 stdout 与退出码。
- **E01-REQ-23 — 夹具隔离校验:** IF 正式树含 `fixture: true` 条目或夹具树含非夹具条目，THEN 维护入口 `validate` shall 失败。
- **E01-REQ-24 (UAC-16) — 版本不可变:** IF 已入快照且 `archive_state: present` 的版本摘要变化，THEN 维护入口 shall 拒绝生成新快照。
- **E01-REQ-25 — 生命周期推导:** 维护入口 `snapshot` shall 只从 `kb/decisions/` 推导每个版本的生命周期。
- **E01-REQ-26 (OKR-2) — 规模统计:** WHEN 管理员运行 `stats`，维护入口 shall 按 OKR-2 口径输出各种类的不同 `id` 计数。
- **E01-REQ-27 (OKR-1) — CI 桥接:** `scripts/ci/tests/test_local_kb_suite.py` shall 在 `windows-quality-gate.yml` 中运行全部 `kb/tool/tests`。
- **E01-REQ-28 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved | UAC owned (④侧) |
| --- | --- | --- | --- | --- | --- |
| **S1** | 维护者生成快照，读取器按 `id@version` 离线重开并区分每种失败 | E01-REQ-01 至 09、18 至 20、23 至 25、27 | INV-2、INV-3（含 3a）、INV-6、INV-7（含 7a、7b）、INV-9、INV-10、INV-11、INV-16 | OKR-1、OKR-3 | UAC-01、UAC-16、UAC-19 |
| **S2** | 查询返回确定、可解释、只读的候选 | E01-REQ-08、10 至 17、26 | INV-1（含 1a）、INV-4、INV-5、INV-8、INV-10、INV-13 | OKR-2、OKR-3 | UAC-04、UAC-17、UAC-19 |
| **S3** | Local 01 与 Local 02 以同一契约夹具与薄壳验证结果 | E01-REQ-14、19、21、22、28 | INV-4、INV-16 | OKR-1、OKR-3 | UAC-04 |

## Done when

- `python -m unittest discover -s kb/tool/tests -t kb/tool` 通过，并经 `scripts/ci/tests/test_local_kb_suite.py` 在 CI 运行（OKR-1）。
- 10 个结果状态各有夹具测试；同一夹具同一输入 100 次运行输出逐字节一致（OKR-3 Good；INV-2 至 INV-6、INV-13）。
- 在 `kb/fixtures/game-project/` 下运行 `query` 与 `open` 前后文件树摘要相同（INV-1、INV-1a）。
- `local_kb_admin.py validate`、`snapshot`、`stats` 在正式树上通过，`stats` 输出 OKR-2 口径计数（OKR-2）。
- `run-local-hard-checks` 保持绿色。

## Boundaries

- Non-goal: `decide`、`restore-archive`、`export-readonly` 与完整 INV-15 扫描（归 E07）；`build-template`、`verify-template`（归 E02）。
- Non-goal: 各种类的 `details` 字段设计（归 E03-E06 首个故事）；本 epic 只固定通用信封与 `facets` 机制。
- Non-goal: `recipe-l02`、`h2-l02` 夹具内容（归 E04、E05）；本 epic 只定夹具根约定与隔离校验。
- Touch point: `scripts/python/_knowledge_locator_core.py` — 复制词元规则并注明来源，不导入；owner: epic-catalog-core-readonly-query。
- Touch point: `.gitattributes`（`*.cmd text eol=crlf`）、`scripts/ci/tests/` 桥接；owner: epic-catalog-core-readonly-query。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, section Capabilities / Invariants
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, section Epic map / E01、结果状态封闭枚举、跨仓契约
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md, section AD-1、AD-3 至 AD-11、AD-15、Contract index
- adr — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
- adr — docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md, section 3、4

## Notes

- Decision: 2026-12-11（无人值守）PRD 判断门：父 initiative、PRD E01 段与 saved notes、架构骨干 AD-3 至 AD-11 与 ADR-0033 已定下行为、失败路径与 OKR-3 度量，无开放产品问题，不另做 prd-epic；契约与状态流已由 spine 与 ADR-0033 覆盖，不另做 arch-epic；无界面，不需要 ux-epic。据此直接派生 Requirements 并设 `refined: true`。
- Decision: 2026-12-11 切分为三个故事：S1 重开链路（最高风险，先证明快照、契约与失败状态），S2 查询管线，S3 跨仓契约夹具；三者共用 `kb/tool/local_kb/`，按 S1 → S2 → S3 顺序串行。
- Decision: 2026-12-11 `kb/.gdignore`（空文件）由 S1 建立，`.gitignore` 的 `kb/` 规则归 E02 S1；E02 S1 可并行，若 S1 未合入则以相同内容自建 `kb/.gdignore`，合并无冲突。
- Decision: 2026-12-11 无人值守构建不设 `plan_checkpoint` / `done_checkpoint`；高风险项以故事 Notes 中的额外检查替代。
- Decision: 2026-12-11 S1 把维护入口 `validate` 与种类扩展做成可插拔检查：每个种类的 `details` 校验与每类校验规则各占一个模块文件并按约定注册，E02-E07 只新增文件、不改共享调度，以消除跨 epic 并行时的代码冲突（validate-checks Dependencies/Collisions）。
- Assumption: 评分权重与别称匹配细则在 S2 中由测试锁定（spine Explicitly deferred decisions）。
