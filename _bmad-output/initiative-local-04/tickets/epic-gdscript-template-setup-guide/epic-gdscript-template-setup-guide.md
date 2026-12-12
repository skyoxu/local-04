---
type: epic
title: "E02 通用 GDScript 工程模板与建仓指引"
parent: initiative-local-04
covers: [CAP-4, CAP-5]
okrs: [OKR-1, OKR-2, OKR-4]
invariants: [INV-1, INV-3, INV-7, INV-11, INV-12, INV-15]
sources:
  - _bmad-output/initiative-local-04/initiative-local-04.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - local-04-knowledge-prd-v0.1.md
companions:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
after: []
refined: true
risk: high
---

# E02 通用 GDScript 工程模板与建仓指引

## Description

在 `kb/entries/engineering-template/local04.godot.windows-gdscript/0.1.1/src/` 从原始归档取得静态 GDScript 工程（ADR-0036），确定性打包为 ZIP 并登记为条目；在 Windows Godot 4.5.1 mono 上完成导入、冒烟、变异与导出验证；另登记只读建仓与单项目 GDD 指引 `local04.setup_guide@0.1.0`。规范见 [ADR-0035](../../../../docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md) 与骨干 AD-2、AD-12 至 AD-14。

## Outcome

Local 02 与独立开发者取得 `local04.godot.windows-gdscript@0.1.1`，在 Windows Godot 4.5.1 上冒烟计数 1、1、2，“释放触发”变异在按下步骤失败（OKR-4 Passable），导出模板安装后两个同级工程导出并可辨认（OKR-4 Good）。

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | ④侧验收覆盖（UAC-01 模板部分、02、03、14a、14b、15） | 0 | 100% “④完整”行 | + “④部分”行的④侧 | 同 initiative | epic 关闭时汇总证据 | S1、S2、S3、S4 |
| OKR-2 | 目录规模：1 模板 | 0 | 1 模板入快照 | 同左 | 同左 | `local_kb_admin.py stats` | S2 |
| OKR-4 | Windows 4.5.1 验证深度 | 上游仅 Linux 4.7.2 | 导入 + headless 冒烟 1、1、2 | + PCK 导出并从包启动；两个同级工程可辨认 | + EXE、桌面交互复核、实拍 | `kb/verifications/` 与 `logs/kb/verify/**` | S1、S2、S3 |

## Invariants

- **INV-1 — 查询只读:** `local-kb` 查询入口 shall 不写入目标游戏项目的任何文件。
- **INV-3 — 原件缺失可辨:** IF 该版本已登记但归档缺失、校验失败或固定依赖缺失，THEN `local-kb open` shall 返回 `unavailable` 并列出缺失项。
- **INV-7 — 发布权:** IF 一次 `published` 或 `retired` 状态变更缺少管理员决定记录，THEN 维护入口 shall 拒绝该变更。
- **INV-11 — 出处固定:** 每个条目 shall 携带来源仓库或数据集、固定修订与许可/署名信息。
- **INV-12 — 验证分记:** 每条验证记录 shall 分别标明引擎版本、操作系统与运行方式。
- **INV-15 — 宿主边界:** ④交付的全部 GDScript 工程、模块最小宿主与配方参考场景 shall 遵守 AGENTS 宿主边界。

INV-7 在本 epic 以其后缀规则 INV-7b（版本不可变）起作用：已登记 ZIP 与源树重建结果不一致即拒绝。

## Requirements

