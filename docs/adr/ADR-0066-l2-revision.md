---
ADR-ID: ADR-0066
title: Bilingual L2 revision for pinned capability views
status: Accepted
decision-time: '2027-01-02'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_l2r1.py
    assert: Verify archived versions, source isolation, bilingual identity and migration
scope: [kb/capabilities/l2r1/, kb/releases/l2-r1/, kb/tool/tests/]
tech-tags: [local-kb, offline, versioned-data]
depends-on: [ADR-0040, ADR-0041, ADR-0042, ADR-0045]
depended-by: []
supersedes: []
---

# ADR-0066 双语 L2 目录修订与历史引用

## 背景

Local 01 的 H1 需要分别识别单体机制和具体使用场景。旧 L2 将玩法描述、实现任务、规则分支也作为候选。多机制段落不能直接当作一个机制，也不能把同一段里的所有条件复制给每个机制。历史包已被签认、实验及其他仓库固定引用。

## 决策

- 将维护范围内的图谱发布为带基线版本、模式与内容摘要的独立数据修订。旧 ZIP、回执、签认和调用协议保持原样。新读取器逐项校验基线身份、修订清单、图谱和迁移表。修订与旧接口不得静默互换。
- L2 限于独立定义和有来源的实例。保留旧定义与游戏、类型实例。Play 和 Task 拆成单体行为，引用已有定义或按可验证行为新增定义。新增实例按场景注明来源和本地整理身份，禁止将其描述为上游游戏库的原生标注。
- 删去 Variant 节点，保留互斥规则及各自出处。只有明确适用于拆分后实例的能力才附给该实例。段落上下文单列，不能用来自动推断每个实例的能力或签认结论。
- 中文与英文共享 ID、版本和原文定位。创作与隔离两种模式分别构建。常规查询只列定义与实例，在同一机制及所选范围内优先返回 Curated，缺少时返回 Template。原文与 L3 供维护追溯，不能用来替用户选择分支。

## 后果

[修订目录](../../kb/capabilities/l2r1/README.md)提供显式查询及旧引用迁移。修订生效范围为 Local 04 数据层。Local 01、Local 02 切换版本以及历史评测重跑均为独立动作。复用同一版本族的图谱时仍保留每个原包的独立身份。
