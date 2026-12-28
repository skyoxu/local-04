---
id: 6
type: story
title: "Composite retrieval"
parent: epic-capability-graph
covers: [E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0043-query-evidence.md, docs/adr/ADR-0044-bounded-evidence.md, docs/adr/ADR-0045-definition-contrast.md]
after: [5]
refined: true
hitl: false
risk: high
---

# Composite retrieval

## Description

接入双模式查询和反例回归。依据 2026-12-28 用户批准的三批增量及 E09，承接 S5 的组合定义与证据范围。交付独立候选供消费者复验。

## Requirements

- **E09-REQ-05 — 作品消歧:** WHEN 仅给出作品名，查询入口 shall 把作品反查与机制命中分开。
- **E09-REQ-06 — 局部证据:** WHEN 相邻两行有相同对象和明确承接，行为读取器 shall 关联可追溯的动作、频率与效果。
- **E09-REQ-07 — 终止关联:** IF 换主语、否定、例外、空行或范围改变，THEN 读取器 shall 停止跨行合并。
- **E09-REQ-08 (OKR-1) — 区分反例:** IF 定义缺少可选反例，THEN 反例查询 shall 返回未知。
- **E09-REQ-09 — 可信根:** WHEN 请求固定版本与模式，分发校验器 shall 按可信清单逐层核验回执、包和读取器。
- **E09-REQ-10 — 拒绝替换:** IF 错模式、重封包或反例绑定失效，THEN 校验器 shall 拒绝该输入。
- **E09-REQ-11 (OKR-3) — 交付证据:** WHEN 独立验包，复验记录 shall 区分版本、模式及快照。

## Invariants & Boundaries

只读查询，不更改原有包和消费者默认值。候选不签认、不启用 H2、不新增外源或 i18n。保留既有模式隔离，失败时保留旧版。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| S6A | v2.7 两套固定包 | 走现有离线请求，原句及改写在 D 档定位有证据的相关机制，保留信号、行号、近邻差异与反例。原 16 个目标、误召回、历史回放、11 组正反验证分列，评分与签认分开。 | kb/tool/tests/test_capability_v28.py |
| S6B | 反向与缺证输入 | 缺动作、否定、跨主体、错来源、错版本及相反结算均不得推导完整组合。旧包可重开。 | kb/capabilities/v28/check28.py |

## References

- [E09](../epic-capability-graph.md) 与上游 9.5。固定输入见 [v2.7](../../../../../kb/capabilities/v27/README.md)。
- 按两模式分别验包。分列原句、独立改写、反例、标准词和实际引文。检查前十候选与强度、依据和行号。不得跨请求借证。7 项既有偏差与本轮负例分开记录。 验证入口为 [双包对照](../../../../../kb/capabilities/v28/check28.py)。

## Notes

- Decision: 只在 kb/capabilities/v28 维护，冻结输入不取自日志。将固定输出按原分母报告。
