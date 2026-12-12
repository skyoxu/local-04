---
type: epic
title: "E06 引擎工具目录与官方排错索引"
parent: initiative-local-04
covers: [CAP-11, CAP-12]
okrs: [OKR-1, OKR-2]
invariants: [INV-5, INV-10, INV-11, INV-12]
sources:
  - _bmad-output/initiative-local-04/initiative-local-04.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - local-04-knowledge-prd-v0.1.md
companions:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
after: []
refined: true
risk: medium
---

# E06 引擎工具目录与官方排错索引

## Description

登记 5 张工具卡（godot-mcp、godot-ai、godot-agent、Godot-MCP、godot-skill，各固定提交）与 5 条官方排错条目（godot-docs `33e08e14`），为 `tool` 与 `troubleshooting` 种类定下 `facets` / `details` 字段，并交付 `kb/tool/lookup_debug.py` 别名。工具与症状清单见 [upstream-load-bearing-details.md](../../upstream-load-bearing-details.md) 的 E06 节；环境软评估见骨干 AD-7。

## Outcome

Local 02 按“创建场景”与环境筛选工具时看到兼容性诊断（Godot 4.6+ 与 Python 3.13+ 时找到 aigengame/godot-agent，4.5 时显示版本限制），按“高速穿墙”打开官方条目与复测办法，未知症状返回已查范围；目录含 5 工具、5 排错（OKR-2 Passable）。

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | ④侧验收覆盖（UAC-13） | 0 | 100% “④完整”行 | 同左 | 同 initiative | epic 关闭时汇总证据 | S1、S2 |
| OKR-2 | 目录规模：工具与排错 | 0 | 5 工具、5 排错 | 同左 | 同左 | `local_kb_admin.py stats` | S1、S2 |

## Invariants

- **INV-5 — 零命中回显:** IF 查询零命中，THEN `local-kb query` shall 返回目录版本、来源范围与筛选条件。
- **INV-10 — 离线可用:** `local-kb` shall 只用本机快照与固定归档完成查询与重开。
- **INV-11 — 出处固定:** 每个条目 shall 携带来源仓库或数据集、固定修订与许可/署名信息。
- **INV-12 — 验证分记:** 每条验证记录 shall 分别标明引擎版本、操作系统与运行方式。

## Requirements

- **E06-REQ-01 — 工具卡字段:** 每个 `tool` 条目 shall 提供操作、Godot 版本、语言、运行方式、桌面条件与固定提交。
- **E06-REQ-02 (UAC-13) — 适用诊断:** WHEN 按“创建场景”且 Godot 4.6+、Python 3.13+ 查询，`local-kb query` shall 把 aigengame/godot-agent 标为 `applicable`。
- **E06-REQ-03 (UAC-13) — 版本限制:** WHEN 同一查询给 Godot 4.5，`local-kb query` shall 把该候选标为 `unmet_conditions` 并给出版本限制。
- **E06-REQ-04 — 待核验:** IF 无已知不满足项且所请求操作缺少必要环境条件，THEN `local-kb query` shall 把相关候选标为 `needs_verification` 并附原因。
- **E06-REQ-05 — 可读可装已装:** WHEN 调用方提交已安装工具，`local-kb query` shall 区分可读指导、可安装工具与已安装工具。
- **E06-REQ-06 — 证据层级:** 工具结果 shall 区分上游声明、本机已安装与项目已验证三种证据层级。
- **E06-REQ-07 — 不安装:** `local-kb` shall 不触发任何工具安装。
- **E06-REQ-08 — Star 仅辨认:** 每个 `tool` 条目 shall 记录需求快照 Star 值与核对值，且不参与评分。
- **E06-REQ-09 — 排错字段:** 每个 `troubleshooting` 条目 shall 提供中文症状、别称、适用环境、官方检查与复测建议。
- **E06-REQ-10 (UAC-13) — 高速穿墙:** WHEN 调用 `lookup_debug.py 高速穿墙`，`local-kb` shall 返回官方物理排错条目与复测办法。
- **E06-REQ-11 (UAC-13) — 未知症状:** IF 可见集合非空且症状零命中，THEN `lookup_debug.py` shall 返回目录版本与检索条目数。
- **E06-REQ-12 — 别名约束:** IF `lookup_debug.py` 收到 `--kind` 或空症状，THEN 别名 shall 返回 `invalid_request`。
- **E06-REQ-13 (OKR-2) — 规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计 5 个 `tool` 与 5 个 `troubleshooting` 条目。
- **E06-REQ-14 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved | UAC owned (④侧) |
| --- | --- | --- | --- | --- | --- |
| **S1** | ②按操作与环境筛选工具并看到兼容性诊断 | E06-REQ-01 至 08、14 | INV-10、INV-11、INV-12 | OKR-1、OKR-2 | UAC-13 |
| **S2** | ②按中文症状查到官方排错条目与复测办法 | E06-REQ-09 至 14 | INV-5、INV-10、INV-11 | OKR-1、OKR-2 | UAC-13 |

## Done when

- 工具黄金查询在 Godot 4.6+、Python 3.13+ 时把 godot-agent 标为适用，在 4.5 时标出版本限制，查询过程不安装任何工具（OKR-1）。
- `lookup_debug.py 高速穿墙` 返回官方条目与复测办法；未知症状返回目录版本与检索条目数（INV-5）。
- `stats` 统计 5 工具、5 排错，全部带固定提交与许可（OKR-2；INV-11）。

## Boundaries

- Non-goal: 安装、运行或验证任何工具（归 ②）；本 epic 只交付只读目录。
- Non-goal: 旧包断开回调 Debug 卡（上游 §6 不纳入）。
- Non-goal: “本项目已验证操作”的记录（属 ② 项目），本 epic 只提供字段。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, section Capabilities
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, section Epic map / E06
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md, section AD-7、AD-9、AD-11
- companion — _bmad-output/initiative-local-04/upstream-load-bearing-details.md, section E06

## Notes

- Decision: 2026-12-11（无人值守）PRD 判断门：PRD E06 段、saved notes 与伴随文件 E06 节已给出工具清单、固定提交、症状与黄金查询；种类字段属 spine 延后到首个故事的决定。不另做 prd-epic、arch-epic；无界面。设 `refined: true`。
- Decision: 2026-12-11 S1 与 S2 都扩展受限 Schema 的种类模块，串行；E06 与主链路弱耦合，排在 E05 之后（initiative OQ-11）。
- Decision: 2026-12-12 OQ-8 已核实。五张工具卡保留来源修订和许可链接，以自写说明描述条件。排错内容记录 godot-docs 固定提交、改写和 CC BY 3.0 署名。
