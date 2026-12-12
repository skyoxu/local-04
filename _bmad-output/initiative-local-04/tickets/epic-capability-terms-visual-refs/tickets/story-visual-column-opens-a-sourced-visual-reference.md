---
id: 2
type: story
title: "Visual column opens a sourced visual reference"
parent: epic-capability-terms-visual-refs
covers: [E03-REQ-07, E03-REQ-08, E03-REQ-09, E03-REQ-10, E03-REQ-11, E03-REQ-12]
okrs: [OKR-1, OKR-2]
invariants: [INV-11, INV-12, INV-14]
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
after: [1]
refined: true
hitl: false
risk: medium
---

# Visual column opens a sourced visual reference

## Description

The visual-ref kind gets media, source, perception-cue, resource-slot and feedback fields, one visual reference is registered, and open returns its media path while the pending-verification label shows until a repo-verified visual record exists.

## Requirements

- **E03-REQ-07 — 视觉字段:** 每个 `visual-ref` 条目 shall 提供媒体、原始出处、玩家感知线索与资源槽字段。
- **E03-REQ-08 (UAC-12) — 反馈字段:** 每个 `visual-ref` 条目 shall 提供触发、时长、强度、可打断时点与静音识别方式字段。
- **E03-REQ-09 — 视觉待验标记:** IF 所选快照内无 `repo-verified` 视觉通过记录，THEN `local-kb` shall 输出“候选参考，当前版本视觉待验证”。
- **E03-REQ-10 (UAC-04) — 视觉栏打开:** WHEN 视觉栏按 `id@version` 打开参考，`local-kb open` shall 返回媒体相对路径与原始出处。
- **E03-REQ-11 (OKR-2) — 视觉规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计至少 1 个 `visual-ref` 条目。
- **E03-REQ-12 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-11`（出处固定）
- Binding invariants: `INV-12`（验证分记）
- Binding invariants: `INV-14`（视觉待验）
- Non-goal: Capability 来源批量全量导入（以后做）；本 epic 只入首批。
- Non-goal: 视觉条目的本仓实拍（随 E04 模块入库）；本 epic 交付字段与待验标记。
- Non-goal: ①的措辞修订四项记录（归 ①）；词条只提供 GDD 原段对应的候选与理由。

## Verification

核对媒体格式、尺寸、背景、分辨率和替换条件。仅源 Demo 或无状态、场景、附件的桌面记录不能证明本版视觉通过。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E03-REQ-07 | 视觉字段 | 每个 `visual-ref` 条目 提供媒体、原始出处、玩家感知线索与资源槽字段。 | unittest / 3.2 |
| E03-REQ-08 | 反馈字段 | 每个 `visual-ref` 条目 提供触发、时长、强度、可打断时点与静音识别方式字段。 | unittest / 3.2 |
| E03-REQ-09 | IF 所选快照内无 `repo-verified` 视觉通过记录 | `local-kb` 输出“候选参考，当前版本视觉待验证”。 | unittest / 3.2 |
| E03-REQ-10 | WHEN 视觉栏按 `id@version` 打开参考 | `local-kb open` 返回媒体相对路径与原始出处。 | unittest / 3.2 |
| E03-REQ-11 | WHEN 管理员运行 `stats` | 维护入口 统计至少 1 个 `visual-ref` 条目。 | unittest / 3.2 |
| E03-REQ-12 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | unittest / 3.2 |

Verify: local-kb open on the visual reference returns ok with a media path and source; the result carries the pending-verification label; stats counts one visual-ref.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-capability-terms-visual-refs/epic-capability-terms-visual-refs.md, section Requirements
- context — _bmad-output/initiative-local-04/upstream-load-bearing-details.md
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
- context — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
