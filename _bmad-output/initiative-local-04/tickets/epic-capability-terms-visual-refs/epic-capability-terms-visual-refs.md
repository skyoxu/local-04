---
type: epic
title: "E03 Capability 词条与视觉参考"
parent: initiative-local-04
covers: [CAP-6, CAP-7]
okrs: [OKR-1, OKR-2]
invariants: [INV-11, INV-12, INV-14]
sources:
  - _bmad-output/initiative-local-04/initiative-local-04.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - local-04-knowledge-prd-v0.1.md
companions:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
after: []
refined: true
risk: medium
---

# E03 Capability 词条与视觉参考

## Description

为 `capability` 与 `visual-ref` 两个种类定下 `facets` / `details` 字段（不改通用信封），从固定修订的五个公开来源整理首批词条与一条视觉参考，逐源核验许可后入库。来源与字段清单见 PRD E03 段与 [upstream-load-bearing-details.md](../../upstream-load-bearing-details.md) 的 E03 节；视觉状态判定见骨干 AD-9。

## Outcome

Local 01 与 Local 02 查“背包满时不入包”同时得到等义改写与“销毁”新增规则的区分，各带出处；视觉栏可按 `id@version` 打开同一条目的参考；目录含 6 个词条与 1 个视觉参考（OKR-2 Passable，Good 为 12 个词条）。

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | ④侧验收覆盖（UAC-04 词条与视觉部分、UAC-12 字段部分） | 0 | 100% “④完整”行 | + “④部分”行的④侧 | 同 initiative | epic 关闭时汇总证据 | S1、S2 |
| OKR-2 | 目录规模：词条与视觉参考 | 0 | 6 词条、1 视觉参考 | 12 词条 | 同 Good | `local_kb_admin.py stats` | S1、S2 |

## Invariants

- **INV-11 — 出处固定:** 每个条目 shall 携带来源仓库或数据集、固定修订与许可/署名信息。
- **INV-12 — 验证分记:** 每条验证记录 shall 分别标明引擎版本、操作系统与运行方式。
- **INV-14 — 视觉待验:** IF 视觉条目只有源 Demo 画面，THEN 条目 shall 显示“候选参考，当前版本视觉待验证”。

## Requirements

- **E03-REQ-01 — 词条字段:** 每个 `capability` 条目 shall 提供建议用语、别称、行为含义、适用范围、近义差别与来源。
- **E03-REQ-02 (UAC-04) — 改写与新增规则区分:** WHEN 查询“背包满时不入包”，`local-kb query` shall 返回区分等义改写与“销毁”新增规则的候选。
- **E03-REQ-03 — 许可受限来源:** IF 来源许可不允许再分发，THEN 条目 shall 只含固定链接、修订与本仓自写摘要。
- **E03-REQ-04 — 设计问题来源:** 词条 shall 可引用 A2Z GameSpec-Bench 的任务名与修订作为设计问题。
- **E03-REQ-05 — 外部断言边界:** 每个词条 shall 标注其为公共参考，不作项目实测证据。
- **E03-REQ-06 (OKR-2) — 词条规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计至少 6 个 `capability` 条目。
- **E03-REQ-07 — 视觉字段:** 每个 `visual-ref` 条目 shall 提供媒体、原始出处、玩家感知线索与资源槽字段。
- **E03-REQ-08 (UAC-12) — 反馈字段:** 每个 `visual-ref` 条目 shall 提供触发、时长、强度、可打断时点与静音识别方式字段。
- **E03-REQ-09 — 视觉待验标记:** IF 所选快照内无 `repo-verified` 视觉通过记录，THEN `local-kb` shall 输出“候选参考，当前版本视觉待验证”。
- **E03-REQ-10 (UAC-04) — 视觉栏打开:** WHEN 视觉栏按 `id@version` 打开参考，`local-kb open` shall 返回媒体相对路径与原始出处。
- **E03-REQ-11 (OKR-2) — 视觉规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计至少 1 个 `visual-ref` 条目。
- **E03-REQ-12 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved | UAC owned (④侧) |
| --- | --- | --- | --- | --- | --- |
| **S1** | ①与②查同一原句得到带出处的词条比较 | E03-REQ-01 至 06、12 | INV-11 | OKR-1、OKR-2 | UAC-04 |
| **S2** | 视觉栏打开带出处、感知线索与反馈字段的视觉参考 | E03-REQ-07 至 12 | INV-11、INV-12、INV-14 | OKR-1、OKR-2 | UAC-04、UAC-12 |

## Done when

- 黄金查询“背包满时不入包”返回改写与“销毁”新增规则两类候选，各带出处与许可（OKR-1；INV-11）。
- `stats` 统计至少 6 个 `capability` 与 1 个 `visual-ref`，正式目录全部为 candidate（OKR-2 Passable）。
- 视觉条目在无本仓实测记录时输出“候选参考，当前版本视觉待验证”（INV-14）。
- 每个外部来源的许可核验结论写入条目出处字段（initiative OQ-8 政策）。

## Boundaries

- Non-goal: Capability 来源批量全量导入（以后做）；本 epic 只入首批。
- Non-goal: 视觉条目的本仓实拍（随 E04 模块入库）；本 epic 交付字段与待验标记。
- Non-goal: ①的措辞修订四项记录（归 ①）；词条只提供 GDD 原段对应的候选与理由。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, section Capabilities
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, section Epic map / E03
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md, section AD-3、AD-7、AD-9、Explicitly deferred decisions
- companion — _bmad-output/initiative-local-04/upstream-load-bearing-details.md, section E03

## Notes

- Decision: 2026-12-11（无人值守）PRD 判断门：PRD E03 段、saved notes 与伴随文件 E03 节已给出来源、字段、黄金查询与许可政策；种类字段属 spine 明确延后到首个故事的决定，不构成开放产品问题。不另做 prd-epic、arch-epic；无界面（条目数据）。设 `refined: true`。
- Decision: 2026-12-11 S2 排在 S1 之后：两者都扩展受限 Schema 校验器的种类模块，串行避免冲突。
- Assumption: 抓取五个来源原料需联网，由构建代理在沙箱外执行；某来源不可达时该来源只登记固定链接与自写摘要（OQ-8 政策）。
- Open question: OQ-8 逐源许可核验（Game Design Index、Open Game Mechanics Dataset、GameGenres、GameLogicBench、A2Z）在 S1 登记前完成。owner: S1 构建者。
