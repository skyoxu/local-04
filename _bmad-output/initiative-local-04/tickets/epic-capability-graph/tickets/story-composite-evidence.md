---
id: 5
type: story
title: "Composite evidence"
parent: epic-capability-graph
covers: [E09-REQ-01, E09-REQ-02, E09-REQ-03, E09-REQ-08]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0040-capability-views.md, docs/adr/ADR-0042-material-review.md, docs/adr/ADR-0045-definition-contrast.md]
after: [4]
refined: true
hitl: false
risk: high
---

# Composite evidence

## Description

从许可正文提取组合规则。依据 2026-12-28 用户批准的三批增量及 E09，承接 S4 的可重开关系与固定原件。供 S6 按同一快照继续验证。

## Requirements

- **E09-REQ-01 — 定义拆分:** WHEN 同一容器内存在不同触发或拒绝条件，分层视图 shall 按行为证据区分独立定义和实例。
- **E09-REQ-02 — 范围覆盖:** WHEN 局部作用域与全局默认值重叠，范围读取器 shall 保留明确选择的依据。
- **E09-REQ-03 — 失效关系:** IF 目标定义或证据版本不匹配，THEN 核验器 shall 拒绝引用。
- **E09-REQ-08 (OKR-1) — 区分反例:** IF 定义缺少可选反例，THEN 反例查询 shall 返回未知。

## Invariants & Boundaries

只读查询，不更改原有包和消费者默认值。候选不签认、不启用 H2、不新增外源或 i18n。保留既有模式隔离，失败时保留旧版。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| S5A | v2.7 两套固定包 | 固定 01 窗口、回焦，04 裁决、问询，05 卖出，06 推拉，08 循环，09 选择、回退，10 缓存、汇流。每个定义能重开原文和边界。回退只允许依据充分的局部结论。 | kb/tool/tests/test_capability_v28.py |
| S5B | 反向与缺证输入 | 原文不支持的项目策略不能作为通用结论。四源模式不得见 A2Z 规则或衍生检索词。 | kb/capabilities/v28/check28.py |

## References

- [E09](../epic-capability-graph.md) 与上游 9.4。固定输入见 [v2.7](../../../../../kb/capabilities/v27/README.md)。
- 按同模式许可正文固化独立片段锚，先验原文与定义，再绑定反例。四源只新增基价返售，其他十组只有创作包可见。补充稿、评分数据和 GameGenres 正文不参与提取。09B 与 10B 保持部分证据。 验证入口为 [双包对照](../../../../../kb/capabilities/v28/check28.py)。

## Notes

- Decision: 只在 kb/capabilities/v28 维护，冻结输入不取自日志。后续批次需验证真实离线入口。
