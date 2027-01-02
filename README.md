# Local 04 · 模板内嵌知识库

[整稿检索 1.6.3](kb/mechanics/evidence.md) · [证据复核与两组对照](assessments/mechanic-coverage/evidence.md) · [整稿检索 1.6.2](kb/mechanics/scope.md) · [模式回归与两组盲测](assessments/mechanic-coverage/scope.md) · [1.6.1](kb/mechanics/roles.md) · [动作对象与 24 稿盲测](assessments/mechanic-coverage/roles.md) · [1.6.0 与 1.5.3](kb/mechanics/chains.md) · [行为链与 24 稿盲测](assessments/mechanic-coverage/chains.md) · [1.5.2 GLB 修复](assessments/mechanic-coverage/context.md) · [1.5.1 精度修订](assessments/mechanic-coverage/precision.md) · [1.5.0 整稿基线](assessments/mechanic-coverage/document.md) · [独立来源整稿预评测](assessments/mechanic-coverage/blind.md) · [1.4.1 复核评测](assessments/mechanic-coverage/review.md) · [1.4.x 混合检索](kb/mechanics/hybrid.md) · [1.4.0 三组对照](assessments/mechanic-coverage/hybrid.md) · [1.3.0 诊断与隔离评测](assessments/mechanic-coverage/semantic.md) · [1.2.0 组合与跨来源评测](assessments/mechanic-coverage/pairing.md) · [1.1.0 百稿复验](assessments/mechanic-coverage/adaptation.md) · [1.0.0 百稿基线](assessments/mechanic-coverage/README.md) · [逐稿明细](assessments/mechanic-coverage/cases.md)

[Local 02 M00 双语言交付及兼容读取](docs/workflows/local-02-m00.md) · [M00–M15 分模块联调对账表](docs/workflows/local-02-module-tracking.md)

[39 套机制骨架、44 份类型指南与 16 套组合对照](kb/mechanics/README.md) · 仅供本地查询，H2 保持关闭。

[R5 机制检索](kb/capabilities/l2r1/QUERY.md) · [English](kb/capabilities/l2r1/QUERY.en.md) · [版本清单](kb/releases/l2-query-v1.json)。在 Local 04 根目录使用 `query.py` 查询 v2.6 至 v2.14 的双语定义、场景实例及依赖关系。

[离线发布包与校验命令](kb/releases/README.md) 包括 GDD v1 和 Capability v2.0 至 v2.14，各自提供创作与隔离评测两种模式。

在 Windows 上用 Python 3.11 或更高版本打开 [离线知识库](kb/README.md)。检索、重开和查看来源只需 Python 标准库。运行样例另需 Godot。模板和条目的采用由目标项目决定。

```powershell
python kb/tool/local_kb.py query --kind capability --text "背包满时不入包"
python kb/tool/local_kb.py open ui.score_display@0.1.0
```

- [当前产品需求 v0.2](local-04-knowledge-prd-v0.2.md) · [历史需求 v0.1](local-04-knowledge-prd-v0.1.md) · [原工作流程图](local-04-knowledge-flows.pdf)
- [Local 01 联调契约与复验步骤](docs/workflows/local-01-kb-contract.md) · H1 可零引用，唯一已发布主骨架由 Local 02 在 H2 确认
- [逐项需求对账](_bmad-output/initiative-local-04/requirements-reconciliation.md)与[实施验证记录](_bmad-output/initiative-local-04/delivery-report.md)
- [仓库维护约定](AGENTS.md)与[只读契约](docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md)

本仓保留原有 Godot + C# 根工程及其质量检查。下方的上游工程说明保留了原有徽章。GDScript 与 C# 工程模板已随 [M00 基线](docs/workflows/local-02-m00.md) 发布。

## 原子模块

