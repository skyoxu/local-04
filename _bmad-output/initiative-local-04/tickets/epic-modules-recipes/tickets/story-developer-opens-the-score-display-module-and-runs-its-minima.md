---
id: 1
type: story
title: "Developer opens the score display module and runs its minimal host"
parent: epic-modules-recipes
covers: [E04-REQ-01, E04-REQ-02, E04-REQ-03, E04-REQ-04, E04-REQ-05, E04-REQ-06, E04-REQ-07, E04-REQ-08, E04-REQ-09, E04-REQ-10, E04-REQ-23, E04-REQ-24, E04-REQ-25]
okrs: [OKR-1, OKR-2, OKR-4]
invariants: [INV-11, INV-12, INV-14, INV-15]
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
after: ["1.1", "2.1", "2.2"]
refined: true
hitl: false
risk: high
---

# Developer opens the score display module and runs its minimal host

## Description

ui.score_display@0.1.0 is split from Dodge the Creeps 14fcc0e with a six-question card and a minimal host mounted on the template GameMount, verified headless on Windows Godot 4.5.1 with a current-version capture. Needs GameMount from E02 story 1 and verify-template from E02 story 2.

## Requirements

- **E04-REQ-01 (UAC-06) — 固定来源:** `ui.score_display@0.1.0` shall 记录 Dodge the Creeps 修订 `14fcc0e` 的源场景、节点与素材路径。
- **E04-REQ-02 (UAC-17) — 六问卡:** 模块卡 shall 回答适用项目、驱动与配置、实例化连接释放、状态改变、依赖与素材、验证六问。
- **E04-REQ-03 — 重复值:** WHEN 宿主重复传入 7，`ScoreDisplay` shall 仍显示 7。
- **E04-REQ-04 — 文字隔离:** WHEN 调用方只改显示文字，宿主分数 shall 保持不变。
- **E04-REQ-05 (UAC-09) — 7 改 9:** WHEN 演示宿主分数由 7 改为 9，显示 shall 由 `HUD 7` 变为 `HUD 9`。
- **E04-REQ-06 (UAC-09) — 只连接一次:** WHEN 演示宿主重放接线，`score_changed(int)` 信号 shall 只连接一次。
- **E04-REQ-07 (UAC-06) — 独立导入:** WHEN 模块连同传递依赖复制到独立目录，Godot 4.5.1 shall 无缺失资源完成导入。
- **E04-REQ-08 (OKR-4) — 模块实测:** WHEN 模块最小宿主在 Windows 4.5.1 headless 通过，维护入口 shall 写分记环境的验证记录。
- **E04-REQ-09 — 本版实拍:** WHEN 最小宿主显示 `SCORE  7`，维护入口 shall 保存本版画面为 `visual-capture` 验证记录附件。
- **E04-REQ-10 (UAC-16) — 两宿主互不影响:** WHEN 一个宿主夹具改参数，另一宿主夹具的显示 shall 保持不变。
- **E04-REQ-23 (OKR-2) — 规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计至少 1 个 `module` 与 1 个 `recipe` 条目。
- **E04-REQ-24 — 宿主边界:** 模块最小宿主与配方参考场景 shall 通过 INV-15 最小静态检查。
- **E04-REQ-25 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-11`（出处固定）
- Binding invariants: `INV-12`（验证分记）
- Binding invariants: `INV-14`（视觉待验）
- Binding invariants: `INV-15`（宿主边界）
- Non-goal: `local02 recipe plan/check` 的 `scope=flow/project` 校验（归 ②）；本 epic 只交付夹具。
- Non-goal: 原 HUD 的开始按钮与消息计时；带对照场景的完整镜头/物理配方（以后做）。
- Non-goal: newrouge K3 C# 控件入模块目录。

## Verification

分别验证独立宿主、重复通知、释放后无回调，核对原 Demo 与本版截图归属、状态、引擎和环境。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E04-REQ-01 | 固定来源 | `ui.score_display@0.1.0` 记录 Dodge the Creeps 修订 `14fcc0e` 的源场景、节点与素材路径。 | Godot + unittest / 4.1 |
| E04-REQ-02 | 六问卡 | 模块卡 回答适用项目、驱动与配置、实例化连接释放、状态改变、依赖与素材、验证六问。 | Godot + unittest / 4.1 |
| E04-REQ-03 | WHEN 宿主重复传入 7 | `ScoreDisplay` 仍显示 7。 | Godot + unittest / 4.1 |
| E04-REQ-04 | WHEN 调用方只改显示文字 | 宿主分数 保持不变。 | Godot + unittest / 4.1 |
| E04-REQ-05 | WHEN 演示宿主分数由 7 改为 9 | 显示 由 `HUD 7` 变为 `HUD 9`。 | Godot + unittest / 4.1 |
| E04-REQ-06 | WHEN 演示宿主重放接线 | `score_changed(int)` 信号 只连接一次。 | Godot + unittest / 4.1 |
| E04-REQ-07 | WHEN 模块连同传递依赖复制到独立目录 | Godot 4.5.1 无缺失资源完成导入。 | Godot + unittest / 4.1 |
| E04-REQ-08 | WHEN 模块最小宿主在 Windows 4.5.1 headless 通过 | 维护入口 写分记环境的验证记录。 | Godot + unittest / 4.1 |
| E04-REQ-09 | WHEN 最小宿主显示 `SCORE  7` | 维护入口 保存本版画面为 `visual-capture` 验证记录附件。 | Godot + unittest / 4.1 |
| E04-REQ-10 | WHEN 一个宿主夹具改参数 | 另一宿主夹具的显示 保持不变。 | Godot + unittest / 4.1 |
| E04-REQ-23 | WHEN 管理员运行 `stats` | 维护入口 统计至少 1 个 `module` 与 1 个 `recipe` 条目。 | Godot + unittest / 4.1 |
| E04-REQ-24 | 宿主边界 | 模块最小宿主与配方参考场景 通过 INV-15 最小静态检查。 | Godot + unittest / 4.1 |
| E04-REQ-25 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | Godot + unittest / 4.1 |

Verify: local-kb open ui.score_display@0.1.0 returns ok with card, source and host paths; the host test shows 7 stays 7, 7 to 9 updates once, two hosts stay independent; a VR record and a SCORE 7 capture exist.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-modules-recipes/epic-modules-recipes.md, section Requirements
- context — _bmad-output/initiative-local-04/upstream-load-bearing-details.md
- context — docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
