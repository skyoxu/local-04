---
id: 11
type: story
title: "Document context retrieval"
parent: epic-capability-graph
covers: [E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0043-query-evidence.md, docs/adr/ADR-0044-bounded-evidence.md, docs/adr/ADR-0045-definition-contrast.md]
after: [10]
refined: true
hitl: false
risk: high
---

# Document context retrieval

## Description

2026-12-29 用户要求 v2.11、v2.12 推送后，完善文档结构和局部上下文，独立验证一个高星开源项目的中英文 Embedding 模型。为设计者区分实际玩法、说明和验收文字，按原文定位可核实的相邻证据。沿用 v2.12 上游和对外契约。

## Requirements

- **E09-REQ-05** 保留作品、标准词、档位、来源、层级、分页与证据边界。
- **E09-REQ-06** 真实可归属的局部续述可提供相邻原行依据。保留作用方向和必要条件，原词可定位。
- **E09-REQ-07** 分离说明、界面和验收段，阻断跨标题、分栏、换主体、否定或条件借证。保留独立合法正例。
- **E09-REQ-08** 对证据不足保留未知或弱参考。模型输出不承担机制判定。
- **E09-REQ-09** 固定双模式锚、复建及旧版重开。模型及依赖不进包。
- **E09-REQ-10** 错回执、错模式、错摘要或替换包须拒绝。
- **E09-REQ-11** 全部评测与全量回归，分列已见、全新中英各 12 份及负控，独立比较规则、向量、混合候选，复核生产适用性。

## Constraints

只使用本地既有资料，排除历史样本与近重复，封版后开盲，样本不足如实报告。不追求满分，不按稿名、来源或答案定制。只下载一份公开模型及必要推理依赖，原稿与向量只在本地。不改兄弟仓、默认 v2.10、知识来源、H2、原子模块或 i18n。

## Verification

| ID | 验证 | 预期 |
|---|---|---|
| S11A | 双语段落、行内说明、边界与后续正例 | 无错误强触发，保留真实行号与已有合法入口 |
| S11B | 同主语续述及主体、条件、否定和分隔变体 | 仅有据相邻续述参与匹配，原词可复核 |
| S11C | 两模式复建、历史和三组已见、全量测试、九稿回放 | 分开列出差异与可重复性，旧版仍可打开 |
| S11D | 一组未见稿、负控及本地 E5 对照 | 给出内容、召回、误报、耗时与适用限制，模型可完整移除 |

## Notes

按后续用户指示增加同稿双向翻译对照。中文 GDD 只查中文数据，英文 GDD 只查英文数据，保留历史实验，单列现有语料和等覆盖对照，不把译稿计入未见样本。

无自动发布或作者签认。首轮验证不以模型收益为验收前提，回退选原固定包。

## References

- [E09](../epic-capability-graph.md)、[上轮结果](../../../../../kb/capabilities/v212/REVIEW.md)。
