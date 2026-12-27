---
type: "epic"
title: "E13 组合推导与兼容性"
parent: "initiative-local-04"
covers: ["CAP-20"]
okrs: ["OKR-1", "OKR-3"]
invariants: ["INV-2", "INV-4", "INV-10", "INV-13", "INV-18", "INV-19"]
sources: ["_bmad-output/initiative-local-04/initiative-local-04.md", "_bmad-output/initiative-local-04/prd-local-04/prd-local-04.md", "local-04-knowledge-prd-v0.2.md", "docs/adr/ADR-0052-mechanics-depth.md", "docs/adr/ADR-0053-mechanic-inference.md", "docs/adr/ADR-0054-mechanic-adaptation.md", "docs/adr/ADR-0055-mechanic-pairing.md"]
companions: ["_bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md"]
after: []
refined: true
risk: "high"
---

# E13 组合推导与兼容性

## Description

用固定成员与约束解释可组合、存在冲突或尚不能确定的原因。依据 [v0.2](../../../../local-04-knowledge-prd-v0.2.md) §2.3、7、8.1。

## Outcome

仅出草稿，不写项目、不改变已签体验，不解锁 H2。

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
- **INV-13 — 无模型决定:** `local-kb` shall 以确定性规则产生候选，不调用模型。
- **INV-18 — 宿主与状态:** 宿主 shall 控制全局输入、主循环、时钟和玩法字段的唯一写入权，表现模块的写入范围限于本地表现、音频与缓存。
- **INV-19 — 建议与决定:** 查询、评测与推导入口 shall 只返回参考及依据，不自动采纳、发布、改稿、指定主项或签认。

## Requirements

- **E13-REQ-01 — 成员选择:** WHEN 重开 arena_run@0.1.0，组合入口 shall 给出必要成员、可选叶节点与固定依赖。
- **E13-REQ-02 — 所有者冲突:** IF 宿主、状态写入、复位或事件签名不相容，THEN 组合器 shall 拒绝冲突方案。
- **E13-REQ-03 (OKR-1) — 宿主责任:** WHEN 检查有效组合的接线，核验输出 shall 注明输入与时钟所有者。
- **E13-REQ-04 — 行为依据:** WHEN 同一原段有多种可能的实现，推导器 shall 保留可追溯的主次候选和歧义。
- **E13-REQ-05 — 前置阻断:** IF 拓扑不支持或存在未决硬约束，THEN 兼容检查 shall 阻止产生可执行装配。
- **E13-REQ-06 (OKR-3) — 旧版可查:** WHEN 按历史版本重开同一请求，回放程序 shall 分版本核对候选及策略。

## Story Coverage Matrix

| Story | Slice | Requirements Covered | Binding Invariants | OKRs Moved |
|---|---|---|---|---|
| **S1** | 核对组合成员及生命周期 | E13-REQ-01, E13-REQ-02, E13-REQ-03 | INV-2, INV-4, INV-10, INV-13, INV-18, INV-19 | OKR-1, OKR-3 |
| **S2** | 从原段推导变体并解释兼容性 | E13-REQ-04, E13-REQ-05, E13-REQ-06 | INV-2, INV-4, INV-10, INV-13, INV-18, INV-19 | OKR-1, OKR-3 |

## Done when

- 核对组合成员及生命周期。单删可选项撤接线与生命周期。缺必选或混删拒绝整个计划，无计划输出。核正反查一致。不得用覆盖次序隐藏冲突，不分配项目采纳结论。
- 从原段推导变体并解释兼容性。复查变体固定版本、输入、状态和资源，不以顺序选定唯一主项。不得给出可执行的初始化、结算或销毁顺序。
- 对照 OKR-1、OKR-3 保留上述回归条件和消费者边界。入口、输入版本、实测与待验分列，不以通过数量替代失败分支。

## Boundaries

- Non-goal: 仅出草稿，不写项目、不改变已签体验，不解锁 H2。
- Touch point: S1 复用 12.2 的固定输入。详见下方依赖说明。
- Touch point: S2 复用 1 的固定输入。详见下方依赖说明。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, Capabilities
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, Epic map
- upstream — local-04-knowledge-prd-v0.2.md §2.3、7、8.1
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- decision — docs/adr/ADR-0052-mechanics-depth.md
- decision — docs/adr/ADR-0053-mechanic-inference.md
- decision — docs/adr/ADR-0054-mechanic-adaptation.md
- decision — docs/adr/ADR-0055-mechanic-pairing.md

## Notes

- Decision: 2026-12-27 由 v0.2 及已授权的增量对账补入。先确认 v4 的成员和宿主资料，再以固定成员应用配对策略。既有实测保留原时间与口径，新票不追记为历史实施。
- Decision: 2026-12-27 补叶节点删除、草稿冲突和控制权待定。
