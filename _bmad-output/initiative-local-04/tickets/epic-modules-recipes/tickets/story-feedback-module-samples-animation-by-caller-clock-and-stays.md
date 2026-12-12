---
id: 3
type: story
title: "Feedback module samples animation by caller clock and stays readable when muted"
parent: epic-modules-recipes
covers: [E04-REQ-08, E04-REQ-19, E04-REQ-20, E04-REQ-21, E04-REQ-22, E04-REQ-24, E04-REQ-25]
okrs: [OKR-1, OKR-2, OKR-4]
invariants: [INV-11, INV-12, INV-15]
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - _bmad-output/initiative-local-04/initiative-local-04.md
after: [1]
refined: true
hitl: false
risk: medium
---

# Feedback module samples animation by caller clock and stays readable when muted

## Description

A minimal feedback module split from an official Godot demo with sampled animation and a sound cue is registered and verified, sampling by caller-supplied absolute time and showing the same state visually when muted. Its verification does not block stories 1 and 2.

## Requirements

- **E04-REQ-08 (OKR-4) — 模块实测:** WHEN 模块最小宿主在 Windows 4.5.1 headless 通过，维护入口 shall 写分记环境的验证记录。
- **E04-REQ-19 (UAC-12) — 反馈模块:** 目录 shall 含一个拆自官方 Demo、带可采样动画与声音提示的最小反馈模块。
- **E04-REQ-20 — 时钟采样:** 反馈模块 shall 按调用方提供的绝对时间采样动画。
- **E04-REQ-21 — 表现不结算:** 反馈模块 shall 不触发玩法结算。
- **E04-REQ-22 (UAC-12) — 静音辨识:** WHEN 声音静音，反馈模块 shall 以视觉线索呈现同一状态。
- **E04-REQ-24 — 宿主边界:** 模块最小宿主与配方参考场景 shall 通过 INV-15 最小静态检查。
- **E04-REQ-25 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-11`（出处固定）
- Binding invariants: `INV-12`（验证分记）
- Binding invariants: `INV-15`（宿主边界）
- Non-goal: `local02 recipe plan/check` 的 `scope=flow/project` 校验（归 ②）；本 epic 只交付夹具。
- Non-goal: 原 HUD 的开始按钮与消息计时；带对照场景的完整镜头/物理配方（以后做）。
- Non-goal: newrouge K3 C# 控件入模块目录。

## Verification

实测 t1→t2→t1、重复采样与暂停后姿态一致，静音仍能判断状态，无结算。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E04-REQ-08 | WHEN 模块最小宿主在 Windows 4.5.1 headless 通过 | 维护入口 写分记环境的验证记录。 | Godot + unittest / 4.3 |
| E04-REQ-19 | 反馈模块 | 目录 含一个拆自官方 Demo、带可采样动画与声音提示的最小反馈模块。 | Godot + unittest / 4.3 |
| E04-REQ-20 | 时钟采样 | 反馈模块 按调用方提供的绝对时间采样动画。 | Godot + unittest / 4.3 |
| E04-REQ-21 | 表现不结算 | 反馈模块 不触发玩法结算。 | Godot + unittest / 4.3 |
| E04-REQ-22 | WHEN 声音静音 | 反馈模块 以视觉线索呈现同一状态。 | Godot + unittest / 4.3 |
| E04-REQ-24 | 宿主边界 | 模块最小宿主与配方参考场景 通过 INV-15 最小静态检查。 | Godot + unittest / 4.3 |
| E04-REQ-25 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | Godot + unittest / 4.3 |

Verify: A headless test samples the animation at fixed times and gets fixed frames; with sound muted the visual cue still shows the state; no gameplay settlement is triggered; a VR record exists.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-modules-recipes/epic-modules-recipes.md, section Requirements
- context — _bmad-output/initiative-local-04/upstream-load-bearing-details.md
- context — docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
- context — _bmad-output/initiative-local-04/initiative-local-04.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
