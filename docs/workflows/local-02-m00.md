# Local 02 × Local 04 · M00 交付基线

2026-12-25 · 工程初始化与接管。依据 Local 04 PRD §1.1–1.3、§4、§7.3，Local 04 修订 7 §1.3、Local 02 M00 修订 3 S03、ADR-0033、0035、0036、0046。查询、验包和工程准备已复验。真实项目采用和创作者签收由 Local 02 记录。

## 一份发行数据，两种读取方式

正式快照 `kbs-f328bb9082a962b0`（2026.12.11）的 catalog.json SHA-256 为 `53ecb6fbe766caef3c50b6d4c6a5fa8708d6d029a1a7131697892514e928c3c3`。仅以下三项从 candidate 转为 published。其余 50 条未变，包括两条候选机制骨架。没有开放 H2。发布状态不授予额外的再分发许可。

| 固定条目 | 当前发布决定 | Local 02 原固定快照 | 使用范围 |
|---|---|---|---|
| [local04.setup_guide@0.1.0](../../kb/entries/engineering-template/local04.setup_guide/0.1.0/body.md) | [DR-0002](../../kb/decisions/DR-0002.json) | kbs-07b076cddbbd05bd | 只读检查顺序、playable-ea 与仓内 GDD 入口 |
| [local04.godot.windows-gdscript@0.1.1](../../kb/entries/engineering-template/local04.godot.windows-gdscript/0.1.1/) | [DR-0003](../../kb/decisions/DR-0003.json) | kbs-07b076cddbbd05bd | Godot 4.5.1 标准版，原件 9 个、发行 8 个有效载荷 |
| [local04.godot.windows-csharp@0.1.0](../../kb/entries/engineering-template/local04.godot.windows-csharp/0.1.0/) | [DR-0004](../../kb/decisions/DR-0004.json) | kbs-5b1d01428c2e4b35 | Godot 4.5.1 .NET、net8.0，原件 14 个、发行 13 个有效载荷 |

[机器清单](local-02-m00.json)给出相对仓根的路径、原件和发行件各自的 SHA-256、登记元数据、来源、许可与历史目录摘要。各 ZIP 另有 template-manifest.json。只在原件中保留空 artifacts/.gdignore，解开发行物后在项目内补建。GDScript 参考 newrouge 47c8e1f0，保留出处。C# 源码许可见 [LICENSE.txt](../../kb/entries/engineering-template/local04.godot.windows-csharp/0.1.0/src/LICENSE.txt)。引擎、SDK 与运行时包另备。

## M00 增量交付与复验

本节适用 Local 02 已支持两版配套清单的读取器。原发行记录及旧版用法保留在下文。Local 04 的模板依据为 `3e97c760bf0bc4ac0dd83dab9832cdc8bc13046f`。本轮对接的 Local 02 文件 `local02/blueprint.py` 的 SHA-256 为 `d18e9ff60115dc55ed5b18dc3a277f5226161218766092426d655c4d18d4b7d4`。读取器仍核对模板来源，不能任意替换仓根。配套目录与只读 kb 分开提供，原发布清单不增加字段。见 [增量约束与复验顺序](../../_bmad-output/initiative-local-04/m00-repair.md) 和 [ADR-0047](../adr/ADR-0047-m00-publication-and-extensions.md)。

| 配套清单 | SHA-256 | 每种语言所需文件，另加清单 |
|---|---|---|
| [v1](../templates/m00/engineering-extensions-1/manifest.json) | `cb71945fce733f7e708249784350874ba3ff00252754d1d6607220aa47b85f3e` | 三份，保留原显示示例 |
| [v2](../templates/m00/engineering-extensions-2/manifest.json) | `ffb94e686c42717df6922362885d15e9883df712a7ffd30d55c56ad0daef7cdb` | 五份，含独立计数器与检查脚本 |

在 Local 04 仓根执行。全量检查需要十份文件。单语言交付在指定目录使用 `--root` 并选择 `--language`。

```powershell
python -B kb/tool/local_kb_admin.py validate
python -B -m unittest discover -s kb/tool/tests -p "test_m00*.py" -v
python -B -m unittest discover -s kb/tool/tests -p test_publication_gate.py -v
python -B kb/tool/verify_m00_extensions.py
python -B kb/tool/verify_m00_extensions.py --language GDScript
python -B kb/tool/verify_m00_extensions.py --language "C#"
```

在与本轮固定依据相符的 Local 02 开发环境中，仅查询模板。示例在 Local 02 仓根运行。先按[固定来源与交接](local-04-reader-compatibility.md)准备独立检出，配套从当前 Local 04 仓根取。

```powershell
if ($env:LOCAL_KB_ROOT) { throw 'Use a fresh process without LOCAL_KB_ROOT.' }
$source = (Resolve-Path ../local04-compat).Path
$publisher = (Resolve-Path ../local04).Path
$extras = Join-Path $publisher 'docs/templates/m00/engineering-extensions-2'
python -B -m local02 template $source --language GDScript --extensions $extras
python -B -m local02 template $source --language "C#" --extensions $extras
```