[模块检索和接线说明](kb/README.md#原子模块的检索和接入) · [接入契约](docs/adr/ADR-0050-module-contract.md)。下列维护命令分别验证独立运行和最小宿主接入。使用本机 Godot 4.5.1 mono 控制台程序，结果仅写入日志，不修改原件和发布状态。

```powershell
python kb/tool/local_kb_admin.py verify-module ui.score_display@0.1.0 --godot-bin "$env:GODOT_BIN"
python kb/tool/local_kb_admin.py verify-module ui.result_pulse@0.1.0 --godot-bin "$env:GODOT_BIN"
```

## GDD 提取后检索

[独立离线读取与复验](kb/gdd/README.md) · [五源清点和验收记录](_bmad-output/initiative-local-04/gdd-integration.md)。本轮沿用六个 Capability。隔离演练与独立盲测分别记录，现有样本只作回归。

[BMAD 7.3 逐条对账](_bmad-output/initiative-local-04/reconciliation-73.md) · [Local 01 和 Local 02 固定来源](docs/workflows/local-04-reader-compatibility.md)

## Local 04 维护与复验

以下命令从仓库根执行。只读分发副本不带维护入口。维护工具、条目、快照及契约归 `kb/`。模板工程本身的 `knowledge/` 目录仍沿用原有职责。

```powershell
python kb/tool/local_kb_admin.py validate
python kb/tool/local_kb_admin.py stats
python -m unittest discover -s kb/tool/tests -t kb/tool
python kb/tool/local_kb_admin.py build-template
python kb/tool/local_kb_admin.py export-readonly --output artifacts/kb/readonly-example
```

模板打包输出到 `artifacts/kb/build/`。导出目录必须尚不存在。维护命令也支持 `--kb-root` 指向独立的维护副本。导出包含台账内快照以及它们引用的归档、验证附件和读取器。不会复制测试、夹具、决定文件或管理员代码。

需要复验时在 Windows 上设置当前终端的 `GODOT_BIN`，指向 Godot 4.5.1 mono 控制台程序，安装对应的 Windows Desktop x86_64 导出模板。以下操作会运行引擎并追加验证记录。截图需要图形桌面。建议先在独立维护副本上复验。

```powershell
python kb/tool/local_kb_admin.py verify-template --godot-bin "$env:GODOT_BIN"
python kb/tool/local_kb_admin.py verify-exports --godot-bin "$env:GODOT_BIN"
python kb/tool/local_kb_admin.py verify-score --godot-bin "$env:GODOT_BIN"
python kb/tool/local_kb_admin.py verify-recipe --godot-bin "$env:GODOT_BIN"
python kb/tool/local_kb_admin.py verify-feedback --godot-bin "$env:GODOT_BIN" --capture
```

- 用 `snapshot --catalog-version <目录版本>` 生成和激活快照。相同输入产生相同快照。已有版本的内容冻结，修改内容时登记新版本。
- 用 `decide --help` 查看发布与退役参数。只有管理员作出明确决定后才填写真实决定人、日期、理由及变更前后状态。测试数据放在独立夹具中。
- 用 `restore-archive --help` 查看单次补档参数。摘要必须与预登记值一致。无预期摘要时记录原件未经比对。双重文件锁阻止切换与回滚时，保留已登记的内容，解锁后按错误提示用同一目录版本重试快照，避免再次补档或重复写决定。
- 根工程全量检查前运行 `dotnet build GodotGame.csproj --configuration Debug`，再执行 `python scripts/python/dev_cli.py run-local-hard-checks --godot-bin "$env:GODOT_BIN" --delivery-profile playable-ea`。原始证据保存在 `logs/`。

[![Windows Export Slim](https://github.com/skyoxu/godotgame/actions/workflows/windows-export-slim.yml/badge.svg)](https://github.com/skyoxu/godotgame/actions/workflows/windows-export-slim.yml) [![Windows Release](https://github.com/skyoxu/godotgame/actions/workflows/windows-release.yml/badge.svg)](https://github.com/skyoxu/godotgame/actions/workflows/windows-release.yml) [![Windows Quality Gate](https://github.com/skyoxu/godotgame/actions/workflows/windows-quality-gate.yml/badge.svg)](https://github.com/skyoxu/godotgame/actions/workflows/windows-quality-gate.yml)

## 上游 Godot Windows-only Template (C#)

即开即用，可复制的 Godot 4 + .NET（Windows-only）项目模板。

## Highest Encoding Rule
- All Chinese text reads and writes must use Python with explicit UTF-8, for example `Path(path).read_text(encoding="utf-8")` and `Path(path).write_text(text, encoding="utf-8", newline="\n")`.
- Do not use PowerShell, `Get-Content`, `Set-Content`, `Out-File`, `Add-Content`, `type`, `echo`, `copy con`, or other Windows-native text tools to read or write Chinese text.
- If a command script must contain Chinese literals, write it as a Python file or use ASCII-only Python source with Unicode escapes, then write the target file as UTF-8.
- This rule applies to `AGENTS.md`, `README.md`, `workflow.md`, `docs/**/*.md`, `.agents/skills/**/SKILL.md`, prototype records, and project-health documentation.
- Code, tests, logs, and machine output remain English unless the file is explicitly user-facing documentation.

## About This Template

Production-ready Godot 4.5 + C# game template with enterprise-grade tooling.

### Why This Template
- **Historical lineage**: this repository was originally bootstrapped from a legacy stack and is now fully standardized on Godot 4.5 + C# .NET 8 (Windows-only).
- **Purpose**: Eliminate setup overhead with pre-configured best practices
- **For**: Windows desktop games (simulation, management, strategy)

### Key Features
- **AI-Friendly**: Optimized for BMAD, SuperClaude, Claude Code workflows
- **Quality Gates**: Coverage (≥90%), Performance (P95≤20ms), Security baseline
- **Testable Architecture**: Ports & Adapters + 80% xUnit + 15% GdUnit4
- **Complete Stack**: Godot 4.5, C# .NET 8, xUnit, GdUnit4, godot-sqlite, Sentry

**Full technical details**: See `CLAUDE.md`

---

## 3‑Minute From Zero to Export（3 分钟从 0 到导出）

1) 安装 Godot .NET（mono）并设置环境：
   - `setx GODOT_BIN C:\Godot\Godot_v4.5.1-stable_mono_win64.exe`
2) 运行最小测试与冒烟（可选示例）：
   - `./scripts/test.ps1 -GodotBin "$env:GODOT_BIN"`（默认不含示例；`-IncludeDemo` 可启用）
   - `./scripts/ci/smoke_headless.ps1 -GodotBin "$env:GODOT_BIN"`
3) 在 Godot Editor 安装 Export Templates（Windows Desktop）。
4) 导出与运行 EXE：
   - `./scripts/ci/export_windows.ps1 -GodotBin "$env:GODOT_BIN" -Output build\Game.exe`
   - `./scripts/ci/smoke_exe.ps1 -ExePath build\Game.exe`

