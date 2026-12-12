---
ADR-ID: ADR-0035
title: GDScript Engineering Template Packaging and Windows Verification
status: Accepted
decision-time: '2026-12-11'
deciders: [Winston (BMad architect, unattended run), orchestrator acceptance on behalf of repository maintainer]
archRefs: [CH07, CH08]
verification:
  - path: kb/entries/engineering-template/local04.godot.windows-gdscript/0.1.1/
    assert: Rebuilding the ZIP from src/ is byte-identical to the registered ZIP; embedded template-manifest.json digests match
  - path: kb/verifications/engineering-template/local04.godot.windows-gdscript/0.1.1/
    assert: Records state engine version, OS and run mode separately; smoke counts 1, 1, 2; release-trigger mutation fails at the press step
impact-scope:
  - kb/entries/engineering-template/
  - kb/entries/module/
  - kb/entries/recipe/
  - kb/verifications/
  - kb/tool/
  - .gitignore
  - .gitattributes
  - export_presets.cfg
tech-tags: [godot, gdscript, template, zip, sha256, export, windows, verification]
depends-on: [ADR-0018, ADR-0019, ADR-0031, ADR-0033, ADR-0034]
depended-by: [ADR-0036]
supersedes: []
---

# ADR-0035: GDScript 工程模板打包与 Windows 验证

> 接受说明：本 ADR 在 BMad 无人值守运行中由编排方授权以 `Accepted` 落盘（2026-12-11）。导出模板的联网下载已由编排方授权在构建阶段执行。维护者回来后可 supersede。

## Context

Local 04（简称 ④）需求母文档 `local-04-knowledge-prd-v0.1.md` §1.3 要求 ④ 维护一份可解压运行的静态 GDScript 工程 `local04.godot.windows-gdscript@0.1.1`：ZIP 根目录即工程根，内含 Godot 资源标识与逐文件 SHA-256 清单、`qa/smoke.gd`、Windows 预设与 README。原版外部 ZIP 本机不可得，需在本仓重建（spec OQ-1）。原环境实测于 Linux Godot 4.7.2，不能作为本仓 Windows 证据（INV-12）。本机编辑器已核实为 Godot 4.5.1 mono（`4.5.1.stable.mono.official.f62fdbde1`），`%APPDATA%\Godot\export_templates` 当前为空（PRD RSK-1）。本仓已有 mono 导出模板安装脚本 `scripts/ci/install_export_templates.ps1`。

## Options（导出模板，OQ-5）

| 方案 | 做法 | 优点 | 代价 |
| --- | --- | --- | --- |
| A | 用已装的 4.5.1 mono 编辑器 + 4.5.1 mono 导出模板 | 不再装编辑器；同一模板包也服务根 C# 工程；已有安装下载源 | 导出产物带 mono 运行时组件；与多数 GDScript 用户的标准版环境不同 |
| B | 另装 4.5.1 标准版编辑器 + 标准版导出模板 | 产物更小，贴近 GDScript 用户 | 多一份编辑器与模板下载；根 C# 工程仍需 mono 模板 |
| C | 两者都装 | 覆盖两种环境 | 下载与维护翻倍 |

.NET 编辑器导出时只查找 mono 导出模板，即使工程不含 C#（已核实，2026-12-11）。选择方案 A；方案 B 作为 OKR-4 Excellent（补充验证目标）延后。

## Decision

### 1) 模板源、归档与 `GameMount` 约定

