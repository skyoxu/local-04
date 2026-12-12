---
id: 1
type: story
title: "Template source imports and passes the Windows headless smoke"
parent: epic-gdscript-template-setup-guide
covers: [E02-REQ-01, E02-REQ-02, E02-REQ-03, E02-REQ-04, E02-REQ-05, E02-REQ-06, E02-REQ-07, E02-REQ-08, E02-REQ-09, E02-REQ-27]
okrs: [OKR-1, OKR-4]
invariants: [INV-12, INV-15]
context:
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - export_presets.cfg
  - .gitignore
after: []
refined: true
hitl: false
risk: high
---

# Template source imports and passes the Windows headless smoke

## Description

The original GDScript project (ADR-0036) under kb/entries imports on Windows Godot 4.5.1 and its smoke counts 1, 1, 2 for space press, space release and left click, while a release-trigger mutation fails at the press step. The root project stays isolated from kb/.

## Requirements

- **E02-REQ-01 (UAC-14a) — 冷烟计数:** WHEN `qa/smoke.gd` 依次注入空格按下、空格释放与鼠标左击，模板 shall 记录确认计数 1、1、2。
- **E02-REQ-02 — 启动日志:** WHEN 模板主场景就绪，`scripts/main.gd` shall 输出 `[bootstrap] ready` 日志行。
- **E02-REQ-03 — 输入信号:** WHEN `project_confirm` 输入被接受，`scripts/main.gd` shall 发出 `confirmed(total)` 信号。
- **E02-REQ-04 — 输入日志:** WHEN `project_confirm` 输入被接受，`scripts/main.gd` shall 向 `user://logs/godot.log` 追加一行 `[input]` 日志。
- **E02-REQ-05 (UAC-14a) — 变异失败:** IF 输入触发被改为“释放触发”，THEN 冒烟 shall 在按下步骤失败。
- **E02-REQ-06 — GDScript 纯净:** 模板 `project.godot` shall 不含 `C#` 特性、`[dotnet]` 节、Chapter 编排或网络调用。
- **E02-REQ-07 — 挂点:** 模板 `scenes/main.tscn` shall 提供原版 `Node` 直属子节点 `GameMount`。
- **E02-REQ-08 — 根工程隔离:** 根 Godot 工程 shall 不导入 `kb/` 下任何资源。
- **E02-REQ-09 — 根预设排除:** 根 `export_presets.cfg` shall 在 `exclude_filter` 中包含 `res://kb/**`。
- **E02-REQ-27 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-12`（验证分记）
- Binding invariants: `INV-15`（宿主边界）
- Non-goal: 完整 INV-15 扫描与误报豁免（归 E07）；本 epic 只做模板自检的最小规则。
- Non-goal: 标准版（非 mono）编辑器与导出模板验证（OKR-4 Excellent，延后）。
- Non-goal: 真实目标游戏仓的合入与接线（归 ②）；本 epic 只用样例既有游戏。

## Verification

空格按下、释放、点击后逐步断言 UI 和计数 1/1/2，信号历史 [1]、[1]、[1,2] 与输入日志。改成释放触发时必须在按下步骤失败。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E02-REQ-01 | WHEN `qa/smoke.gd` 依次注入空格按下、空格释放与鼠标左击 | 模板 记录确认计数 1、1、2。 | Godot + unittest / 2.1 |
| E02-REQ-02 | WHEN 模板主场景就绪 | `scripts/main.gd` 输出 `[bootstrap] ready` 日志行。 | Godot + unittest / 2.1 |
| E02-REQ-03 | WHEN `project_confirm` 输入被接受 | `scripts/main.gd` 发出 `confirmed(total)` 信号。 | Godot + unittest / 2.1 |
| E02-REQ-04 | WHEN `project_confirm` 输入被接受 | `scripts/main.gd` 向 `user://logs/godot.log` 追加一行 `[input]` 日志。 | Godot + unittest / 2.1 |
| E02-REQ-05 | IF 输入触发被改为“释放触发” | 冒烟 在按下步骤失败。 | Godot + unittest / 2.1 |
| E02-REQ-06 | GDScript 纯净 | 模板 `project.godot` 不含 `C#` 特性、`[dotnet]` 节、Chapter 编排或网络调用。 | Godot + unittest / 2.1 |
| E02-REQ-07 | 挂点 | 模板 `scenes/main.tscn` 提供原版 `Node` 直属子节点 `GameMount`。 | Godot + unittest / 2.1 |
| E02-REQ-08 | 根工程隔离 | 根 Godot 工程 不导入 `kb/` 下任何资源。 | Godot + unittest / 2.1 |
| E02-REQ-09 | 根预设排除 | 根 `export_presets.cfg` 在 `exclude_filter` 中包含 `res://kb/**`。 | Godot + unittest / 2.1 |
| E02-REQ-27 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | Godot + unittest / 2.1 |

Verify: Run Godot 4.5.1 headless import and qa/smoke.gd on a copy of src/ under logs/kb/verify/; the log shows [bootstrap] ready and counts 1, 1, 2; the mutated copy fails at the press step.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-gdscript-template-setup-guide/epic-gdscript-template-setup-guide.md, section Requirements
- context — docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
- context — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- context — _bmad-output/initiative-local-04/upstream-load-bearing-details.md
- context — export_presets.cfg
- context — .gitignore

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。

- Decision: 2026-12-12 按 ADR-0036 保存 0.1.1 原始 ZIP，源树与原件对应，确定性 ZIP 独立生成。0.1.0 登记预期摘要，补档归 Story 7.2。
