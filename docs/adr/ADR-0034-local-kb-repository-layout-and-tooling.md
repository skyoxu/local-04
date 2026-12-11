---
ADR-ID: ADR-0034
title: Local 04 Repository Layout and local-kb Tooling
status: Accepted
decision-time: '2026-12-11'
deciders: [Winston (BMad architect, unattended run), orchestrator acceptance on behalf of repository maintainer]
archRefs: [CH05, CH07, CH08]
verification:
  - path: kb/.gdignore
    assert: Root Godot project does not import any file under kb/
  - path: kb/tool/local_kb.py
    assert: Read-only entry uses only the Python standard library and writes no file by default
  - path: kb/tool/tests/
    assert: Suites run with python -m unittest discover -s kb/tool/tests -t kb/tool and pass in CI
impact-scope:
  - kb/
  - .gitignore
  - .gitattributes
  - scripts/ci/tests/
  - scripts/python/local_hard_checks_support.py
  - scripts/sc/schemas/sc-local-hard-checks-summary.schema.json
  - scripts/sc/_summary_schema_local_hard_checks.py
  - scripts/sc/tests/test_local_hard_checks_harness.py
  - docs/workflows/local-hard-checks.md
  - docs/agents/16-directory-responsibilities.md
tech-tags: [local-kb, layout, python, stdlib, windows, cli, godot-isolation]
depends-on: [ADR-0011, ADR-0019, ADR-0020, ADR-0025]
depended-by: [ADR-0033, ADR-0035]
supersedes: []
---

# ADR-0034: Local 04 仓内布局与 `local-kb` 工具栈

> 接受说明：本 ADR 在 BMad 无人值守运行中由编排方授权以 `Accepted` 落盘（2026-12-11）。维护者回来后可 supersede。

## Context

本仓根是 Godot 4.5 + C# 模板工程（`project.godot` 含 `C#` 特性，`Game.Core`、`Game.Godot`）。Local 04（简称 ④）的交付物为版本化知识条目、静态 GDScript 工程模板与只读查询 CLI，供独立开发者、Local 01（简称 ①）与 Local 02（简称 ②）使用（spec OQ-2、OQ-7）。已在代码核实的约束如下：

- `knowledge/`、`scripts/python/`、`scripts/sc/` 受泄漏测试约束（`scripts/ci/tests/test_knowledge_template_leakage.py`），不得出现兄弟仓业务标识；④条目出处必须写明来源仓库名与固定修订。
- `.gdignore` 已用于 `docs/`、`logs/`、`_bmad/`；`.gitignore` 全局忽略 `*.uid` 与 `logs/*`。
- `scripts/python/dev_cli.py` 已达 847 行，受 `AGENTS.md` 体量棘轮规则约束（禁止继续堆大）。
- 本机核实 Python 3.12.10，无 `pytest`、无 `jsonschema`；既有 Python 测试全部使用标准库 `unittest`。目标 GDScript 游戏仓也不保证具备 .NET SDK。
- `scripts/sc/schemas/sc-local-hard-checks-summary.schema.json` 与 `scripts/sc/_summary_schema_local_hard_checks.py` 定义了封闭的 5 步枚举；`windows-quality-gate.yml` 通过 `scripts/ci/tests/` 执行回归测试，不运行 `run-local-hard-checks`。

## Options

| 方案 | 放置 | 优点 | 代价 |
| --- | --- | --- | --- |
| A | 数据进 `knowledge/`，CLI 进 `scripts/python/`，挂 `dev_cli` 子命令 | 沿用现有入口 | 触发泄漏测试；`dev_cli.py` 违背棘轮规则；目标游戏仓没有 `dev_cli` |
| B | 并列 `kb/` 树，数据与读取器同在 `kb/`，独立入口 | 复制 `kb/` 即可分发；与 Chapter 控制面无交集 | 多一个顶层目录；须独立接入 CI 与硬检查 |
| C | CLI 用 C# 写进 `Game.Core` | 复用 xUnit | 需要 .NET SDK；GDScript 游戏仓无法直接运行 |

选择方案 B。

## Decision

### 1) 顶层布局与隔离

