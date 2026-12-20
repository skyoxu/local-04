---
ADR-ID: ADR-0044
title: Bound evidence for reference retrieval
status: Accepted
decision-time: '2026-12-20'
deciders: [Local 04 implementation agent under delegated scope]
archRefs: [CH07, CH08]
verification:
  - path: kb/tool/tests/test_capability_v24.py
    assert: Distinguish independent statements and narrowly scoped continuations
  - path: kb/capabilities/v24/verify24.py
    assert: Replay isolated packages with fixed labels and report losses separately
scope: [kb/capabilities/v24/, kb/tool/tests/]
tech-tags: [local-kb, offline, evaluation]
depends-on: [ADR-0040, ADR-0041, ADR-0042, ADR-0043]
depended-by: []
supersedes: []
---

# ADR-0044 有限的相邻行证据与参考强度

## Context

Local 01 在 7ae168e 的同稿报告中记录了作品名消歧后的候选损失。缺少整稿语义标注，不能把变化量用作误配或漏召数量。

## Decision

先按单行判定，在目标和效果明确时接受相邻两行的明确续述。禁止跨空行、请求、主语变化、条件范围变化、否定或例外借用证据。频率必须修饰目标效果。保留明确区分的局部参考，不能用相关性确认项目规则。只在 comparison 内补充信息，作品反查独立，历史签认仍按旧版读取。

## Consequences

只改离线读取逻辑，保持双语分层、固定来源和 A2Z 整源隔离。控制题先固定，保留题另写，均置于交付包外。分开报告找回、损失、首位、前十、负例、耗时和未决项。由消费端按项目分组和真实行号约束传入范围。
