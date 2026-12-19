---
ADR-ID: ADR-0042
title: Evidence scoped mechanism associations
status: Accepted
decision-time: '2026-12-19'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_capability_v22.py
    assert: Reject substituted cohorts and broken references and preserve edge identity
  - path: kb/capabilities/v22/check22.py
    assert: Reopen original expressions and check both directions and isolation
scope: [kb/capabilities/v22/, kb/tool/tests/]
tech-tags: [local-kb, offline, evaluation]
depends-on: [ADR-0033, ADR-0039, ADR-0040, ADR-0041]
depended-by: []
supersedes: []
---

# ADR-0042 定义与实例的适用范围

## Context

v2.1 创作快照将 424 条定义保留为资料。已有实例边有时沿用同名定义的结论。例如原句只说明扣命时，生命值耗减与检查点恢复均缺少依据。合并能力须保留原始键。一个能力可以有多种有条件的用法。

## Decision

固定旧快照的 material 键集和指纹。每个原键作一个主决定，分别统计稳定候选 ID 和有向关系。来源定义作为术语依据时登记在 parents。复用既有术语时保留历史节点摘要，以独立 supports 边证明用法，禁止改写历史依据。能力概括共享行为，具体条件和例外留在定义与实例侧。

只有完整原句或带固定游戏名前缀的定义复用才允许继承。不同表达以原键及完整原句核准局部目标。每条边保留端点、原件位置、来源修订和适用范围。反向索引取同一条边。只对已生效关联扩展检索词，召回不能判为行为等价。无证据的例外继续可读。

创作、隔离分别从各自的旧固定包生成 2026.12.3。评测侧核验原过滤策略，禁止访问创作侧的条目或派生结果。新增定义仅允许 GDI、OGM。仅复用旧 v2 请求与结果封装，固定新读取器和摘要。

## Consequences

早期读取器、回执和签认按原版本保留。消费方只读本快照给出的实例边，不自行从依赖、别名或定义补边。宁可保留未关联的改写，也不自动将通用结论扩展到每个实例。八类模板字段暂缓。详见[交接手册](../../kb/capabilities/v22/README.md)。
