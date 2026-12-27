---
id: 2
type: story
title: "Exclude a2z"
parent: epic-gdd-postcheck
covers: [E08-REQ-05, E08-REQ-06, E08-REQ-07, E08-REQ-08]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0039-local-gdd-isolated-views.md]
after: []
refined: true
hitl: false
risk: high
---

# Exclude a2z

## Description

把五源创作资料与四源评测资料分开，允许独立复核污染范围。

## Requirements

- **E08-REQ-05 — 清点:** WHEN 按固定修订清点五源，复验者 shall 核实对照冻结清单和出处，不把压缩包数当任务数。
- **E08-REQ-06 — 派生污染:** IF 直接或传递来源包含 A2Z，THEN 复验者 shall 核实核对排除整源、重复、传递和混合关系后才建索引、打分、排序和截断。
- **E08-REQ-07 — 无法证明:** IF 过滤依据缺失或错误，THEN 复验者 shall 核实拒绝错误过滤摘要，不能改查作者包。
- **E08-REQ-08 (OKR-1) — 核验模式:** WHEN 比较两个交付视图，复验者 shall 核实创作仍含五源，隔离结果只含四源。

## Invariants & Boundaries

- Binding invariants: INV-1 — 查询只读、INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-11 — 出处固定、INV-17 — 模式隔离、INV-19 — 建议与决定、INV-20 — 独立运行。
- Must not change: 首轮提取、改稿和 H1 签认归 Local 01。T08 同稿与 T09 业务接收分开记录。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E08-REQ-05 | 按固定修订清点五源 | 维护端按来源记录原始分母、排除与保留理由 | 对照冻结清单和出处，不把压缩包数当任务数 |
| E08-REQ-06 | 直接或传递来源包含 A2Z | 隔离构建在生成评测视图、索引和打分前排除污染项 | 核对排除整源、重复、传递和混合关系后才建索引、打分、排序和截断 |
| E08-REQ-07 | 过滤依据缺失或错误 | 读取器停止隔离评测 | 拒绝错误过滤摘要，不能改查作者包 |
| E08-REQ-08 | 比较两个交付视图 | 校验器分别检查快照和过滤摘要 | 创作仍含五源，隔离结果只含四源 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_gdd_views.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_offline_releases.py`。

按 UAC-04 R02-02 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-gdd-postcheck/epic-gdd-postcheck.md
- architecture — docs/adr/ADR-0039-local-gdd-isolated-views.md

## Notes

- Risk: 在无开发缓存、无运行日志的独立副本执行 `python -B kb/releases/verify.py gdd-v1 both`。以 A2Z100 隔离清单重查直接、传递、混合关联和过滤后建索引与排序，不以旧版过滤清单替代。
