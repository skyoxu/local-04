# M00 · C# 工程独立复验

适用 `local04.godot.windows-csharp@0.1.0`，Windows x86_64，Godot 4.5.1 .NET 版，net8.0。只在隔离副本中选用。原工程、历史依据和已采用的项目决定保持不动。示例仅检查输入和生命周期。

## 选择工程和文件

1. 指定一个含 project.godot 的根，核对主场景、脚本、运行引擎及导出预设。父目录存在多个工程时逐一列根，让使用者指定一个。嵌套工程不可共享导入缓存和导出目录。工具仓、发行资料目录、日志目录均不能当作目标游戏。
2. 检查 LocalGame.sln 引用的 LocalGame.csproj、程序集名称 LocalGame 和 scripts/Main.cs。混有 .gd 的工程仍须按实际加载的程序集选 .NET 引擎。多个解决方案或程序集无法确定归属时暂停。不要把两套模板解压到同一工程。
3. 对照配套 manifest.json 的 `templates["C#"]` 及受信的清单摘要。固定发行 ZIP 的 SHA-256 为 `51032a4bb55868d4d58210929f85b190158e4a0f4347e8a3ba6784f98d964794`。扩展清单中的配套文件从本目录读取，distribution_path 相对 Local 04 仓根。校验 ZIP 内 template-manifest.json 的 ID、版本、文件全集和摘要，拒绝越界、重名、缺件、额外文件及原件冒充发行物。新建两个空副本 A 和 B，分别用于原包导出与可选实验。各自补空 artifacts/.gdignore。新建仅供反例的 C 时从 B 的源码复制，排除导入缓存、构建输出和日志。
4. 准备 .NET SDK 8.0（实测 8.0.428）、Godot.NET.Sdk 4.5.1 和匹配的 mono Windows 导出模板。按包内 README 在隔离根配置 NuGet.Config，指向引擎的 GodotSharp/Tools/nupkgs 和本地 win-x64 运行包源（实测 Microsoft.NETCore.App、Microsoft.WindowsDesktop.App、Microsoft.AspNetCore.App 8.0.34）。使用短路径。以下 godot 表示所选控制台程序。在相应副本的工程根逐条执行，失败即停。

## 副本 A · 原始自检和发行

```powershell
godot --version
dotnet --version
dotnet restore LocalGame.sln
dotnet build LocalGame.sln --no-restore
godot --headless --path . --import
godot --headless --path . -- --self-test
New-Item -ItemType Directory -Path ../release-cs
godot --headless --path . --export-release "Windows Desktop" ../release-cs/game.exe
Set-Location ../release-cs
.\game.exe --headless --quit-after 8
.\game.exe --headless -- --self-test
```

自检须退出 0 且有 `[smoke] passed`。发布启动须有 `[bootstrap] ready`，检查标准输出、错误输出和 user://logs/godot.log。任何脚本、程序集、导出错误均需处理，即使退出码为 0。应从干净输出目录再启动，避免误读另一游戏的同名文件。

带走同一次构建的 game.exe、外置 game.pck 和完整 data_LocalGame_windows_x86_64/ 目录。包含 LocalGame.dll、GodotSharp.dll、运行时配置、依赖表、hostfxr、coreclr 和其余配套文件。样本共 189 个文件。不能单发 PCK 或裁剪数据目录。qa/Smoke.cs 虽不作为源文件随包，仍编译进程序集，支持 --self-test。逐文件对照 manifest.json 中 windows.observed_files，本次清单限指定引擎与构建。导出排除 qa/*、docs/*、README.md、LICENSE.txt、NuGet.Config、template-manifest.json、artifacts/*。本次打包日志还记录了 packages.lock.json 与 scripts/Main.cs 资源路径，若有额外保密要求应在项目端单独核查 PCK 内容。源码 ZIP、缓存、日志和实验探针不随发行目录复制。许可与署名另外保留。

## 副本 B · 可拆卸计数显示

Main 场景在 scenes/main.tscn。Main 独占确认计数，更新 Status 后发送 confirmed(total)。输入动作 project_confirm 绑定物理空格和鼠标左键。GameMount 是挂点，显示节点只读计数。进入时订阅并同步，退出时断开，重新进入读取当前值。卸下时仍保留同一实例以检验是否泄漏订阅。关闭测试后释放。

核对配套摘要，复制 csharp/CounterView.cs 到 scripts/CounterView.cs。仅在 B 中用 csharp/Smoke.cs 替换 qa/Smoke.cs，沿用原有编译项和 --self-test 入口。保留模板原有 .uid。不要从 B 或 C 生成发行包。B、C 每次测试前均须回到各自含 project.godot 的根目录。

```powershell
dotnet restore LocalGame.sln
dotnet build LocalGame.sln --no-restore
godot --headless --path . --import
godot --headless --path . --fixed-fps 60 --quit-after 90 -- --self-test
godot --headless --path . --fixed-fps 60 --quit-after 90 -- --self-test --idle-control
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

仅在 C 的 scripts/Main.cs 把 IsActionPressed 改为 IsActionReleased，重新还原和编译，重新导入并运行 B 的输入命令。须在第 4 帧发现按下没有加一，输出 `[extension] failed step=press` 并退出 1。若编译失败、缺依赖或卡住，不能计为检出反例。

Local 04 项目配套资料，内部复验与改写时保留出处和许可。模板来源与许可见固定条目。未额外授予公开再分发权。
