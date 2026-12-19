---
ADR-ID: ADR-0040
title: Isolated capability views and mechanism queries
status: Accepted
decision-time: '2026-12-19'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_capability_v2.py
    assert: Verify pinned references, source projection, bilingual queries and replay
scope: [kb/capabilities/, kb/tool/tests/]
tech-tags: [local-kb, offline, evaluation]
depends-on: [ADR-0033, ADR-0039]
depended-by: []
supersedes: []
---

# ADR-0040 分层能力目录与只读关系查询

## Context

旧六项快照与 GDD v1 保留原协议及计数断言。新目录需要表达多对多关系、图内互指和按来源隔离的编辑判断。范围见[增量规格](../../_bmad-output/initiative-local-04/capability-v2.md)。

## Decision

引入独立 local-capability v2 请求、结果和清单。先复用 ADR-0039 的原件过滤闭包，再从可见原件生成独立图、候选、索引与统计。编辑项必须具有全部父项。维护端锁定分组与过滤清单，启动方锁定单包模式和摘要。缺失或不匹配时停止，不使用共享缓存或回退。评分包仍归独立评分方。

以来源键和精确定位保留原文，版本化引用固定内容。旧版迁移记录只映射可见身份。新增项遵循 ADR-0033 的候选语义，发布仍由原流程处理。按图保留依赖方向及质量，单次只展开一跳。跨语言别名用于召回，等义与效果差异必须有独立编辑依据。

## Consequences

四层资料可重复只读核对。体积和启动成本增加，建议按同一视图批量调用。来源图结构完整性不证明设计语义。独立盲测、运行权限、项目采纳和签认均无变化。八类模板字段暂缓。