- 新建顶层目录 `kb/`，包含 `contracts/`、`entries/`、`decisions/`、`verifications/`、`snapshots/`、`fixtures/`、`tool/`。
- `kb/.gdignore` 必须存在；所有嵌套 Godot 工程（工程模板 `src/`、模块最小宿主、配方参考场景）必须仅放在 `kb/` 下；根 `project.godot` 与根 `export_presets.cfg` 不得引用 `kb/`。
- `.gitignore` 增加 `!kb/**/*.uid`（跟踪嵌套工程资源标识）、`kb/**/.godot/` 与 `kb/**/artifacts/`。
- `docs/game-type-guides/`（24 份指南、`README.md`、`game-types.csv`）保持原样不动；E05 将 24 份指南导入 `kb/entries/type-guide/<id>/<version>/` 并注明源路径与固定提交为出处。
- `knowledge/`、`dev_cli knowledge-*` 与其契约保持不变；④不使用 `knowledge-locator-result.v3`。
- `ADR-0020` 的契约 SSoT（`Game.Core/Contracts/**`）指游戏运行时 C# 契约；④的 JSON 数据契约属于工具与跨仓契约，放于 `kb/contracts/`，与既有 `knowledge/contracts/` 先例一致，不构成对 `ADR-0020` 的偏离。

### 2) 工具语言、依赖与体量规则

- `local-kb` 读取器与维护入口统一使用 Python（最低 3.11），仅依赖标准库（`json`、`hashlib`、`zipfile`、`argparse`、`unittest`、`subprocess` 等）。
- 新模块不超过 400 行、新函数不超过 80 行；`kb/tool/local_kb/` 按职责拆分为请求解析、快照加载、查询管线、精确重开、结果序列化、受限 Schema 校验与管理维护模块。
- 存储与输出路径一律使用相对 kb 根的 POSIX 路径，禁止盘符与绝对路径；单个文件相对 kb 根路径不超过 120 字符（为目标仓安装前缀与 `.godot/imported/` 预留 Windows `MAX_PATH` 余量；建议目标仓 kb 根绝对路径不超过 80 字符）；同目录禁止仅大小写不同的文件名。

### 3) 入口、别名脚本与维护子命令分期（OQ-7）

- **读取器**：`python kb/tool/local_kb.py <query|open> ...`，并附 Windows 薄壳 `kb/tool/local-kb.cmd`（以 CRLF 提交，`.gitattributes` 增 `*.cmd text eol=crlf`；依次探测 `py -3` 与 `python`，选中后只执行一次 `local_kb.py` 并 `exit /b %ERRORLEVEL%`，不得用 `||` 在业务退出码 `2`/`3`/`4` 时二次重跑；解释器均不可用时退出码 `5`。`local_kb.py` 在 Python 低于 3.11 时同样退出 `5`）。
- **CLI 别名脚本**：`kb/tool/open_recipe.py <id@version>` 等价于 `open --kind recipe <id@version>`；`kb/tool/lookup_debug.py <症状>` 等价于 `query --kind troubleshooting --text <症状>`。两者禁止调用方覆盖 `--kind`（返回 `invalid_request`/`kind_override`）、要求非空目标参数（空即 `invalid_request`/`target_empty`）或筛选条件，并透传 `--kb-root`、`--snapshot`、`--log` 等公共选项，输出同一结果契约与退出码。
- **根目录解析**：`--kb-root` > 环境变量 `LOCAL_KB_ROOT` > 脚本所属的 `kb/` 根目录（空字符串视作未设置）。若解析后的根目录不存在或有效快照缺失，按 `ADR-0033 §3` 返回 `no_catalog`（或指定 `--snapshot` 时返回 `snapshot_missing`）。
- **只读与编码边界**：读取器默认零写入，仅向显式 `--log <path>` 写日志；读取器不得导入维护代码；`kb/tool/` 不得导入 `scripts/python/**`；`dev_cli.py` 不新增 `local-kb` 子命令。读取器启动时将 stdout、stderr 重设为 UTF-8。
- **维护入口分期（`python kb/tool/local_kb_admin.py`）**：
  - **E01**：脚手架、基础 `validate`（Schema、ID 全局唯一性、UTF-8 无 BOM 与乱码检查、路径长度与大小写冲突检查、依赖环检测、夹具/正式树隔离）、`snapshot`、`stats`（按 OKR-2 口径统计：排除 `fixture: true`、`archive_state == "missing"` 与 `retired`，按不同 `id` 计数，并单列 `engineering-template` 运行时模板与 `maturity: guidance` 条目）。
  - **E02**：`build-template`、`verify-template`、最小 INV-15 静态边界检查与 `VR-*.json` 写入。
  - **E07**：`decide`、`restore-archive`（0.1.0 单次补档）、完整 INV-15 `validate`（见 ADR-0035）与 `export-readonly` 分发裁剪命令。

