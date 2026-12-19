---
ADR-ID: ADR-0039
title: Separate source inventory and sealed offline GDD views
status: Accepted
decision-time: '2026-12-19'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_gdd_views.py
    assert: Verify exclusion closure before ranking and pinned opens
  - path: kb/tool/tests/test_shared_contract.py
    assert: Preserve v1 replay
scope: [kb/gdd/, kb/tool/tests/]
tech-tags: [local-kb, offline, evaluation]
depends-on: [ADR-0033, ADR-0037, ADR-0038]
depended-by: []
supersedes: []
---

# ADR-0039 独立的 GDD 资料索引与隔离读取

## Context

Local 01 的交接文档 `execution-plans/2026-12-19-local04-gdd-integration.md` 在本地提交 `0183cdc` 增加了五源清点、提取后检索和独立评测。现有 v1 拒绝未知参数，只有条目引用，没有普通资料身份和评测边界。给候选加显示过滤会遗漏精确打开、排名和派生资料。

## Decision

保留既有 v1 和六个 Capability。另设标准库离线读取协议 `local-gdd.request.v1` / `local-gdd.result.v1`。以版本化原始清单、转换版本、原件摘要、条目快照及分组构建只读视图。普通资料按源、路径与修订定位。其原有结构在重开时保留。评分依据单独构建，只供评分者按键读取。禁止自动生成项目规则或发布条目。

评测维护者在受信环境校验清单和固定摘要，先按组、来源链、重复和所有依赖求排除闭包，再导出允许的原件与索引。来源不明、缺清单、修订不一致或依赖无法证明时停止评测。排除集及审计明细留在维护端。无独立样本时只允许明确标识的隔离演练。已用于调优、回放的任务不转为独立盲测。

消费端只接收单个视图和只读入口。启动方从可信交接记录提供视图摘要与模式，标准输入不能切换目录和模式。按可见条目确定性排序，不建共享缓存。每次请求绑定快照和过滤摘要。缺档或损坏不可回退。时间仅用于观测，回放比较时剔除耗时。

## Consequences

使用独立目录会增加磁盘占用。文件摘要可检测漂移，不能替代进程权限隔离。评测方需限制被测进程只能访问获准视图，不能提供管理端、完整仓、创作包、评分包或联网权限。交付隔离演练不证明提取算法有收益。H1 继续允许零引用，工程选型留给 H2。
