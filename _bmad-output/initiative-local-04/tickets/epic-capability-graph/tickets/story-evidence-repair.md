---
id: 8
type: story
title: "Evidence repair"
parent: epic-capability-graph
covers: [E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0043-query-evidence.md, docs/adr/ADR-0044-bounded-evidence.md, docs/adr/ADR-0045-definition-contrast.md]
after: [7]
refined: true
hitl: false
risk: high
---

# Evidence repair

## Description

固定 v2.9 作为只读基线。对已知偏差校正语义强度与主体归属。两项证据不完整的规则经已许可材料复查后，只按可证实的范围提供依据和对照。

## Requirements

- **E09-REQ-05 — 意图:** WHEN 查询作品名或限制档位、层、来源时，补充规则 shall 尊重当前作用域。
- **E09-REQ-06 — 归属:** WHEN 同一编号的发射者明确说明再次执行同一动作的等待，读取器 shall 返回两行候选与原词证。
- **E09-REQ-07 — 反例:** IF 另一主体恢复体力、伤害被否定或仅有向心吸力，THEN 读取器 shall 拒绝相应的强行为结论。
- **E09-REQ-08 — 补证:** WHEN 原件局部相关，反例查询 shall 区分构造对照和原件，保留未收录时的未知响应。
- **E09-REQ-09 — 发布边界:** WHEN 比较两版，复验工具 shall 逐模式核对 v2.9 父包与候选可信锚。
- **E09-REQ-10 — 隔离:** IF 版本、模式或回执被替换，THEN 校验器 shall 拒绝。
- **E09-REQ-11 — 回放:** WHEN 给出分数，报告 shall 分列正式默认九稿、候选对照与直接来源覆盖。

## Invariants & Boundaries

沿用已接受的 ADR-0043 至 ADR-0045。旧快照不变，未授权切换下一版。排除 07、新外源、H2、i18n、自动采纳和改稿。

## Verification

| ID | 输入 | 预期与复核 |
|---|---|---|
| S8A | v2.4 至 v2.6 历史、短语、组合及反例 | 七个已知问题按原判据消除。含中英文持续扣血、可能误伤、在制撤单全退、引力弱参考、同编号等待和跨人恢复。跨人双行不返回体力候选，单查首行保留弱参考。其余逐题对照。 |
| S8B | 09B 和 10B | 按节点选择撤销与按先到、坐标、下游顺序争用分别有正反演算和创作包对照，标明依据缺口。评测包不含创作派生。 |
| S8C | 两种包及冻结九稿 | 重建、验包、失败关闭、实际默认复验和候选差异分别留证。 |

## References

- [基线](../../../../../kb/capabilities/v29/REVIEW.md) 和 [E09](../epic-capability-graph.md) 的覆盖矩阵。
