---
id: 3
type: story
title: "Local 01 and Local 02 verify the contract against one shared fixture"
parent: epic-catalog-core-readonly-query
covers: [E01-REQ-14, E01-REQ-19, E01-REQ-21, E01-REQ-22, E01-REQ-28]
okrs: [OKR-1, OKR-3]
invariants: [INV-4, INV-16]
context:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
after: [2]
refined: true
hitl: false
risk: medium
---

# Local 01 and Local 02 verify the contract against one shared fixture

## Description

The contract-l01 fixture gives every result status a reproducible input and expected output, and the cmd shell returns the same bytes and exit code as the Python entry. Sibling repos consume it through stdout JSON only.

## Requirements

- **E01-REQ-14 (OKR-3) — 逐字节确定:** `local-kb` shall 对同一快照同一输入在 100 次重复运行中输出逐字节相同的结果。
- **E01-REQ-19 — 退出码:** `local-kb` shall 按 0 正常结果、2 非法请求、3 无目录或快照缺失、4 条目不可得映射退出码。
- **E01-REQ-21 (UAC-04) — ①契约夹具:** `kb/fixtures/contract-l01` shall 为结果枚举每个状态各提供至少一组输入与期望输出。
- **E01-REQ-22 — 薄壳一致:** WHEN 同一输入分别经 `local_kb.py` 与 `local-kb.cmd` 调用，`local-kb` shall 返回相同 stdout 与退出码。
- **E01-REQ-28 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-4`（结果确定）
- Binding invariants: `INV-16`（夹具隔离）
- Non-goal: `decide`、`restore-archive`、`export-readonly` 与完整 INV-15 扫描（归 E07）；`build-template`、`verify-template`（归 E02）。
- Non-goal: 各种类的 `details` 字段设计（归 E03-E06 首个故事）；本 epic 只固定通用信封与 `facets` 机制。
- Non-goal: `recipe-l02`、`h2-l02` 夹具内容（归 E04、E05）；本 epic 只定夹具根约定与隔离校验。

## Verification

同一批输入覆盖十态、中文、非法 JSON、非法快照、目录损坏、外置日志、两种入口的退出码和 UTF-8 原始字节。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E01-REQ-14 | 逐字节确定 | `local-kb` 对同一快照同一输入在 100 次重复运行中输出逐字节相同的结果。 | unittest / 1.3 |
| E01-REQ-19 | 退出码 | `local-kb` 按 0 正常结果、2 非法请求、3 无目录或快照缺失、4 条目不可得映射退出码。 | unittest / 1.3 |
| E01-REQ-21 | ①契约夹具 | `kb/fixtures/contract-l01` 为结果枚举每个状态各提供至少一组输入与期望输出。 | unittest / 1.3 |
| E01-REQ-22 | WHEN 同一输入分别经 `local_kb.py` 与 `local-kb.cmd` 调用 | `local-kb` 返回相同 stdout 与退出码。 | unittest / 1.3 |
| E01-REQ-28 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | unittest / 1.3 |

Verify: A table-driven test runs every contract-l01 case through local_kb.py and local-kb.cmd and compares stdout bytes and exit codes with the stored expectations.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-catalog-core-readonly-query/epic-catalog-core-readonly-query.md, section Requirements
- context — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
- context — docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。
