---
id: 3
type: story
title: "All delivered GDScript passes the full host-boundary scan"
parent: epic-admin-maintenance-publish
covers: [E07-REQ-14, E07-REQ-15, E07-REQ-16, E07-REQ-17]
okrs: [OKR-1]
invariants: [INV-15, INV-16]
context:
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
after: [2, "2.2"]
refined: true
hitl: false
risk: medium
---

# All delivered GDScript passes the full host-boundary scan

## Description

validate scans every .gd, .tscn, .tres, .cfg and project.godot under kb/entries and kb/fixtures against the full ADR-0035 rule list, fails with file and rule on any violation, and exempts only negative fixtures.

## Requirements

- **E07-REQ-14 — 完整边界扫描:** 维护入口 `validate` shall 按 ADR-0035 §2 清单扫描 `kb/entries/**` 与 `kb/fixtures/**`。
- **E07-REQ-15 — 违规报告:** IF 扫描发现违规，THEN `validate` shall 失败并列出文件与规则。
- **E07-REQ-16 — 负向夹具:** 维护入口 `validate` shall 只豁免 `kb/fixtures/<set>/negative/` 下的负向夹具。
- **E07-REQ-17 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-15`（宿主边界）
- Binding invariants: `INV-16`（夹具隔离）
- Non-goal: 决定记录的签名或作者身份校验（单一管理员，延后）。
- Non-goal: 项目交付触发发布；交付后反馈回灌。
- Non-goal: 读取流程（A-G）调用维护入口。

## Verification

每条禁用规则有独立负例。验证正式树和夹具树，只有指定的 negative 路径可豁免，根工程不得导入嵌套工程。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E07-REQ-14 | 完整边界扫描 | 维护入口 `validate` 按 ADR-0035 §2 清单扫描 `kb/entries/**` 与 `kb/fixtures/**`。 | unittest / 7.3 |
| E07-REQ-15 | IF 扫描发现违规 | `validate` 失败并列出文件与规则。 | unittest / 7.3 |
| E07-REQ-16 | 负向夹具 | 维护入口 `validate` 只豁免 `kb/fixtures/<set>/negative/` 下的负向夹具。 | unittest / 7.3 |
| E07-REQ-17 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | unittest / 7.3 |

Verify: validate passes on the formal tree; each rule has one negative fixture under kb/fixtures/<set>/negative/ that the same scan rejects when pointed at it, naming file and rule.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-admin-maintenance-publish/epic-admin-maintenance-publish.md, section Requirements
- context — docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
- context — docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
- context — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
