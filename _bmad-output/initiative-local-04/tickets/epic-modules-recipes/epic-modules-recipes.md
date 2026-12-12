---
type: epic
title: "E04 原子模块与组合配方"
parent: initiative-local-04
covers: [CAP-8, CAP-9, CAP-14]
okrs: [OKR-1, OKR-2, OKR-4]
invariants: [INV-3, INV-11, INV-12, INV-14, INV-15, INV-16]
sources:
  - _bmad-output/initiative-local-04/initiative-local-04.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - local-04-knowledge-prd-v0.1.md
companions:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
after: []
refined: true
risk: high
---

# E04 原子模块与组合配方

## Description

从官方 Dodge the Creeps（修订 `14fcc0e`）拆出 `ui.score_display@0.1.0` 模块卡与最小宿主，组合为 `recipe.timer_score_display@0.1.0` 并提供 `kb/tool/open_recipe.py` 别名与 `kb/fixtures/recipe-l02` 配方夹具；按 initiative OQ-9 决定再入库一个含可采样动画与声音提示的最小反馈模块。来源见 PRD E04 段与 [upstream-load-bearing-details.md](../../upstream-load-bearing-details.md) 的 E04 节。

## Outcome

Local 02 与独立开发者可打开模块卡与配方的固定版本、运行最小宿主并看到本版实测范围；配方重开返回正文、候选状态与固定模块依赖，未知版本报告已查范围且不取近似版本；② 的 `recipe plan/check` 可读配方夹具（OKR-2：1 模块、1 配方；OKR-4：模块 headless 实测）。

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | ④侧验收覆盖（UAC-01 模块部分、06、07、08、09、10、11、12、16、17） | 0 | 100% “④完整”行 | + “④部分”行的④侧 | 同 initiative | epic 关闭时汇总证据 | S1、S2、S3 |
| OKR-2 | 目录规模：模块与配方 | 0 | 1 模块、1 配方 | 同左 | + 3 个官方 Demo 模块（至少 1 个含动画或声音） | `local_kb_admin.py stats` | S1、S2、S3 |
| OKR-4 | Windows 4.5.1 验证深度（模块） | 上游仅 Linux 4.7.2 | 模块最小宿主导入 + headless 通过 | + 本版实拍 | 同 initiative | `kb/verifications/` 与 `logs/kb/verify/**` | S1、S3 |

## Invariants

- **INV-3 — 原件缺失可辨:** IF 该版本已登记但归档缺失、校验失败或固定依赖缺失，THEN `local-kb open` shall 返回 `unavailable` 并列出缺失项。
- **INV-11 — 出处固定:** 每个条目 shall 携带来源仓库或数据集、固定修订与许可/署名信息。
- **INV-12 — 验证分记:** 每条验证记录 shall 分别标明引擎版本、操作系统与运行方式。
- **INV-14 — 视觉待验:** IF 视觉条目只有源 Demo 画面，THEN 条目 shall 显示“候选参考，当前版本视觉待验证”。
- **INV-15 — 宿主边界:** ④交付的全部 GDScript 工程、模块最小宿主与配方参考场景 shall 遵守 AGENTS 宿主边界。
- **INV-16 — 夹具隔离:** IF 条目属于一致性夹具快照，THEN 该条目 shall 带 `fixture` 标记且不进入正式目录快照。

## Requirements

