---
id: 2
type: story
title: "Query behavior"
parent: epic-capability-graph
covers: [E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0043-query-evidence.md, docs/adr/ADR-0044-bounded-evidence.md, docs/adr/ADR-0045-definition-contrast.md]
after: [1]
refined: true
hitl: false
risk: high
---

# Query behavior

## Description

按中英文动作和适用条件查证机制，保留弱相关与未知的区别。

## Requirements

- **E09-REQ-05 — 作品消歧:** WHEN 仅给出作品名，复验者 shall 核实显式查作品保留来源，标题不证明规则等价。
- **E09-REQ-06 — 局部证据:** WHEN 相邻两行有相同对象和明确承接，复验者 shall 核实检查单位与生命周期，弱相关只展示证据。
- **E09-REQ-07 — 终止关联:** IF 换主语、否定、例外、空行或范围改变，THEN 复验者 shall 核实不以另一对象的周期补足持续效果。
- **E09-REQ-08 (OKR-1) — 区分反例:** IF 定义缺少可选反例，THEN 复验者 shall 核实有记录才区分行为不同、证据不足、可共存，构造例有标记。

## Invariants & Boundaries

- Binding invariants: INV-1 — 查询只读、INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-11 — 出处固定、INV-17 — 模式隔离、INV-19 — 建议与决定、INV-20 — 独立运行。
- Must not change: 目录内六个样例独立保留。反例以外的七类统一字段暂缓，不按条数评价设计。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E09-REQ-05 | 仅给出作品名 | 查询入口把作品反查与机制命中分开 | 显式查作品保留来源，标题不证明规则等价 |
| E09-REQ-06 | 相邻两行有相同对象和明确承接 | 行为读取器关联可追溯的动作、频率与效果 | 检查单位与生命周期，弱相关只展示证据 |
| E09-REQ-07 | 换主语、否定、例外、空行或范围改变 | 读取器停止跨行合并 | 不以另一对象的周期补足持续效果 |
| E09-REQ-08 | 定义缺少可选反例 | 反例查询返回未知 | 有记录才区分行为不同、证据不足、可共存，构造例有标记 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_capability_v23.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_capability_v24.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_mechanism_quality.py`。

按 UAC-04 R02-02 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-capability-graph/epic-capability-graph.md
- architecture — docs/adr/ADR-0043-query-evidence.md
- architecture — docs/adr/ADR-0044-bounded-evidence.md
- architecture — docs/adr/ADR-0045-definition-contrast.md

## Notes

- Risk: 将输入动作、状态变化和条件分别交换，核同义、差异与信息不足。v2.6 只选配反例，其余七类模板字段维持暂缓。不得用相似度直接采纳。 UAC-18 仅作旁证，正式归属见 PRD。