- **E02-REQ-01 (UAC-14a) — 冷烟计数:** WHEN `qa/smoke.gd` 依次注入空格按下、空格释放与鼠标左击，模板 shall 记录确认计数 1、1、2。
- **E02-REQ-02 — 启动日志:** WHEN 模板主场景就绪，`scripts/main.gd` shall 输出 `[bootstrap] ready` 日志行。
- **E02-REQ-03 — 输入信号:** WHEN `project_confirm` 输入被接受，`scripts/main.gd` shall 发出 `confirmed(total)` 信号。
- **E02-REQ-04 — 输入日志:** WHEN `project_confirm` 输入被接受，`scripts/main.gd` shall 向 `user://logs/godot.log` 追加一行 `[input]` 日志。
- **E02-REQ-05 (UAC-14a) — 变异失败:** IF 输入触发被改为“释放触发”，THEN 冒烟 shall 在按下步骤失败。
- **E02-REQ-06 — GDScript 纯净:** 模板 `project.godot` shall 不含 `C#` 特性、`[dotnet]` 节、Chapter 编排或网络调用。
- **E02-REQ-07 — 挂点:** 模板 `scenes/main.tscn` shall 提供原版 `Node` 直属子节点 `GameMount`。
- **E02-REQ-08 — 根工程隔离:** 根 Godot 工程 shall 不导入 `kb/` 下任何资源。
- **E02-REQ-09 — 根预设排除:** 根 `export_presets.cfg` shall 在 `exclude_filter` 中包含 `res://kb/**`。
- **E02-REQ-10 — 确定性 ZIP:** WHEN 管理员两次运行 `build-template`，维护入口 shall 产出逐字节相同的 ZIP。
- **E02-REQ-11 — 内嵌清单:** 模板 ZIP shall 内嵌列出其余每个文件 SHA-256 的 `template-manifest.json`。
- **E02-REQ-12 — 漂移拒绝:** IF 源树重建的 ZIP 与已登记 ZIP 不一致，THEN 维护入口 shall 拒绝该版本。
- **E02-REQ-13 — 换行拒绝:** IF `src/` 文本文件含 CRLF、`..` 或软链接，THEN 维护入口 shall 拒绝构建。
- **E02-REQ-14 (UAC-01, OKR-2) — 模板重开:** WHEN 模板 0.1.1 已入快照，`local-kb open` shall 返回 `ok` 与 ZIP 相对路径及摘要。
- **E02-REQ-15 — 0.1.0 缺失:** WHEN 从补档前快照请求 `local04.godot.windows-gdscript@0.1.0`，`local-kb open` shall 返回 `unavailable`。
- **E02-REQ-16 — 隔离副本:** 维护入口 `verify-template` shall 只在 `logs/kb/verify/<run-id>/` 下的解压副本中导入、冒烟与变异。
- **E02-REQ-17 (OKR-4) — 验证记录:** WHEN `verify-template` 完成，维护入口 shall 写一条分记引擎版本、操作系统与 `run_mode` 的 `VR-*.json`。
- **E02-REQ-18 — 最小边界检查:** IF 模板源含 `res://` 与 `user://` 之外路径、`http://` 或 `OS.execute`，THEN 维护入口 shall 拒绝构建。
- **E02-REQ-19 — 导出模板安装:** WHEN 首次导出验证前，管理员 shall 安装 4.5.1 mono 导出模板并写一条 `locally-installed` 记录。
- **E02-REQ-20 (UAC-14b) — 同级工程可辨:** WHEN 两个同级副本以同一构建名依次导出，各自 PCK shall 在空目录启动时输出各自工程标识。
- **E02-REQ-21 (UAC-15) — 仅采用导出预设:** WHEN 样例既有游戏只合入导出预设，导出结果 shall 保留原场景、节点与 InputMap。
- **E02-REQ-22 (UAC-15) — PCK 与 EXE 分记:** WHEN 样例既有游戏导出完成，维护入口 shall 分别记录 PCK 启动与 EXE 结果。
- **E02-REQ-23 — mono 如实:** 每条导出验证记录 shall 标明 mono 编辑器与 mono 导出模板变体。
- **E02-REQ-24 (UAC-02) — 指引内容:** WHEN 开发者打开 `local04.setup_guide@0.1.0`，指引 shall 给出 `playable-ea` 默认、入口检查顺序与元数据“待重构”标记。
- **E02-REQ-25 (UAC-02) — 阅读不改仓:** WHEN 开发者阅读或重开指引，游戏仓文件 shall 保持不变。
- **E02-REQ-26 (UAC-03) — 单项目 GDD:** 指引 shall 规定模板入口只指向仓内 `docs/gdd/`，项目索引字段含来源项目与修订。
- **E02-REQ-27 (OKR-1) — 验收证据:** 本 epic 负责的每个 UAC shall 至少有一个名称含该 UAC ID 的自动化测试或 `kb/verifications/` 记录。

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved | UAC owned (④侧) |
| --- | --- | --- | --- | --- | --- |
| **S1** | 模板源树在 Windows Godot 4.5.1 上导入并冒烟 1、1、2，变异失败 | E02-REQ-01 至 09、27 | INV-12、INV-15 | OKR-1、OKR-4 | UAC-14a |
| **S2** | 维护者确定性打包、实测并登记模板，0.1.1 可重开、0.1.0 在补档前快照报缺 | E02-REQ-10 至 18、27 | INV-3、INV-7（含 7b）、INV-11、INV-12、INV-15 | OKR-1、OKR-2、OKR-4 | UAC-01 |
| **S3** | 安装导出模板后两同级工程与样例既有游戏导出并启动 | E02-REQ-19 至 23、27 | INV-12、INV-15 | OKR-1、OKR-4 | UAC-14b、UAC-15 |
| **S4** | 开发者只读打开建仓与单项目 GDD 指引 | E02-REQ-24 至 27 | INV-1、INV-11 | OKR-1 | UAC-02、UAC-03 |

