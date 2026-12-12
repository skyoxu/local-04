---
id: 3
type: story
title: "Two sibling projects and a sample existing game export and launch"
parent: epic-gdscript-template-setup-guide
covers: [E02-REQ-19, E02-REQ-20, E02-REQ-21, E02-REQ-22, E02-REQ-23, E02-REQ-27]
okrs: [OKR-1, OKR-4]
invariants: [INV-12, INV-15]
context:
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - scripts/ci/install_export_templates.ps1
after: [2]
refined: true
hitl: false
risk: high
---

# Two sibling projects and a sample existing game export and launch

## Description

After installing the 4.5.1 mono export templates, two sibling copies of the template export under one build name and each PCK launches in an empty folder with its own project identity; a sample existing game adopting only the export preset keeps its scenes and InputMap. Needs network for the template download.

## Requirements

- **E02-REQ-19 — 导出模板安装:** WHEN 首次导出验证前，管理员 shall 安装 4.5.1 mono 导出模板并写一条 `locally-installed` 记录。
- **E02-REQ-20 (UAC-14b) — 同级工程可辨:** WHEN 两个同级副本以同一构建名依次导出，各自 PCK shall 在空目录启动时输出各自工程标识。
- **E02-REQ-21 (UAC-15) — 仅采用导出预设:** WHEN 样例既有游戏只合入导出预设，导出结果 shall 保留原场景、节点与 InputMap。
- **E02-REQ-22 (UAC-15) — PCK 与 EXE 分记:** WHEN 样例既有游戏导出完成，维护入口 shall 分别记录 PCK 启动与 EXE 结果。
- **E02-REQ-23 — mono 如实:** 每条导出验证记录 shall 标明 mono 编辑器与 mono 导出模板变体。
- **E02-REQ-27 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-12`（验证分记）
- Binding invariants: `INV-15`（宿主边界）
- Non-goal: 完整 INV-15 扫描与误报豁免（归 E07）；本 epic 只做模板自检的最小规则。
- Non-goal: 标准版（非 mono）编辑器与导出模板验证（OKR-4 Excellent，延后）。
- Non-goal: 真实目标游戏仓的合入与接线（归 ②）；本 epic 只用样例既有游戏。

## Verification

A 与 B 用同构建名导出完才分别启动并核实身份。仅合入预设时比对场景、节点、InputMap、用户改动摘要并跑原游戏冒烟，分别记录 PCK、EXE。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E02-REQ-19 | WHEN 首次导出验证前 | 管理员 安装 4.5.1 mono 导出模板并写一条 `locally-installed` 记录。 | Godot + unittest / 2.3 |
| E02-REQ-20 | WHEN 两个同级副本以同一构建名依次导出 | 各自 PCK 在空目录启动时输出各自工程标识。 | Godot + unittest / 2.3 |
| E02-REQ-21 | WHEN 样例既有游戏只合入导出预设 | 导出结果 保留原场景、节点与 InputMap。 | Godot + unittest / 2.3 |
| E02-REQ-22 | WHEN 样例既有游戏导出完成 | 维护入口 分别记录 PCK 启动与 EXE 结果。 | Godot + unittest / 2.3 |
| E02-REQ-23 | mono 如实 | 每条导出验证记录 标明 mono 编辑器与 mono 导出模板变体。 | Godot + unittest / 2.3 |
| E02-REQ-27 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | Godot + unittest / 2.3 |

Verify: The export-template install record exists; both sibling PCKs launched with --main-pack print different project names; the sample game export keeps its original scene and InputMap and its PCK and EXE results are recorded separately.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-gdscript-template-setup-guide/epic-gdscript-template-setup-guide.md, section Requirements
- context — docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
- context — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- context — scripts/ci/install_export_templates.ps1

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