One‑liner（已在 Editor 安装 Export Templates 后）：
- PowerShell：`$env:GODOT_BIN='C:\\Godot\\Godot_v4.5.1-stable_mono_win64.exe'; ./scripts/ci/export_windows.ps1 -GodotBin "$env:GODOT_BIN" -Output build\Game.exe; ./scripts/ci/smoke_exe.ps1 -ExePath build\Game.exe`

## What You Get（模板内容）
- 适配层 Autoload：EventBus/DataStore/Logger/Audio/Time/Input/SqlDb
- 场景分层：ScreenRoot + Overlays；ScreenNavigator（淡入淡出 + Enter/Exit 钩子）
- 安全基线：仅允许 `res://`/`user://` 读取，启动审计 JSONL，HTTP 验证示例
- 可观测性：本地 JSONL（Security/Sentry 占位），性能指标（[PERF] + perf.json）
- 测试体系：xUnit + GdUnit4（示例默认关闭），一键脚本
- 导出与冒烟：Windows-only 脚本与文档

## Delivery Profiles
- `DELIVERY_PROFILE=playable-ea`：最快的可玩性校验档位；覆盖率、语义审查、验收硬门尽量止损，安全默认派生到 `host-safe`。
- `DELIVERY_PROFILE=fast-ship`：模板默认档位；保留基本主机安全、核心测试和发版前的必要约束，适合日常开发。
- `DELIVERY_PROFILE=standard`：收口档位；ADR、验收、语义门禁更严格，安全默认派生到 `strict`。
- 生效优先级：CLI `--delivery-profile` > 环境变量 `DELIVERY_PROFILE` > 仓库默认 `fast-ship`。
- CI 工作流 `windows-quality-gate.yml` / `ci-windows.yml` 已接入 `delivery_profile` 输入，并会在 Step Summary 固化 `DeliveryProfile:` 与 `SecurityProfile:`。
- `prototype lane` 是探索通道，不是新的 `DELIVERY_PROFILE`；它只决定工作是否进入正式任务流，不替代正式交付门禁。

