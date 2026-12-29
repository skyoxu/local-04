---
id: 16
type: story
title: "Context budget"
parent: epic-capability-graph
covers: [E09-REQ-01, E09-REQ-03, E09-REQ-06, E09-REQ-07, E09-REQ-09, E09-REQ-10, E09-REQ-11]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0040-capability-views.md, docs/adr/ADR-0043-query-evidence.md, docs/adr/ADR-0044-bounded-evidence.md, docs/adr/ADR-0045-definition-contrast.md]
after: [15]
refined: true
hitl: false
risk: high
---

# Context budget

## Description

维护者需要降低分句推理开销，检验在当前三十个候选中利用多路一致性调整前十是否值得。承接 9.15，限本机同语种原稿，按批次可独立回退。

## Requirements

- **E09-REQ-01** 四组比较 v2.18、仅按需分句、仅重排、组合。报告每组推理次数、进程 CPU 和延迟、峰值内存，按语种分列。
- **E09-REQ-03** 重排只用当次候选的可复核名次，保留定义、引用和快照。不使用作品名、样例及标注规则。
- **E09-REQ-06** 原句优先。根据向量和词法一致性决定是否补充至多两处原文字区间，动作和结果取同句。
- **E09-REQ-07** 保留原有拒答与否定、例外、换行边界。拒答不执行推理，不跨语种。
- **E09-REQ-09** 固定两模式的 v2.14 目录与本地模型。正反例可独立复算，冻结后变更单列。
- **E09-REQ-10** 旧 96 份全部转为固定回归。从已有缓存独立选取中英文各 12 份新设计资料，先冻结方法与标注再揭晓。文档类型与不足如实注明，单句不外推整稿。
- **E09-REQ-11** 保留原句向量首位、前五和词法前三的前十名额、原有外层保护，记录直接与部分覆盖的增减、对照侵入、前十与前三十。不变更生产入口、其他仓库或发行包。

## Verification

| ID | 操作 | 预期 |
|---|---|---|
| S16A | 一致与分歧、拒答和例外 | 推理次数和位置可核对 |
| S16B | 既有候选重排与保护冲突 | 不扩池，锁定头部，稳定处理并列 |
| S16C | 双语及双模式 CLI，旧稿复算和新稿盲测 | 同语种独立计分，报告退步和资源代价，拒绝错误回执 |
| S16D | 全量回归和独立审核 | 记录结果和回退方法 |

## References

[9.15](story-gameplay-query-context.md) · [E09](../epic-capability-graph.md) · [前期结果](../../../../../kb/capabilities/v218/REVIEW.md)
