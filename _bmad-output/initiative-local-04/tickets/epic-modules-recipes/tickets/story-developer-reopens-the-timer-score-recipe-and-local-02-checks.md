---
id: 2
type: story
title: "Developer reopens the timer score recipe and Local 02 checks it with fixtures"
parent: epic-modules-recipes
covers: [E04-REQ-11, E04-REQ-12, E04-REQ-13, E04-REQ-14, E04-REQ-15, E04-REQ-16, E04-REQ-17, E04-REQ-18, E04-REQ-23, E04-REQ-24, E04-REQ-25]
okrs: [OKR-1, OKR-2]
invariants: [INV-3, INV-11, INV-15, INV-16]
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
after: [1]
refined: true
hitl: false
risk: high
---

# Developer reopens the timer score recipe and Local 02 checks it with fixtures

## Description

recipe.timer_score_display@0.1.0 pins its module dependency, declares the wiring order and ships timer-driven and pickup-driven hosts; open_recipe.py reopens it and the recipe-l02 fixture gives Local 02 the four failure cases. Needs the module entry from story 1.

## Requirements

- **E04-REQ-11 (UAC-07) — 配方重开:** WHEN 调用 `open_recipe.py recipe.timer_score_display@0.1.0`，`local-kb` shall 返回正文、候选状态与固定模块依赖。
- **E04-REQ-12 (UAC-07) — 未知版本:** IF 配方版本或模块 ID 未登记，THEN `open_recipe.py` shall 返回 `version_missing` 或 `id_missing` 及已查范围。
- **E04-REQ-13 — 依赖缺失:** IF 配方任一固定依赖缺失，THEN `local-kb open` shall 返回 `unavailable` 并列出缺失依赖。
- **E04-REQ-14 — 接线顺序:** 配方 shall 声明接线顺序：挂载 Label、连接 `score_changed(int)`、显示初值、启动 Timer。
- **E04-REQ-15 (UAC-11) — 两种接法:** 配方 shall 为计时驱动与领取事件驱动各提供持有分数的最小宿主。
- **E04-REQ-16 (UAC-11) — 单次改值:** WHEN 一次有效事件发生，每个最小宿主 shall 只改一次分数。
- **E04-REQ-17 (UAC-10) — 配方夹具:** `kb/fixtures/recipe-l02` shall 覆盖漏填模块版本、省略引用、未知配方版本与依赖版本冲突，并提供 UAC-08 的任务范围对照输入与期望。
- **E04-REQ-18 — 别名约束:** IF `open_recipe.py` 收到 `--kind` 或空目标，THEN 别名 shall 返回 `invalid_request`。
- **E04-REQ-23 (OKR-2) — 规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计至少 1 个 `module` 与 1 个 `recipe` 条目。
- **E04-REQ-24 — 宿主边界:** 模块最小宿主与配方参考场景 shall 通过 INV-15 最小静态检查。
- **E04-REQ-25 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-3`（原件缺失可辨）；含 `INV-3a`（不回退快照）
- Binding invariants: `INV-11`（出处固定）
- Binding invariants: `INV-15`（宿主边界）
- Binding invariants: `INV-16`（夹具隔离）
- Non-goal: `local02 recipe plan/check` 的 `scope=flow/project` 校验（归 ②）；本 epic 只交付夹具。
- Non-goal: 原 HUD 的开始按钮与消息计时；带对照场景的完整镜头/物理配方（以后做）。
- Non-goal: newrouge K3 C# 控件入模块目录。

## Verification

UAC-08 夹具覆盖直接模块、Flow 正确和错误 H4、项目零或两 Flow、缺目标或 Pn。UAC-10 核对缺引用和版本冲突。模块交给配方别名应 kind_mismatch。两宿主测试 0→1、重复通知、停表、清零、重开和释放。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E04-REQ-11 | WHEN 调用 `open_recipe.py recipe.timer_score_display@0.1.0` | `local-kb` 返回正文、候选状态与固定模块依赖。 | Godot + unittest / 4.2 |
| E04-REQ-12 | IF 配方版本或模块 ID 未登记 | `open_recipe.py` 返回 `version_missing` 或 `id_missing` 及已查范围。 | Godot + unittest / 4.2 |
| E04-REQ-13 | IF 配方任一固定依赖缺失 | `local-kb open` 返回 `unavailable` 并列出缺失依赖。 | Godot + unittest / 4.2 |
| E04-REQ-14 | 接线顺序 | 配方 声明接线顺序：挂载 Label、连接 `score_changed(int)`、显示初值、启动 Timer。 | Godot + unittest / 4.2 |
| E04-REQ-15 | 两种接法 | 配方 为计时驱动与领取事件驱动各提供持有分数的最小宿主。 | Godot + unittest / 4.2 |
| E04-REQ-16 | WHEN 一次有效事件发生 | 每个最小宿主 只改一次分数。 | Godot + unittest / 4.2 |
| E04-REQ-17 | 配方夹具 | `kb/fixtures/recipe-l02` 覆盖漏填模块版本、省略引用、未知配方版本与依赖版本冲突，并提供 UAC-08 的任务范围对照输入与期望。 | Godot + unittest / 4.2 |
| E04-REQ-18 | IF `open_recipe.py` 收到 `--kind` 或空目标 | 别名 返回 `invalid_request`。 | Godot + unittest / 4.2 |
| E04-REQ-23 | WHEN 管理员运行 `stats` | 维护入口 统计至少 1 个 `module` 与 1 个 `recipe` 条目。 | Godot + unittest / 4.2 |
| E04-REQ-24 | 宿主边界 | 模块最小宿主与配方参考场景 通过 INV-15 最小静态检查。 | Godot + unittest / 4.2 |
| E04-REQ-25 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | Godot + unittest / 4.2 |

Verify: open_recipe.py recipe.timer_score_display@0.1.0 returns ok with body, lifecycle and pinned dependency; an unknown version returns version_missing with searched scope; a fixture with a missing dependency returns unavailable; both hosts change the score once per event.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-modules-recipes/epic-modules-recipes.md, section Requirements
- context — _bmad-output/initiative-local-04/upstream-load-bearing-details.md
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
- context — docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