## Quick Links

### Daily Ops
- Daily Workflow: `workflow.md`
- Bootstrap Workflow Example: `workflow.example.md`
- Chapter 6 T56 Optimization Guide: `docs/workflows/chapter-6-t56-optimization-guide.md`
- Chapter 7 UI Wiring GDD: `docs/gdd/ui-gdd-flow.md`
- Chapter 3-7 Component Routing: `docs/workflows/chapter3-7-component-routing.md`
- UI/UX Implementation Policy: `docs/workflows/ui-ux-implementation-policy.md`
- Chapter 7 Profile: `docs/workflows/chapter7-profile.json` (minimal seed: `docs/workflows/templates/chapter7-profile.minimal.example.json`)
- Chapter 7 Profile Guide: `docs/workflows/chapter7-profile-guide.md`
- Stable Public Entrypoints: `docs/workflows/stable-public-entrypoints.md`
- Delivery Profile 说明：`DELIVERY_PROFILE.md`
- Session Recovery: `docs/agents/01-session-recovery.md`
- Persistent Harness: `docs/agents/03-persistent-harness.md`
- Local Hard Checks: `docs/workflows/local-hard-checks.md`
- Project Health Dashboard: `docs/workflows/project-health-dashboard.md`
- Unified Technical Debt Register: `docs/technical-debt.md`

### Migration / Template Upgrade
- Template Bootstrap Checklist: `docs/workflows/template-bootstrap-checklist.md`
- Template Upgrade Protocol: `docs/workflows/template-upgrade-protocol.md`
- AlterLab Patch Policy: `docs/workflows/alterlab-patch-policy.md`
- Godogen Absorption Policy: `docs/workflows/godogen-absorption-policy.md`
- Workflow Rule Feedback Protocol: `docs/workflows/workflow-rule-feedback-protocol.md`
- Workflow Rule Feedback Template: `docs/workflows/templates/workflow-rule-feedback-template.md`
- Cloud Platform Evolution Plan: `docs/workflows/cloud-platform-evolution-plan.md`
- Business Repo Upgrade Guide: `docs/workflows/business-repo-upgrade-guide.md`
- Prototype Lane: `docs/workflows/prototype-lane.md`
- Prototype Lane Playbook: `docs/workflows/prototype-lane-playbook.md`
- Prototype TDD: `docs/workflows/prototype-tdd.md`
- Overlay Generation Quickstart: `docs/workflows/overlay-generation-quickstart.md`
- Overlay Generation SOP: `docs/workflows/overlay-generation-sop.md`
- Overlay Authoring Guide: `docs/workflows/overlays-authoring-guide.md`
- Godot+C# 快速开始（godotgame 项目）：`docs/TEMPLATE_GODOT_GETTING_STARTED.md`
- Windows-only 快速指引：`docs/migration/Phase-17-Windows-Only-Quickstart.md`
- FeatureFlags 快速指引：`docs/migration/Phase-18-Staged-Release-and-Canary-Strategy.md`
- 导出清单：`docs/migration/Phase-17-Export-Checklist.md`
- Headless 冒烟：`docs/migration/Phase-12-Headless-Smoke-Tests.md`
- 场景设计：`docs/migration/Phase-8-Scene-Design.md`
- 测试体系：`docs/migration/Phase-10-Unit-Tests.md`
- 安全基线：`docs/migration/Phase-14-Godot-Security-Baseline.md`
- 手动发布指引：`docs/release/WINDOWS_MANUAL_RELEASE.md`
- Release/Sentry 软门禁与工作流说明：`docs/workflows/GM-NG-T2-playable-guide.md`

## Recovery First

任务在 context reset、跨会话或隔天恢复时，先走恢复链，不要直接重开一轮完整 Chapter 6。

1. 先读：`docs/agents/01-session-recovery.md`
2. 先执行：`py -3 scripts/python/dev_cli.py resume-task --task-id <id>`
3. 只有当 recovery summary 仍然不够时，再执行：`py -3 scripts/python/inspect_run.py --kind pipeline --task-id <id>`