- **源树与隔离**：模板源树位于 `kb/entries/engineering-template/local04.godot.windows-gdscript/0.1.1/src/`，归档 `local04.godot.windows-gdscript-0.1.1.zip` 与之同目录；两者受 `kb/.gdignore` 保护不被根工程导入。E02 在根 `export_presets.cfg` 的 `exclude_filter` 追加 `res://kb/**` 作为纵深防御。
- **确定性 ZIP 构建规则**：由 `local_kb_admin.py build-template` 生成。采用 `ZIP_STORED`（不压缩，避免 zlib 版本差异）、固定时间戳 `1980-01-01 00:00:00`、按 POSIX 路径分段（`path.split("/")`）升序排列、仅写入文件条目（不写入目录项）、固定属性（`create_system=3`、文件 `external_attr = 0o100644 << 16`）、文件名限 ASCII（`validate` 拒绝非 ASCII 路径）、根目录即工程根。排除 `.godot/`、`__pycache__/`、`artifacts/` 以及源树中误放的 `template-manifest.json`；这一排除列表与 ADR-0033 §1 的游离文件豁免列表统一为 `.godot/`、`__pycache__/`、`artifacts/`（误放的 `src/template-manifest.json` 由 `validate` 拒绝）。`.import` 侧车文件与 `.gitkeep` 等点文件作为普通文件入包。
- **行尾与哈希一致性**：依赖 `.gitattributes` 保持 `.gd`、`.tscn`、`.tres`、`.json`、`.md`、`.cfg` 为 `LF`（E02 增补 `*.uid text eol=lf`）；`build-template` 与 `validate` 拒绝 `src/` 文本文件（固定扩展名集合 `.gd`、`.tscn`、`.tres`、`.cfg`、`.godot`、`.json`、`.md`、`.uid`、`.import`、`.txt`；其余视为二进制，不做换行检查）中的 `CRLF`、`..` 与软链接/重解析点。ZIP 内嵌 `template-manifest.json`（UTF-8 无 BOM、`LF`、`sort_keys=True`、`ensure_ascii=False`、两空格缩进、结尾单个 `\n`），记录除自身外每个文件的相对路径与 SHA-256 哈希。版本目录 `entry.json` 列出 `src/`（排除项外）全部文件、`body.md`（若有）与 `.zip` 的 SHA-256 哈希。维护入口重建 ZIP 后必须与已登记 ZIP 逐字节一致（INV-7b）。
- **`0.1.0` 缺失条目与引导条目区分**：模板 `0.1.0`（`local04.godot.windows-gdscript@0.1.0`）仅登记 `entry.json`，设 `archive_state: "missing"` 与 `files: []`，`open` 返回 `unavailable`，直到管理员执行单次补档恢复（spec OQ-1，ADR-0033）。建仓指引 `local04.setup_guide@0.1.0` 作为 `kind: engineering-template`、`maturity: guidance` 独立条目登记，设 `archive_state: "present"` 且仅含 `entry.json` 与 `body.md`，不要求 `src/` 与 `.zip`。
- **GDScript 纯净性与 `GameMount` 跨 Epic 约定**：模板 `project.godot` 的 `config/features` 不得包含 `"C#"`，不得含 `[dotnet]` 节、Chapter 编排、商业配置或网络调用。`scenes/main.tscn` 必须提供直属子节点 `GameMount`（按 ADR-0036 保留原件的 `Node`，节点路径 `GameMount`）供 E04 模块最小宿主挂载，`scripts/main.gd` 不硬编码与宿主冲突的计分状态。

### 2) 宿主边界静态检查规则（INV-15）

- 维护入口 `validate` 必须扫描 `kb/entries/**` 与 `kb/fixtures/**`（仅豁免 `kb/fixtures/<set>/negative/` 下的负向测试夹具）中的 `.gd`、`.tscn`、`.tres`、`.cfg` 与 `project.godot`。
- `export_presets.cfg` 仅豁免元数据键 `export_path=` 的相对输出路径；其余全部脚本、场景、资源与配置均拒绝 `res://` 与 `user://` 之外的文件路径、`http://` 字面量、`OS.execute`、`OS.shell_open`、`OS.create_process`、`OS.create_instance`、`*.gdextension`、`ProjectSettings.load_resource_pack`、从 `user://` 或外部路径加载脚本/资源，以及未受 `GD_OFFLINE_MODE` 与 `ALLOWED_EXTERNAL_HOSTS` 约束的 `HTTPRequest`/`HTTPClient`/`StreamPeerTCP`/`WebSocketPeer` 调用（权威定义见 ADR-0019、ADR-0031）。

### 3) Windows 验证流程

