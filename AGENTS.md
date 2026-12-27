# Repository Guide

本文件是 `local04` 的路由层，不承载大段细节。结构取自 `skyoxu/newrouge` main（`47c8e1f`）的 AGENTS.md，并按本仓模板 `skyoxu/godotgame` main（`8cc6098`）的实际目录与命令适配。稳定规则放到 `docs/agents/**`、`docs/workflows/**`、`docs/adr/**`、`docs/architecture/**`。

## 项目标识

- Repository: `local04`（Local 04 / ④ 模板内嵌知识库）
- 模板来源: `skyoxu/godotgame` main；本仓保留模板的 Godot + C# 工程与脚本链路
- 产品范围: 为本地游戏项目提供固定版本的通用工程模板（GDScript 与 C#）、Capability 词条、视觉参考、机制类别骨架、Godot 原子模块、组合配方、引擎工具目录与官方排错索引，以及只读查询入口
- 需求上游（SSoT）: `local-04-knowledge-prd-v0.2.md`。历史条目、已交付故事及原始行号按 `local-04-knowledge-prd-v0.1.md` 追溯
- 兄弟仓 Local 01 设计工作台以 `C:\kaifa\local01` 最新本地实现为准。历史 PRD 副本仅供追溯，联调见 [首轮契约](docs/workflows/local-01-kb-contract.md)。
- 母文档（仅追溯来源）: `newrouge-local-game-workflow-v0.1.md`、`user-sandbox-refactor-discussion-v0.4.md`
- 默认交付姿态: `playable-ea`（Local 04 PRD §1.1）；默认安全姿态: `host-safe`
- 模板升级对齐基线: `docs/workflows/template-upgrade-protocol.md`

## 最高编码规则

- 所有中文文本的读写必须使用 Python 并显式 UTF-8，例如 `Path(path).read_text(encoding="utf-8")` 与 `Path(path).write_text(text, encoding="utf-8", newline="\n")`。
- 不得使用 PowerShell、`Get-Content`、`Set-Content`、`Out-File`、`Add-Content`、`type`、`echo`、`copy con` 等 Windows 原生文本工具读写中文文本。
- 命令脚本需要中文字面量时，写成 Python 文件，或使用 ASCII 源码加 Unicode 转义，再以 UTF-8 写出目标文件。
- 适用于 `AGENTS.md`、`README.md`、`workflow.md`、`docs/**/*.md`、`.agents/skills/**/SKILL.md`、`_bmad-output/**`、原型记录与 project-health 文档。
- 本机沙箱内 `py -3` 可能找不到解释器，此时改用 `python`。

## 不可协商规则

- 与用户沟通统一使用中文。
- 默认环境是 Windows，命令必须可在 Windows 执行。
- 文档读写统一 UTF-8。
- 不使用 Emoji。
- 代码、脚本、测试、注释、打印文本统一英文；仅明确面向用户的文档使用中文。
- 日志、审计和证据统一放在 `logs/**`。
- 非 trivial 任务必须显式分步并持续更新进度。
- 不保留无用兼容层，过期路径应清理。
- 代码与脚本体量红线（详参 `docs/agents/12-execution-rules.md`）：新增单个脚本/模块原则上不超过 `400` 行、单个新增函数原则上不超过 `80` 行；修改存量超标文件实行棘轮原则（只许净减或按职责外拆，禁止继续堆大）；确需豁免须先说明理由。
- Review `Needs Fix` 按 fix-through 与 P1 floor 处理：必修项先修；允许延期的 findings 进入 `docs/technical-debt.md`。只有真实政策/权威/不可逆决定才写 `decision-logs/`，只有跨 session、顺序协调、迁移或分阶段恢复需要才写 `execution-plans/`。
- 代码或测试变更至少引用一条已接受 ADR；阈值、契约、安全口径或发布策略变化时新增或 supersede ADR。
- 高风险动作先询问；禁止通过关闭测试拿绿灯；不回退用户改动。