在重开完整 `6.7` 前，至少先看这些信号：

- `Latest reason`
- `Latest run type`
- `Latest reuse mode`
- `Latest artifact integrity`
- `Chapter6 blocked by`
- `recommended_action_why`

如果恢复链已经显示 `planned-only`、`artifact_integrity`、`rerun_guard`、`llm_retry_stop_loss`、`sc_test_retry_stop_loss` 或 `needs-fix-fast`，先按恢复建议做窄修复或回退，不要直接付出一次新的完整重跑成本。

### Deep Reference
- 文档索引：`docs/PROJECT_DOCUMENTATION_INDEX.md`
- Script Entrypoints Index: `docs/workflows/script-entrypoints-index.md`
- Harness Run Protocol: `docs/workflows/run-protocol.md`
- Harness Boundary Matrix: `docs/workflows/harness-boundary-matrix.md`
- Harness Marathon: `docs/agents/06-harness-marathon.md`
- Directory Responsibilities: `docs/agents/16-directory-responsibilities.md`
- AGENTS 构建原则：`docs/agents/11-agents-construction-principles.md`
- Actions 快速链路验证（Dry Run）：`.github/workflows/windows-smoke-dry-run.yml`
## Task / ADR / PRD 工具

README 只保留稳定公共入口摘要，不再在这里维护长脚本清单。

- 日常推荐入口：`docs/workflows/stable-public-entrypoints.md`
- 全量工作流入口、依赖、参数扫描：`docs/workflows/script-entrypoints-index.md`

稳定公共入口按用途分为 3 组：

1. 仓库 bootstrap / 恢复
- `py -3 scripts/python/dev_cli.py run-local-hard-checks`
- `py -3 scripts/python/dev_cli.py project-health-scan`
- `py -3 scripts/python/dev_cli.py serve-project-health`
- `py -3 scripts/python/dev_cli.py resume-task --task-id <id>`
- `py -3 scripts/python/dev_cli.py run-prototype-tdd --slug <slug> --stage <red|green|refactor> ...`
- `py -3 scripts/python/dev_cli.py run-prototype-workflow --prototype-file docs/prototypes/<your-file>.md`
- `py -3 scripts/python/dev_cli.py inspect-run --kind <kind> [--task-id <id>]`
- `py -3 scripts/python/dev_cli.py chapter6-route --task-id <id> --recommendation-only`
- `py -3 scripts/python/dev_cli.py run-single-task-chapter6 --task-id <id> --godot-bin "$env:GODOT_BIN" --delivery-profile <profile>`
- `py -3 scripts/python/dev_cli.py run-chapter7-ui-wiring --delivery-profile <profile>`

2. 任务交付主环
- `py -3 scripts/sc/run_review_pipeline.py --task-id <id> --godot-bin "$env:GODOT_BIN" --delivery-profile <profile>`
- `py -3 scripts/sc/llm_generate_tests_from_acceptance_refs.py --task-id <id> --tdd-stage red-first --verify <mode>`
- `py -3 scripts/sc/check_tdd_execution_plan.py --task-id <id> --tdd-stage red-first --verify auto --execution-plan-policy <mode>`
- `py -3 scripts/sc/build.py tdd --stage <red|green|refactor>`

3. 任务元数据 / 架构一致性
- `py -3 scripts/python/task_links_validate.py`
- `py -3 scripts/python/check_tasks_all_refs.py`
- `py -3 scripts/python/validate_task_master_triplet.py`
- `py -3 scripts/python/validate_contracts.py`
- `py -3 scripts/python/check_domain_contracts.py`
- `py -3 scripts/python/sync_task_overlay_refs.py --prd-id <PRD-ID> --write`
- `py -3 scripts/sc/llm_generate_overlays_batch.py ...`

止损规则：
- 不要再把一次性迁移、兄弟仓同步、编码修复、文档清洗脚本堆到 README 首页。
- 如果某个脚本不在上面的稳定公共入口里，先去 `stable-public-entrypoints.md` 或 `script-entrypoints-index.md` 查，不要凭印象直接运行。

## New project task-gate alignment

When you copy this template to create a new project, enable task-scoped gates after real Taskmaster files are ready:

