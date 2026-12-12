---
id: 2
type: story
title: "Maintainer packs verifies and registers the template deterministically"
parent: epic-gdscript-template-setup-guide
covers: [E02-REQ-10, E02-REQ-11, E02-REQ-12, E02-REQ-13, E02-REQ-14, E02-REQ-15, E02-REQ-16, E02-REQ-17, E02-REQ-18, E02-REQ-27]
okrs: [OKR-1, OKR-2, OKR-4]
invariants: [INV-3, INV-7, INV-11, INV-12, INV-15]
context:
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
after: [1, "1.1"]
refined: true
hitl: false
risk: high
---

# Maintainer packs verifies and registers the template deterministically

## Description

build-template packs src/ into a byte-reproducible ZIP with an embedded manifest, verify-template reruns the smoke in an isolated copy and writes a verification record, and the template is registered so open returns 0.1.1 ok and 0.1.0 unavailable before restoration. Needs the entry envelope, snapshot and admin scaffold from E01 story 1.

## Requirements

- **E02-REQ-10 — 确定性 ZIP:** WHEN 管理员两次运行 `build-template`，维护入口 shall 产出逐字节相同的 ZIP。
- **E02-REQ-11 — 内嵌清单:** 模板 ZIP shall 内嵌列出其余每个文件 SHA-256 的 `template-manifest.json`。
- **E02-REQ-12 — 漂移拒绝:** IF 源树重建的 ZIP 与已登记 ZIP 不一致，THEN 维护入口 shall 拒绝该版本。
- **E02-REQ-13 — 换行拒绝:** IF `src/` 文本文件含 CRLF、`..` 或软链接，THEN 维护入口 shall 拒绝构建。
- **E02-REQ-14 (UAC-01, OKR-2) — 模板重开:** WHEN 模板 0.1.1 已入快照，`local-kb open` shall 返回 `ok` 与 ZIP 相对路径及摘要。
- **E02-REQ-15 — 0.1.0 缺失:** WHEN 从补档前快照请求 `local04.godot.windows-gdscript@0.1.0`，`local-kb open` shall 返回 `unavailable`。
- **E02-REQ-16 — 隔离副本:** 维护入口 `verify-template` shall 只在 `logs/kb/verify/<run-id>/` 下的解压副本中导入、冒烟与变异。
- **E02-REQ-17 (OKR-4) — 验证记录:** WHEN `verify-template` 完成，维护入口 shall 写一条分记引擎版本、操作系统与 `run_mode` 的 `VR-*.json`。
- **E02-REQ-18 — 最小边界检查:** IF 模板源含 `res://` 与 `user://` 之外路径、`http://` 或 `OS.execute`，THEN 维护入口 shall 拒绝构建。
- **E02-REQ-27 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Invariants & Boundaries

- Binding invariants: `INV-3`（原件缺失可辨）；含 `INV-3a`（不回退快照）
- Binding invariants: `INV-7`（发布权）；含 `INV-7a`（合法转移）；含 `INV-7b`（版本不可变）
- Binding invariants: `INV-11`（出处固定）
- Binding invariants: `INV-12`（验证分记）
- Binding invariants: `INV-15`（宿主边界）
- Non-goal: 完整 INV-15 扫描与误报豁免（归 E07）；本 epic 只做模板自检的最小规则。
- Non-goal: 标准版（非 mono）编辑器与导出模板验证（OKR-4 Excellent，延后）。
- Non-goal: 真实目标游戏仓的合入与接线（归 ②）；本 epic 只用样例既有游戏。

## Verification

两次打包字节相同。变更源文件、伪造 ZIP 或引入 CRLF 均失败。记录真实编辑器、导出模板版本和运行方式。

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E02-REQ-10 | WHEN 管理员两次运行 `build-template` | 维护入口 产出逐字节相同的 ZIP。 | Godot + unittest / 2.2 |
| E02-REQ-11 | 内嵌清单 | 模板 ZIP 内嵌列出其余每个文件 SHA-256 的 `template-manifest.json`。 | Godot + unittest / 2.2 |
| E02-REQ-12 | IF 源树重建的 ZIP 与已登记 ZIP 不一致 | 维护入口 拒绝该版本。 | Godot + unittest / 2.2 |
| E02-REQ-13 | IF `src/` 文本文件含 CRLF、`..` 或软链接 | 维护入口 拒绝构建。 | Godot + unittest / 2.2 |
| E02-REQ-14 | WHEN 模板 0.1.1 已入快照 | `local-kb open` 返回 `ok` 与 ZIP 相对路径及摘要。 | Godot + unittest / 2.2 |
| E02-REQ-15 | WHEN 从补档前快照请求 `local04.godot.windows-gdscript@0.1.0` | `local-kb open` 返回 `unavailable`。 | Godot + unittest / 2.2 |
| E02-REQ-16 | 隔离副本 | 维护入口 `verify-template` 只在 `logs/kb/verify/<run-id>/` 下的解压副本中导入、冒烟与变异。 | Godot + unittest / 2.2 |
| E02-REQ-17 | WHEN `verify-template` 完成 | 维护入口 写一条分记引擎版本、操作系统与 `run_mode` 的 `VR-*.json`。 | Godot + unittest / 2.2 |
| E02-REQ-18 | IF 模板源含 `res://` 与 `user://` 之外路径、`http://` 或 `OS.execute` | 维护入口 拒绝构建。 | Godot + unittest / 2.2 |
| E02-REQ-27 | 验收证据 | 本 epic 负责的每个 UAC 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。 | Godot + unittest / 2.2 |

Verify: Two build-template runs give identical ZIP bytes; verify-template writes a VR record naming 4.5.1 mono, windows and headless; local-kb open returns ok for 0.1.1 and unavailable for 0.1.0 before restoration.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-gdscript-template-setup-guide/epic-gdscript-template-setup-guide.md, section Requirements
- context — docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
- context — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
- context — docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md

## Notes

- Decision: 2026-12-12 按父 Epic 的职责划分验收，项目接线、签认与升级决定保留在消费方。

- Decision: 2026-12-12 按 ADR-0036 保存 0.1.1 原始 ZIP，源树与原件对应，确定性 ZIP 独立生成。0.1.0 登记预期摘要，补档归 Story 7.2。
