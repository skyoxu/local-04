---
id: 9
type: story
title: "Natural mechanism recall"
parent: epic-capability-graph
covers: [E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0043-query-evidence.md, docs/adr/ADR-0044-bounded-evidence.md, docs/adr/ADR-0045-definition-contrast.md]
after: [8]
refined: true
hitl: false
risk: high
---

# Natural mechanism recall

## Description

从 v2.10 的节点与原文证据出发，按三批连续交付一套可复建的本机候选。用户要求来自 2026-12-29 的 v2.11 指示。九稿不代表新稿，先前 24 稿 1/24 自然原行、2/24 全稿同目标、24/24 中文标准词。原批次锚为 logs/kb/v210-validation-4497898a/verified-index.json 的 d48298b4743f7757bcfda498cdbbb2a1cfd23971685c91295ebebcdf322942f3。

## Requirements

- **E09-REQ-05 — 作用域** WHEN 作品反查或指定来源、层级和档位时，读取器 shall 保持明确作用域。
- **E09-REQ-06 — 候选** WHEN 原文存在同一事件的动作及对象、触发或效果时，读取器 shall 提供可定位的现有机制候选。
- **E09-REQ-07 — 消歧** IF 证据被否定、主体改变或属于引语比喻、非玩法对象，THEN 读取器 shall 停止对应强关联。
- **E09-REQ-08 — 反例** WHEN 使用近邻机制作比较，系统 shall 保留原定义适用范围并允许未知。
- **E09-REQ-09 — 锚点** WHEN 离线重建，校验器 shall 核验原有锚和新双模式回执。
- **E09-REQ-10 — 失效** IF 模式或快照不一致，THEN 校验器 shall 拒绝。
- **E09-REQ-11 — 新稿** WHEN 候选冻结，评测方 shall 区分固定与独立两组逐稿结果。

## Constraints

INV-1、2、4、10、11、17、19、20 按 E09 原有约束。只读，确定性，不引入来源、Embedding、i18n 或 H2，不代替签认。创作与整源排除评测各自继承，不注入题目、标签、项目身份或作品特判。默认入口不变。

## Verification

| ID | 输入 | 预期与复核 |
|---|---|---|
| S9A | 旧 24 稿原始协议及中英文改写 | 比较同一批目标、负控及标准词，提升原行命中，按双模式核实具体候选与原词。 |
| S9B | 伤害保留、台词冲刺、摇筛、翻滚躲避及配对正例 | 四项指定误报消除，否定、分句和相邻行单独复查，原有受限行为不得扩权。 |
| S9C | v2.10 与 v2.11、九稿、旧 24 和独立 12 中文 + 12 英文 | 本地缓存筛重，盲测前固定样本、预标与候选，按相同消费者复测。分列命中、误报、差异和分数，保留全量回归与七阶段审核证据，不按新稿调参。 |

## Notes

风险为高。两个模式的同一读取器既可能越过误报边界，也可能使评测答案泄漏。按 E09-REQ-08、10、11 分开验证无对应反例返回 unknown、重封包和绑定损坏拒绝，以及各版本、模式、快照脱离开发缓存与日志重开。

- 固定 v2.10 的原始 24 条行为、24 个负控、标准词和全文目标位置回放。原始协议摘要 44584c02fdedd20d2bdf05a8f03260074ec2fb9b6b3e258f6bc6bb93db74d2fd。沿用 50 × 原行目标命中率 + 30 × 有效强触发组比例（空为零）+ 20 × 中文标准词前三比例。直接与部分依据分别按 1 与 0.5 计分，原行漏召、整稿同目标、负控误报和全稿误报另列。另跑双模式历史、独立九稿与整稿历史基准。
- 预标方与开发隔离，核对本机旧清单、调优和回归记录，剔除已用项目与相同或近似正文。候选冻结后开发方才可读新样本与标签。中文或英文任一不足 12 份则报告实际缺口，不补合成题或重复稿。新稿沿用同一公式，区别已见回归、留出和默认入口。

## References

- [基线](../../../../../kb/capabilities/v210/REVIEW.md) 和 [E09](../epic-capability-graph.md)，OKR-1 与 OKR-3。
