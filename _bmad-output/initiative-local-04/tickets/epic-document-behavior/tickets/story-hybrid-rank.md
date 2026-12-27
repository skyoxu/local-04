---
id: 1
type: story
title: "Hybrid rank"
parent: epic-document-behavior
covers: [E14-REQ-01, E14-REQ-02, E14-REQ-03]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-13, INV-19]
context: [docs/adr/ADR-0056-mechanic-semantic.md, docs/adr/ADR-0057-mechanic-hybrid.md, docs/adr/ADR-0058-mechanic-review.md]
after: ['13.2']
refined: true
hitl: false
risk: high
---

# Hybrid rank

## Description

按中英文行为线索补充候选，展开时保留诊断和真实来源。

## Requirements

- **E14-REQ-01 — 混合检索:** WHEN 中英文同一行为分别查询，复验者 shall 核实复核精确命中、跨句行为与原始顺序。
- **E14-REQ-02 — 非玩法:** IF 仅有美术描述或重复名词，THEN 复验者 shall 核实重复词不冒充独立动作，否定和无关段落不补证。
- **E14-REQ-03 (OKR-3) — 分层复核:** WHEN 同一稿件以固定模式重复检索，复验者 shall 核实候选与坐标可重现，展开不改原始请求。

## Invariants & Boundaries

- Binding invariants: INV-1 — 查询只读、INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-13 — 无模型决定、INV-19 — 建议与决定。
- Must not change: 实测改进与产品约束分别呈现。暂缓 Embedding，禁止从评测答案反推候选。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E14-REQ-01 | 中英文同一行为分别查询 | 读取器保留确定性依据及补充证据位置 | 复核精确命中、跨句行为与原始顺序 |
| E14-REQ-02 | 仅有美术描述或重复名词 | 复核器抑制无行为依据的主项 | 重复词不冒充独立动作，否定和无关段落不补证 |
| E14-REQ-03 | 同一稿件以固定模式重复检索 | 回放程序分列原始与展开视图 | 候选与坐标可重现，展开不改原始请求 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_semantic.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_hybrid.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_mechanic_review.py`。

按 UAC-05 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-document-behavior/epic-document-behavior.md
- architecture — docs/adr/ADR-0056-mechanic-semantic.md
- architecture — docs/adr/ADR-0057-mechanic-hybrid.md
- architecture — docs/adr/ADR-0058-mechanic-review.md

## Notes

- Risk: 同一句保留字面依据和行为依据各自的原文位置。纯美术段、重复名词、否定行为不能因混合排序挤掉确定性候选。区分原始视图和展开视图。 UAC-04 仅作旁证，正式归属见 PRD。
