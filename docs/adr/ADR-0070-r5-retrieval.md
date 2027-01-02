---
ADR-ID: ADR-0070
title: Pin bilingual R5 retrieval separately from immutable capability graphs
status: Accepted
decision-time: '2027-01-02'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_l2_query.py
    assert: Verify bilingual candidate evidence, scoped behavior and role separation
  - path: kb/tool/tests/test_l2_query_protocol.py
    assert: Check retained bindings, input validation, provenance, isolation and directional edges
scope: [kb/capabilities/l2r1/, kb/releases/l2-query-v1.json, kb/tool/tests/]
tech-tags: [local-kb, offline, versioned-data]
depends-on: [ADR-0040, ADR-0045, ADR-0066, ADR-0067, ADR-0068, ADR-0069]
depended-by: []
supersedes: []
---

# ADR-0070 固定 R5 双语检索规则与目录身份

## 背景

R5 的独立定义和实例保留了双语知识。名称查询遗漏自然语言规则，按已命中的定义列举实例也不能验证实例本身是否有相关行为。消费方需要在固定基线上按批次核对两条路径，能重开引用并核查关系来源。

## 决策

1. 在九个保留版本的创作和隔离模式上发布[查询协议 v1](../../kb/capabilities/l2r1/QUERY.md)。沿用已核验的 R5 图、来源与迁移记录。原 ZIP、回执、R1 至 R5 数据、旧精确入口与旧签认件不变。检索规则、双语词表、版本、模式、原始快照、过滤摘要、回执和图摘要共同确定 `reader_id`。调用者独立固定该身份。批次中途不换包，错误不回退。
2. 在当前模式的 L2 上分别召回定义与实例。名称、别名和原文整段匹配优先。自由表述按中英文动作、对象、条件、结果、字词及正文检索，记录命中片段和未匹配的语义要素。词项相似和排序分数只用于召回。保留经核对的局部行为比较，按需验证同包反例。不得依据词项相似度判定等价。
3. 按实例正文检索后沿明确的 `uses_definition` 找到定义。借用的同名标题不作第二条证据。在同一定义及指定范围先筛 Curated，缺少再选 Template。按定义展示时在关联实例中选择，单独由实例召回时在匹配正文的实例中选择。支持只查定义、只查实例、联合查询和分别翻页。候选只有在同一片段和不同正文的 Curated 实例均有匹配时才可获得联合排序加分，仍需核实语境。L1 保留直接关联，L3 与 Material 不参与检索。
4. 依赖、前置、协同、冲突和相关关系按原图提供单跳查询。区分出边、入边及实例范围，保留原边方向、证据位置与质量。关联只供设计核对，不能据此新增项目玩法或执行顺序。
5. 保持单次批量上限 32、文本上限 1,024 字符、每页 1 至 50 条。请求体最多 1 MiB，每批定义页长与实例页长乘积之和不超过 2,500，控制单次展开规模。

## 后果

本次仅影响 Local 04 查询供给。独立定义允许无实例或无直接能力。隔离模式没有 A2Z 实例。GDI 实例原文仍为英文，可用中文查询，中文机制标题明确来自定义。Local 01 的接入、签认和联合评测独立安排。目录原文回查只验证检索与溯源完整性。
