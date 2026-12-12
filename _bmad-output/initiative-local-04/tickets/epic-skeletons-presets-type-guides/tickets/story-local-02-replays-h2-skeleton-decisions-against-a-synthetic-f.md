---
id: 3
type: story
title: "Local 02 replays H2 skeleton decisions against a synthetic fixture snapshot"
parent: epic-skeletons-presets-type-guides
covers: [E05-REQ-10, E05-REQ-11, E05-REQ-12, E05-REQ-14]
okrs: [OKR-1]
invariants: [INV-2, INV-3, INV-8, INV-9, INV-16]
context:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
after: [2]
refined: true
hitl: false
risk: medium
---

# Local 02 replays H2 skeleton decisions against a synthetic fixture snapshot

## Description

The h2-l02 fixture is a full kb root with fixture-flagged published skeletons covering one-main-zero-secondary, one-main-many-secondary and every not-confirmable case, so Local 02 can test H2 selection through stdout JSON only.

## Requirements

- **E05-REQ-10 (UAC-05) — H2 夹具用例:** `kb/fixtures/h2-l02` shall 覆盖 1 主 0 次、1 主多次、0 主、多主、并列、临时条目、不可解析引用、退役版重开与快照缺失。
- **E05-REQ-11 — 同分说明:** WHEN 卡牌与格子探索同分，`local-kb query` shall 说明双方都匹配“回合”与“移动”及各自支撑条件。
- **E05-REQ-12 (UAC-05) — 无 H1 门槛:** ④ shall 不提供 H1 主机制锁定校验。
- **E05-REQ-14 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-2`（精确版本）
- Binding invariants: `INV-3`（原件缺失可辨）；含 `INV-3a`（不回退快照）
- Binding invariants: `INV-8`（退役出默认）
- Binding invariants: `INV-9`（退役可重开）
- Binding invariants: `INV-16`（夹具隔离）
- Non-goal: ② 的 `local02 mechanics match/check` 判定逻辑与 H2 签认（归 ②）；本 epic 只交付数据与夹具。
- Non-goal: 正式目录中的骨架发布（需 E07 与管理员决定）。
- Non-goal: 3D 骨架。

## Verification

在既有用例外补零匹配、无快照、同一主次重复与同范围冲突，标注 Local 02 预期，不在此实现签认。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E05-REQ-10 | H2 夹具用例 | `kb/fixtures/h2-l02` 覆盖 1 主 0 次、1 主多次、0 主、多主、并列、临时条目、不可解析引用、退役版重开与快照缺失。 | unittest / 5.3 |
| E05-REQ-11 | WHEN 卡牌与格子探索同分 | `local-kb query` 说明双方都匹配“回合”与“移动”及各自支撑条件。 | unittest / 5.3 |
| E05-REQ-12 | 无 H1 门槛 | ④ 不提供 H1 主机制锁定校验。 | unittest / 5.3 |
| E05-REQ-14 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | unittest / 5.3 |

Verify: A table-driven test runs each h2-l02 case through local-kb with --kb-root and gets the stored status and lifecycle; validate rejects copying any fixture entry into the formal tree.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-skeletons-presets-type-guides/epic-skeletons-presets-type-guides.md, section Requirements
- context — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
- context — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
