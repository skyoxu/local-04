---
id: 2
type: story
title: "Admin restores a missing archive once and exports a read-only kb copy"
parent: epic-admin-maintenance-publish
covers: [E07-REQ-10, E07-REQ-11, E07-REQ-12, E07-REQ-13, E07-REQ-17]
okrs: [OKR-1, OKR-3]
invariants: [INV-3, INV-7]
context:
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
after: [1, "1.3", "2.2"]
refined: true
hitl: false
risk: medium
---

# Admin restores a missing archive once and exports a read-only kb copy

## Description

restore-archive turns a missing version present exactly once and marks it unverified when no expected digest exists, and export-readonly writes a kb copy without fixtures, tests, decisions or the maintenance entry that answers every query byte-for-byte like the source.

## Requirements

- **E07-REQ-10 — 单次补档:** WHEN 管理员对 `archive_state: missing` 版本运行 `restore-archive`，维护入口 shall 只允许一次转为 `present`。
- **E07-REQ-11 — 原件无法比对:** IF 补档时没有 `expected_archive_sha256` 可比，THEN 补档决定 shall 标 `original_unverified: true`。
- **E07-REQ-12 — 只读副本:** WHEN 管理员运行 `export-readonly`，维护入口 shall 产出不含 `fixtures/`、`tests/`、`decisions/` 与 `local_kb_admin.py` 的 kb 副本。
- **E07-REQ-13 (OKR-3) — 副本同结果:** WHEN 在只读副本上运行 `local-kb`，结果 shall 与原 kb 根同输入逐字节一致。
- **E07-REQ-17 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-3`（原件缺失可辨）；含 `INV-3a`（不回退快照）
- Binding invariants: `INV-7`（发布权）；含 `INV-7a`（合法转移）；含 `INV-7b`（版本不可变）
- Non-goal: 决定记录的签名或作者身份校验（单一管理员，延后）。
- Non-goal: 项目交付触发发布；交付后反馈回灌。
- Non-goal: 读取流程（A-G）调用维护入口。

## Verification

摘要不符或切换失败不得消耗补档机会。正确补档后旧快照仍 unavailable。只读包与原根同请求字节一致。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E07-REQ-10 | WHEN 管理员对 `archive_state: missing` 版本运行 `restore-archive` | 维护入口 只允许一次转为 `present`。 | unittest / 7.2 |
| E07-REQ-11 | IF 补档时没有 `expected_archive_sha256` 可比 | 补档决定 标 `original_unverified: true`。 | unittest / 7.2 |
| E07-REQ-12 | WHEN 管理员运行 `export-readonly` | 维护入口 产出不含 `fixtures/`、`tests/`、`decisions/` 与 `local_kb_admin.py` 的 kb 副本。 | unittest / 7.2 |
| E07-REQ-13 | WHEN 在只读副本上运行 `local-kb` | 结果 与原 kb 根同输入逐字节一致。 | unittest / 7.2 |
| E07-REQ-17 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | unittest / 7.2 |

Verify: Restore template 0.1.0 in a temporary kb root once (second attempt rejected); export-readonly output lacks fixtures, tests, decisions and local_kb_admin.py, and the contract-l01 cases give identical bytes on both roots.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-admin-maintenance-publish/epic-admin-maintenance-publish.md, section Requirements
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
- context — docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
- context — docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。

- Decision: 按 ADR-0036 核验原件摘要并显式补档，旧快照保持不可用，新快照能重开，不发布。
