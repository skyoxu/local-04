---
id: 1
type: story
title: "Bilingual guides"
parent: epic-guide-profiles
covers: [E12-REQ-01, E12-REQ-02, E12-REQ-03, E12-REQ-04]
okrs: [OKR-1, OKR-2]
invariants: [INV-2, INV-4, INV-10, INV-11, INV-13, INV-19]
context: [docs/adr/ADR-0051-guide-expansion.md]
after: ['5.1']
refined: true
hitl: false
risk: medium
---

# Bilingual guides

## Description

开发者按名称、别称或 Steam 主类型找出资料与设计分歧。

## Requirements

- **E12-REQ-01 — 术语:** WHEN 按中英文主类型或登记别名查询，复验者 shall 核实策略与 Strategy 对照，查询不修改 24 份原始资料。
- **E12-REQ-02 — 分页:** WHEN 省略条数限制查询 44 份指南，复验者 shall 核实显式 limit=50 可检查完整集合，不承诺 Steam 全部标签。
- **E12-REQ-03 — 筛选:** IF 已选范围无匹配，THEN 复验者 shall 核实无扩大后的默认候选，空可见范围不泄露计数。
- **E12-REQ-04 (OKR-2) — 统计口径:** WHEN 按主目录版本复核指南，复验者 shall 核实当前快照可按独立 ID 核对 44 份，历史快照维持原值。

## Invariants & Boundaries

- Binding invariants: INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-11 — 出处固定、INV-13 — 无模型决定、INV-19 — 建议与决定。
- Must not change: 中英文词表用于检索，不做界面国际化。不得用类型标签代替实现结论。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E12-REQ-01 | 按中英文主类型或登记别名查询 | 目录返回命中指南及实际筛选范围 | 策略与 Strategy 对照，查询不修改 24 份原始资料 |
| E12-REQ-02 | 省略条数限制查询 44 份指南 | 入口返回前 20 条并标明截断 | 显式 limit=50 可检查完整集合，不承诺 Steam 全部标签 |
| E12-REQ-03 | 已选范围无匹配 | 目录返回空结果及范围 | 无扩大后的默认候选，空可见范围不泄露计数 |
| E12-REQ-04 | 按主目录版本复核指南 | 对账表区分原始 24 份与后补 20 份 | 当前快照可按独立 ID 核对 44 份，历史快照维持原值 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_guide_expansion.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_type_guides.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_query.py`。

按 UAC-05 R02-03 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-guide-profiles/epic-guide-profiles.md
- architecture — docs/adr/ADR-0051-guide-expansion.md

## Notes

- Risk: 按实际检索范围核同名别名与一词多类。无候选保留原词，不因双语检索启用界面本地化。只报已登记映射，不宣称覆盖全部 Steam 标签。 UAC-04 仅作旁证，正式归属见 PRD。
