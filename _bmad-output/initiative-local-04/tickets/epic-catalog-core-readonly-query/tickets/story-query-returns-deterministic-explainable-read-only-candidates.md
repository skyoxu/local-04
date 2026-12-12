---
id: 2
type: story
title: "Query returns deterministic explainable read-only candidates"
parent: epic-catalog-core-readonly-query
covers: [E01-REQ-08, E01-REQ-10, E01-REQ-11, E01-REQ-12, E01-REQ-13, E01-REQ-14, E01-REQ-15, E01-REQ-16, E01-REQ-17, E01-REQ-26]
okrs: [OKR-2, OKR-3]
invariants: [INV-1, INV-4, INV-5, INV-8, INV-10, INV-13]
context:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - scripts/python/_knowledge_locator_core.py
  - docs/game-type-guides/game-types.csv
after: [1]
refined: true
hitl: false
risk: high
---

# Query returns deterministic explainable read-only candidates

## Description

local-kb query filters by kind, scope, lifecycle and facets, scores aliases and tokens deterministically, and returns hit, multiple or zero_hit with reasons and searched scope without writing any file. Builds on the snapshot and result contract from story 1.

## Requirements

- **E01-REQ-08 — 非法请求:** IF `query` 缺 `kind`、`kind` 未知或不符、引用格式错误或参数冲突，THEN `local-kb` shall 返回 `invalid_request` 与 `reason`。
- **E01-REQ-10 (UAC-17) — 查询状态:** WHEN `query` 完成筛选与评分，`local-kb` shall 按截断前命中数返回 `zero_hit`、`hit` 或 `multiple` 及匹配理由。
- **E01-REQ-11 (UAC-04) — 零命中回显:** IF 查询零命中，THEN `local-kb query` shall 回显 `catalog_version`、来源范围与筛选条件。
- **E01-REQ-12 (UAC-19) — 默认排除退役:** IF 请求未带 `--include-retired`，THEN `local-kb query` shall 排除已退役条目。
- **E01-REQ-13 — 空可见集合:** IF 可见集合为空，THEN `local-kb query` shall 返回 `zero_hit` 与空候选列表且不含计数。
- **E01-REQ-14 (OKR-3) — 逐字节确定:** `local-kb` shall 对同一快照同一输入在 100 次重复运行中输出逐字节相同的结果。
- **E01-REQ-15 (UAC-17) — 环境软评估:** WHEN 候选带环境条件，`local-kb query` shall 标注适用性状态而不过滤该候选。
- **E01-REQ-16 — 默认零写入:** IF 调用未给 `--log`，THEN `local-kb` shall 不创建、修改或删除任何文件。
- **E01-REQ-17 — 离线无模型:** `local-kb` shall 不发起网络连接或模型调用。
- **E01-REQ-26 (OKR-2) — 规模统计:** WHEN 管理员运行 `stats`，维护入口 shall 按 OKR-2 口径输出各种类的不同 `id` 计数。

## Invariants & Boundaries

- Binding invariants: `INV-1`（查询只读）；含 `INV-1a`（默认零写入）
- Binding invariants: `INV-4`（结果确定）
- Binding invariants: `INV-5`（零命中回显）
- Binding invariants: `INV-8`（退役出默认）
- Binding invariants: `INV-10`（离线可用）
- Binding invariants: `INV-13`（无模型决定）
- Non-goal: `decide`、`restore-archive`、`export-readonly` 与完整 INV-15 扫描（归 E07）；`build-template`、`verify-template`（归 E02）。
- Non-goal: 各种类的 `details` 字段设计（归 E03-E06 首个故事）；本 epic 只固定通用信封与 `facets` 机制。
- Non-goal: `recipe-l02`、`h2-l02` 夹具内容（归 E04、E05）；本 epic 只定夹具根约定与隔离校验。

## Verification

query 无 kind 拒绝，open 可不传。精确 ID 与别称并存，测试数值版本、空分词、同键或与异键且、截断前命中总数、无权范围无计数。区分硬筛选与环境软提示。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E01-REQ-08 | IF `query` 缺 `kind`、`kind` 未知或不符、引用格式错误或参数冲突 | `local-kb` 返回 `invalid_request` 与 `reason`。 | unittest / 1.2 |
| E01-REQ-10 | WHEN `query` 完成筛选与评分 | `local-kb` 按截断前命中数返回 `zero_hit`、`hit` 或 `multiple` 及匹配理由。 | unittest / 1.2 |
| E01-REQ-11 | IF 查询零命中 | `local-kb query` 回显 `catalog_version`、来源范围与筛选条件。 | unittest / 1.2 |
| E01-REQ-12 | IF 请求未带 `--include-retired` | `local-kb query` 排除已退役条目。 | unittest / 1.2 |
| E01-REQ-13 | IF 可见集合为空 | `local-kb query` 返回 `zero_hit` 与空候选列表且不含计数。 | unittest / 1.2 |
| E01-REQ-14 | 逐字节确定 | `local-kb` 对同一快照同一输入在 100 次重复运行中输出逐字节相同的结果。 | unittest / 1.2 |
| E01-REQ-15 | WHEN 候选带环境条件 | `local-kb query` 标注适用性状态而不过滤该候选。 | unittest / 1.2 |
| E01-REQ-16 | IF 调用未给 `--log` | `local-kb` 不创建、修改或删除任何文件。 | unittest / 1.2 |
| E01-REQ-17 | 离线无模型 | `local-kb` 不发起网络连接或模型调用。 | unittest / 1.2 |
| E01-REQ-26 | WHEN 管理员运行 `stats` | 维护入口 按 OKR-2 口径输出各种类的不同 `id` 计数。 | unittest / 1.2 |

Verify: Query fixtures return hit, multiple and zero_hit with echoed scope; 100 repeated runs are byte-identical; the game-project fixture tree is unchanged.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-catalog-core-readonly-query/epic-catalog-core-readonly-query.md, section Requirements
- context — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
- context — scripts/python/_knowledge_locator_core.py
- context — docs/game-type-guides/game-types.csv

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
