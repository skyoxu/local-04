---
id: 1
type: story
title: "Compose plan"
parent: epic-mechanic-composition
covers: [E13-REQ-01, E13-REQ-02, E13-REQ-03]
okrs: [OKR-1, OKR-3]
invariants: [INV-2, INV-4, INV-10, INV-13, INV-18, INV-19]
context: [docs/adr/ADR-0052-mechanics-depth.md, kb/mechanics/depth.md]
after: ['12.2']
refined: true
hitl: false
risk: high
---

# Compose plan

## Description

按固定成员和接口选择组合，检查初始化、复位和拆卸责任。

## Requirements

- **E13-REQ-01 — 成员选择:** WHEN 重开 arena_run@0.1.0，复验者 shall 核实单删可选项撤接线与生命周期。缺必选或混删拒绝整个计划，无计划输出。核正反查一致。
- **E13-REQ-02 — 所有者冲突:** IF 宿主、状态写入、复位或事件签名不相容，THEN 复验者 shall 核实不得用覆盖次序隐藏冲突，不分配项目采纳结论。
- **E13-REQ-03 (OKR-1) — 宿主责任:** WHEN 检查有效组合的接线，复验者 shall 核实对照初始化与逆序拆卸，确认所有 16 套例子都有固定依据。

## Invariants & Boundaries

- Binding invariants: INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-13 — 无模型决定、INV-18 — 宿主与状态、INV-19 — 建议与决定。
- Must not change: 仅出草稿，不写项目、不改变已签体验，不解锁 H2。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E13-REQ-01 | 重开 arena_run@0.1.0 | 组合入口给出必要成员、可选叶节点与固定依赖 | 单删可选项撤接线与生命周期。缺必选或混删拒绝整个计划，无计划输出。核正反查一致 |
| E13-REQ-02 | 宿主、状态写入、复位或事件签名不相容 | 组合器拒绝冲突方案 | 不得用覆盖次序隐藏冲突，不分配项目采纳结论 |
| E13-REQ-03 | 检查有效组合的接线 | 核验输出注明输入与时钟所有者 | 对照初始化与逆序拆卸，确认所有 16 套例子都有固定依据 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_depth.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_mechanic_revision.py`。

按 UAC-05 UAC-18 R02-03 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-mechanic-composition/epic-mechanic-composition.md
- architecture — docs/adr/ADR-0052-mechanics-depth.md
- architecture — kb/mechanics/depth.md

## Notes

- Risk: 仅省略可选叶节点应移除相关接线与生命周期。缺必选或必选与可选混删均须整体拒绝且不输出计划。不得把可选叶节点的输入带入宿主。
