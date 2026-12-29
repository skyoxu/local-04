---
id: 10
type: story
title: "Graph event retrieval"
parent: epic-capability-graph
covers: [E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0043-query-evidence.md, docs/adr/ADR-0044-bounded-evidence.md, docs/adr/ADR-0045-definition-contrast.md]
after: [9]
refined: true
hitl: false
risk: high
---

# Graph event retrieval

## Description

2026-12-29 用户确认按 v2.11 的四步建议继续。基于两份 v2.11 固定离线包，按同一视图中的机制定义和直接支持关系生成通用检索入口，解析事件后按用户语言返回原文依据。范围和限制见 [前序审核](../../../../../kb/capabilities/v211/REVIEW.md)。未授权改变默认入口、修改兄弟仓、发布或签认。

## Requirements

- **E09-REQ-05** 作品反查、词条、档位、来源和层级限制优先，不因事件识别扩大范围。
- **E09-REQ-06** 新事件须有可追溯动作、对象与必要的状态、条件、数量或时间证据。只使用同一快照的定义及直接支持边，已有跨行契约保留。
- **E09-REQ-07** 作用相反、对象改变、否定、引语和分栏不能补齐证据。友军减伤不得变成范围攻击，真正的范围伤害仍可定位。
- **E09-REQ-08** 既有反例及未知语义保持。
- **E09-REQ-09** 双模式独立复建，可信锚校验到实际包与读取器。
- **E09-REQ-10** 错模式、错快照、错摘要或被替换的包须拒绝。
- **E09-REQ-11** 分开报告覆盖、原句与整稿召回、强候选正确性、负控与新版差异，保留实际分母。

## Constraints

沿用 E09 不变量。不引入新来源、Embedding、i18n 或 H2，不使用项目身份、稿件关键词特例和题目答案。旧 48 份均属已见材料。本次新评测仅使用本地未见原文，候选冻结后才允许开发方读取标签，不按命中率反调。没有满分门槛。未见稿不足须报告实际数量。正式入口保持 v2.10。

## Verification

| ID | 验证 | 预期 |
|---|---|---|
| S10A | 定义与直接支持关系清点及无效绑定 | 同模式有效定义才有入口，不能通过邻居猜测等价 |
| S10B | 双语事件与反向、换主体、换条件、缺词、分页反例 | 强候选可回指同行原词，证据不够允许不命中 |
| S10C | 双模式、历史回归、原件重开、已见两组 24 份 | 技术回放与实测语义差异分列，保留旧快照 |
| S10D | 新的本地留出，目标中文英文各 12 份 | 区分实际触发和目标命中，给出原始结果和限制，无触发不计满分 |

## Notes

实施只涉及本仓检索、验证和两个新版本包。外部契约和数据集不变。基线由 9.9 的封存清单与当前 HEAD 共同界定，禁止覆盖原始评测。

## References

- [E09](../epic-capability-graph.md)、[上一版](../../../../../kb/capabilities/v211/README.md)。
