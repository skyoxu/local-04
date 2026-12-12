# Windows 单机 Godot 工程骨架

固定模板 `local04.godot.windows-gdscript@0.1.1`。默认交付档为 `playable-ea`。选择符合项目 ADR 的 Godot 4.x、GDScript 和 Windows Desktop x86_64。模板由 Local 04 维护，采用的文件和游戏代码由 Local 02 在项目仓内管理。

## 选择采用范围

| 工程情况 | 接入和验证 |
| --- | --- |
| 新项目完整复制 | 在独立空目录解压，按 `template-manifest.json` 核对文件摘要。打开 `project.godot`，给本项目设置自己的名称。保留示例主场景时，运行下面的模板冒烟。 |
| 已有项目选择合入 | 在临时目录解压并逐文件与现有项目比较，保存所选文件和解决过的冲突。从该游戏原有主场景启动并运行自己的冒烟，再检查实际采用的输入、日志或导出能力。若完整沿用示例主场景和 `project_confirm` 契约，也可运行模板冒烟。 |
| 只采用 Windows 导出预设 | 保留原主场景、节点和 InputMap，只合入适用的预设设置，运行游戏原有的冒烟。用同一预设导出本项目的 PCK，在导出的包中启动原有场景。有 Windows 导出模板和桌面时，再验证 EXE 及实际操作。 |

## 启动与示例输入

在工程根目录执行。Windows 可将 `godot` 换为本机 Godot 控制台程序。

```text
godot --headless --path . --import
godot --headless --path . --quit-after 3
```

完整模板的冒烟命令为 `godot --headless --path . --script res://qa/smoke.gd`。主场景负责计数，通过 `confirmed(total)` 通知订阅者，可在 `GameMount` 下替换游戏内容。示例依次发送三个输入，各步均核对计数、界面和订阅者已收到的全部信号。

| 输入 | 计数 | 已收到的信号值 | 界面 |
| --- | ---: | --- | --- |
| 按下空格 | 1 | `[1]` | `Confirmations: 1` |
| 释放空格 | 1 | `[1]` | `Confirmations: 1` |
| 鼠标左键按下 | 2 | `[1, 2]` | `Confirmations: 2` |

启动记录为 `[bootstrap] ready`。每次确认会在标准输出和 `user://logs/godot.log` 写入 `[input] project_confirm total=…`。在编辑器可打开本游戏的用户数据目录。

## 分项目导出

从各自的工程根目录运行。每个游戏把产物写到本工程的 `artifacts/windows/<构建版本>/`。下例使用 `dev-001`，需保留多次构建时选用不同版本名。模板带有 `artifacts/.gdignore`，Windows 预设也排除 `artifacts/*`。已有项目采用该目录时，如缺少标记，可在 `artifacts` 下新建空文件 `.gdignore`。

在 PowerShell 中先执行 `New-Item -ItemType Directory -Force artifacts/windows/dev-001 | Out-Null`。在 Bash 中执行 `mkdir -p artifacts/windows/dev-001`。然后按需运行以下命令。

```text
godot --headless --path . --export-pack "Windows Desktop" artifacts/windows/dev-001/game.pck
godot --headless --main-pack artifacts/windows/dev-001/game.pck --quit-after 3
godot --headless --path . --export-release "Windows Desktop" artifacts/windows/dev-001/game.exe
```

前两条用于资源打包和启动。第三条需要与引擎版本匹配的官方 Windows 导出模板。桌面验收时，将生成的 EXE 与配套 PCK 保存在同一目录，在 Windows 启动并操作目标游戏，核对实际反馈与日志。模板清单分别标记已验证的环境和仍待验证的目标。

## 来源

骨架按 newrouge 的启动、输入、日志与 Windows 导出职责重新编写。项目内发布配置由项目 ADR 决定。出处和各个文件的 SHA-256 见 `template-manifest.json`。[newrouge 固定版工程](https://github.com/skyoxu/newrouge/blob/47c8e1f02a3fd68af97fe2d218c066e7bcb79d11/project.godot) · [Windows 预设](https://github.com/skyoxu/newrouge/blob/47c8e1f02a3fd68af97fe2d218c066e7bcb79d11/export_presets.cfg)

