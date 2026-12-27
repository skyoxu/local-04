---
id: 2
type: story
title: "Profile links"
parent: epic-guide-profiles
covers: [E12-REQ-05, E12-REQ-06, E12-REQ-07, E12-REQ-08]
okrs: [OKR-1, OKR-2]
invariants: [INV-2, INV-4, INV-10, INV-11, INV-13, INV-17, INV-19]
context: [docs/adr/ADR-0048-mechanic-candidates.md, docs/adr/ADR-0049-mechanic-revision.md, docs/adr/ADR-0051-guide-expansion.md, docs/adr/ADR-0052-mechanics-depth.md, kb/mechanics/v4/manifest.json]
after: [1, '5.2', '9.3']
refined: true
hitl: false
risk: medium
---

# Profile links

## Description

从章节依据查到引擎候选及能力关联，旧包按请求重开。

## Requirements

- **E12-REQ-05 — 八维声明:** WHEN 核对骨架及轻预设，复验者 shall 核实逐维检查取值约束、作用域与拒绝条件，重生不冒充复位。
- **E12-REQ-06 — 可追溯:** WHEN 给定指南或骨架的固定引用，复验者 shall 核实指南与预设不能占主项，资料关联不成为执行依赖。
- **E12-REQ-07 — 拒绝漂移:** IF 关联断裂、摘要变化或版本错误，THEN 复验者 shall 核实不使用新包替换历史值，保留主目录的发布状态。
- **E12-REQ-08 (OKR-1) — 分母:** WHEN 验证 v4 候选包，复验者 shall 核实39 骨架加 6 预设构成 45 份参数，核 114 条关联和 16 组合，不与检索变体累加。

## Invariants & Boundaries

- Binding invariants: INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-11 — 出处固定、INV-13 — 无模型决定、INV-19 — 建议与决定、INV-17 — 模式隔离。
- Must not change: 中英文词表用于检索，不做界面国际化。不得用类型标签代替实现结论。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E12-REQ-05 | 核对骨架及轻预设 | 校验器检查空间、时间、输入、运动与物理、镜头、集成、循环与资源规则 | 逐维检查取值约束、作用域与拒绝条件，重生不冒充复位 |
| E12-REQ-06 | 给定指南或骨架的固定引用 | 候选入口双向定位对应章节和角色资格 | 指南与预设不能占主项，资料关联不成为执行依赖 |
| E12-REQ-07 | 关联断裂、摘要变化或版本错误 | 校验器停止该版本读取 | 不使用新包替换历史值，保留主目录的发布状态 |
| E12-REQ-08 | 验证 v4 候选包 | 核验输出分别报告资料类型 | 39 骨架加 6 预设构成 45 份参数，核 114 条关联和 16 组合，不与检索变体累加 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_mechanic_candidates.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_mechanic_revision.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_guide_expansion.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_depth.py`。

按 UAC-05 UAC-18 R02-03 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-guide-profiles/epic-guide-profiles.md
- architecture — docs/adr/ADR-0048-mechanic-candidates.md
- architecture — docs/adr/ADR-0049-mechanic-revision.md
- architecture — docs/adr/ADR-0051-guide-expansion.md
- architecture — docs/adr/ADR-0052-mechanics-depth.md
- architecture — kb/mechanics/v4/manifest.json

## Notes

- Risk: 分别核 unknown、not_applicable、0 及直接、条件、推导依据。条件未满足或无项目证据不得建议。创作图可反查，隔离包不得混入受排除来源的 L1、L2 或派生关系。
