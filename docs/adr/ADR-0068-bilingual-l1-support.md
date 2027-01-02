---
ADR-ID: ADR-0068
title: Expose bilingual evidence for scoped L1 candidates
status: Accepted
decision-time: '2027-01-02'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_l1_supplement.py
    assert: Verify bilingual capability identity, evidence and scope against archived R3
scope: [kb/capabilities/l2r1/, kb/releases/l2-r4/, kb/tool/tests/]
tech-tags: [local-kb, offline, versioned-data]
depends-on: [ADR-0040, ADR-0066, ADR-0067]
depended-by: []
supersedes: []
---

# ADR-0068 双语 L1 候选与关联证据

## 背景

同一个 L2 定义在不同游戏中可能由不同的能力支持。比如致死判定可能来自环境危险，也可能来自其他规则。查询者需要知道关联适用的场景及其依据。

## 决策

- R4 继续按独立修订发布。仅当机制定义本身要求某项能力时，才将能力关联到定义。仅在单个场景有证据的关联只挂在该实例上。
- 修订读取器的 `capabilities` 保持只列直接关联。通过定义间接可达的能力由调用者依据 `definition` 引用另查。用 `--open` 打开有本轮关联的定义或实例时，附带 `support_evidence`，提供来源、行段、双语依据和候选标志。历史关联不推造新证据。
- 新 L1 的中英文名称可作为对应定义的检索别名。已翻译的 L1 可按引用打开双语正文。原文与译文共享节点，`--stats` 的 `capability` 只统计一次。关联不会自动成为 H1 签认。

## 验证

按[修订说明](../../kb/capabilities/l2r1/README.md)核实创作与隔离范围、历史重开和证据行。原 ZIP 查询入口及 Local 01 的默认选择保持不变。
