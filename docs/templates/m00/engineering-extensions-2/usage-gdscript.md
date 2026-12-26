# M00 · GDScript 工程独立复验

适用 `local04.godot.windows-gdscript@0.1.1`，Windows x86_64，Godot 4.5.1 标准版。只在隔离副本中选用。原工程、历史依据和已采用的项目决定保持不动。示例仅检查输入和生命周期。

## 单语言取得与离线复验

此页可单独合入项目。合入时只保存说明，实验代码留在资料目录。若当前目录只有此页，先从 Local 02 采用记录的 extension.source 或 Local 04 工作区的 `docs/templates/m00/engineering-extensions-2/` 取得扩展根。根内需有 v2.0.0 的 manifest.json 和下列文件，路径均相对扩展根。

- `gdscript/CheckCounter.gd`
- `gdscript/CheckSwap.gd`
- `gdscript/CounterView.gd`
- `gdscript/SwapCounter.gd`
- `usage-gdscript.md`

用接收端已固定的 extension.manifest_sha256 校验根清单，再按 templates["GDScript"].file_paths 查 files 中对应的 SHA-256 和字节数。缺少资料、版本不符或摘要不符就停止该实验，从同版存档恢复。无需取得另一语言，完整交付检查才需要两组。配套清单和脚本不要复制进真实游戏。source_commit 指模板基线，扩展自身按清单摘要固定。工程 ZIP 另按 distribution_path 从 Local 04 仓根或同版归档取得。

## 选择工程和文件

1. 指定一个含 project.godot 的根，核对主场景、脚本、运行引擎及导出预设。父目录存在多个工程时逐一列根，让使用者指定一个。嵌套工程不可共享导入缓存和导出目录。工具仓、发行资料目录、日志目录均不能当作目标游戏。
2. 入口脚本是 scripts/main.gd。混有 .cs 文件时先查主场景、外部脚本、自动加载与实际程序集依赖。闲置 .cs 不能单独决定选型。活动代码依赖 .NET 时停止标准版复验，另核实 .NET 环境。不要把两套模板解压到同一工程。
3. 对照配套 manifest.json 的 `templates["GDScript"]` 及受信的清单摘要。固定发行 ZIP 的 SHA-256 为 `a4efb3d0d491d67b03255e01a045accd32d3981c1e798b37dbd2a3188041516b`。扩展清单中的配套文件从扩展根读取，distribution_path 相对 Local 04 仓根。校验 ZIP 内 template-manifest.json 的 ID、版本、文件全集和摘要，拒绝越界、重名、缺件、额外文件及原件冒充发行物。新建两个空副本 A 和 B，分别用于原包导出与可选实验。各自补空 artifacts/.gdignore。新建仅供反例的 C 时从 B 的源码复制，排除导入缓存、构建输出和日志。
4. 准备相同版本的标准 Windows 导出模板。无需 .NET、第三方插件或联网资源。以下 godot 表示所选控制台程序。在相应副本的工程根逐条执行，失败即停。

## 副本 A · 原始自检和发行

```powershell
godot --version
godot --headless --path . --import
godot --headless --path . --script res://qa/smoke.gd
New-Item -ItemType Directory -Path ../release-gd
godot --headless --path . --export-release "Windows Desktop" ../release-gd/game.exe
Set-Location ../release-gd
.\game.exe --headless --quit-after 8
```

自检须退出 0 且有 `[smoke] passed`。发布启动须有 `[bootstrap] ready`，检查标准输出、错误输出和 user://logs/godot.log。任何脚本、程序集、导出错误均需处理，即使退出码为 0。应从干净输出目录再启动，避免误读另一游戏的同名文件。

