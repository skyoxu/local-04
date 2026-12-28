---
id: 7
type: story
title: "Contextual retrieval"
parent: epic-capability-graph
covers: [E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0043-query-evidence.md, docs/adr/ADR-0044-bounded-evidence.md, docs/adr/ADR-0045-definition-contrast.md]
after: [6]
refined: true
hitl: false
risk: high
---

# Contextual retrieval

## Description

版本 v2.9 继续处理 E09 的 D 档检索。Local 04 提供有证据边界的中英文组合短语候选和稳定排序。Local 01 独立核验关联事实所在的冻结原行后补查。保留原碎片、原 03 补查与完整行三路证据，跨行和跨请求不得自动拼接。只使用已核准的本地来源，无新增数据、H2 或 i18n。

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

| ID | 输入 | 可观察结果 | 验证 |
|---|---|---|---|
| S7A | v2.8 的 22 个历史诊断短语和独立改写 | 候选前三改善，完整行为优先，缺动作的短语至多 reference，单独给强命中计数 | kb/tool/tests/test_capability_v29.py |
| S7B | 相反结果、否定、跨栏、换行、作品、限制来源 | 不得拼装证据或升级成结论。原有双模式契约、反例与历史排序受保护 | kb/capabilities/v29/check29.py |
| S7C | 固定九稿，排除 07 | 校验身份后逐组核对原碎片、03 补查、完整来源行。新旧读包的原生结果与真实消费者分列，计入可证实目标，单列误报与漏查 | 联调评测与验收回执 |

## References

- [E09](../epic-capability-graph.md) 的 9.6 与 [v2.8 评测](../../../../../kb/capabilities/v28/REVIEW.md)。
- Decision: 保留 v2.8 全部条目、关系和目录版本。按检索实现重新计算包、视图和快照身份。只显式选择候选。
