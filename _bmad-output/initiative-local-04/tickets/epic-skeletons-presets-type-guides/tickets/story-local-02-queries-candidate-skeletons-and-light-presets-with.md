---
id: 2
type: story
title: "Local 02 queries candidate skeletons and light presets with defaults and conflicts"
parent: epic-skeletons-presets-type-guides
covers: [E05-REQ-05, E05-REQ-06, E05-REQ-07, E05-REQ-08, E05-REQ-09, E05-REQ-11, E05-REQ-13, E05-REQ-14]
okrs: [OKR-1, OKR-2]
invariants: [INV-11]
context:
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
after: [1]
refined: true
hitl: false
risk: medium
---

# Local 02 queries candidate skeletons and light presets with defaults and conflicts

## Description

Card battle and grid exploration are registered as candidate mechanic skeletons with eight dimensions, and light presets declare scope, dependency and conflict, so a skeleton query returns candidates, defaults, conflicts and searched scope.

## Requirements

- **E05-REQ-05 — 八维度:** 每个 `mechanic-skeleton` 条目 shall 填写空间、时间、输入、运动与物理、镜头、集成约定、循环与资源规则八维度。
- **E05-REQ-06 — 单维度拒绝:** IF 候选只描述“2D”或“实时”等单一维度，THEN 维护入口 shall 拒绝其登记为 `mechanic-skeleton`。
- **E05-REQ-07 (UAC-18) — 预设字段:** 每个 `light-preset` 条目 shall 声明作用域、依赖与冲突字段。
- **E05-REQ-08 (UAC-18) — 同范围冲突:** IF 两个覆盖项作用于同一范围，THEN 条目 shall 写明取舍或共存条件。
- **E05-REQ-09 — 骨架查询:** WHEN ② 查询骨架，`local-kb query` shall 返回候选、默认值、冲突与已查范围。
- **E05-REQ-11 — 同分说明:** WHEN 卡牌与格子探索同分，`local-kb query` shall 说明双方都匹配“回合”与“移动”及各自支撑条件。
- **E05-REQ-13 (OKR-2) — 规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计 24 个 `type-guide` 与 2 个候选骨架。
- **E05-REQ-14 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-11`（出处固定）
- Non-goal: ② 的 `local02 mechanics match/check` 判定逻辑与 H2 签认（归 ②）；本 epic 只交付数据与夹具。
- Non-goal: 正式目录中的骨架发布（需 E07 与管理员决定）。
- Non-goal: 3D 骨架。

## Verification

两条候选骨架、轻预设可重开。检查状态写入者、作用范围、冲突和设计边界，正式目录不代签。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E05-REQ-05 | 八维度 | 每个 `mechanic-skeleton` 条目 填写空间、时间、输入、运动与物理、镜头、集成约定、循环与资源规则八维度。 | unittest / 5.2 |
| E05-REQ-06 | IF 候选只描述“2D”或“实时”等单一维度 | 维护入口 拒绝其登记为 `mechanic-skeleton`。 | unittest / 5.2 |
| E05-REQ-07 | 预设字段 | 每个 `light-preset` 条目 声明作用域、依赖与冲突字段。 | unittest / 5.2 |
| E05-REQ-08 | IF 两个覆盖项作用于同一范围 | 条目 写明取舍或共存条件。 | unittest / 5.2 |
| E05-REQ-09 | WHEN ② 查询骨架 | `local-kb query` 返回候选、默认值、冲突与已查范围。 | unittest / 5.2 |
| E05-REQ-11 | WHEN 卡牌与格子探索同分 | `local-kb query` 说明双方都匹配“回合”与“移动”及各自支撑条件。 | unittest / 5.2 |
| E05-REQ-13 | WHEN 管理员运行 `stats` | 维护入口 统计 24 个 `type-guide` 与 2 个候选骨架。 | unittest / 5.2 |
| E05-REQ-14 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | unittest / 5.2 |

Verify: local-kb query --kind mechanic-skeleton for turn-based movement returns multiple with both skeletons, defaults and the shared turn and movement reasons; a single-dimension 2D skeleton is rejected by validate; each light preset shows scope, dependency and conflict.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-skeletons-presets-type-guides/epic-skeletons-presets-type-guides.md, section Requirements
- context — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
- context — _bmad-output/initiative-local-04/upstream-load-bearing-details.md
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
