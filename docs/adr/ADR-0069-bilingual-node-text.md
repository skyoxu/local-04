---
ADR-ID: ADR-0069
title: Read bilingual L1 and L3 text through a pinned overlay
status: Accepted
decision-time: '2027-01-02'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_bilingual_levels.py
    assert: Verify complete bilingual text, unchanged sources, lookup identity and language direction
scope: [kb/capabilities/l2r1/, kb/releases/l2-r5/, kb/tool/tests/]
tech-tags: [local-kb, offline, versioned-data]
depends-on: [ADR-0066, ADR-0067, ADR-0068]
depended-by: []
supersedes: []
---

# ADR-0069 双语 L1 和 L3 正文读取

## 背景

旧 L1 中部分原文为中文。L3 的原始引文用来核对规则。修改底层原件或用译文替换引文会破坏历史追溯。

## 决策

- R5 通过完整节点引用和原始标题、说明的联合摘要绑定新增译文。保持原始节点和证据不变。译文的语言、节点层级、唯一性、准确的原文摘要和双语完整性在构建时校验。
- R5 按引用读取 L1 或 L3 时，主标题和说明为英文，中文位于同一结果的中文字段。中文原件仍可直接在原始节点读取。需要原显示行为时可显式选择 R4。
- 隔离模式只加载共享译文，保留本模式原有节点和关联。既有的机制查询、场景优先级和签认边界不变。补译 L3 不增设反向推断。

## 验证

[修订说明](../../kb/capabilities/l2r1/README.md)提供双向翻译示例和复建命令。针对两种模式分别对照 R4 的节点、边、检索词、历史译文和迁移记录。
