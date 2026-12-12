---
id: 4
type: story
title: "Developer reads the setup and single-project GDD guide read-only"
parent: epic-gdscript-template-setup-guide
covers: [E02-REQ-24, E02-REQ-25, E02-REQ-26, E02-REQ-27]
okrs: [OKR-1]
invariants: [INV-1, INV-11]
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - local-04-knowledge-prd-v0.1.md
after: ["1.1"]
refined: true
hitl: false
risk: medium
---

# Developer reads the setup and single-project GDD guide read-only

## Description

The setup guide entry local04.setup_guide@0.1.0 states the playable-ea default, entry and check order, the metadata to-be-refactored mark and the two-GDD convention, and opening it changes no game-repo file. Needs the entry envelope and open from E01 story 1.

## Requirements

- **E02-REQ-24 (UAC-02) — 指引内容:** WHEN 开发者打开 `local04.setup_guide@0.1.0`，指引 shall 给出 `playable-ea` 默认、入口检查顺序与元数据“待重构”标记。
- **E02-REQ-25 (UAC-02) — 阅读不改仓:** WHEN 开发者阅读或重开指引，游戏仓文件 shall 保持不变。
- **E02-REQ-26 (UAC-03) — 单项目 GDD:** 指引 shall 规定模板入口只指向仓内 `docs/gdd/`，项目索引字段含来源项目与修订。
- **E02-REQ-27 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-1`（查询只读）；含 `INV-1a`（默认零写入）
- Binding invariants: `INV-11`（出处固定）
- Non-goal: 完整 INV-15 扫描与误报豁免（归 E07）；本 epic 只做模板自检的最小规则。
- Non-goal: 标准版（非 mono）编辑器与导出模板验证（OKR-4 Excellent，延后）。
- Non-goal: 真实目标游戏仓的合入与接线（归 ②）；本 epic 只用样例既有游戏。

## Verification

雾港与钟楼两项目中只索引已接收的雾港仓内 GDD 与签认 H1 引用。两个独立文件可分别修改，移走工作区仍可读取已接收版本。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E02-REQ-24 | WHEN 开发者打开 `local04.setup_guide@0.1.0` | 指引 给出 `playable-ea` 默认、入口检查顺序与元数据“待重构”标记。 | unittest / 2.4 |
| E02-REQ-25 | WHEN 开发者阅读或重开指引 | 游戏仓文件 保持不变。 | unittest / 2.4 |
| E02-REQ-26 | 单项目 GDD | 指引 规定模板入口只指向仓内 `docs/gdd/`，项目索引字段含来源项目与修订。 | unittest / 2.4 |
| E02-REQ-27 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | unittest / 2.4 |

Verify: local-kb open local04.setup_guide@0.1.0 returns ok with body.md; the body contains the playable-ea default, the check order and the docs/gdd/ convention; a game-project tree digest is unchanged.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-gdscript-template-setup-guide/epic-gdscript-template-setup-guide.md, section Requirements
- context — _bmad-output/initiative-local-04/upstream-load-bearing-details.md
- context — docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
- context — local-04-knowledge-prd-v0.1.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
