---
type: epic
title: "E07 管理员维护与发布"
parent: initiative-local-04
covers: [CAP-13]
okrs: [OKR-1, OKR-3]
invariants: [INV-3, INV-7, INV-8, INV-9, INV-15, INV-16]
sources:
  - _bmad-output/initiative-local-04/initiative-local-04.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - local-04-knowledge-prd-v0.1.md
companions:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
after: []
refined: true
risk: high
---

# E07 管理员维护与发布

## Description

在 E01 维护入口脚手架上补齐 `decide`（完整 `local-kb.decision.v1`）、`restore-archive`（缺失原件单次补档）、`export-readonly`（只读分发裁剪）与完整 INV-15 `validate`。规范见 ADR-0033 §2-§3、ADR-0034 §3、ADR-0035 §2 与骨干 AD-4、AD-5、AD-14。

## Outcome

GitHub 版管理员以决定记录发布或退役条目：非法转移与已登记版本的内容改动被拒绝，退役条目退出默认候选、按版本重开显示退役标记；缺失原件可单次补档；②可得到不含维护代码的只读 `kb/` 副本；全部交付 GDScript 通过完整宿主边界检查（OKR-1、OKR-3）。

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | ④侧验收覆盖（UAC-19 维护部分） | 0 | 100% “④完整”行 | + “④部分”行的④侧 | 同 initiative | epic 关闭时汇总证据 | S1、S2、S3 |
| OKR-3 | 结果状态可区分（发布与退役后状态仍可区分且可重复） | 0 | 退役前后 `query`、`open` 状态各有测试 | + 切换快照后同输入重复输出一致 | 同 initiative | 单元测试，每次 CI | S1、S2 |

反向指标：未经决定记录而为 `published` 的条目数为 0（INV-7）。

## Invariants

- **INV-3 — 原件缺失可辨:** IF 该版本已登记但归档缺失、校验失败或固定依赖缺失，THEN `local-kb open` shall 返回 `unavailable` 并列出缺失项。
- **INV-7 — 发布权:** IF 一次 `published` 或 `retired` 状态变更缺少管理员决定记录，THEN 维护入口 shall 拒绝该变更。
- **INV-8 — 退役出默认:** IF 条目已退役，THEN `local-kb query` shall 把该条目排除出默认候选。
- **INV-9 — 退役可重开:** WHEN 按 `id@version` 打开已退役条目，`local-kb open` shall 返回原内容并附退役标记。
- **INV-15 — 宿主边界:** ④交付的全部 GDScript 工程、模块最小宿主与配方参考场景 shall 遵守 AGENTS 宿主边界。
- **INV-16 — 夹具隔离:** IF 条目属于一致性夹具快照，THEN 该条目 shall 带 `fixture` 标记且不进入正式目录快照。

INV-7 的后缀规则 INV-7a（合法转移）与 INV-7b（版本不可变）由本 epic 的维护入口完整执行。

## Requirements