### 4) 测试、静态守卫与 CI 集成

- 测试框架为标准库 `unittest`，测试位于 `kb/tool/tests/`，各测试文件可独立运行，统一发现命令：`python -m unittest discover -s kb/tool/tests -t kb/tool`。
- **双线接入（E01 实施）**：
  1. 在 `scripts/ci/tests/` 新增零业务标识符的薄测试桥接 `test_local_kb_suite.py`，使 `.github/workflows/windows-quality-gate.yml` 自动运行全部 `kb/tool/tests/`。
  2. 若将 `kb-tool-tests` 接入 `scripts/python/local_hard_checks_support.py`（使用 `sys.executable` 以兼容沙箱与本机），必须同步更新 `scripts/sc/schemas/sc-local-hard-checks-summary.schema.json`、`scripts/sc/_summary_schema_local_hard_checks.py`、`scripts/sc/tests/test_local_hard_checks_harness.py` 与 `docs/workflows/local-hard-checks.md`。
- `kb/tool/` 代码同样遵守无兄弟仓业务标识符原则（加入泄漏测试范围或等价检查），而 `kb/entries/` 允许在 `provenance` 字段记录固定仓库出处；`local_kb_admin.py validate` 负责覆盖 `kb/` 下的 UTF-8 无 BOM 与防乱码扫描。
- 按条目种类的测试策略：

| 对象 | 测试重点 |
| --- | --- |
| 读取器内核 | 10 个结果状态全覆盖；100 次同快照重复字节一致；`kb/fixtures/game-project/` 只读前后端哈希校验 |
| 数据条目（词条、视觉、骨架、预设、指南、工具、排错） | 受限 Schema 校验 + 来自 PRD 验收的黄金查询（如“背包满时不入包”、“高速穿墙”、工具版本兼容诊断） |
| 模板、模块、配方 | 无引擎单元测试（ZIP 逐字节重建、清单哈希、依赖 DAG）+ 维护入口驱动的 Windows Godot headless 实测（ADR-0035） |
| 维护入口 | 非法转移、逆序决定、缺失决定、跨快照哈希篡改、游离文件、夹具串树、宿主边界违规拒绝测试 |

### 5) 分发（OQ-2 / OQ-10）

- `kb/` 目录本身即分发载体，②在目标游戏仓保存只读副本（包含 `tool/local_kb.py`、`tool/local-kb.cmd`、`tool/open_recipe.py`、`tool/lookup_debug.py`、`tool/local_kb/`、`contracts/`、`snapshots/`、`entries/`、`verifications/`）。读取器在运行期不依赖 `decisions/`、`fixtures/`、`tests/` 或 `local_kb_admin.py`。E07 提供 `export-readonly` 裁剪命令以产出只读副本。

## Consequences

- 仓库新增顶层 `kb/`，已在 `docs/agents/16-directory-responsibilities.md` 登记职责。
- 母文档样例命令格式 `python knowledge/open_recipe.py` 在本仓对应 `python kb/tool/open_recipe.py`。
- `E01` 接线 `run-local-hard-checks` 与 CI 时必须同步放开封闭步骤名 schema，避免回归测试失败。
- 受限 Schema 校验器与标准库约束由 `kb/tool/local_kb/` 自包含实现，确保目标 GDScript 游戏仓零外部依赖即可离线查询。

## Verification

- 根工程执行 `godot --headless --import` 后 `.godot/` 中不出现 `kb/` 下资源。
- 在无第三方包的 Python 3.11+ 环境运行全部 `kb/tool/tests` 与 `scripts/ci/tests` 通过。
- `check-directory-boundaries`、`docs_utf8_integrity` 与 `run-local-hard-checks` 保持绿色。

## References

- `_bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md`
- ADR-0011（Windows 平台）、ADR-0019（安全基线）、ADR-0020（契约位置）、ADR-0025（测试策略）、ADR-0033、ADR-0035