- **隔离解压与路径长度保护**：维护入口把模板 ZIP 或模块最小宿主解压到 `logs/kb/verify/<run-id>/<project>/`（校验相对路径总长受限，防止 `.godot/imported/` 触发 Windows 260 字符 `MAX_PATH`），每次运行前清空解压目录内的旧 `artifacts/`，不修改源树。解压副本必须改写为含 `run-id` 的唯一 `application/config/name`，并启用 `application/config/use_custom_user_dir` 与唯一 `custom_user_dir_name`（如 `local04-verify-<run-id>`）；维护入口只可清理该 run-id 对应的 `user://` 目录，不得触碰其他 `%APPDATA%\Godot\app_userdata` 或同名真实工程数据。
- **预检与无界面冒烟**：调用 `--godot-bin` 或 `GODOT_BIN`，先核验 `--version` 与对应导出模板目录；按 `GODOT_BIN` 记录版本原文。依次执行 `--headless --import` 与 `qa/smoke.gd` 冒烟，断言日志输出 `[bootstrap] ready`、`[input]`、信号 `confirmed(total)` 及空格按下/释放/左击计数 `1, 1, 2`（注意：GDScript 模板不产生本仓 C# 模板的 `[TEMPLATE_SMOKE_READY]` 标记；参照 `scripts/ci/export_windows.ps1` 与 `smoke_exe.ps1` 时需去掉 .NET 步骤并改用 GDScript 标记）。
- **反向变异验证**：仅在解压副本上将输入触发改写为“释放触发”，断言冒烟在按下步骤失败。
- **导出与独立包复核**：`export_presets.cfg` 设 `binary_format/embed_pck=false`（或同时运行 `--export-pack` 与 `--export-release`），预设为 `Windows Desktop` x86_64，产物输出至解压工程 `artifacts/windows/<build>/`。复核 `.pck` 时**必须在一个空临时目录（不含 `project.godot`，且不在仓库根与 `src/` 目录内）**执行 `godot --headless --main-pack <pck>`，防止散落磁盘文件或根 C# 工程掩盖缺包。两个不同 `config/name` 的同级测试工程副本以同一构建名依次导出并启动，通过启动日志中的工程标识区分（OKR-4）。
- **验证落盘**：原始日志写 `logs/kb/verify/<run-id>/`；结论写 `kb/verifications/<kind>/<id>/<version>/VR-<YYYYMMDD>-<2 位以上数字>.json`（遵循 ADR-0033 §2 字段与 `raw_log` 规范）。

### 4) 导出模板安装决策与验收口径（OQ-5）

- 在构建阶段（E02 导出验证前）由管理员在沙箱外（`BypassSandbox`）执行一次安装：使用 `https://github.com/godotengine/godot/releases/download/4.5.1-stable/Godot_v4.5.1-stable_mono_export_templates.tpz`（2026-12-11 以 HTTP HEAD 核实可达，包体 1,276,830,924 字节）。
- **PowerShell 5.1 兼容性约束**：既有 `scripts/ci/install_export_templates.ps1` 直接对 `.tpz` 调用 `Expand-Archive`，在 Windows PowerShell 5.1 下会因扩展名非 `.zip` 而失败，且脚本向当前工作目录写 `godot/`。因此安装流程必须在 `logs/tmp/export-templates/` 内执行，并在切换目录前将 `$env:RUNNER_TEMP` 设为绝对路径，解压 `.tpz` 时使用 `System.IO.Compression.ZipFile` 或 Python `zipfile`（或在 E02 修复 `install_export_templates.ps1`）。
- 验收标准：`%APPDATA%\Godot\export_templates\4.5.1.stable.mono\windows_release_x86_64.exe` 与 `windows_debug_x86_64.exe` 均存在，并写入一条 `evidence_level: locally-installed`（`raw_log: null`）的 `VR-*.json` 验证记录。完整操作命令序列维护在架构骨干 `Structural seed and operations`。

## Consequences

- 模板归档具备跨机逐字节可重现性，且在 Windows 环境下完整覆盖导入、冒烟、变异失败与独立 `.pck`/`.exe` 启动验证。
- Windows 证据如实标注 `mono` 环境；标准版（非 mono）环境结论不可外推，待后续补充验证。
- 导出模板安装前，导出相关验收（`UAC-14b`、`UAC-15` 导出步骤）保持“受阻（受 OQ-5 阻塞）”状态，不计入 OKR-1 Passable 分母。

## Verification

- 单元测试：ZIP 重建逐字节一致；`template-manifest.json` 哈希与文件一致；`.godot/` 与 CRLF 不在 ZIP 中。
- Godot 实测：冒烟计数 `1, 1, 2`；变异在按下步骤失败；两同级工程导出及隔离目录 `--main-pack` 启动日志可互相区分（安装导出模板后）。

## References

- `_bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md`
- ADR-0018（Godot 运行时与分发）、ADR-0019、ADR-0031、ADR-0033、ADR-0034
- `scripts/ci/install_export_templates.ps1`、`scripts/ci/export_windows.ps1`、`scripts/ci/smoke_exe.ps1`