## Context Reset 与按任务读取

Context Reset 后先读取本文件，再按当前任务范围选择首要入口；不要固定预加载一组无关文档，也不要用“目录中最新 plan/decision”猜测当前任务。跨领域任务取必要路由的并集。

| 任务范围 | 首要入口 | 按需补充 |
| --- | --- | --- |
| 项目身份/状态 | `README.md` | 本文件“项目标识”；当前 BMad initiative 的 ticket |
| Local 04 需求 | `local-04-knowledge-prd-v0.2.md` | ①联调见 `docs/workflows/local-01-kb-contract.md` 和 Local 01 最新实现。母文档仅用于追溯 |
| BMad 规划与实施（本仓主流程） | `_bmad-output/` 下当前 initiative 的 PRD、spec、architecture 与 tickets | 见下文“BMad 7 工作流”；`_bmad/config.toml` |
| Architecture/Contract | `docs/architecture/ADR_INDEX_GODOT.md` | 相关 ADR、Base/Overlay、`Game.Core/Contracts/**` |
| Knowledge 检索/发布（模板内核） | `knowledge/`（contracts、policies、catalogs） | `dev_cli.py knowledge-locate/knowledge-context/knowledge-check/knowledge-publish`；`docs/workflows/project-health-knowledge.md` |
| Testing | `docs/testing-framework.md` | `docs/agents/04-closed-loop-testing.md`、`docs/agents/09-quality-gates-and-done.md` |
| Harness/工作流维护 | `docs/workflows/run-protocol.md` | `docs/workflows/local-hard-checks.md`、`docs/workflows/stable-public-entrypoints.md`、`docs/workflows/script-entrypoints-index.md` |
| 模板定制/升级 | `docs/agents/10-template-customization.md` | `docs/workflows/template-bootstrap-checklist.md`、`docs/workflows/template-upgrade-protocol.md` |
| 安全/发布/运行运维 | `docs/agents/15-security-release-health-and-runtime-ops.md` | `DELIVERY_PROFILE.md` |
| 目录职责 | `docs/agents/16-directory-responsibilities.md` | `docs/agents/02-repo-map.md` |
| 模板 Chapter 3–7 / Prototype（仅显式要求时） | `workflow.md` | `.agents/skills/workflow-chapter*/SKILL.md`、`docs/workflows/prototype-lane.md`；Local 04 PRD §1.1 已将 Chapter 系列、Taskmaster 三联与章节门禁移出本仓需求 |
| 显式 plan/decision 工作 | 用户或当前任务绑定的具体文件 | 该文件引用的来源；不按目录时间戳猜测 |

历史日志是证据而不是当前指令。被当前 ticket、ADR、冻结来源或显式 plan/decision 引用时再展开；source 缺失且影响边界判断时 fail closed，不用摘要猜测替代。

## Local 七阶段交付与审核

本项目与另两个 Local 项目共用全局 `review-delivery-workflow` 和 BMAD 7.3。收到七阶段交付、审核或复验请求时，先读 `~/.agents/skills/review-delivery-workflow/SKILL.md` 与其 `references/local-bmad-73.md`，各阶段审查前再完整读对应检查表。未列出技能时直接核对该路径。只要求审核时保持只读，历史交接副本仅用于追溯。明确要求实施时按表调用，七阶段内默认 `review=high`、`commit=none`，不自动提交或推送。

## BMad 7 工作流

本仓使用 BMad Method 7.x（全局安装，`_bmad/config.toml`，输出目录 `_bmad-output/`）。6.x 的 `bmad-create-prd`、`bmad-create-architecture`、`bmad-create-epics-and-stories`、`bmad-sprint-planning`、`bmad-dev-story` 等已退役，不再使用。

