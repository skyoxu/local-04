---
id: 1
type: story
title: "Resource closure"
parent: epic-module-integration
covers: [E11-REQ-01, E11-REQ-02, E11-REQ-03, E11-REQ-04]
okrs: [OKR-1]
invariants: [INV-1, INV-2, INV-7, INV-12, INV-15, INV-18]
context: [docs/adr/ADR-0050-module-contract.md]
after: ['4.1', '4.3']
refined: true
hitl: false
risk: high
---

# Resource closure

## Description

在复制前验证模块内部资源图，区分真正的环与可共享的依赖。

## Requirements

- **E11-REQ-01 — 递归引用:** IF 脚本直接引用自身或经场景返回起点，THEN 复验者 shall 核实自环、场景回边和非根环均报资源环，未写入目录。
- **E11-REQ-02 — 共享资源:** WHEN 场景和脚本共同引用同一字体，复验者 shall 核实保留两条引用路径，复制清单只含一份字体。
- **E11-REQ-03 — 传递闭包:** IF 缺少字体或许可、路径越界、间接依赖缺档、目标冲突或新版本无独立契约，THEN 复验者 shall 核实拒绝 ../ 越界和借用旧契约，列出缺失的间接版本或冲突路径。
- **E11-REQ-04 (OKR-1) — 回归:** WHEN 重新核验两个既有模块，复验者 shall 核实确认 UI 计分与结果反馈投影仍通过，旧快照字段不变。

## Invariants & Boundaries

- Binding invariants: INV-1 — 查询只读、INV-2 — 精确版本、INV-7 — 发布权、INV-12 — 验证分记、INV-15 — 宿主边界、INV-18 — 宿主与状态。
- Must not change: 沿用两份候选与既有配方。项目 H4、批次与实际接收由 Local 02 负责。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E11-REQ-01 | 脚本直接引用自身或经场景返回起点 | 维护端在生成模块投影前拒绝资源环 | 自环、场景回边和非根环均报资源环，未写入目录 |
| E11-REQ-02 | 场景和脚本共同引用同一字体 | 投影提供唯一的资源复制项 | 保留两条引用路径，复制清单只含一份字体 |
| E11-REQ-03 | 缺少字体或许可、路径越界、间接依赖缺档、目标冲突或新版本无独立契约 | 维护端拒绝不完整或冲突的复制 | 拒绝 ../ 越界和借用旧契约，列出缺失的间接版本或冲突路径 |
| E11-REQ-04 | 重新核验两个既有模块 | 维护校验保留原件及历史快照身份 | 确认 UI 计分与结果反馈投影仍通过，旧快照字段不变 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_module_contract.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_score.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_feedback.py`。

按 UAC-06 UAC-10 R02-04 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-module-integration/epic-module-integration.md
- architecture — docs/adr/ADR-0050-module-contract.md

## Notes

- Risk: 共享字体不能误判为环。检查脚本自引、场景回边、非根环和跨条目缺档。核对当前投影、旧快照与原件不变。
