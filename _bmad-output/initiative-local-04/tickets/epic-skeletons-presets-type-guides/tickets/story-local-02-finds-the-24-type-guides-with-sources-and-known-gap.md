---
id: 1
type: story
title: "Local 02 finds the 24 type guides with sources and known gaps"
parent: epic-skeletons-presets-type-guides
covers: [E05-REQ-01, E05-REQ-02, E05-REQ-03, E05-REQ-04, E05-REQ-13]
okrs: [OKR-2]
invariants: [INV-11]
context:
  - docs/game-type-guides/README.md
  - docs/game-type-guides/game-types.csv
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
after: ["1.2"]
refined: true
hitl: false
risk: low
---

# Local 02 finds the 24 type guides with sources and known gaps

## Description

The 24 game-type guides are imported as type-guide entries with source path and pinned commit, open questions and placeholders listed as known gaps, and the originals left untouched. Needs the entry envelope and query from E01 stories 1 and 2.

## Requirements

- **E05-REQ-01 — 指南入库:** 维护者 shall 把 24 份类型指南各登记为 `type-guide` 条目，出处写源路径与固定提交。
- **E05-REQ-02 — 原件不动:** 导入流程 shall 不修改 `docs/game-type-guides/` 下任何文件。
- **E05-REQ-03 — 已知缺口:** IF 指南含未决问题或占位符，THEN 对应条目 shall 把它列为已知缺口。
- **E05-REQ-04 — 指南不占骨架:** 类型指南与模块条目 shall 不占主骨架名额。
- **E05-REQ-13 (OKR-2) — 规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计 24 个 `type-guide` 与 2 个候选骨架。

## Invariants & Boundaries

- Binding invariants: `INV-11`（出处固定）
- Non-goal: ② 的 `local02 mechanics match/check` 判定逻辑与 H2 签认（归 ②）；本 epic 只交付数据与夹具。
- Non-goal: 正式目录中的骨架发布（需 E07 与管理员决定）。
- Non-goal: 3D 骨架。

## Verification

按固定修订对照 24 个原文、来源与缺口。导入前后 docs/game-type-guides 无差异。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E05-REQ-01 | 指南入库 | 维护者 把 24 份类型指南各登记为 `type-guide` 条目，出处写源路径与固定提交。 | unittest / 5.1 |
| E05-REQ-02 | 原件不动 | 导入流程 不修改 `docs/game-type-guides/` 下任何文件。 | unittest / 5.1 |
| E05-REQ-03 | IF 指南含未决问题或占位符 | 对应条目 把它列为已知缺口。 | unittest / 5.1 |
| E05-REQ-04 | 指南不占骨架 | 类型指南与模块条目 不占主骨架名额。 | unittest / 5.1 |
| E05-REQ-13 | WHEN 管理员运行 `stats` | 维护入口 统计 24 个 `type-guide` 与 2 个候选骨架。 | unittest / 5.1 |

Verify: stats counts 24 type-guide entries; local-kb query --kind type-guide --text action-platformer returns hit with source path and commit; git diff on docs/game-type-guides is empty.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-skeletons-presets-type-guides/epic-skeletons-presets-type-guides.md, section Requirements
- context — docs/game-type-guides/README.md
- context — docs/game-type-guides/game-types.csv
- context — docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
- context — _bmad-output/initiative-local-04/upstream-load-bearing-details.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
