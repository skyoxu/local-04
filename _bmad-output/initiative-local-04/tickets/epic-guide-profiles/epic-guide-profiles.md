---
type: "epic"
title: "E12 双语指南与八维机制资料"
parent: "initiative-local-04"
covers: ["CAP-19"]
okrs: ["OKR-1", "OKR-2"]
invariants: ["INV-2", "INV-4", "INV-10", "INV-11", "INV-13", "INV-17", "INV-19"]
sources: ["_bmad-output/initiative-local-04/initiative-local-04.md", "_bmad-output/initiative-local-04/prd-local-04/prd-local-04.md", "local-04-knowledge-prd-v0.2.md", "docs/adr/ADR-0051-guide-expansion.md", "docs/adr/ADR-0048-mechanic-candidates.md", "docs/adr/ADR-0049-mechanic-revision.md", "docs/adr/ADR-0052-mechanics-depth.md"]
companions: ["_bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md"]
after: []
refined: true
risk: "medium"
---

# E12 双语指南与八维机制资料

## Description

按类型、章节和工程约束双向定位固定版本的候选资料。依据 [v0.2](../../../../local-04-knowledge-prd-v0.2.md) §2.3、4.1、8.1。

## Outcome

中英文词表用于检索，不做界面国际化。不得用类型标签代替实现结论。

## OKRs

按 [PRD 的当期读法](../../prd-local-04/prd-local-04.md#okrs) 核对。原分档仅作首轮历史提议，不是本次发布门槛。

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
|---|---|---|---|---|---|---|---|
| OKR-1 | ④侧验收覆盖：上游 §4 中归属④的验收部分（PRD Acceptance traceability）有自动化测试或记录证据的比例；分母不含“受 OQ-5 阻塞”或“延后”子项，这些子项单列 | 0 | 100% 的“④完整”行 | 100% 的“④完整”行 + 100% 的“④部分”行的④侧 | Good + 受阻与延后子项全部关闭，且①或②的一端以真实集成测试消费一致性夹具 | 每个 epic 关闭时汇总 `logs/` 证据 | S1, S2 |
| OKR-2 | 首轮目录规模：已入库且通过本仓校验的条目数（按种类） | 0 | 1 模板、1 模块、1 配方、5 排错、5 工具、24 类型指南（`docs/game-type-guides/` 中除 `README.md` 与 `game-types.csv` 外的 24 份）、2 候选骨架（卡牌战斗、格子探索）、6 Capability 词条、1 视觉参考 | Passable + 3 轻预设 + 12 Capability 词条 | Good + 3 个官方 Demo 模块（至少 1 个含动画或声音） | 目录校验 CLI 统计，epic 关闭时读 | S1, S2 |

## Invariants

- **INV-2 — 精确版本:** IF 请求的 `id@version` 在所选快照中未登记，THEN `local-kb open` shall 返回 `id_missing` 或 `version_missing` 并附已查范围，不返回近似版本。
- **INV-4 — 结果确定:** `local-kb` shall 对相同快照与相同输入返回相同候选及相同顺序，并在结果中回显所用快照 ID。
- **INV-10 — 离线可用:** `local-kb` shall 只用本机快照与固定归档完成查询与重开。
- **INV-11 — 出处固定:** 每个条目 shall 携带来源仓库或数据集、固定修订与许可/署名信息。
- **INV-13 — 无模型决定:** `local-kb` shall 以确定性规则产生候选，不调用模型。
- **INV-19 — 建议与决定:** 查询、评测与推导入口 shall 只返回参考及依据，不自动采纳、发布、改稿、指定主项或签认。

- **INV-17 — 模式隔离:** IF 模式不符、回执或摘要不可信、评测包混入 A2Z 整源、派生数据或污染关联，或隔离不可证，THEN 读取器 shall 停止相应读取或评测，禁止换包或回退通用目录。

## Requirements

- **E12-REQ-01 — 术语:** WHEN 按中英文主类型或登记别名查询，目录 shall 返回命中指南及实际筛选范围。
- **E12-REQ-02 — 分页:** WHEN 省略条数限制查询 44 份指南，入口 shall 返回前 20 条并标明截断。
- **E12-REQ-03 — 筛选:** IF 已选范围无匹配，THEN 目录 shall 返回空结果及范围。
- **E12-REQ-04 (OKR-2) — 统计口径:** WHEN 按主目录版本复核指南，对账表 shall 区分原始 24 份与后补 20 份。
- **E12-REQ-05 — 八维声明:** WHEN 核对骨架及轻预设，校验器 shall 检查空间、时间、输入、运动与物理、镜头、集成、循环与资源规则。
- **E12-REQ-06 — 可追溯:** WHEN 给定指南或骨架的固定引用，候选入口 shall 双向定位对应章节和角色资格。
- **E12-REQ-07 — 拒绝漂移:** IF 关联断裂、摘要变化或版本错误，THEN 校验器 shall 停止该版本读取。
- **E12-REQ-08 (OKR-1) — 分母:** WHEN 验证 v4 候选包，核验输出 shall 分别报告资料类型。

## Story Coverage Matrix

| Story | Slice | Requirements Covered | Binding Invariants | OKRs Moved |
|---|---|---|---|---|
| **S1** | 从中英文术语定位指南与依据 | E12-REQ-01, E12-REQ-02, E12-REQ-03, E12-REQ-04 | INV-2, INV-4, INV-10, INV-11, INV-13, INV-19 | OKR-1, OKR-2 |
| **S2** | 按固定引用反查八维资料及关联 | E12-REQ-05, E12-REQ-06, E12-REQ-07, E12-REQ-08 | INV-2, INV-4, INV-10, INV-11, INV-13, INV-17, INV-19 | OKR-1, OKR-2 |

## Done when

- 从中英文术语定位指南与依据。策略与 Strategy 对照，查询不修改 24 份原始资料。无扩大后的默认候选，空可见范围不泄露计数。
- 按固定引用反查八维资料及关联。逐维检查取值约束、作用域与拒绝条件，重生不冒充复位。不使用新包替换历史值，保留主目录的发布状态。
- 对照 OKR-1、OKR-2 保留上述回归条件和消费者边界。入口、输入版本、实测与待验分列，不以通过数量替代失败分支。

## Boundaries

- Non-goal: 中英文词表用于检索，不做界面国际化。不得用类型标签代替实现结论。
- Touch point: S1 复用 5.1 的固定输入。详见下方依赖说明。
- Touch point: S2 复用 1, 5.2, 9.3 的固定输入。详见下方依赖说明。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, Capabilities
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, Epic map
- upstream — local-04-knowledge-prd-v0.2.md §2.3、4.1、8.1
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- decision — docs/adr/ADR-0051-guide-expansion.md
- decision — docs/adr/ADR-0048-mechanic-candidates.md
- decision — docs/adr/ADR-0049-mechanic-revision.md
- decision — docs/adr/ADR-0052-mechanics-depth.md

## Notes

- Decision: 2026-12-27 由 v0.2 及已授权的增量对账补入。以原指南为基础查词，反查再用骨架和创作能力图。既有实测保留原时间与口径，新票不追记为历史实施。
- Decision: 2026-12-27 补隔离模式和三类取值，逐条核对关联依据。
