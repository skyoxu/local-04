---
id: 4
type: story
title: "Relation provenance"
parent: epic-capability-graph
covers: [E09-REQ-01, E09-REQ-03, E09-REQ-09]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0040-capability-views.md, docs/adr/ADR-0041-granularity-and-scope.md, docs/adr/ADR-0045-definition-contrast.md]
after: [3]
refined: true
hitl: false
risk: high
---

# Relation provenance

## Description

按固定原件构建 OGM 关系。依据 2026-12-28 用户批准的三批增量及 E09，承接 S3 的离线分发与 v2.7 可信回执。供 S5 按同一快照继续验证。

## Requirements

- **E09-REQ-01 — 定义拆分:** WHEN 同一容器内存在不同触发或拒绝条件，分层视图 shall 按行为证据区分独立定义和实例。
- **E09-REQ-03 — 失效关系:** IF 目标定义或证据版本不匹配，THEN 核验器 shall 拒绝引用。
- **E09-REQ-09 — 可信根:** WHEN 请求固定版本与模式，分发校验器 shall 按可信清单逐层核验回执、包和读取器。

## Invariants & Boundaries

只读查询，不更改原有包和消费者默认值。候选不签认、不启用 H2、不新增外源或 i18n。保留既有模式隔离，失败时保留旧版。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| S4A | v2.7 两套固定包 | 01 采样窗口与 09 条件选择的关系端点均可开。534 条保留原方向和类型，532 条可在包内定位，外部目标只入维护台账。互相依赖不触发自动采纳。 | kb/tool/tests/test_capability_v28.py |
| S4B | 反向与缺证输入 | 缺端点、异常类型、错误原件或自环应拒绝，软冲突不可变为硬性禁配。 | kb/capabilities/v28/check28.py |

## References

- [E09](../epic-capability-graph.md) 与上游 9.3。固定输入见 [v2.7](../../../../../kb/capabilities/v27/README.md)。
- 先用 v2.7 双包独立验边。按源、原文指针、类型与目标逐一核对。只准两条固定外部声明不解析。双向声明各自有原文，一跳反查不能生成互需边。 验证入口为 [双包对照](../../../../../kb/capabilities/v28/check28.py)。

## Notes

- Decision: 只在 kb/capabilities/v28 维护，冻结输入不取自日志。后续批次需验证真实离线入口。
