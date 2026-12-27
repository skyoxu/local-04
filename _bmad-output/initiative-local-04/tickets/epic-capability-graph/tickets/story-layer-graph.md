---
id: 1
type: story
title: "Layer graph"
parent: epic-capability-graph
covers: [E09-REQ-01, E09-REQ-02, E09-REQ-03, E09-REQ-04]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0040-capability-views.md, docs/adr/ADR-0041-granularity-and-scope.md, docs/adr/ADR-0042-material-review.md]
after: ['8.2']
refined: true
hitl: false
risk: high
---

# Layer graph

## Description

按 L0 到 L3 解释预设、能力、机制与规则之间的多对多关系。

## Requirements

- **E09-REQ-01 — 定义拆分:** WHEN 同一容器内存在不同触发或拒绝条件，复验者 shall 核实反查定义、实例和原文位置，原键可找回。
- **E09-REQ-02 — 范围覆盖:** WHEN 局部作用域与全局默认值重叠，复验者 shall 核实缺失作用域不默许替换，冲突留待决定。
- **E09-REQ-03 — 失效关系:** IF 目标定义或证据版本不匹配，THEN 复验者 shall 核实断链、重复键与旧版本替代均不可通过。
- **E09-REQ-04 (OKR-1) — 复审范围:** WHEN 复核 v2.2 物料，复验者 shall 核实按 v22/README.md 的固定口径核对。引用并集 8054/9969，有关联图 1388/1401。排除无依据继承，按图去重。

## Invariants & Boundaries

- Binding invariants: INV-1 — 查询只读、INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-11 — 出处固定、INV-17 — 模式隔离、INV-19 — 建议与决定、INV-20 — 独立运行。
- Must not change: 目录内六个样例独立保留。反例以外的七类统一字段暂缓，不按条数评价设计。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E09-REQ-01 | 同一容器内存在不同触发或拒绝条件 | 分层视图按行为证据区分独立定义和实例 | 反查定义、实例和原文位置，原键可找回 |
| E09-REQ-02 | 局部作用域与全局默认值重叠 | 范围读取器保留明确选择的依据 | 缺失作用域不默许替换，冲突留待决定 |
| E09-REQ-03 | 目标定义或证据版本不匹配 | 核验器拒绝引用 | 断链、重复键与旧版本替代均不可通过 |
| E09-REQ-04 | 复核 v2.2 物料 | 复审台账保留 424 个原键的核对结论，逐模式核直接证据、有效继承和去重并集 | 按 v22/README.md 的固定口径核对。引用并集 8054/9969，有关联图 1388/1401。排除无依据继承，按图去重 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_capability_v2.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_capability_v21.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_capability_v22.py`。

按 UAC-04 R02-02 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-capability-graph/epic-capability-graph.md
- architecture — docs/adr/ADR-0040-capability-views.md
- architecture — docs/adr/ADR-0041-granularity-and-scope.md
- architecture — docs/adr/ADR-0042-material-review.md

## Notes

- Risk: 同一行为关联多个作用域时，按固定版追到实际来源。错版、重复关系、超过深度或跨模式关系必须显式报告，不因其他边可用而静默跳过。