1) Prepare triplet files:
- `.taskmaster/tasks/tasks.json`
- `.taskmaster/tasks/tasks_back.json`
- `.taskmaster/tasks/tasks_gameplay.json`

2) Pick one delivery profile and let scripts derive the default security posture:
- Playable EA posture:
  - `py -3 scripts/sc/run_review_pipeline.py --task-id <id> --godot-bin "$env:GODOT_BIN" --delivery-profile playable-ea --skip-llm-review`
- Fast ship posture (template default):
  - `py -3 scripts/sc/run_review_pipeline.py --task-id <id> --godot-bin "$env:GODOT_BIN" --delivery-profile fast-ship --skip-llm-review`
- Standard posture (release tightening):
  - `py -3 scripts/sc/run_review_pipeline.py --task-id <id> --godot-bin "$env:GODOT_BIN" --delivery-profile standard --skip-llm-review`
- Remove `--skip-llm-review` only when you intentionally want the advisory LLM review stage as part of the unified pipeline.
- Only pass `--security-profile` when you intentionally need to break the default mapping.
- Optional per-task review hint: add `semantic_review_tier` to `tasks_back.json` / `tasks_gameplay.json` with `auto | minimal | targeted | full`; this only changes `sc-llm-review`, not deterministic gates.
- Stop-loss escalation still applies: `P1` tasks escalate to at least `targeted`; `P0`, contract/security/workflow/CI/release/ADR/architecture/performance-heavy tasks escalate to `full`.
- `P0/P1` review findings stay in the must-fix path; `P2/P3/P4` are synced into `docs/technical-debt.md` after a successful `sc-llm-review`.

3) Keep profile observability in CI:
- Step Summary should contain both `DeliveryProfile: <playable-ea|fast-ship|standard>` and `SecurityProfile: <host-safe|strict>`.
- LLM scripts are diagnostic only and do not replace hard gates.

4) Initialize `overlay_task_drift` only after real Taskmaster triplet files exist:
- `py -3 scripts/python/remind_overlay_task_drift.py --write --overlay-index docs/architecture/overlays/PRD-Guild-Manager/08/_index.md`
- Do not run `--write` in the bare template state; otherwise the baseline only records missing task files.

<!-- END:NEW_PROJECT_SANGUO_ALIGNMENT -->

## Notes
- DB 后端：默认插件优先；`GODOT_DB_BACKEND=plugin|managed` 可控。
- 示例 UI/测试：默认关闭；设置 `TEMPLATE_DEMO=1` 启用（Examples/**）。

## Feature Flags（特性旗标）
- Autoload：`/root/FeatureFlags`（文件：`Game.Godot/Scripts/Config/FeatureFlags.cs`）
- 环境变量优先生效：
  - 单项：`setx FEATURE_demo_screens 1`
  - 多项：`setx GAME_FEATURES "demo_screens,perf_overlay"`
- 文件配置：`user://config/features.json`（示例：`{"demo_screens": true}`）
- 代码示例：`if (FeatureFlags.IsEnabled("demo_screens")) { /* ... */ }`

## 如何发版（打 tag）
- 确认主分支已包含所需变更：`git status && git push`
- 创建版本标签：`git tag v0.1.1 -m "v0.1.1 release"`
- 推送标签触发发布：`git push origin v0.1.1`
- 工作流：`Windows Release (Tag)` 自动导出并将 `build/Game.exe` 附加到 GitHub Release。
- 如需手动导出：运行 `Windows Release (Manual)` 或 `Windows Export Slim`。

## 自定义应用元数据（图标/公司/描述）
- 文件：`export_presets.cfg` → `[preset.0.options]` 段。
- 关键字段：
  - `application/product_name`（产品名），`application/company_name`（公司名）
  - `application/file_description`（文件描述），`application/*_version`（版本）
  - 图标：`application/icon`（推荐 ICO：`res://icon.ico`；当前为 `res://icon.svg`）
- 修改后，运行 `Windows Export Slim` 或 `Windows Release (Manual)` 验证导出产物。
## Game Project Metadata
- Game Name: TBD
- Game Type: TBD
- Game Type Source: TBD
- Game Type Guide: TBD

