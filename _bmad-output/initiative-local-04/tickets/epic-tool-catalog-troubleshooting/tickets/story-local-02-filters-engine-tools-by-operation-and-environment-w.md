---
id: 1
type: story
title: "Local 02 filters engine tools by operation and environment with compatibility diagnosis"
parent: epic-tool-catalog-troubleshooting
covers: [E06-REQ-01, E06-REQ-02, E06-REQ-03, E06-REQ-04, E06-REQ-05, E06-REQ-06, E06-REQ-07, E06-REQ-08, E06-REQ-13, E06-REQ-14]
okrs: [OKR-1, OKR-2]
invariants: [INV-10, INV-11, INV-12]
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
after: ["1.2"]
refined: true
hitl: false
risk: medium
---

# Local 02 filters engine tools by operation and environment with compatibility diagnosis

## Description

Five tool cards with pinned commits and structured facets are registered, and a tool query classifies each candidate as applicable, unmet, reference-only or needs-verification from caller-supplied environment without installing anything. Needs soft environment evaluation from E01 story 2.

## Requirements

- **E06-REQ-01 — 工具卡字段:** 每个 `tool` 条目 shall 提供操作、Godot 版本、语言、运行方式、桌面条件与固定提交。
- **E06-REQ-02 (UAC-13) — 适用诊断:** WHEN 按“创建场景”且 Godot 4.6+、Python 3.13+ 查询，`local-kb query` shall 把 aigengame/godot-agent 标为 `applicable`。
- **E06-REQ-03 (UAC-13) — 版本限制:** WHEN 同一查询给 Godot 4.5，`local-kb query` shall 把该候选标为 `unmet_conditions` 并给出版本限制。
- **E06-REQ-04 — 待核验:** IF 调用方未提交某环境条件，THEN `local-kb query` shall 把相关候选标为 `needs_verification` 并附原因。
- **E06-REQ-05 — 可读可装已装:** WHEN 调用方提交已安装工具，`local-kb query` shall 区分可读指导、可安装工具与已安装工具。
- **E06-REQ-06 — 证据层级:** 工具结果 shall 区分上游声明、本机已安装与项目已验证三种证据层级。
- **E06-REQ-07 — 不安装:** `local-kb` shall 不触发任何工具安装。
- **E06-REQ-08 — Star 仅辨认:** 每个 `tool` 条目 shall 记录需求快照 Star 值与核对值，且不参与评分。
- **E06-REQ-13 (OKR-2) — 规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计 5 个 `tool` 与 5 个 `troubleshooting` 条目。
- **E06-REQ-14 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-10`（离线可用）
- Binding invariants: `INV-11`（出处固定）
- Binding invariants: `INV-12`（验证分记）
- Non-goal: 安装、运行或验证任何工具（归 ②）；本 epic 只交付只读目录。
- Non-goal: 旧包断开回调 Debug 卡（上游 §6 不纳入）。
- Non-goal: “本项目已验证操作”的记录（属 ② 项目），本 epic 只提供字段。

## Verification

核对创建场景、编辑节点、抓屏的环境差异。无桌面不阻创建。检查 .NET、插件缺失、参考型指南，已知不兼容优先于未知。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E06-REQ-01 | 工具卡字段 | 每个 `tool` 条目 提供操作、Godot 版本、语言、运行方式、桌面条件与固定提交。 | unittest / 6.1 |
| E06-REQ-02 | WHEN 按“创建场景”且 Godot 4.6+、Python 3.13+ 查询 | `local-kb query` 把 aigengame/godot-agent 标为 `applicable`。 | unittest / 6.1 |
| E06-REQ-03 | WHEN 同一查询给 Godot 4.5 | `local-kb query` 把该候选标为 `unmet_conditions` 并给出版本限制。 | unittest / 6.1 |
| E06-REQ-04 | IF 调用方未提交某环境条件 | `local-kb query` 把相关候选标为 `needs_verification` 并附原因。 | unittest / 6.1 |
| E06-REQ-05 | WHEN 调用方提交已安装工具 | `local-kb query` 区分可读指导、可安装工具与已安装工具。 | unittest / 6.1 |
| E06-REQ-06 | 证据层级 | 工具结果 区分上游声明、本机已安装与项目已验证三种证据层级。 | unittest / 6.1 |
| E06-REQ-07 | 不安装 | `local-kb` 不触发任何工具安装。 | unittest / 6.1 |
| E06-REQ-08 | Star 仅辨认 | 每个 `tool` 条目 记录需求快照 Star 值与核对值，且不参与评分。 | unittest / 6.1 |
| E06-REQ-13 | WHEN 管理员运行 `stats` | 维护入口 统计 5 个 `tool` 与 5 个 `troubleshooting` 条目。 | unittest / 6.1 |
| E06-REQ-14 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | unittest / 6.1 |

Verify: Query create-scene with Godot 4.6 and Python 3.13 marks aigengame/godot-agent applicable; the same query with Godot 4.5 marks it unmet with the version limit; an omitted condition yields needs_verification with a reason.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-tool-catalog-troubleshooting/epic-tool-catalog-troubleshooting.md, section Requirements
- context — _bmad-output/initiative-local-04/upstream-load-bearing-details.md
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
- context — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
