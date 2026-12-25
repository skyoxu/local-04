# LocalGame · Windows C# 最小工程

Local 04 自建的 2D 示例，固定引用 `local04.godot.windows-csharp@0.1.0`。根目录就是工程目录。默认档位 `playable-ea`，采用时保留已有项目的显式选择。适用 Windows x86_64、Godot 4.5.1 .NET、.NET SDK 8.0、net8.0。普通版编辑器不能加载程序集。

## 在独立空目录复验

先核对固定条目中发行 ZIP 的 SHA-256，再检验包内 template-manifest.json 的身份、文件全集和逐文件 SHA-256。清单不列自身。不要在知识库原件或其他游戏里运行。以下步骤只操作解包副本。先准备匹配的 mono Windows x86_64 导出模板和文件夹。不要把缓存、包源或用户配置提交到工程。

在工程根放置仅供本机使用的 `NuGet.Config`，将示例中的两个目录改为实际绝对路径。第一处是所选编辑器相邻的 GodotSharp/Tools/nupkgs，含 Godot.NET.Sdk、Godot.SourceGenerators、GodotSharp、GodotSharpEditor 4.5.1。第二处放置与 SDK 对应的、已核准的 win-x64 运行包。SDK 8.0.428 实测对应 Microsoft.NETCore.App、Microsoft.WindowsDesktop.App、Microsoft.AspNetCore.App 的 Runtime.win-x64 8.0.34。项目没有业务 NuGet 依赖。SDK 解析发生在还原前，先设置包源。缺包时停止并补齐环境。

```xml
<configuration>
  <packageSources>
    <clear />
    <add key="Godot" value="C:\offline\GodotSharp\Tools\nupkgs" />
    <add key="Runtime" value="C:\offline\feed" />
  </packageSources>
</configuration>
```

从解包根目录运行。将 godot 解析到选定的 .NET 控制台程序。每一步单独核对退出码、错误和预期日志，自检必须看见通过标记。

```powershell
godot --version
dotnet --version
dotnet restore LocalGame.sln
dotnet build LocalGame.sln --no-restore
godot --headless --path . --import
godot --headless --path . --quit-after 3
godot --headless --path . --quit-after 90 -- --self-test
```

启动应打印 `[bootstrap] ready`。空格按下、按住产生重复事件、释放、鼠标左键按下，计数依次为 1、1、1、2。信号依次累计 [1]、[1]、[1]、[1,2]。Status 同步。标准输出和 `user://logs/godot.log` 应有两条 `[input] project_confirm total=` 记录和 `[smoke] passed`。人工复验直接运行主场景，不传自检开关。反例只在另一个副本将 Main.cs 的 IsActionPressed 改为 IsActionReleased，重新编译后运行同一自检，应在首个 press 步骤退出 1。

## Windows 交付

```powershell
New-Item -ItemType Directory -Force artifacts/windows/demo/release
New-Item -ItemType File -Force artifacts/.gdignore
godot --headless --path . --export-release "Windows Desktop" artifacts/windows/demo/release/LocalGame.exe
.\artifacts\windows\demo\release\LocalGame.exe --headless --quit-after 90 -- --self-test
```

只向空的版本目录导出，保留整套 EXE、PCK、data_LocalGame_windows_x86_64 及导出器生成的其他依赖。把整个目录复制到工程外再启动。单独 PCK 缺少托管程序集和运行时，不能据此判定部署成功。无窗口自检覆盖逻辑与信号，真实窗口、焦点、显示效果和发布机验收由项目方另测。参见 [架构](docs/architecture.md)、[决策示例](docs/ADR-001.md) 与 [来源](LICENSE.txt)。
