# GDScript 最小工程的可选架构说明

适配 `local04.godot.windows-gdscript@0.1.1`，对应 Local 02 M00 r3 S03 与 Local 04 PRD r7 §1.3。供新建项目选择，正式约束沿用项目已有 ADR。仅采用导出预设时保留原来的入口、输入和状态。

## 从启动到一次确认

1. `project.godot` 指向 `res://scenes/main.tscn`。根节点 Main 挂载 `res://scripts/main.gd`，在 `_ready()` 打印 `[bootstrap] ready`。同级子节点 GameMount 是游戏内容挂点，Status 是反馈 Label。
2. InputMap 的 `project_confirm` 绑定物理空格键与鼠标左键。未被 UI 消费的按下事件到达 Main 的 `_unhandled_input`。释放不计数，Status 忽略鼠标输入。
3. Main 是 `confirmation_count` 的唯一写入者，初始为 0。它先加一、更新 Status、记录 `[input] project_confirm total=…`，再发送 `confirmed(total: int)` 并标记输入已处理。该值只随当前场景实例存活。订阅者读取结果，禁止由显示回调重复累加。外接对象重复进入时先检查连接，退出时解除仍存活的跨树连接。
4. 启动和输入记录同时可查标准输出与该游戏的 `user://logs/godot.log`。不同游戏设置独立名称。无需读取知识库开发日志。

## 验证和构建

在独立空目录核对并解开发行 ZIP。Windows x86_64 使用 Godot 4.5.1 标准版及匹配的 Windows 导出模板。无 .NET 编译步骤。在游戏根执行以下命令，godot 指向选定引擎。

```text
godot --headless --path . --import
godot --headless --path . --quit-after 3
godot --headless --path . --script res://qa/smoke.gd
```

冒烟使用真实主场景和输入。依次按下空格、释放空格、左击，计数及 Status 尾数应为 1、1、2，累计信号应为 [1]、[1]、[1,2]。以退出码 0 与 `[smoke] passed` 复核。若替换场景或动作，改用该游戏自己的操作验证。

发行包未带原件中的 `artifacts/.gdignore`。先在本游戏中新建空标记和独立的 `artifacts/windows/demo/` 输出目录，再执行下面的命令。换构建时换目录。

```text
godot --headless --path . --export-pack "Windows Desktop" artifacts/windows/demo/game.pck
godot --headless --main-pack artifacts/windows/demo/game.pck --quit-after 3
godot --headless --path . --export-release "Windows Desktop" artifacts/windows/demo/game.exe
```

预设排除 qa、README、模板清单和 artifacts。独立运行的 EXE 要与同次生成的外置 PCK 一起保留，分开核实包启动和窗口操作。不要共用另一游戏的输出目录。可选文档保留在项目资料区，不能加入原始 ZIP 或替换其清单。

本说明与 ADR 示例由 Local 04 编写，按项目提供资料使用，复制时保留来源与许可说明。来源与文件摘要见同目录 manifest.json。
