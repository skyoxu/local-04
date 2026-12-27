---
type: "epic"
title: "E08 GDD 事后核对与隔离"
parent: "initiative-local-04"
covers: ["CAP-15"]
okrs: ["OKR-1", "OKR-3"]
invariants: ["INV-1", "INV-2", "INV-4", "INV-10", "INV-11", "INV-17", "INV-19", "INV-20"]
sources: ["_bmad-output/initiative-local-04/initiative-local-04.md", "_bmad-output/initiative-local-04/prd-local-04/prd-local-04.md", "local-04-knowledge-prd-v0.2.md", "docs/adr/ADR-0037-local-kb-consumer-baseline.md", "docs/adr/ADR-0039-local-gdd-isolated-views.md"]
companions: ["_bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md"]
after: []
refined: true
risk: "high"
---

# E08 GDD 事后核对与隔离

## Description

从已保存原段查明资料出处，独立重开创作或评测视图。依据 [v0.2](../../../../local-04-knowledge-prd-v0.2.md) §2.1、2.2、8.1。

## Outcome

首轮提取、改稿和 H1 签认归 Local 01。T08 同稿与 T09 业务接收分开记录。

## OKRs

按 [PRD 的当期读法](../../prd-local-04/prd-local-04.md#okrs) 核对。原分档仅作首轮历史提议，不是本次发布门槛。

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
|---|---|---|---|---|---|---|---|
| OKR-1 | ④侧验收覆盖：上游 §4 中归属④的验收部分（PRD Acceptance traceability）有自动化测试或记录证据的比例；分母不含“受 OQ-5 阻塞”或“延后”子项，这些子项单列 | 0 | 100% 的“④完整”行 | 100% 的“④完整”行 + 100% 的“④部分”行的④侧 | Good + 受阻与延后子项全部关闭，且①或②的一端以真实集成测试消费一致性夹具 | 每个 epic 关闭时汇总 `logs/` 证据 | S1, S2 |
| OKR-3 | 结果状态可区分：PRD 结果状态封闭枚举中每个状态有夹具测试的比例 | 0 | 100%，每种状态至少一条夹具 | 100%，且同一快照重复运行 100 次的规范化 JSON 输出（不含时间戳与绝对路径）逐字节一致 | Good + ①、②两端各有一条集成测试读取同一夹具 | 单元测试 + 确定性重复测试，每次 CI | S1, S2 |

## Invariants

- **INV-1 — 查询只读:** `local-kb` 查询入口 shall 不写入目标游戏项目的任何文件。
- **INV-2 — 精确版本:** IF 请求的 `id@version` 在所选快照中未登记，THEN `local-kb open` shall 返回 `id_missing` 或 `version_missing` 并附已查范围，不返回近似版本。
- **INV-4 — 结果确定:** `local-kb` shall 对相同快照与相同输入返回相同候选及相同顺序，并在结果中回显所用快照 ID。
- **INV-10 — 离线可用:** `local-kb` shall 只用本机快照与固定归档完成查询与重开。
- **INV-11 — 出处固定:** 每个条目 shall 携带来源仓库或数据集、固定修订与许可/署名信息。
- **INV-17 — 模式隔离:** IF 模式不符、回执或摘要不可信、评测包混入 A2Z 整源、派生数据或污染关联，或隔离不可证，THEN 读取器 shall 停止相应读取或评测，禁止换包或回退通用目录。
- **INV-19 — 建议与决定:** 查询、评测与推导入口 shall 只返回参考及依据，不自动采纳、发布、改稿、指定主项或签认。
- **INV-20 — 独立运行:** 已分发内容的读取、启动与固定重开 shall 独立于 `logs/`、评测集及开发缓存。

## Requirements

- **E08-REQ-01 — 事后核词:** WHEN 提交原稿中拒收物品的句子，GDD 读取器 shall 返回带来源的候选。
- **E08-REQ-02 — 原版回查:** WHEN 按历史快照打开视觉引用，只读入口 shall 按固定条目返回来源或缺件状态。
- **E08-REQ-03 — 快照隔离:** IF 指定快照缺失，THEN 读取器 shall 报告 snapshot_missing。
- **E08-REQ-04 (OKR-3) — 结果复验:** WHEN 回放 18 个共享样例，复验程序 shall 逐例比对十类状态及退出码。
- **E08-REQ-05 — 清点:** WHEN 按固定修订清点五源，维护端 shall 按来源记录原始分母、排除与保留理由。
- **E08-REQ-06 — 派生污染:** IF 直接或传递来源包含 A2Z，THEN 隔离构建 shall 在生成评测视图、索引和打分前排除污染项。
- **E08-REQ-07 — 无法证明:** IF 过滤依据缺失或错误，THEN 读取器 shall 停止隔离评测。
- **E08-REQ-08 (OKR-1) — 核验模式:** WHEN 比较两个交付视图，校验器 shall 分别检查快照和过滤摘要。

## Story Coverage Matrix

| Story | Slice | Requirements Covered | Binding Invariants | OKRs Moved |
|---|---|---|---|---|
| **S1** | 原稿核对与视觉回查 | E08-REQ-01, E08-REQ-02, E08-REQ-03, E08-REQ-04 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1, OKR-3 |
| **S2** | 全源清点和派生隔离 | E08-REQ-05, E08-REQ-06, E08-REQ-07, E08-REQ-08 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1, OKR-3 |

## Done when

- 原稿核对与视觉回查。命中退出 0，不改原句。指定快照缺失时退出 3，不用当前快照。
- 全源清点和派生隔离。对照冻结清单和出处，不把压缩包数当任务数。核对排除整源、重复、传递和混合关系后才建索引、打分、排序和截断。
- 对照 OKR-1、OKR-3 保留上述回归条件和消费者边界。入口、输入版本、实测与待验分列，不以通过数量替代失败分支。

## Boundaries

- Non-goal: 首轮提取、改稿和 H1 签认归 Local 01。T08 同稿与 T09 业务接收分开记录。
- Touch point: S1 复用 1.3, 3.2 的固定输入。详见下方依赖说明。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, Capabilities
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, Epic map
- upstream — local-04-knowledge-prd-v0.2.md §2.1、2.2、8.1
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- decision — docs/adr/ADR-0037-local-kb-consumer-baseline.md
- decision — docs/adr/ADR-0039-local-gdd-isolated-views.md

## Notes

- Decision: 2026-12-27 由 v0.2 及已授权的增量对账补入。原段核对复用 v1 共享契约和视觉版本。五源隔离可独立复验。既有实测保留原时间与口径，新票不追记为历史实施。
- Decision: 2026-12-27 拆分命中与快照缺失的退出码，补 H1 零引用和原稿视角切换。