- **② 模板来源**。② 的 `template` 响应保留历史来源，GDScript 对应 `kbs-07b076cddbbd05bd`，C# 对应 `kbs-5b1d01428c2e4b35`。两者的 `origin.lifecycle` 均为 `candidate`。另以 `origin.publication_evidence` 核实 `kbs-f328bb9082a962b0` 的发布决定，保留旧快照的原始状态。
- **④ 默认读取**。不传快照应读到上表三项 published，条目摘要与发布清单一致。指针缺失、摘要错误或回退到缺少发布决定的目录时，validate 和 export-readonly 必须失败。显式传入原快照可读回当时状态。
- **单语言恢复**。项目可选文件只有该语言说明。以 extension.source 和 manifest_sha256 定位同版资料，按 recovery.required 恢复并复核后重试。另一语言缺件不阻断。所选资料缺失返回 extension_missing，内容或清单摘要错误返回 extension_digest。不得跳过摘要校验。
- **独立实验**。按 [GDScript](../templates/m00/engineering-extensions-2/usage-gdscript.md) 或 [C#](../templates/m00/engineering-extensions-2/usage-csharp.md) 说明在不同副本运行显示与替换实验。先验证原输入、等帧空跑及错误释放。再按挂载、退出、重挂、退出观察 K 键计数和回调均为 1、1、2、2。原计数及信号始终为零，末次解绑后恢复空格只加一。若未停用原输入，实验必须失败。原工程及发行包不接收这些检查脚本。

## 原交付的读取方式

本节复现历史交付。必须在固定的 `3e97c760` 独立检出内执行，使用 Python 3.11+，不要在当前 main 导出同名旧快照。只读导出目标须为空缺的新目录。复用已有交付时先核对该目录下的快照和摘要。

```powershell
python -B kb/tool/local_kb_admin.py validate
python -B -m unittest discover -s kb/tool/tests -p test_m00_release.py -v
python -B kb/tool/local_kb.py open local04.godot.windows-csharp@0.1.0 --snapshot kbs-f328bb9082a962b0
python -B kb/tool/local_kb_admin.py export-readonly --output artifacts/kb/m00-delivery/kbs-f328bb9082a962b0/kb
```

**旧版 Local 02 使用上一步导出的 kb 绝对路径。** 也可单独检出 `75ea15cba77f991dc49a6fc989cdb15b7462ca14` 使用其仓根。不要把持续更新的 main 仓根传给旧版新建流程。该读取器检查 Git HEAD，并按表中两份历史目录读取 candidate。只读包保留历史和正式目录，历史结果与原交付一致。改用正式快照需要 Local 02 后续显式更新受信任版本和生命周期校验，不应跳过检查。历史工程继续按原采用记录重开。

在 Local 02 开发根运行，按实际位置替换示例中的相对路径。示例仅查询，不操作游戏。

```powershell
$kb = (Resolve-Path '../local04-compat/artifacts/kb/m00-delivery/kbs-f328bb9082a962b0/kb').Path
python -B -m local02 kb $kb
python -B -m local02 kb $kb --ref local04.godot.windows-gdscript@0.1.1
python -B -m local02 kb $kb --ref local04.godot.windows-csharp@0.1.0
```

本轮对两种只读导出及恢复的验收结果见[独立导出与恢复](local-04-reader-compatibility.md#独立导出与恢复)。以下保留原交付历史。

## 原交付复验范围

- Local 04 使用与 GitHub main 核对过的 75ea15cb 独立 Git 副本，只检出 kb 和根文件。另一轮使用新发布数据导出的独立只读包。两轮均不带开发日志、未登记的模板文件或历史运行目录。
- Local 02 当时尚无提交。复制 local02/*.py、evidence/handoff-manifest.json 和本机所需工具到独立目录。读取器 kb.py 的 SHA-256 为 `20b694483112d6666df7a36a34c5af026ccee6cf1e94692002b5b20ef7336c06`。七份源码按文件名映射到各自的 SHA-256，调用 Python json.dumps(mapping, sort_keys=True) 后取 UTF-8 SHA-256 得 `363868e09dcaaab4cd464db5a4583c3d05610912e3ad3c349974f0f6cf90be2c`。其他会话此后修改的源码另行验收。
- 环境为 Windows x86_64、Python 3.12、Godot 4.5.1 stable 官方构建 f62fdbde1，分别使用标准版和 mono 版及对应 Windows 导出模板。.NET SDK 8.0.428，Godot.NET.Sdk 4.5.1，离线包源含引擎 nupkgs 与 win-x64 8.0.34 运行时包。使用本机已安装工具，未在空白系统重新安装依赖。
- 各用独立空游戏目录，在 Local 02 执行 `python -B -m local02 prepare request.json`，请求字段为 id、同名 name、root、kb、target=4.5.1、language、build=same。核对 state、逐步日志、实际运行目录和打包启动结果。未执行 apply。场景测试核对空格按下、释放、左击及计数 1、1、2、信号和显示。窗口人工操作不在本轮复验范围。

| 入口 | GDScript | C# |
|---|---|---|
| 固定提交 | Moss 到达 ready，导入、启动、冒烟、PCK 与 EXE 通过 | PineCS 到达 ready，还原、编译、程序集、冒烟、带运行时的包与 EXE 通过 |
| 独立只读包 | Reed 到达 ready，PCK 与 EXE 通过 | Fern 到达 ready，带运行时的包与 EXE 通过，另验两者自检 |

## 失败与处置

1. Birch 在深层临时根进行 C# 导出时 MSBuild 报 MSB3030，依赖路径达到 261 字符。Godot 返回 0 仍记录 .NET 构建失败。缩短工具根并保持相同工具和模板后通过。建议在短路径下准备 Local 02 及隔离缓存，同时检查日志、实际产物和进程退出码。
2. C# 单独 PCK 启动失败。交付应保留完整 Windows 发行目录，含匹配运行时、程序集和数据。GDScript 发行时也要将 EXE 与同次生成的外置 PCK 一同保留。
3. 固定发行物未加入后续项目决策。GDScript 原 README 提供入口与接线说明，独立可继承 ADR 示例的配套消费须另行核对。C# 模板自带 docs/architecture.md 与 docs/ADR-001.md。两种语言的模板通过不代表跨语言模块已验证。

后续按[分模块对账表](local-02-module-tracking.md)推进。
