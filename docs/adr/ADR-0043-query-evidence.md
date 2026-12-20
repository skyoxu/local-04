---
ADR-ID: ADR-0043
title: Work identity and mechanism candidate admission
status: Accepted
decision-time: '2026-12-20'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_capability_v23.py
    assert: Keep work identity out of admission and distinguish action scopes
  - path: kb/capabilities/v23/verify23.py
    assert: Compare paired questions across pinned releases and verify isolated archives
scope: [kb/capabilities/v23/, kb/tool/tests/]
tech-tags: [local-kb, offline, evaluation]
depends-on: [ADR-0039, ADR-0040, ADR-0041, ADR-0042]
depended-by: []
supersedes: []
---

# ADR-0043 作品身份、机制词和语境证据

## Context

v2.2 的图谱别名同时含机制名、作品 slug 和图名。Local 01 本地报告记录 870 个有候选分组中 219 个首位来自作品名，163 个只有这类候选。排序截断后去掉它们，无法恢复已被挤出的候选。短词在设计稿中也可能描述界面、局次、动作的对象或不同的效果。

## Decision

在每份可见视图内分别建立作品索引、机制词索引和行为证据规则。机制查询不使用作品别名或任意摘要子串召回。先判断候选是否有机制依据，再按来源、语言、作品上下文和证据排序、去重、截断。保留作品反查，输出 insufficient，不能作为行为依据。按 ID 重开仍使用原有证据和版本。

对容易混淆的动作，在分句内检查动作、对象、目标状态和否定。缺少条件时允许无结果。行为改述最多为 related，只有原有整句核对和炮塔作用范围判断可给出等价或效果不同。依据写入 comparison，保持原结果 Schema。禁止用被排除源、测试句或打分结果生成索引。读取器文件摘要进入快照，固定包摘要仍由可信启动器核对。

## Consequences

两种模式都从同模式 v2.2 包独立生成。保留旧版读端，消费端不得复用旧预选逻辑。C/D 同稿由 Local 01 另跑。规则覆盖有限，存在漏召和否定范围误读，不能用小样例通过率推算业务正确率。见[交接与未闭项](../../kb/capabilities/v23/README.md)。
