---
id: 1
type: story
title: "Local 01 and Local 02 compare capability terms with sources"
parent: epic-capability-terms-visual-refs
covers: [E03-REQ-01, E03-REQ-02, E03-REQ-03, E03-REQ-04, E03-REQ-05, E03-REQ-06, E03-REQ-12]
okrs: [OKR-1, OKR-2]
invariants: [INV-11]
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
after: ["1.2"]
refined: true
hitl: false
risk: medium
---

# Local 01 and Local 02 compare capability terms with sources

## Description

The capability kind gets its facets and details, and at least six license-checked capability entries from the five pinned sources are registered, so querying the inventory-full sentence separates an equivalent rewording from the destroy rule. Needs the query pipeline from E01 story 2.

## Requirements

- **E03-REQ-01 — 词条字段:** 每个 `capability` 条目 shall 提供建议用语、别称、行为含义、适用范围、近义差别与来源。
- **E03-REQ-02 (UAC-04) — 改写与新增规则区分:** WHEN 查询“背包满时不入包”，`local-kb query` shall 返回区分等义改写与“销毁”新增规则的候选。
- **E03-REQ-03 — 许可受限来源:** IF 来源许可不允许再分发，THEN 条目 shall 只含固定链接、修订与本仓自写摘要。
- **E03-REQ-04 — 设计问题来源:** 词条 shall 可引用 A2Z GameSpec-Bench 的任务名与修订作为设计问题。
- **E03-REQ-05 — 外部断言边界:** 每个词条 shall 标注其为公共参考，不作项目实测证据。
- **E03-REQ-06 (OKR-2) — 词条规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计至少 6 个 `capability` 条目。
- **E03-REQ-12 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-11`（出处固定）
- Non-goal: Capability 来源批量全量导入（以后做）；本 epic 只入首批。
- Non-goal: 视觉条目的本仓实拍（随 E04 模块入库）；本 epic 交付字段与待验标记。
- Non-goal: ①的措辞修订四项记录（归 ①）；词条只提供 GDD 原段对应的候选与理由。

## Verification

同句查询背包满时不入包，保留原句、等义表达和新增销毁规则的差别。无命中保留筛选。逐源记录修订、署名与再分发条件。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E03-REQ-01 | 词条字段 | 每个 `capability` 条目 提供建议用语、别称、行为含义、适用范围、近义差别与来源。 | unittest / 3.1 |
| E03-REQ-02 | WHEN 查询“背包满时不入包” | `local-kb query` 返回区分等义改写与“销毁”新增规则的候选。 | unittest / 3.1 |
| E03-REQ-03 | IF 来源许可不允许再分发 | 条目 只含固定链接、修订与本仓自写摘要。 | unittest / 3.1 |
| E03-REQ-04 | 设计问题来源 | 词条 可引用 A2Z GameSpec-Bench 的任务名与修订作为设计问题。 | unittest / 3.1 |
| E03-REQ-05 | 外部断言边界 | 每个词条 标注其为公共参考，不作项目实测证据。 | unittest / 3.1 |
| E03-REQ-06 | WHEN 管理员运行 `stats` | 维护入口 统计至少 6 个 `capability` 条目。 | unittest / 3.1 |
| E03-REQ-12 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | unittest / 3.1 |

Verify: local-kb query --kind capability --text with the inventory-full sentence returns candidates labelled rewrite and new rule, each with source, revision and license; stats counts at least six capability entries.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-capability-terms-visual-refs/epic-capability-terms-visual-refs.md, section Requirements
- context — _bmad-output/initiative-local-04/upstream-load-bearing-details.md
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
- context — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
