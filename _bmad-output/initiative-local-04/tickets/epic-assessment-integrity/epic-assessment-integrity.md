---
type: "epic"
title: "E15 评测隔离与可复现性"
parent: "initiative-local-04"
covers: ["CAP-22"]
okrs: ["OKR-1", "OKR-3"]
invariants: ["INV-2", "INV-4", "INV-10", "INV-11", "INV-17", "INV-19", "INV-20"]
sources: ["_bmad-output/initiative-local-04/initiative-local-04.md", "_bmad-output/initiative-local-04/prd-local-04/prd-local-04.md", "local-04-knowledge-prd-v0.2.md", "docs/adr/ADR-0053-mechanic-inference.md", "docs/adr/ADR-0056-mechanic-semantic.md", "docs/adr/ADR-0057-mechanic-hybrid.md", "docs/adr/ADR-0065-mechanic-evidence.md", "docs/adr/ADR-0064-mechanic-scope.md"]
companions: ["_bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md"]
after: []
refined: true
risk: "high"
---

# E15 评测隔离与可复现性

## Description

按同稿、同条件和冻结口径解释算法收益、损失和不可判定项。依据 [v0.2](../../../../local-04-knowledge-prd-v0.2.md) §2.1、2.3、6、8.1。

## Outcome

历史回放不得重新宣称盲测。AI 预标不能代替人工金标或跨仓签认。

## OKRs

按 [PRD 的当期读法](../../prd-local-04/prd-local-04.md#okrs) 核对。原分档仅作首轮历史提议，不是本次发布门槛。

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
|---|---|---|---|---|---|---|---|
| OKR-1 | ④侧验收覆盖：上游 §4 中归属④的验收部分（PRD Acceptance traceability）有自动化测试或记录证据的比例；分母不含“受 OQ-5 阻塞”或“延后”子项，这些子项单列 | 0 | 100% 的“④完整”行 | 100% 的“④完整”行 + 100% 的“④部分”行的④侧 | Good + 受阻与延后子项全部关闭，且①或②的一端以真实集成测试消费一致性夹具 | 每个 epic 关闭时汇总 `logs/` 证据 | S1, S2 |
| OKR-3 | 结果状态可区分：PRD 结果状态封闭枚举中每个状态有夹具测试的比例 | 0 | 100%，每种状态至少一条夹具 | 100%，且同一快照重复运行 100 次的规范化 JSON 输出（不含时间戳与绝对路径）逐字节一致 | Good + ①、②两端各有一条集成测试读取同一夹具 | 单元测试 + 确定性重复测试，每次 CI | S1, S2 |

## Invariants

- **INV-2 — 精确版本:** IF 请求的 `id@version` 在所选快照中未登记，THEN `local-kb open` shall 返回 `id_missing` 或 `version_missing` 并附已查范围，不返回近似版本。
- **INV-4 — 结果确定:** `local-kb` shall 对相同快照与相同输入返回相同候选及相同顺序，并在结果中回显所用快照 ID。
- **INV-10 — 离线可用:** `local-kb` shall 只用本机快照与固定归档完成查询与重开。
- **INV-11 — 出处固定:** 每个条目 shall 携带来源仓库或数据集、固定修订与许可/署名信息。
- **INV-17 — 模式隔离:** IF 模式不符、回执或摘要不可信、评测包混入 A2Z 整源、派生数据或污染关联，或隔离不可证，THEN 读取器 shall 停止相应读取或评测，禁止换包或回退通用目录。
- **INV-19 — 建议与决定:** 查询、评测与推导入口 shall 只返回参考及依据，不自动采纳、发布、改稿、指定主项或签认。
- **INV-20 — 独立运行:** 已分发内容的读取、启动与固定重开 shall 独立于 `logs/`、评测集及开发缓存。

## Requirements

- **E15-REQ-01 — 冻结输入:** WHEN 重算固定 100 稿和跨来源测试，评测器 shall 核对输入及标注身份。
- **E15-REQ-02 — 无可靠标签:** IF 某一维没有可判定标签，THEN 计分器 shall 从该维分母排除该稿。
- **E15-REQ-03 (OKR-1) — 同稿口径:** WHEN 核对 T08 与机制评测，报告 shall 分列整稿、片段以及未通过核验的数量。
- **E15-REQ-04 — 隔离:** WHEN 首次计分前确定样本，评测记录 shall 保留来源修订、许可、正文摘要及预标身份。
- **E15-REQ-05 — 污染:** IF 正文重复、标签或程序身份偏移，THEN 复验工具 shall 拒绝不相符的批次。
- **E15-REQ-06 (OKR-3) — 测量:** WHEN 重放已封存的 24 份自然样本和 12 份分层材料，报告 shall 分别记录首位、前三和损失。

## Story Coverage Matrix

| Story | Slice | Requirements Covered | Binding Invariants | OKRs Moved |
|---|---|---|---|---|
| **S1** | 同稿基线与跨来源分母 | E15-REQ-01, E15-REQ-02, E15-REQ-03 | INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1, OKR-3 |
| **S2** | 分列自然组、分层组与已知回归 | E15-REQ-04, E15-REQ-05, E15-REQ-06 | INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1, OKR-3 |

## Done when

- 同稿基线与跨来源分母。相同原文、分组、目录、限制和版本，报告逐稿差异。其他维度独立计分，不把未知算命中或失败。
- 分列自然组、分层组与已知回归。分层组排除自然组及既往项目，分开记录中英文和未定项。保留错误尝试和旧结果，不覆盖原回执。
- 对照 OKR-1、OKR-3 保留上述回归条件和消费者边界。入口、输入版本、实测与待验分列，不以通过数量替代失败分支。

## Boundaries

- Non-goal: 历史回放不得重新宣称盲测。AI 预标不能代替人工金标或跨仓签认。
- Touch point: S1 复用 9.3, 14.3 的固定输入。详见下方依赖说明。
- Touch point: S2 复用 1 的固定输入。详见下方依赖说明。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, Capabilities
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, Epic map
- upstream — local-04-knowledge-prd-v0.2.md §2.1、2.3、6、8.1
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- decision — docs/adr/ADR-0053-mechanic-inference.md
- decision — docs/adr/ADR-0056-mechanic-semantic.md
- decision — docs/adr/ADR-0057-mechanic-hybrid.md
- decision — docs/adr/ADR-0065-mechanic-evidence.md
- decision — docs/adr/ADR-0064-mechanic-scope.md

## Notes

- Decision: 2026-12-27 由 v0.2 及已授权的增量对账补入。先按固定分发包和检索程序确定可比较分母，再重放两组样本。既有实测保留原时间与口径，新票不追记为历史实施。
- Decision: 2026-12-27 分列 GDD 与机制回放、T08、冻结批次及实际隔离条件。