## Done when

- `verify-template` 在 Windows Godot 4.5.1 mono 上记录导入与冒烟计数 1、1、2，变异在按下步骤失败，验证记录入 `kb/verifications/`、原始日志入 `logs/kb/verify/`（OKR-4 Passable；INV-12）。
- 两次 `build-template` 产出逐字节相同 ZIP，内嵌清单哈希与文件一致（INV-7b）。
- 导出模板安装记录存在，两个同级工程 PCK 在空目录启动可辨认；未安装前 UAC-14b、UAC-15 导出步骤单列为“受阻”（OKR-4 Good）。
- `local-kb open` 对模板 0.1.1 返回 `ok`、对补档前快照的 0.1.0 返回 `unavailable`，对指引返回 `ok`（OKR-1、OKR-2）。
- 根工程 headless 导入后 `.godot/` 不含 `kb/` 资源；`run-local-hard-checks` 保持绿色。

## Boundaries

- Non-goal: 完整 INV-15 扫描与误报豁免（归 E07）；本 epic 只做模板自检的最小规则。
- Non-goal: 标准版（非 mono）编辑器与导出模板验证（OKR-4 Excellent，延后）。
- Non-goal: 真实目标游戏仓的合入与接线（归 ②）；本 epic 只用样例既有游戏。
- Touch point: 根 `export_presets.cfg`、`.gitignore`（`!kb/**/*.uid`、`kb/**/.godot/`、`kb/**/artifacts/`）、`.gitattributes`（`*.uid text eol=lf`）；owner: epic-gdscript-template-setup-guide。
- Touch point: `scripts/ci/install_export_templates.ps1` — 可顺带修复 PowerShell 5.1 下 `.tpz` 解压问题，非必需；owner: epic-gdscript-template-setup-guide。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, section Capabilities
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, section Epic map / E02、Acceptance traceability
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md, section AD-2、AD-12、AD-13、AD-14、Structural seed and operations
- adr — docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
- companion — _bmad-output/initiative-local-04/upstream-load-bearing-details.md, section E02

## Notes

- Decision: 2026-12-11（无人值守）PRD 判断门：PRD E02 段与 saved notes、上游 §1.3 实物表、ADR-0035 已定下模板实物、冒烟断言、导出口径与失败路径；无开放产品问题，不另做 prd-epic；打包与验证流程已由 ADR-0035 规定，不另做 arch-epic；无界面设计需求。据此设 `refined: true`。
- Decision: 2026-12-11 S1 不依赖 E01，可与 E01 S1 并行（只写模板源树与根预设/`.gitignore`，以直接 Godot 命令取证）；S2 需要 E01 S1 的条目信封、快照与维护入口脚手架；S3 依赖 S2 的 `verify-template`；S4 只需 E01 S1。
- Decision: 2026-12-11 导出模板联网安装由编排方授权的构建代理在沙箱外执行（`BypassSandbox`），故 S3 `hitl = false`；网络不可用时 S3 停在“受阻”并单列 UAC-14b、UAC-15 导出步骤（ADR-0035 Consequences）。
- Assumption: 模板内部文件写法、渲染器选择与 `qa/smoke.gd` 写法在 S1 决定（spine Explicitly deferred decisions）。
- Decision: 2026-12-11 S3 的导出验证以独立维护子命令与独立模块实现（不改 S2 的 `verify-template` 核心），E04 S1 扩展 `verify-template` 以支持模块最小宿主；两者只在维护入口的子命令注册处相邻，按 E01 的可插拔约定新增注册项即可，不设互相 `after`，避免 E04 等待联网的导出故事。

- Decision: 2026-12-12 按 ADR-0036 保存 0.1.1 原始 ZIP，源树与原件对应，确定性 ZIP 独立生成。0.1.0 登记预期摘要，补档归 Story 7.2。