- 路由与建议: `bmad`
- PRD: `bmad-agent-pm`（John）
- spec / initiative、epic、story 切分与看板: `bmad-agent-po`（Sofia）
- 架构与 ADR: `bmad-agent-architect`（Winston）
- 实施使用 `bmad-agent-dev`（Amelia）的 `BUILD`，无人值守用 `auto`，经授权的多 Story 编排用 `ORCHESTRATE`。
- 审查: `bmad-review`（产物）、`bmad-code-review`（代码）

## 权威来源

优先使用以下来源，不要随意重建索引。

- 需求: `local-04-knowledge-prd-v0.2.md`；BMad 规划产物 `_bmad-output/**`
- PRD（模板）: `docs/prd/**`
- ADR: `docs/adr/ADR-*.md`、`docs/architecture/ADR_INDEX_GODOT.md`
- Base 架构: `docs/architecture/base/**`
- Overlay: `docs/architecture/overlays/<PRD-ID>/08/**`
- 测试规则: `docs/testing-framework.md`
- 交付与执行协议: `DELIVERY_PROFILE.md`、`docs/workflows/run-protocol.md`、`docs/workflows/local-hard-checks.md`
- Taskmaster 三联 `.taskmaster/tasks/*.json`: 本仓当前不存在，仅在显式走模板 Chapter 3 后才可作为来源。

## 核心入口

- 仓库硬检查: `python scripts/python/dev_cli.py run-local-hard-checks --godot-bin "$env:GODOT_BIN"`
- 项目健康: `python scripts/python/dev_cli.py project-health-scan`（结果 `logs/ci/project-health/latest.html`）
- 知识检索: `python scripts/python/dev_cli.py knowledge-locate ...`
- 目录边界: `python scripts/python/dev_cli.py check-directory-boundaries`
- 任务恢复（仅当模板 Chapter 6 运行已存在）: `python scripts/python/dev_cli.py resume-task --task-id <id> --recommendation-only`，再 `chapter6-route --task-id <id> --recommendation-only`

## Recovery Stop-Loss Signals

- `rerun_guard`: 确定性路径已经给出停止信号，不要盲目重跑。
- `llm_retry_stop_loss`: 确定性已绿，且首轮长时 LLM 已超时；优先走窄化收敛而非全量重跑。
- `sc_test_retry_stop_loss`: 同一运行内重复单测重试已证明无效；先修单测根因再继续。
- `waste_signals`: 在已知单测/根因失败后仍发生引擎链路消耗；应先止损再执行后续步骤。

## 架构与契约规则

- 契约 SSoT 在 `Game.Core/Contracts/**`；契约代码 BCL-only，不得引用 `Godot.*`。
- 领域逻辑在 `Game.Core/**`；Godot 适配在 `Game.Godot/**` 与 adapter 层。
- Base 第 08 章只保留模板；功能纵切仅放在 `docs/architecture/overlays/<PRD-ID>/08/**`，不复制 Base/ADR 的阈值正文。
- 架构变更按 arc42 顺序：不可逆决定 -> 横切规则 -> 运行骨架 -> 功能切片。
- 宿主边界在所有档位保持硬约束：仅 `res://` 与 `user://`、仅 HTTPS、`ALLOWED_EXTERNAL_HOSTS`、`GD_OFFLINE_MODE`、禁止动态加载外部代码。
- ④ 对外只读：查询入口不写目标游戏项目；建仓、接线、签认属于 ① / ②。

## 测试规则

- 领域逻辑: xUnit（`Game.Core.Tests/**`）。
- 场景与引擎胶水: GdUnit4（`Tests.Godot/**`）。
- Python 工具与 CLI: 与脚本同仓的单元测试，输出证据到 `logs/**`。
- 禁止通过关闭测试拿绿灯。

## 文档规则

- 保持仓库标识为 `local04`，清理过期模板名与无效示例。
- 契约字段用路径引用，不做文档内重复粘贴。
- 本文件保持路由层；细节写入 `docs/agents/**` 或对应 owning doc。
- 持久意图写 `execution-plans/`，决策写 `decision-logs/`，高频证据写 `logs/`。
