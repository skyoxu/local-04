---
ADR-ID: ADR-0045
title: Freeze definitions before optional contrast examples
status: Accepted
decision-time: '2026-12-20'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/capabilities/v25/check25.py
    assert: Verify both archives and compare with frozen retrieval
  - path: kb/capabilities/v26/check26.py
    assert: Verify optional examples against an identical catalog
scope: [kb/capabilities/v25/, kb/capabilities/v26/, kb/tool/tests/]
tech-tags: [local-kb, versioned-data, isolation]
depends-on: [ADR-0040, ADR-0042, ADR-0044]
depended-by: []
supersedes: []
---

# ADR-0045 先固定定义，再单独验证反例

## Context

依据 Local 01 本地 e8ac0fc 的机制质量要求，保留 v2.4 不可变包和读取器。目录行数包含任务、实例和变体，不能代表通用行为数量。

## Decision

第一阶段只变更资料和显式关系。以同模式受信快照重建，四源候选先冻结，创作资料单独读取。新增行为有独立 ID、许可原文位置、近邻差异与验证例。仅补检索词也递增定义补丁版并重定向显式引用。原任务和实例保留，关联不能替代等价判断。第二阶段只附可选 counterexamples 索引，绑定第一阶段定义版本、快照和过滤摘要，旧读法不变。不向生产接口添加其他字段，不改变发布规则。

## Consequences

分别校验双语查询、作用对象、原件、跨版本与跨模式拒绝、独立对照和新旧回放。反例按陈述使用，不做硬排除。消费端不读取索引时结果应一致。工作台与模型验证由 Local 01 执行。