- **E07-REQ-01 — 决定记录:** WHEN 管理员运行 `decide`，维护入口 shall 写入含决定人、日期、引用、原状态、新状态与理由的 `DR-*.json`。
- **E07-REQ-02 — 缺决定拒绝:** IF 一次 `published` 或 `retired` 变更没有决定记录，THEN 维护入口 shall 拒绝该变更。
- **E07-REQ-03 — 非法转移拒绝:** IF 转移不属于 candidate→published、candidate→retired、published→retired，THEN 维护入口 shall 拒绝该转移。
- **E07-REQ-04 — 编号与日期:** IF 决定编号重复、逆序或日期递减，THEN 维护入口 `validate` shall 失败。
- **E07-REQ-05 — 内容改动拒绝:** IF 已登记版本内容摘要变化，THEN 维护入口 shall 拒绝该变更并提示登记新版本。
- **E07-REQ-06 — 原子切换:** WHEN 决定生效，维护入口 shall 生成新快照并以原子替换切换 `current.json`。
- **E07-REQ-07 (UAC-19) — 退役出默认:** WHEN 条目退役后的快照生效，`local-kb query` shall 把该条目排除出默认候选。
- **E07-REQ-08 (UAC-19) — 退役可重开:** WHEN 条目退役后的快照生效，`local-kb open` shall 返回原内容与退役标记。
- **E07-REQ-09 — 首轮无发布:** 首轮正式目录 shall 不含任何 `published` 决定记录。
- **E07-REQ-10 — 单次补档:** WHEN 管理员对 `archive_state: missing` 版本运行 `restore-archive`，维护入口 shall 只允许一次转为 `present`。
- **E07-REQ-11 — 原件无法比对:** IF 补档时没有 `expected_archive_sha256` 可比，THEN 补档决定 shall 标 `original_unverified: true`。
- **E07-REQ-12 — 只读副本:** WHEN 管理员运行 `export-readonly`，维护入口 shall 产出不含 `fixtures/`、`tests/`、`decisions/` 与 `local_kb_admin.py` 的 kb 副本。
- **E07-REQ-13 (OKR-3) — 副本同结果:** WHEN 在只读副本上运行 `local-kb`，结果 shall 与原 kb 根同输入逐字节一致。
- **E07-REQ-14 — 完整边界扫描:** 维护入口 `validate` shall 按 ADR-0035 §2 清单扫描 `kb/entries/**` 与 `kb/fixtures/**`。
- **E07-REQ-15 — 违规报告:** IF 扫描发现违规，THEN `validate` shall 失败并列出文件与规则。
- **E07-REQ-16 — 负向夹具:** 维护入口 `validate` shall 只豁免 `kb/fixtures/<set>/negative/` 下的负向夹具。
- **E07-REQ-17 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved | UAC owned (④侧) |
| --- | --- | --- | --- | --- | --- |
| **S1** | 管理员以决定记录退役或发布条目，查询与重开随新快照变化 | E07-REQ-01 至 09、17 | INV-7（含 7a、7b）、INV-8、INV-9、INV-16 | OKR-1、OKR-3 | UAC-19 |
| **S2** | 管理员单次补档缺失原件并导出只读副本 | E07-REQ-10 至 13、17 | INV-3、INV-7（含 7b） | OKR-1、OKR-3 | — |
| **S3** | 全部交付 GDScript 通过完整宿主边界扫描 | E07-REQ-14 至 17 | INV-15、INV-16 | OKR-1 | — |

## Done when

- 非法转移、缺决定、逆序编号与已登记版本内容改动各有拒绝测试（INV-7、INV-7a、INV-7b）。
- 在临时 kb 根退役一个条目后，默认 `query` 不再返回它，`open` 返回原内容与 `lifecycle: retired`（OKR-3；INV-8、INV-9）。
- 模板 0.1.0 补档一次成功、第二次被拒；`export-readonly` 副本上的 `local-kb` 输出与原根逐字节一致（OKR-3）。
- `validate` 对正式树全部 GDScript 通过完整 INV-15 扫描，每条规则各有一个负向夹具被拒绝（INV-15）。
- 正式目录无 `published` 决定记录（initiative OQ-3）。

## Boundaries

- Non-goal: 决定记录的签名或作者身份校验（单一管理员，延后）。
- Non-goal: 项目交付触发发布；交付后反馈回灌。
- Non-goal: 读取流程（A-G）调用维护入口。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, section Capabilities / Notes（OQ-1、OQ-3）
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, section Epic map / E07
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md, section AD-3、AD-4、AD-5、AD-14
- adr — docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md, section 3、5
- adr — docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md, section 2

## Notes

- Decision: 2026-12-11（无人值守）PRD 判断门：PRD E07 段、ADR-0033 生命周期与快照规则、ADR-0034 §3 子命令分期、ADR-0035 §2 扫描清单已定下行为与失败路径；不另做 prd-epic、arch-epic；无界面。设 `refined: true`。
- Decision: 2026-12-11 三个故事都扩展 `local_kb_admin.py`，串行 S1 → S2 → S3；S3 在 E02、E04 的 GDScript 入库后运行能覆盖更多真实文件，但不以其为前置（扫描对现有文件生效）。
- Assumption: 首轮 `catalog_version` 暂用 `2026.12.0`，管理员可改（spine Open questions）。