- **E04-REQ-01 (UAC-06) — 固定来源:** `ui.score_display@0.1.0` shall 记录 Dodge the Creeps 修订 `14fcc0e` 的源场景、节点与素材路径。
- **E04-REQ-02 (UAC-17) — 六问卡:** 模块卡 shall 回答适用项目、驱动与配置、实例化连接释放、状态改变、依赖与素材、验证六问。
- **E04-REQ-03 — 重复值:** WHEN 宿主重复传入 7，`ScoreDisplay` shall 仍显示 7。
- **E04-REQ-04 — 文字隔离:** WHEN 调用方只改显示文字，宿主分数 shall 保持不变。
- **E04-REQ-05 (UAC-09) — 7 改 9:** WHEN 演示宿主分数由 7 改为 9，显示 shall 由 `HUD 7` 变为 `HUD 9`。
- **E04-REQ-06 (UAC-09) — 只连接一次:** WHEN 演示宿主重放接线，`score_changed(int)` 信号 shall 只连接一次。
- **E04-REQ-07 (UAC-06) — 独立导入:** WHEN 模块连同传递依赖复制到独立目录，Godot 4.5.1 shall 无缺失资源完成导入。
- **E04-REQ-08 (OKR-4) — 模块实测:** WHEN 模块最小宿主在 Windows 4.5.1 headless 通过，维护入口 shall 写分记环境的验证记录。
- **E04-REQ-09 — 本版实拍:** WHEN 最小宿主显示 `SCORE  7`，维护入口 shall 保存本版画面为 `visual-capture` 验证记录附件。
- **E04-REQ-10 (UAC-16) — 两宿主互不影响:** WHEN 一个宿主夹具改参数，另一宿主夹具的显示 shall 保持不变。
- **E04-REQ-11 (UAC-07) — 配方重开:** WHEN 调用 `open_recipe.py recipe.timer_score_display@0.1.0`，`local-kb` shall 返回正文、候选状态与固定模块依赖。
- **E04-REQ-12 (UAC-07) — 未知版本:** IF 配方版本或模块 ID 未登记，THEN `open_recipe.py` shall 返回 `version_missing` 或 `id_missing` 及已查范围。
- **E04-REQ-13 — 依赖缺失:** IF 配方任一固定依赖缺失，THEN `local-kb open` shall 返回 `unavailable` 并列出缺失依赖。
- **E04-REQ-14 — 接线顺序:** 配方 shall 声明接线顺序：挂载 Label、连接 `score_changed(int)`、显示初值、启动 Timer。
- **E04-REQ-15 (UAC-11) — 两种接法:** 配方 shall 为计时驱动与领取事件驱动各提供持有分数的最小宿主。
- **E04-REQ-16 (UAC-11) — 单次改值:** WHEN 一次有效事件发生，每个最小宿主 shall 只改一次分数。
- **E04-REQ-17 (UAC-10) — 配方夹具:** `kb/fixtures/recipe-l02` shall 覆盖漏填模块版本、省略引用、未知配方版本与依赖版本冲突，并提供 UAC-08 的任务范围对照输入与期望。
- **E04-REQ-18 — 别名约束:** IF `open_recipe.py` 收到 `--kind` 或空目标，THEN 别名 shall 返回 `invalid_request`。
- **E04-REQ-19 (UAC-12) — 反馈模块:** 目录 shall 含一个拆自官方 Demo、带可采样动画与声音提示的最小反馈模块。
- **E04-REQ-20 — 时钟采样:** 反馈模块 shall 按调用方提供的绝对时间采样动画。
- **E04-REQ-21 — 表现不结算:** 反馈模块 shall 不触发玩法结算。
- **E04-REQ-22 (UAC-12) — 静音辨识:** WHEN 声音静音，反馈模块 shall 以视觉线索呈现同一状态。
- **E04-REQ-23 (OKR-2) — 规模:** WHEN 管理员运行 `stats`，维护入口 shall 统计至少 1 个 `module` 与 1 个 `recipe` 条目。
- **E04-REQ-24 — 宿主边界:** 模块最小宿主与配方参考场景 shall 通过 INV-15 最小静态检查。
- **E04-REQ-25 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved | UAC owned (④侧) |
| --- | --- | --- | --- | --- | --- |
| **S1** | 开发者打开计分模块卡并运行最小宿主，看到本版实测 | E04-REQ-01 至 10、24 至 25 | INV-11、INV-12、INV-14、INV-15 | OKR-1、OKR-2、OKR-4 | UAC-01、UAC-06、UAC-09、UAC-16、UAC-17 |
| **S2** | 开发者重开组合配方，②用配方夹具校验 | E04-REQ-11 至 18、23 至 25 | INV-3、INV-11、INV-15、INV-16 | OKR-1、OKR-2 | UAC-07、UAC-08、UAC-09、UAC-10、UAC-11 |
| **S3** | 最小反馈模块以时钟采样动画与静音可辨的提示入库并实测 | E04-REQ-08、19 至 22、24、25 | INV-11、INV-12、INV-15 | OKR-1、OKR-2、OKR-4 | UAC-12 |

## Done when

- `open` 对 `ui.score_display@0.1.0` 返回源码、卡片与最小宿主；最小宿主在 Windows Godot 4.5.1 headless 通过并有本版实拍（OKR-4；INV-12）。
- `open_recipe.py recipe.timer_score_display@0.1.0` 返回正文、候选状态与固定依赖；未知版本与缺失依赖分别返回 `version_missing`、`unavailable`（OKR-1；INV-3）。
- `kb/fixtures/recipe-l02` 四类用例可被测试读取且全部带 `fixture: true`（INV-16）。
- 反馈模块入库，其实测结果单列，不阻塞 S1、S2 验收（initiative OQ-9）。
- `stats` 统计至少 1 模块、1 配方（OKR-2 Passable）。

## Boundaries

- Non-goal: `local02 recipe plan/check` 的 `scope=flow/project` 校验（归 ②）；本 epic 只交付夹具。
- Non-goal: 原 HUD 的开始按钮与消息计时；带对照场景的完整镜头/物理配方（以后做）。
- Non-goal: newrouge K3 C# 控件入模块目录。
- Touch point: E02 模板的 `GameMount` 挂点与 `verify-template` 验证流程；owner: epic-gdscript-template-setup-guide。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, section Capabilities / Notes（OQ-9）
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, section Epic map / E04、Acceptance traceability
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md, section AD-2、AD-8、AD-9、AD-10、AD-11、AD-13、AD-14
- adr — docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md, section 1、3
- companion — _bmad-output/initiative-local-04/upstream-load-bearing-details.md, section E04

## Notes

- Decision: 2026-12-11（无人值守）PRD 判断门：PRD E04 段与 saved notes、伴随文件 E04 节已给出拆分方法、六问、接线顺序、两种接法与夹具用例；模块宿主挂载约定由 ADR-0035 §1 `GameMount` 定下，剩余“复制目录约定”属 spine 明确延后到本 epic 切分的实现细节（在 S1 决定）。不另做 prd-epic、arch-epic；无独立界面设计需求。设 `refined: true`。
- Decision: 2026-12-11 S1 依赖 E02 S1（`GameMount`）与 E02 S2（`verify-template`）；S2 与 S3 都依赖 S1 的模块条目与宿主约定，彼此无共享代码，可并行。
- Assumption: 反馈模块的官方 Demo 来源与修订在 S3 选定，须含可采样动画与声音（initiative OQ-9）。
- Decision: 2026-12-12 OQ-8 已核实。保留官方 Demo MIT 与字体 OFL-1.1 许可文件。实拍由本仓采集，反馈音由模块运行时生成，未分发上游截图和音轨。
