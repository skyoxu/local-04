---
id: 1
type: story
title: "Admin retires or publishes an entry through a decision record"
parent: epic-admin-maintenance-publish
covers: [E07-REQ-01, E07-REQ-02, E07-REQ-03, E07-REQ-04, E07-REQ-05, E07-REQ-06, E07-REQ-07, E07-REQ-08, E07-REQ-09, E07-REQ-17]
okrs: [OKR-1, OKR-3]
invariants: [INV-7, INV-8, INV-9, INV-16]
context:
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
after: ["1.1", "1.2"]
refined: true
hitl: false
risk: high
---

# Admin retires or publishes an entry through a decision record

## Description

decide writes a full decision record, the maintenance entry rejects missing, illegal, duplicate or out-of-order decisions and content changes, and the new snapshot switches atomically so query drops a retired entry while open still returns it with the retired flag. Needs the snapshot builder and minimal decision shape from E01 story 1.

## Requirements

- **E07-REQ-01 — 决定记录:** WHEN 管理员运行 `decide`，维护入口 shall 写入含决定人、日期、引用、原状态、新状态与理由的 `DR-*.json`。
- **E07-REQ-02 — 缺决定拒绝:** IF 一次 `published` 或 `retired` 变更没有决定记录，THEN 维护入口 shall 拒绝该变更。
- **E07-REQ-03 — 非法转移拒绝:** IF 转移不属于 candidate→published、candidate→retired、published→retired，THEN 维护入口 shall 拒绝该转移。
- **E07-REQ-04 — 编号与日期:** IF 决定编号重复、逆序或日期递减，THEN 维护入口 `validate` shall 失败。
- **E07-REQ-05 — 内容改动拒绝:** IF 已登记版本内容摘要变化，THEN 维护入口 shall 拒绝该变更并提示登记新版本。
- **E07-REQ-06 — 原子切换:** WHEN 决定生效，维护入口 shall 生成新快照并以原子替换切换 `current.json`。
- **E07-REQ-07 (UAC-19) — 退役出默认:** WHEN 条目退役后的快照生效，`local-kb query` shall 把该条目排除出默认候选。
- **E07-REQ-08 (UAC-19) — 退役可重开:** WHEN 条目退役后的快照生效，`local-kb open` shall 返回原内容与退役标记。
- **E07-REQ-09 — 首轮无发布:** 首轮正式目录 shall 不含任何 `published` 决定记录。
- **E07-REQ-17 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-7`（发布权）；含 `INV-7a`（合法转移）；含 `INV-7b`（版本不可变）
- Binding invariants: `INV-8`（退役出默认）
- Binding invariants: `INV-9`（退役可重开）
- Binding invariants: `INV-16`（夹具隔离）
- Non-goal: 决定记录的签名或作者身份校验（单一管理员，延后）。
- Non-goal: 项目交付触发发布；交付后反馈回灌。
- Non-goal: 读取流程（A-G）调用维护入口。

## Verification

临时根检查逆序日期、同整数不同前导零、非法转移、缺失原件、跨根决定和旧版退役重开。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E07-REQ-01 | WHEN 管理员运行 `decide` | 维护入口 写入含决定人、日期、引用、原状态、新状态与理由的 `DR-*.json`。 | unittest / 7.1 |
| E07-REQ-02 | IF 一次 `published` 或 `retired` 变更没有决定记录 | 维护入口 拒绝该变更。 | unittest / 7.1 |
| E07-REQ-03 | IF 转移不属于 candidate→published、candidate→retired、published→retired | 维护入口 拒绝该转移。 | unittest / 7.1 |
| E07-REQ-04 | IF 决定编号重复、逆序或日期递减 | 维护入口 `validate` 失败。 | unittest / 7.1 |
| E07-REQ-05 | IF 已登记版本内容摘要变化 | 维护入口 拒绝该变更并提示登记新版本。 | unittest / 7.1 |
| E07-REQ-06 | WHEN 决定生效 | 维护入口 生成新快照并以原子替换切换 `current.json`。 | unittest / 7.1 |
| E07-REQ-07 | WHEN 条目退役后的快照生效 | `local-kb query` 把该条目排除出默认候选。 | unittest / 7.1 |
| E07-REQ-08 | WHEN 条目退役后的快照生效 | `local-kb open` 返回原内容与退役标记。 | unittest / 7.1 |
| E07-REQ-09 | 首轮无发布 | 首轮正式目录 不含任何 `published` 决定记录。 | unittest / 7.1 |
| E07-REQ-17 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | unittest / 7.1 |

Verify: In a temporary kb root, retire one entry via decide and snapshot: default query no longer returns it, open returns ok with lifecycle retired; an illegal transition and an edited registered file are both rejected.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-admin-maintenance-publish/epic-admin-maintenance-publish.md, section Requirements
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
- context — docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
- context — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
