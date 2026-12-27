---
id: 1
type: story
title: "Frozen pairs"
parent: epic-assessment-integrity
covers: [E15-REQ-01, E15-REQ-02, E15-REQ-03]
okrs: [OKR-1, OKR-3]
invariants: [INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0053-mechanic-inference.md, docs/adr/ADR-0056-mechanic-semantic.md, docs/adr/ADR-0057-mechanic-hybrid.md, docs/adr/ADR-0065-mechanic-evidence.md]
after: ['9.3', '14.3']
refined: true
hitl: false
risk: high
---

# Frozen pairs

## Description

保持 100 份机制回放、来源留出与 Local 01 业务评测各自的独立分母。

## Requirements

- **E15-REQ-01 — 冻结输入:** WHEN 重算固定 100 稿和跨来源测试，复验者 shall 核实相同原文、分组、目录、限制和版本，报告逐稿差异。
- **E15-REQ-02 — 无可靠标签:** IF 某一维没有可判定标签，THEN 复验者 shall 核实其他维度独立计分，不把未知算命中或失败。
- **E15-REQ-03 (OKR-1) — 同稿口径:** WHEN 核对 T08 与机制评测，复验者 shall 核实不把 Local 01 输入总数当有效配对数，历史样本不重复计作未见来源。

## Invariants & Boundaries

- Binding invariants: INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-11 — 出处固定、INV-17 — 模式隔离、INV-19 — 建议与决定、INV-20 — 独立运行。
- Must not change: 历史回放不得重新宣称盲测。AI 预标不能代替人工金标或跨仓签认。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E15-REQ-01 | 重算固定 100 稿和跨来源测试 | 评测器核对输入及标注身份 | 相同原文、分组、目录、限制和版本，报告逐稿差异 |
| E15-REQ-02 | 某一维没有可判定标签 | 计分器从该维分母排除该稿 | 其他维度独立计分，不把未知算命中或失败 |
| E15-REQ-03 | 核对 T08 与机制评测 | 报告分列整稿、片段以及未通过核验的数量 | 不把 Local 01 输入总数当有效配对数，历史样本不重复计作未见来源 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_reader_assessment.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_inference.py`。

按 R02-02 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-assessment-integrity/epic-assessment-integrity.md
- architecture — docs/adr/ADR-0053-mechanic-inference.md
- architecture — docs/adr/ADR-0056-mechanic-semantic.md
- architecture — docs/adr/ADR-0057-mechanic-hybrid.md
- architecture — docs/adr/ADR-0065-mechanic-evidence.md

## Notes

- Risk: 分列 100 稿 GDD 隔离回归、机制同稿对照及 T08 的身份、分母和回执。按稿核可用性、辅助、八维、空间适配、缺口冲突及增损。检查预测进程实际可读范围，不只看标准输入。若能读创作包、答案、开发仓或旧缓存，或回执与隔离不可证，须停止本次评测，禁止换包。 UAC-04、UAC-05 仅作旁证，正式归属见 PRD。
