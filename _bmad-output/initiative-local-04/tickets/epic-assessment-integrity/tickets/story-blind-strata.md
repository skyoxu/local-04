---
id: 2
type: story
title: "Blind strata"
parent: epic-assessment-integrity
covers: [E15-REQ-04, E15-REQ-05, E15-REQ-06]
okrs: [OKR-1, OKR-3]
invariants: [INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0064-mechanic-scope.md, docs/adr/ADR-0065-mechanic-evidence.md, assessments/mechanic-coverage/evidence-reader.json]
after: [1]
refined: true
hitl: false
risk: high
---

# Blind strata

## Description

以固定程序、许可来源和封存标签复核 1.6.3，不发布原稿。

## Requirements

- **E15-REQ-04 — 隔离:** WHEN 首次计分前确定样本，复验者 shall 核实分层组排除自然组及既往项目，分开记录中英文和未定项。
- **E15-REQ-05 — 污染:** IF 正文重复、标签或程序身份偏移，THEN 复验者 shall 核实保留错误尝试和旧结果，不覆盖原回执。
- **E15-REQ-06 (OKR-3) — 测量:** WHEN 重放已封存的 24 份自然样本和 12 份分层材料，复验者 shall 核实区分任一可接受主项与指定机制，重放不算新盲测，不合并重叠口径。

## Invariants & Boundaries

- Binding invariants: INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-11 — 出处固定、INV-17 — 模式隔离、INV-19 — 建议与决定、INV-20 — 独立运行。
- Must not change: 历史回放不得重新宣称盲测。AI 预标不能代替人工金标或跨仓签认。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E15-REQ-04 | 首次计分前确定样本 | 评测记录保留来源修订、许可、正文摘要及预标身份 | 分层组排除自然组及既往项目，分开记录中英文和未定项 |
| E15-REQ-05 | 正文重复、标签或程序身份偏移 | 复验工具拒绝不相符的批次 | 保留错误尝试和旧结果，不覆盖原回执 |
| E15-REQ-06 | 重放已封存的 24 份自然样本和 12 份分层材料 | 报告分别记录首位、前三和损失 | 区分任一可接受主项与指定机制，重放不算新盲测，不合并重叠口径 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_reader_assessment.py`。

按 R02-02 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-assessment-integrity/epic-assessment-integrity.md
- architecture — docs/adr/ADR-0064-mechanic-scope.md
- architecture — docs/adr/ADR-0065-mechanic-evidence.md
- architecture — assessments/mechanic-coverage/evidence-reader.json

## Notes

- Risk: 按 assessments/mechanic-coverage/evidence.md 核 1.6.3 的 history、fresh 与 fresh --strata 回执及封存摘要，24 份自然组与 12 份分层组分别去重、计分、报分母。资料缺失、身份漂移或分组重叠均不可计通过。历史回放不算新盲测。 UAC-04、UAC-05 仅作旁证，正式归属见 PRD。
