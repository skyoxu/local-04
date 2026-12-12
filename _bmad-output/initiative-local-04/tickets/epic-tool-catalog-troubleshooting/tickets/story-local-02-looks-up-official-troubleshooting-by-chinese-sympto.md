---
id: 2
type: story
title: "Local 02 looks up official troubleshooting by Chinese symptom"
parent: epic-tool-catalog-troubleshooting
covers: [E06-REQ-09, E06-REQ-10, E06-REQ-11, E06-REQ-12, E06-REQ-13, E06-REQ-14]
okrs: [OKR-1, OKR-2]
invariants: [INV-5, INV-10, INV-11]
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
after: [1]
refined: true
hitl: false
risk: low
---

# Local 02 looks up official troubleshooting by Chinese symptom

## Description

Five official troubleshooting entries from godot-docs 33e08e14 are registered and lookup_debug.py returns the matching entry with its check and retest advice, or the catalog version and searched count for an unknown symptom.

## Requirements

- **E06-REQ-09 — 排错字段:** 每个 `troubleshooting` 条目 shall 提供中文症状、别称、适用环境、官方检查与复测建议。
- **E06-REQ-10 (UAC-13) — 高速穿墙:** WHEN 调用 `lookup_debug.py 高速穿墙`，`local-kb` shall 返回官方物理排错条目与复测办法。
- **E06-REQ-11 (UAC-13) — 未知症状:** IF 可见集合非空且症状零命中，THEN `lookup_debug.py` shall 返回目录版本与检索条目数。
- **E06-REQ-12 — 别名约束:** IF `lookup_debug.py` 收到 `--kind` 或空症状，THEN 别名 shall 返回 `invalid_request`。
- **E06-REQ-13 (OKR-2) — 规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计 5 个 `tool` 与 5 个 `troubleshooting` 条目。
- **E06-REQ-14 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-5`（零命中回显）
- Binding invariants: `INV-10`（离线可用）
- Binding invariants: `INV-11`（出处固定）
- Non-goal: 安装、运行或验证任何工具（归 ②）；本 epic 只交付只读目录。
- Non-goal: 旧包断开回调 Debug 卡（上游 §6 不纳入）。
- Non-goal: “本项目已验证操作”的记录（属 ② 项目），本 epic 只提供字段。

## Verification

高速穿墙命中固定官方来源及复测办法。未知症状返回可见检索数，空可见范围不得输出任何计数。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E06-REQ-09 | 排错字段 | 每个 `troubleshooting` 条目 提供中文症状、别称、适用环境、官方检查与复测建议。 | unittest / 6.2 |
| E06-REQ-10 | WHEN 调用 `lookup_debug.py 高速穿墙` | `local-kb` 返回官方物理排错条目与复测办法。 | unittest / 6.2 |
| E06-REQ-11 | IF 可见集合非空且症状零命中 | `lookup_debug.py` 返回目录版本与检索条目数。 | unittest / 6.2 |
| E06-REQ-12 | IF `lookup_debug.py` 收到 `--kind` 或空症状 | 别名 返回 `invalid_request`。 | unittest / 6.2 |
| E06-REQ-13 | WHEN 管理员运行 `stats` | 维护入口 统计 5 个 `tool` 与 5 个 `troubleshooting` 条目。 | unittest / 6.2 |
| E06-REQ-14 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | unittest / 6.2 |

Verify: lookup_debug.py with the high-speed tunnelling symptom returns hit on the physics entry with retest advice; an unknown symptom returns zero_hit with catalog version and searched count; --kind returns invalid_request.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-tool-catalog-troubleshooting/epic-tool-catalog-troubleshooting.md, section Requirements
- context — _bmad-output/initiative-local-04/upstream-load-bearing-details.md
- context — docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
