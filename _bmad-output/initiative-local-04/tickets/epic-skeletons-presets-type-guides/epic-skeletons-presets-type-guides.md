---
type: epic
title: "E05 机制骨架、轻预设与类型指南"
parent: initiative-local-04
covers: [CAP-10, CAP-14]
okrs: [OKR-1, OKR-2]
invariants: [INV-2, INV-3, INV-8, INV-9, INV-11, INV-16]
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

# E05 机制骨架、轻预设与类型指南

## Description

把 `docs/game-type-guides/` 的 24 份类型指南导入为 `type-guide` 条目（原件不动），登记两个候选骨架（卡牌战斗、格子探索）与轻预设，并建 `kb/fixtures/h2-l02` 合成夹具快照，供 ② 在 H2 复现主次骨架判定。来源见 PRD E05 段与 [upstream-load-bearing-details.md](../../upstream-load-bearing-details.md) 的 E05 节；夹具机制见骨干 AD-10。

## Outcome

Local 02 在 H2 可查询候选骨架、轻预设与类型指南，得到默认值、冲突与已查范围，并用夹具快照复现 1 主 0 次、1 主多次可确认与各种不可确认用例；目录含 24 份指南与 2 个候选骨架（OKR-2 Passable，Good 加 3 个轻预设）。

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | ④侧验收覆盖（UAC-05、UAC-18） | 0 | 100% “④完整”行 | + “④部分”行的④侧 | 同 initiative | epic 关闭时汇总证据 | S2、S3 |
| OKR-2 | 目录规模：指南、骨架、预设 | 0 | 24 类型指南、2 候选骨架 | + 3 轻预设 | 同 Good | `local_kb_admin.py stats` | S1、S2 |

## Invariants

- **INV-2 — 精确版本:** IF 请求的 `id@version` 在所选快照中未登记，THEN `local-kb open` shall 返回 `id_missing` 或 `version_missing` 并附已查范围，不返回近似版本。
- **INV-3 — 原件缺失可辨:** IF 该版本已登记但归档缺失、校验失败或固定依赖缺失，THEN `local-kb open` shall 返回 `unavailable` 并列出缺失项。
- **INV-8 — 退役出默认:** IF 条目已退役，THEN `local-kb query` shall 把该条目排除出默认候选。
- **INV-9 — 退役可重开:** WHEN 按 `id@version` 打开已退役条目，`local-kb open` shall 返回原内容并附退役标记。
- **INV-11 — 出处固定:** 每个条目 shall 携带来源仓库或数据集、固定修订与许可/署名信息。
- **INV-16 — 夹具隔离:** IF 条目属于一致性夹具快照，THEN 该条目 shall 带 `fixture` 标记且不进入正式目录快照。

`h2-l02` 的“快照缺失”用例同时检验 INV-3a（不回退快照，随 INV-3 登记）。

## Requirements

- **E05-REQ-01 — 指南入库:** 维护者 shall 把 24 份类型指南各登记为 `type-guide` 条目，出处写源路径与固定提交。
- **E05-REQ-02 — 原件不动:** 导入流程 shall 不修改 `docs/game-type-guides/` 下任何文件。
- **E05-REQ-03 — 已知缺口:** IF 指南含未决问题或占位符，THEN 对应条目 shall 把它列为已知缺口。
- **E05-REQ-04 — 指南不占骨架:** 类型指南与模块条目 shall 不占主骨架名额。
- **E05-REQ-05 — 八维度:** 每个 `mechanic-skeleton` 条目 shall 填写空间、时间、输入、运动与物理、镜头、集成约定、循环与资源规则八维度。
- **E05-REQ-06 — 单维度拒绝:** IF 候选只描述“2D”或“实时”等单一维度，THEN 维护入口 shall 拒绝其登记为 `mechanic-skeleton`。
- **E05-REQ-07 (UAC-18) — 预设字段:** 每个 `light-preset` 条目 shall 声明作用域、依赖与冲突字段。
- **E05-REQ-08 (UAC-18) — 同范围冲突:** IF 两个覆盖项作用于同一范围，THEN 条目 shall 写明取舍或共存条件。
- **E05-REQ-09 — 骨架查询:** WHEN ② 查询骨架，`local-kb query` shall 返回候选、默认值、冲突与已查范围。
- **E05-REQ-10 (UAC-05) — H2 夹具用例:** `kb/fixtures/h2-l02` shall 覆盖 1 主 0 次、1 主多次、0 主、多主、并列、临时条目、不可解析引用、退役版重开与快照缺失。
- **E05-REQ-11 — 同分说明:** WHEN 卡牌与格子探索同分，`local-kb query` shall 说明双方都匹配“回合”与“移动”及各自支撑条件。
- **E05-REQ-12 (UAC-05) — 无 H1 门槛:** ④ shall 不提供 H1 主机制锁定校验。
- **E05-REQ-13 (OKR-2) — 规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计 24 个 `type-guide` 与 2 个候选骨架。
- **E05-REQ-14 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved | UAC owned (④侧) |
| --- | --- | --- | --- | --- | --- |
| **S1** | ②查到 24 份带出处与已知缺口的类型指南 | E05-REQ-01 至 04、13 | INV-11 | OKR-2 | — |
| **S2** | ②查询两个候选骨架与轻预设的默认值、冲突与作用域 | E05-REQ-05 至 09、11、13、14 | INV-11 | OKR-1、OKR-2 | UAC-18 |
| **S3** | ②用 H2 夹具快照复现主次骨架判定 | E05-REQ-10 至 12、14 | INV-2、INV-3（含 3a）、INV-8、INV-9、INV-16 | OKR-1 | UAC-05 |

## Done when

- `stats` 统计 24 个 `type-guide` 与 2 个候选骨架，Good 档另有 3 个轻预设（OKR-2）。
- `docs/game-type-guides/` 在导入前后 `git diff` 为空。
- `h2-l02` 九类用例各有可执行测试，全部条目带 `fixture: true`，正式快照不含夹具（OKR-1；INV-16）。
- 正式目录中的骨架保持 candidate；发布不作关闭条件（initiative OQ-3）。

## Boundaries

- Non-goal: ② 的 `local02 mechanics match/check` 判定逻辑与 H2 签认（归 ②）；本 epic 只交付数据与夹具。
- Non-goal: 正式目录中的骨架发布（需 E07 与管理员决定）。
- Non-goal: 3D 骨架。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, section Capabilities
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, section Epic map / E05、Acceptance traceability
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md, section AD-1、AD-3、AD-8、AD-10、AD-15
- companion — _bmad-output/initiative-local-04/upstream-load-bearing-details.md, section E05

## Notes

- Decision: 2026-12-11（无人值守）PRD 判断门：PRD E05 段、saved notes 与上游 §2.3 维度表已给出维度、冲突规则与夹具用例；种类字段属 spine 延后到首个故事的决定。不另做 prd-epic、arch-epic；无界面。设 `refined: true`。
- Decision: 2026-12-11 S1 与 S2 都扩展受限 Schema 的种类模块，串行；S3 读 S2 的骨架形状构造夹具，排在 S2 之后。
- Assumption: 指南固定提交取导入时 `docs/game-type-guides/` 的最近提交（当前 `4f65212a`），由 S1 构建者在导入时核实。
