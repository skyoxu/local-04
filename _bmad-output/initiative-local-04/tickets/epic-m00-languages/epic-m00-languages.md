---
type: "epic"
title: "E10 M00 双语言模板与配套"
parent: "initiative-local-04"
covers: ["CAP-17"]
okrs: ["OKR-1", "OKR-4"]
invariants: ["INV-1", "INV-2", "INV-7", "INV-10", "INV-12", "INV-15", "INV-20"]
sources: ["_bmad-output/initiative-local-04/initiative-local-04.md", "_bmad-output/initiative-local-04/prd-local-04/prd-local-04.md", "local-04-knowledge-prd-v0.2.md", "docs/adr/ADR-0046-managed-windows-template.md", "docs/adr/ADR-0047-m00-publication-and-extensions.md"]
companions: ["_bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md"]
after: []
refined: true
risk: "high"
---

# E10 M00 双语言模板与配套

## Description

在可信输入中选择 GDScript 或 C# 的工程模板和独立配套。依据 [v0.2](../../../../local-04-knowledge-prd-v0.2.md) §1.1–1.3、5、8.1。

## Outcome

Local 02 负责写项目和签认。固定模板和当前配套分开验证，不扩展模块语言。

## OKRs

按 [PRD 的当期读法](../../prd-local-04/prd-local-04.md#okrs) 核对。原分档仅作首轮历史提议，不是本次发布门槛。

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
|---|---|---|---|---|---|---|---|
| OKR-1 | ④侧验收覆盖：上游 §4 中归属④的验收部分（PRD Acceptance traceability）有自动化测试或记录证据的比例；分母不含“受 OQ-5 阻塞”或“延后”子项，这些子项单列 | 0 | 100% 的“④完整”行 | 100% 的“④完整”行 + 100% 的“④部分”行的④侧 | Good + 受阻与延后子项全部关闭，且①或②的一端以真实集成测试消费一致性夹具 | 每个 epic 关闭时汇总 `logs/` 证据 | S1, S2 |
| OKR-4 | Windows 4.5.1 验证深度：模板与模块在 Windows Godot 4.5.1 上通过的验证层级 | 上游仅 Linux 4.7.2 | 导入 + headless 冒烟（按下/释放/左击计数 1、1、2）通过 | Passable + 导出 PCK 并从包启动；两个同级工程依次导出各自可辨认 | Good + 导出 EXE、桌面交互复核、本版最小场景实拍截图 | Godot CLI 运行日志入 `logs/`，E02/E04 关闭时读 | S1, S2 |

## Invariants

- **INV-1 — 查询只读:** `local-kb` 查询入口 shall 不写入目标游戏项目的任何文件。
- **INV-2 — 精确版本:** IF 请求的 `id@version` 在所选快照中未登记，THEN `local-kb open` shall 返回 `id_missing` 或 `version_missing` 并附已查范围，不返回近似版本。
- **INV-7 — 发布权:** IF 一次 `published` 或 `retired` 状态变更缺少管理员决定记录，THEN 维护入口 shall 拒绝该变更。
- **INV-10 — 离线可用:** `local-kb` shall 只用本机快照与固定归档完成查询与重开。
- **INV-12 — 验证分记:** 每条验证记录 shall 分别标明引擎版本、操作系统与运行方式。
- **INV-15 — 宿主边界:** ④交付的全部 GDScript 与 C# 模板工程、模块最小宿主与配方参考场景 shall 遵守 AGENTS 宿主边界（仅 `res://`/`user://`、仅 HTTPS、`ALLOWED_EXTERNAL_HOSTS`、`GD_OFFLINE_MODE`、禁止动态加载外部代码）。
- **INV-20 — 独立运行:** 已分发内容的读取、启动与固定重开 shall 独立于 `logs/`、评测集及开发缓存。

## Requirements

- **E10-REQ-01 — 三项发布:** WHEN 打开发布快照 kbs-f328bb9082a962b0，目录 shall 仅将指引与两种模板列为已发布。
- **E10-REQ-02 — 平台差异:** WHEN 校验 C# 发行件，维护者 shall 核对 .NET 4.5.1、net8.0 和完整发行目录。
- **E10-REQ-03 — 原件保护:** IF ZIP 与内部路径或摘要不符，THEN 维护校验器 shall 拒绝该发行件。
- **E10-REQ-04 (OKR-4) — 平台回执:** WHEN 核查 Windows 交付，验证记录 shall 分列两种语言的实际运行证据。
- **E10-REQ-05 — 选用配套:** WHEN 指定一种语言，配套校验器 shall 核对所选文件与模板身份。
- **E10-REQ-06 — 缺件:** IF 所选语言的配套缺失或错误，THEN 配套校验器 shall 拒绝接收。
- **E10-REQ-07 (OKR-1) — 消费边界:** WHEN 读取可信版本，对账记录 shall 分别标出接收方固定版本与提供方发布版本。

## Story Coverage Matrix

| Story | Slice | Requirements Covered | Binding Invariants | OKRs Moved |
|---|---|---|---|---|
| **S1** | 按语言核验原件与 Windows 交付 | E10-REQ-01, E10-REQ-02, E10-REQ-03, E10-REQ-04 | INV-1, INV-2, INV-7, INV-10, INV-12, INV-15, INV-20 | OKR-1, OKR-4 |
| **S2** | 分语言接收独立工程配套 | E10-REQ-05, E10-REQ-06, E10-REQ-07 | INV-1, INV-2, INV-7, INV-10, INV-12, INV-15, INV-20 | OKR-1, OKR-4 |

## Done when

- 按语言核验原件与 Windows 交付。旧快照仍为候选，GDScript 0.1.1 与 C# 0.1.0 不串用。不能把构建缓存、重名或替换的原件当有效模板。
- 分语言接收独立工程配套。未选语言缺件不影响本次核验，v1 可独立重开。不借用另一语言资源，不改原件。
- 对照 OKR-1、OKR-4 保留上述回归条件和消费者边界。入口、输入版本、实测与待验分列，不以通过数量替代失败分支。

## Boundaries

- Non-goal: Local 02 负责写项目和签认。固定模板和当前配套分开验证，不扩展模块语言。
- Touch point: S1 复用 2.2, 2.3, 2.4, 7.2 的固定输入。详见下方依赖说明。
- Touch point: S2 复用 1 的固定输入。详见下方依赖说明。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, Capabilities
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, Epic map
- upstream — local-04-knowledge-prd-v0.2.md §1.1–1.3、5、8.1
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- decision — docs/adr/ADR-0046-managed-windows-template.md
- decision — docs/adr/ADR-0047-m00-publication-and-extensions.md

## Notes

- Decision: 2026-12-27 由 v0.2 及已授权的增量对账补入。按 E02 原件与实测核清语言，再按所选模板验配套。既有实测保留原时间与口径，新票不追记为历史实施。
- Decision: 2026-12-27 补建仓指引和只读导出依赖，分别验真实宿主与负例。
