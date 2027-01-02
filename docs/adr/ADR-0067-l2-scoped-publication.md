---
ADR-ID: ADR-0067
title: Publish scoped bilingual L2 candidates as an immutable revision
status: Accepted
decision-time: '2027-01-02'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_l2_revision.py
    assert: Check scope, evidence, complete paging, archived references and interrupted publication
scope: [kb/capabilities/l2r1/, kb/releases/l2-r2/, kb/tool/tests/]
tech-tags: [local-kb, offline, versioned-data]
depends-on: [ADR-0040, ADR-0042, ADR-0045, ADR-0066]
depended-by: []
supersedes: []
---

# ADR-0067 双语 L2 的场景证据和整批发布

## 背景

一段玩法文字可以同时证明多个动作。原 Task 或 Play 的摘要行有时只介绍场景，具体规则出现在同一原件的其他位置。限定定义和实例同时指向相同能力也会漏掉只在特定场景成立的关联。

## 决策

1. 按实例登记原件内的实际证据行。新增定义从其来源实例取得对应行段。每个旧任务或玩法都要有迁移目标，旧定义引用和行号仍需逐条核验。历史关联不能直接扩展到拆分出的所有机制。
2. 允许有明确原文依据的实例直接指向 L1。定义不因实例条件而被泛化。原有能力在非 Variant 来源迁移后须保持可达，旧有能力关联的场景至少保留一条公开路径。检查可达性不能证明每一条旧边都适用于新实例。
3. 查询显式返回候选身份和整理来源。先确定场景和质量层级，再按稳定 ID 顺序分别对定义、实例分页。翻页不能让同范围内的 Template 混进 Curated 集合。
4. R2 使用独立目录及固定摘要。原始 ZIP 和 R1 均保持只读。首次安装前，在同一卷的临时目录完成两个模式的所有基线检查及解压复核。整批目录改名后，最后以改名方式安装摘要文件。读取必须同时具有完整目录及匹配的外部摘要。中断留下的无摘要目录不可读，复建只接受内容完全匹配的目录。已有 R2 禁止原地更新，变更内容另发修订。
5. 新目录入口默认 R2，历史 R1 按显式参数读取。R1 本地新增节点以相同 ID 的新版本迁移，旧引用仍可在原图重开。Local 01 默认生产入口和历史联合评测继续固定原版本。

## 验证

[读取与复建说明](../../kb/capabilities/l2r1/README.md)列出双语查询、历史重开及翻页方法。新旧定义的重复率按跨集合计算，不把共享能力、同名或字面相似直接当成等价。
