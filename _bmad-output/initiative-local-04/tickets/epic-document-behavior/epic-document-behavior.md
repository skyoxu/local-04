---
type: "epic"
title: "E14 整稿行为证据检索"
parent: "initiative-local-04"
covers: ["CAP-21"]
okrs: ["OKR-1", "OKR-3"]
invariants: ["INV-1", "INV-2", "INV-4", "INV-10", "INV-13", "INV-19", "INV-20"]
sources: ["_bmad-output/initiative-local-04/initiative-local-04.md", "_bmad-output/initiative-local-04/prd-local-04/prd-local-04.md", "local-04-knowledge-prd-v0.2.md", "docs/adr/ADR-0056-mechanic-semantic.md", "docs/adr/ADR-0057-mechanic-hybrid.md", "docs/adr/ADR-0058-mechanic-review.md", "docs/adr/ADR-0059-mechanic-document.md", "docs/adr/ADR-0060-mechanic-precision.md", "docs/adr/ADR-0061-mechanic-context.md", "docs/adr/ADR-0062-mechanic-chains.md", "docs/adr/ADR-0063-mechanic-roles.md", "docs/adr/ADR-0064-mechanic-scope.md", "docs/adr/ADR-0065-mechanic-evidence.md"]
companions: ["_bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md"]
after: []
refined: true
risk: "high"
---

# E14 整稿行为证据检索

## Description

从中英文 GDD 的局部证据解释候选、原文位置、排序和未决限制。依据 [v0.2](../../../../local-04-knowledge-prd-v0.2.md) §2.3、7、8.1。

## Outcome

实测改进与产品约束分别呈现。暂缓 Embedding，禁止从评测答案反推候选。

## OKRs

