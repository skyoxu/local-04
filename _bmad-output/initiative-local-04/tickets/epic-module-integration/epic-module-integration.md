---
type: "epic"
title: "E11 原子模块接入契约"
parent: "initiative-local-04"
covers: ["CAP-18"]
okrs: ["OKR-1", "OKR-4"]
invariants: ["INV-1", "INV-2", "INV-7", "INV-12", "INV-15", "INV-18"]
sources: ["_bmad-output/initiative-local-04/initiative-local-04.md", "_bmad-output/initiative-local-04/prd-local-04/prd-local-04.md", "local-04-knowledge-prd-v0.2.md", "docs/adr/ADR-0050-module-contract.md"]
companions: ["_bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md"]
after: []
refined: true
risk: "high"
---

# E11 原子模块接入契约

## Description

让宿主能按驱动、时钟和状态筛选模块，复制完整资源并验证接入。依据 [v0.2](../../../../local-04-knowledge-prd-v0.2.md) §3.1–3.4、8.3。

## Outcome

沿用两份候选与既有配方。项目 H4、批次与实际接收由 Local 02 负责。

## OKRs

按 [PRD 的当期读法](../../prd-local-04/prd-local-04.md#okrs) 核对。原分档仅作首轮历史提议，不是本次发布门槛。

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
|---|---|---|---|---|---|---|---|
| OKR-1 | ④侧验收覆盖：上游 §4 中归属④的验收部分（PRD Acceptance traceability）有自动化测试或记录证据的比例；分母不含“受 OQ-5 阻塞”或“延后”子项，这些子项单列 | 0 | 100% 的“④完整”行 | 100% 的“④完整”行 + 100% 的“④部分”行的④侧 | Good + 受阻与延后子项全部关闭，且①或②的一端以真实集成测试消费一致性夹具 | 每个 epic 关闭时汇总 `logs/` 证据 | S1, S2 |
| OKR-4 | Windows 4.5.1 验证深度：模板与模块在 Windows Godot 4.5.1 上通过的验证层级 | 上游仅 Linux 4.7.2 | 导入 + headless 冒烟（按下/释放/左击计数 1、1、2）通过 | Passable + 导出 PCK 并从包启动；两个同级工程依次导出各自可辨认 | Good + 导出 EXE、桌面交互复核、本版最小场景实拍截图 | Godot CLI 运行日志入 `logs/`，E02/E04 关闭时读 | S2 |

## Invariants

- **INV-1 — 查询只读:** `local-kb` 查询入口 shall 不写入目标游戏项目的任何文件。
- **INV-2 — 精确版本:** IF 请求的 `id@version` 在所选快照中未登记，THEN `local-kb open` shall 返回 `id_missing` 或 `version_missing` 并附已查范围，不返回近似版本。
- **INV-7 — 发布权:** IF 一次 `published` 或 `retired` 状态变更缺少管理员决定记录，THEN 维护入口 shall 拒绝该变更。
- **INV-12 — 验证分记:** 每条验证记录 shall 分别标明引擎版本、操作系统与运行方式。
- **INV-15 — 宿主边界:** ④交付的全部 GDScript 与 C# 模板工程、模块最小宿主与配方参考场景 shall 遵守 AGENTS 宿主边界（仅 `res://`/`user://`、仅 HTTPS、`ALLOWED_EXTERNAL_HOSTS`、`GD_OFFLINE_MODE`、禁止动态加载外部代码）。
- **INV-18 — 宿主与状态:** 宿主 shall 控制全局输入、主循环、时钟和玩法字段的唯一写入权，表现模块的写入范围限于本地表现、音频与缓存。

## Requirements

- **E11-REQ-01 — 递归引用:** IF 脚本直接引用自身或经场景返回起点，THEN 维护端 shall 在生成模块投影前拒绝资源环。
- **E11-REQ-02 — 共享资源:** WHEN 场景和脚本共同引用同一字体，投影 shall 提供唯一的资源复制项。
- **E11-REQ-03 — 传递闭包:** IF 模块缺少直接或间接依赖、字体、许可，路径越界、目标冲突或新版本借用旧契约，THEN 维护端 shall 拒绝不完整或冲突的复制。
- **E11-REQ-04 (OKR-1) — 回归:** WHEN 重新核验两个既有模块，维护校验 shall 保留原件及历史快照身份。
- **E11-REQ-05 — 驱动筛选:** WHEN 筛选外部绝对时间或 score_changed 信号，查询器 shall 按同键任选和跨键相交返回模块契约。
- **E11-REQ-06 — 越权:** IF 模块接管全局输入、游戏循环或宿主分数，THEN 模块检查 shall 拒绝越权行为。
- **E11-REQ-07 (OKR-4) — 接线与时间:** WHEN 在两个独立宿主复用模块，宿主验证记录 shall 保留接线与复位结果。

## Story Coverage Matrix

| Story | Slice | Requirements Covered | Binding Invariants | OKRs Moved |
|---|---|---|---|---|
| **S1** | 拒绝资源环并保留共享依赖 | E11-REQ-01, E11-REQ-02, E11-REQ-03, E11-REQ-04 | INV-1, INV-2, INV-7, INV-12, INV-15, INV-18 | OKR-1 |
| **S2** | 核对宿主接线、时钟与写入范围 | E11-REQ-05, E11-REQ-06, E11-REQ-07 | INV-1, INV-2, INV-7, INV-12, INV-15, INV-18 | OKR-1, OKR-4 |

## Done when

- 拒绝资源环并保留共享依赖。自环、场景回边和非根环均报资源环，未写入目录。自环、场景回边和非根环均报资源环，未写入目录。
- 核对宿主接线、时钟与写入范围。绝对采样匹配反馈，信号匹配计分，检索与重开一致。含写 host.score 的检索结果为空，重复写与错误信号签名被拒绝。
- 对照 OKR-1、OKR-4 保留上述回归条件和消费者边界。入口、输入版本、实测与待验分列，不以通过数量替代失败分支。

## Boundaries

- Non-goal: 沿用两份候选与既有配方。项目 H4、批次与实际接收由 Local 02 负责。
- Touch point: S1 复用 4.1, 4.3 的固定输入。详见下方依赖说明。
- Touch point: S2 复用 1, 4.2, 4.3 的固定输入。详见下方依赖说明。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, Capabilities
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, Epic map
- upstream — local-04-knowledge-prd-v0.2.md §3.1–3.4、8.3
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- decision — docs/adr/ADR-0050-module-contract.md

## Notes

- Decision: 2026-12-27 由 v0.2 及已授权的增量对账补入。两份 E04 原件是投影依据。宿主验收另用计时与领取配方。既有实测保留原时间与口径，新票不追记为历史实施。
- Source conflict: 现有资源图去重无法识别自环或回边，违反 §3.2。
- Decision: 2026-12-27 依 E11-REQ-01 修复，保留合法共享依赖。
- Decision: 2026-12-27 补明 E11-REQ-03 的越界、间接缺件与新版本隔离。S1 核 OKR-1，S2 继承 S1 再以双宿主核 OKR-4 和 UAC-16。
- Decision: 2026-12-27 补旧版重开、同键筛选、双宿主与释放验证。
