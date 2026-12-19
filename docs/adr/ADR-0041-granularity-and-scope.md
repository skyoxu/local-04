---
ADR-ID: ADR-0041
title: Evidence units and explicit scope resolution
status: Accepted
decision-time: '2026-12-19'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_capability_v21.py
    assert: Verify distinct claim identities and order independent scope decisions
  - path: kb/capabilities/v21/verify.py
    assert: Replay labeled bilingual cases and validate source and isolation boundaries
scope: [kb/capabilities/v21/, kb/tool/tests/]
tech-tags: [local-kb, offline, evaluation]
depends-on: [ADR-0033, ADR-0039, ADR-0040]
depended-by: []
supersedes: []
---

# ADR-0041 原文证据粒度与范围比较

## Context

首版将章节用于检索。但同段可能有不同规则，同一规则也可能跨行。按标题划分的命中量及共享能力无法证明行为相同。只有知道项目已确认的目标和作用范围，才能说明哪些预设相互冲突。

## Decision

基于两份分别核对摘要的本地完整包建立目录 2026.12.2。复用 local-capability v2 消息封装和原有过滤策略。原件、玩法行为和独立陈述分开定位。标题与未核原段不得进入规则计数。保留旧版本历史，L1 不动，重新整理的实例和明细另发引用。仅创作侧加载原稿编辑表。按预期 L1、L2 行为出处、L3 条件及结果分别复核双语样例。

引入独立无写入的 local-scope v1 比较器。宿主声明已知范围、对象、属性、显式覆盖和已确认目标。观察点只展示当前生效的值及差异。优先级相同而值冲突则保持未决，缺少范围信息显示未知，退出作用域重新取当前外层值。

## Consequences

旧 reader.py 和旧 override 仍用于历史显示。新联调用 reader21.py 和 scopes.py，按[交接手册](../../kb/capabilities/v21/README.md)复验。保留未核段落意味着独立明细计数下降，不能把原章节统计与新规则数直接相减评估质量。消费端仍负责项目上下文、创作者确认与签认历史。八类模板字段继续暂缓。