按 [PRD 的当期读法](../../prd-local-04/prd-local-04.md#okrs) 核对。原分档仅作首轮历史提议，不是本次发布门槛。

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
|---|---|---|---|---|---|---|---|
| OKR-1 | ④侧验收覆盖：上游 §4 中归属④的验收部分（PRD Acceptance traceability）有自动化测试或记录证据的比例；分母不含“受 OQ-5 阻塞”或“延后”子项，这些子项单列 | 0 | 100% 的“④完整”行 | 100% 的“④完整”行 + 100% 的“④部分”行的④侧 | Good + 受阻与延后子项全部关闭，且①或②的一端以真实集成测试消费一致性夹具 | 每个 epic 关闭时汇总 `logs/` 证据 | S1, S2, S3 |
| OKR-3 | 结果状态可区分：PRD 结果状态封闭枚举中每个状态有夹具测试的比例 | 0 | 100%，每种状态至少一条夹具 | 100%，且同一快照重复运行 100 次的规范化 JSON 输出（不含时间戳与绝对路径）逐字节一致 | Good + ①、②两端各有一条集成测试读取同一夹具 | 单元测试 + 确定性重复测试，每次 CI | S1, S2, S3 |

## Invariants

- **INV-1 — 查询只读:** `local-kb` 查询入口 shall 不写入目标游戏项目的任何文件。
- **INV-2 — 精确版本:** IF 请求的 `id@version` 在所选快照中未登记，THEN `local-kb open` shall 返回 `id_missing` 或 `version_missing` 并附已查范围，不返回近似版本。
- **INV-4 — 结果确定:** `local-kb` shall 对相同快照与相同输入返回相同候选及相同顺序，并在结果中回显所用快照 ID。
- **INV-10 — 离线可用:** `local-kb` shall 只用本机快照与固定归档完成查询与重开。
- **INV-13 — 无模型决定:** `local-kb` shall 以确定性规则产生候选，不调用模型。
- **INV-19 — 建议与决定:** 查询、评测与推导入口 shall 只返回参考及依据，不自动采纳、发布、改稿、指定主项或签认。

- **INV-20 — 独立运行:** 已分发内容的读取、启动与固定重开 shall 独立于 `logs/`、评测集及开发缓存。

## Requirements

- **E14-REQ-01 — 混合检索:** WHEN 中英文同一行为分别查询，读取器 shall 保留确定性依据及补充证据位置。
- **E14-REQ-02 — 非玩法:** IF 仅有美术描述或重复名词，THEN 复核器 shall 抑制无行为依据的主项。
- **E14-REQ-03 (OKR-3) — 分层复核:** WHEN 同一稿件以固定模式重复检索，回放程序 shall 分列原始与展开视图。
- **E14-REQ-04 — 整稿:** WHEN 关键操作位于长文后段或同节相邻行，读取器 shall 保留可回查的全文证据位置。
- **E14-REQ-05 — 技术语境:** IF 仅有路径、标识符或代码，THEN 读取器 shall 排除技术文本造成的玩法命中。若同句另有独立行为证据且无阻断、有空位，则仅按该证据补入并保留坐标。
- **E14-REQ-06 — 链路断点:** IF 遇到否定、话题切换或不满足动作条件，THEN 证据组合 shall 停止延伸。
- **E14-REQ-07 (OKR-1) — 历史反例:** WHEN 重放 GLB 与五份历史漏检，对照报告 shall 保留每稿得失和未解决项。
- **E14-REQ-08 — 控制权:** WHEN 玩家手动移动且系统只辅助攻击，复核器 shall 把手动操控保留为独立证据。
- **E14-REQ-09 — 生效范围:** WHEN 同稿含未来联机及当前允许的单机路径，模式读取器 shall 单列现行约束。
- **E14-REQ-10 — 设备限制:** IF 存在现行联机或设备硬缺口，THEN 候选检查 shall 阻止待决组合的执行步骤。
- **E14-REQ-11 (OKR-3) — 撤销证据:** WHEN 原主项因证据不足被移除，结果生成器 shall 重新核定所有派生引用。

## Story Coverage Matrix

| Story | Slice | Requirements Covered | Binding Invariants | OKRs Moved |
|---|---|---|---|---|
| **S1** | 合并确定性与词面证据 | E14-REQ-01, E14-REQ-02, E14-REQ-03 | INV-1, INV-2, INV-4, INV-10, INV-13, INV-19 | OKR-1, OKR-3 |
| **S2** | 在整稿中区分行为链和技术语境 | E14-REQ-04, E14-REQ-05, E14-REQ-06, E14-REQ-07 | INV-1, INV-2, INV-4, INV-10, INV-13, INV-19 | OKR-1, OKR-3 |
| **S3** | 核对控制权、现行模式和结果证据 | E14-REQ-08, E14-REQ-09, E14-REQ-10, E14-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-13, INV-19, INV-20 | OKR-1, OKR-3 |

## Done when

- 合并确定性与词面证据。复核精确命中、跨句行为与原始顺序。重复词不冒充独立动作，否定和无关段落不补证。
- 在整稿中区分行为链和技术语境。校验中文偏移、表格、箭头、数字范围和主循环权重。同句另有自然语言行为时可恢复，不能跨无关章节补证。
- 核对控制权、现行模式和结果证据。自动攻击不独占主项，驾驶需要驾驶对象和操作，背景音乐不等于节拍输入。Paper Star 保留projectile 首位、offline、partial 与 network_authority。缺口优先，不生成配对或生命周期计划。
- 对照 OKR-1、OKR-3 保留上述回归条件和消费者边界。入口、输入版本、实测与待验分列，不以通过数量替代失败分支。

## Boundaries

- Non-goal: 实测改进与产品约束分别呈现。暂缓 Embedding，禁止从评测答案反推候选。
- Touch point: S1 复用 13.2 的固定输入。详见下方依赖说明。
- Touch point: S2 复用 1 的固定输入。详见下方依赖说明。
- Touch point: S3 复用 2 的固定输入。详见下方依赖说明。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, Capabilities
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, Epic map
- upstream — local-04-knowledge-prd-v0.2.md §2.3、7、8.1
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- decision — docs/adr/ADR-0056-mechanic-semantic.md
- decision — docs/adr/ADR-0057-mechanic-hybrid.md
- decision — docs/adr/ADR-0058-mechanic-review.md
- decision — docs/adr/ADR-0059-mechanic-document.md
- decision — docs/adr/ADR-0060-mechanic-precision.md
- decision — docs/adr/ADR-0061-mechanic-context.md
- decision — docs/adr/ADR-0062-mechanic-chains.md
- decision — docs/adr/ADR-0063-mechanic-roles.md
- decision — docs/adr/ADR-0064-mechanic-scope.md
- decision — docs/adr/ADR-0065-mechanic-evidence.md

## Notes

- Decision: 2026-12-27 由 v0.2 及已授权的增量对账补入。以兼容性约束为前置，从词面检索到整稿再核控制权。既有实测保留原时间与口径，新票不追记为历史实施。
- Decision: 2026-12-27 拆分代码、独立行为证据、当前联机和未来联机，补离线重开及撤销引用。