带走同一次构建的 game.exe、外置 game.pck。样本共 2 个文件。开发检查 qa/smoke.gd 不在 PCK 中，发行版用启动日志与实际操作核验。逐文件对照 manifest.json 中 windows.observed_files，本次清单限指定引擎与构建。导出排除 qa/*、README.md、template-manifest.json、artifacts/*。源码 ZIP、缓存、日志和实验探针不随发行目录复制。许可与署名另外保留。

## 副本 B · 可拆卸计数显示

Main 场景在 scenes/main.tscn。Main 独占确认计数，更新 Status 后发送 confirmed(total)。输入动作 project_confirm 绑定物理空格和鼠标左键。GameMount 是挂点，显示节点只读计数。进入时订阅并同步，退出时断开，重新进入读取当前值。卸下时仍保留同一实例以检验是否泄漏订阅。关闭测试后释放。

核对配套摘要，复制 gdscript/CounterView.gd 到 scripts/CounterView.gd，gdscript/CheckCounter.gd 到 qa/CheckCounter.gd。保留原有 qa/smoke.gd。不要从 B 或 C 生成发行包。B、C 每次测试前均须回到各自含 project.godot 的根目录。

```powershell
godot --headless --path . --import
godot --headless --path . --fixed-fps 60 --quit-after 90 --script res://qa/CheckCounter.gd
godot --headless --path . --fixed-fps 60 --quit-after 90 --script res://qa/CheckCounter.gd -- --idle-control
```

| 采样帧 | 已发生操作 | 主计数 | 显示节点 | 累计回调 |
|---|---|---:|---:|---:|
| 2 | 初态 | 0 | 0 | 0 |
| 4 | 空格按下 | 1 | 1 | 1 |
| 6 | 长按重复事件 echo | 1 | 1 | 1 |
| 8 | 空格释放 | 1 | 1 | 1 |
| 10 | 左击 | 2 | 2 | 2 |
| 12 | 卸下 | 2 | 2 | 2 |
| 14 | 离树期间再按 | 3 | 2 | 2 |
| 16 | 第二次进入并释放按键 | 3 | 3 | 2 |
| 18 | 再次按下 | 4 | 4 | 3 |
| 20 | 第二次退出 | 4 | 4 | 3 |

初态 Status 为 Ready. Press Space or click.，之后为 Confirmations: N。信号按 1 到当前计数依次出现。对照组以相同 60 固定帧率经过相同 20 个逻辑帧、两次进入和退出，省略所有输入，数值、信号和回调保持初态。必须退出 0 且分别出现 `[extension] passed frames=20 mode=input` 和 `[extension] passed frames=20 mode=idle`。超时退出不算通过。

## 副本 C · 错误释放反例

仅在 C 的 scripts/main.gd 把 is_action_pressed 改为 is_action_released，重新导入并运行 B 的输入命令。须在第 4 帧发现按下没有加一，输出 `[extension] failed step=press` 并退出 1。若编译失败、缺依赖或卡住，不能计为检出反例。

Local 04 项目配套资料，内部复验与改写时保留出处和许可。模板来源与许可见固定条目。未额外授予公开再分发权。

## 副本 D · 替换实际计数行为

重新解开原版 ZIP 到独立空根，沿用 A 的环境，补空 artifacts/.gdignore。不要沿用 B 的显示实验或 C 的反例。将 `gdscript/SwapCounter.gd` 复制为 `scripts/SwapCounter.gd`，将 `gdscript/CheckSwap.gd` 复制为 `qa/CheckSwap.gd`。保留原冒烟脚本。在 D 根执行。

```powershell
godot --headless --path . --import
godot --headless --path . --fixed-fps 60 --quit-after 90 --script res://qa/CheckSwap.gd
```

暂时禁用 Main 的旧输入处理，在 GameMount 下挂入独立拥有 total 的 K 键计数节点。首次进入、卸下、同实例再次进入、最终卸下，每步发送空格、左击和 K（含重复及释放）。四步累计计数和回调均须为 1、1、2、2，连接依次为有、无、有、无。旧计数与旧信号始终为零，旧文字不变。最终释放节点，恢复旧入口，空格再按一次验证旧计数与信号各为 1。要求退出 0 且出现 `[swap] passed restored=1`，缺少标志或超时均不通过。

反例仅在 D 的另一个实验副本中，将 main.set_process_unhandled_input(false) 的 false 改成 true，重新构建并运行。旧输入应泄漏，首步 old=2、old_events=2，最终退出 1 且输出 `[swap] failed`。不要从实验副本导出或把实验行为带入游戏。
