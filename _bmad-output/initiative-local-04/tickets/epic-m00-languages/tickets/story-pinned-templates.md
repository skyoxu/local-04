---
id: 1
type: story
title: "Pinned templates"
parent: epic-m00-languages
covers: [E10-REQ-01, E10-REQ-02, E10-REQ-03, E10-REQ-04]
okrs: [OKR-1, OKR-4]
invariants: [INV-1, INV-2, INV-7, INV-10, INV-12, INV-15, INV-20]
context: [docs/adr/ADR-0046-managed-windows-template.md, docs/adr/ADR-0047-m00-publication-and-extensions.md, docs/workflows/local-02-m00.json]
after: ['2.2', '2.3', '2.4', '7.2']
refined: true
hitl: false
risk: high
---

# Pinned templates

## Description

从各自历史快照和已发布快照重开指引、原件及发行件。

## Requirements

- **E10-REQ-01 — 三项发布:** WHEN 打开发布快照 kbs-f328bb9082a962b0，复验者 shall 核实旧快照仍为候选，GDScript 0.1.1 与 C# 0.1.0 不串用。
- **E10-REQ-02 — 平台差异:** WHEN 校验 C# 发行件，复验者 shall 核实单 PCK 不足，核对编译、启动、日志与实际产物。
- **E10-REQ-03 — 原件保护:** IF ZIP 与内部路径或摘要不符，THEN 复验者 shall 核实不能把构建缓存、重名或替换的原件当有效模板。
- **E10-REQ-04 (OKR-4) — 平台回执:** WHEN 核查 Windows 交付，复验者 shall 核实计数 1/1/2 与变异、同级工程、仅补预设各核其宿主，不用模拟代替实机。

## Invariants & Boundaries

- Binding invariants: INV-1 — 查询只读、INV-2 — 精确版本、INV-7 — 发布权、INV-10 — 离线可用、INV-12 — 验证分记、INV-15 — 宿主边界、INV-20 — 独立运行。
- Must not change: Local 02 负责写项目和签认。固定模板和当前配套分开验证，不扩展模块语言。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E10-REQ-01 | 打开发布快照 kbs-f328bb9082a962b0 | 目录仅将指引与两种模板列为已发布 | 旧快照仍为候选，GDScript 0.1.1 与 C# 0.1.0 不串用 |
| E10-REQ-02 | 校验 C# 发行件 | 维护者核对 .NET 4.5.1、net8.0 和完整发行目录 | 单 PCK 不足，核对编译、启动、日志与实际产物 |
| E10-REQ-03 | ZIP 与内部路径或摘要不符 | 维护校验器拒绝该发行件 | 不能把构建缓存、重名或替换的原件当有效模板 |
| E10-REQ-04 | 核查 Windows 交付 | 验证记录分列两种语言的实际运行证据 | 计数 1/1/2 与变异、同级工程、仅补预设各核其宿主，不用模拟代替实机 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_managed_template.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_m00_release.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_exports.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_template_source.py`。

按 UAC-01 UAC-02 UAC-03 UAC-14a UAC-14b UAC-15 R02-05 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-m00-languages/epic-m00-languages.md
- architecture — docs/adr/ADR-0046-managed-windows-template.md
- architecture — docs/adr/ADR-0047-m00-publication-and-extensions.md
- architecture — docs/workflows/local-02-m00.json

## Notes

- Risk: 增加 test_publication_gate.py、test_setup_guide.py、test_template_pack.py。核缺省指针不符会拒绝，空目录解包，C# 进程退出 0 但编译失败也判失败。GDScript 的 EXE 和 PCK 必须同次导出。按 docs/workflows/local-02-m00.md 分开检查固定提交、原快照和 export-readonly 副本。每种语言分别查源码、发行 ZIP 和外部配套版本，逐项记录摘要与恢复结果。再真实启动两语言宿主，受控接管保留 InputMap、原场景和宿主入口。模拟引擎结果只算覆盖失败分支。
