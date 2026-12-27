---
id: 2
type: story
title: "Passage chains"
parent: epic-document-behavior
covers: [E14-REQ-04, E14-REQ-05, E14-REQ-06, E14-REQ-07]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-13, INV-19]
context: [docs/adr/ADR-0059-mechanic-document.md, docs/adr/ADR-0060-mechanic-precision.md, docs/adr/ADR-0061-mechanic-context.md, docs/adr/ADR-0062-mechanic-chains.md]
after: [1]
refined: true
hitl: false
risk: high
---

# Passage chains

## Description

从正文、表格和流程保留动作、对象、条件、结果及其坐标。

## Requirements

- **E14-REQ-04 — 整稿:** WHEN 关键操作位于长文后段或同节相邻行，复验者 shall 核实校验中文偏移、表格、箭头、数字范围和主循环权重。
- **E14-REQ-05 — 技术语境:** IF 仅有路径、标识符或代码，THEN 复验者 shall 核实纯技术输入零命中，不跨无关章节补证。
- **E14-REQ-06 — 链路断点:** IF 遇到否定、话题切换或不满足动作条件，THEN 复验者 shall 核实共享名词不足以证明行为，设备缺口仍优先。
- **E14-REQ-07 (OKR-1) — 历史反例:** WHEN 重放 GLB 与五份历史漏检，复验者 shall 核实分别检查 1.5.1 精度、1.5.2 恢复和 1.5.3 至 1.6.0 的结果。

## Invariants & Boundaries

- Binding invariants: INV-1 — 查询只读、INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-13 — 无模型决定、INV-19 — 建议与决定。
- Must not change: 实测改进与产品约束分别呈现。暂缓 Embedding，禁止从评测答案反推候选。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E14-REQ-04 | 关键操作位于长文后段或同节相邻行 | 读取器保留可回查的全文证据位置 | 校验中文偏移、表格、箭头、数字范围和主循环权重 |
| E14-REQ-05 | 仅有路径、标识符或代码 | 读取器排除技术文本造成的玩法命中 | 纯技术输入零命中，不跨无关章节补证 |
| E14-REQ-05 正例 | 同句另有独立自然操作，且无阻断、有空位 | 允许仅按自然操作补入 | 核原文坐标和依据 |
| E14-REQ-06 | 遇到否定、话题切换或不满足动作条件 | 证据组合停止延伸 | 共享名词不足以证明行为，设备缺口仍优先 |
| E14-REQ-07 | 重放 GLB 与五份历史漏检 | 对照报告保留每稿得失和未解决项 | 分别检查 1.5.1 精度、1.5.2 恢复和 1.5.3 至 1.6.0 的结果 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_document.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_precision.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_technical_context.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_gameplay_layout.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_behavior_chains.py`。

按 UAC-05 UAC-18 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-document-behavior/epic-document-behavior.md
- architecture — docs/adr/ADR-0059-mechanic-document.md
- architecture — docs/adr/ADR-0060-mechanic-precision.md
- architecture — docs/adr/ADR-0061-mechanic-context.md
- architecture — docs/adr/ADR-0062-mechanic-chains.md

## Notes

- Risk: 纯代码或路径不命中。另设同句有独立自然语言操作证据的样本，仅在无阻断且有空位时允许补入，并保留坐标。用 assessments/mechanic-coverage/chains_replay.py 与 chains-regression.json 逐稿核 GLB 三份全文、两个单项和另五份固定漏检，附各组得失。 UAC-04 仅作旁证，正式归属见 PRD。
