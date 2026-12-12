# 计分显示

| 项目 | 本条目的约定 |
| --- | --- |
| 条目与版本 | `ui.score_display`，0.1.0。用于把宿主提交的整数呈现在 HUD 中 |
| 来源 | Godot 官方 Dodge the Creeps，固定提交 `14fcc0e133d7eca12596bc6cc92b381d1fa622b1`。`main.gd` 持有分数，`hud.gd` 的 `update_score` 将数字写入 `ScoreLabel`。本样例抽出 Label，增加项目可配置的前缀。[脚本](https://github.com/godotengine/godot-demo-projects/blob/14fcc0e133d7eca12596bc6cc92b381d1fa622b1/2d/dodge_the_creeps/hud.gd) · [原场景](https://github.com/godotengine/godot-demo-projects/blob/14fcc0e133d7eca12596bc6cc92b381d1fa622b1/2d/dodge_the_creeps/hud.tscn) |
| 适用条件 | 最低采用 Godot 4.5.1／GDScript 的 Control 界面。宿主实测范围见 Windows Godot 4.5.1 mono 的 headless 与 GL Compatibility（OpenGL 3.3）记录。模块导出与其他平台需另测 |
| 视觉交付状态 | 按所选快照的验证记录判断。只有上游图片时仍为候选参考，当前版本视觉待验证 |
| 驱动、输入与输出 | 由宿主调用 `show_value(value: int)`。输出为 Label 的 `text`，呈现“前缀＋整数”。整数为有符号 64 位，单位为分，允许负值，不限幅。无逐帧回调、无时钟依赖、无外发信号 |
| 状态归属 | 宿主写游戏分数和加分规则。显示器只写自己的文字及表现属性。重复提交同值的显示一致，改动显示不会反向改分 |
| 参数 | Inspector 的 `prefix: String` 默认为空，无单位，允许任意字符串，可设为 `"SCORE  "`。字体槽为 FontFile，默认 Xolonium Regular，可替换为项目字体。字号 `font_size: int` 默认 48 px，取正整数。颜色 `font_color: Color` 默认 RGBA 为 (0.91, 0.96, 0.93, 1)，每个分量取 0 到 1，无单位。位置和父节点由调用方指定 |
| 依赖和素材 | 根节点 Label，场景引用同目录 GDScript 和 `fonts/Xolonium-Regular.ttf`。字体附原许可；可替换为适配目标语言和界面的字体。简中展示需验证所用字形与回退字体。逻辑不需要纹理、音频或物理资源 |
| 生命期 | 实例化，设置参数，挂入 HUD，再连接分数事件并显示初值。共享事件源长期存活且视图可拆卸时，解绑原连接后再接新视图。宿主释放该子树时，显示器一并释放 |

## 在场景和节点中使用

编辑器可把 `score_display.tscn` 作为子场景拖到项目 HUD 的 Control／Container 下。保存后，宿主 `.tscn` 将它记录为 PackedScene 实例。下例中的 HUD 是宿主已有节点。

```ini
[ext_resource type="PackedScene" path="res://modules/score_display/score_display.tscn" id="1_score"]

[node name="ScoreDisplay" parent="HUD" instance=ExtResource("1_score")]
```

已在场景里放置实例时，从宿主取 `$HUD/ScoreDisplay` 连接。需要在运行时创建时，用以下等价方式。两种接入选择一种，一个事件只连一次。

```gdscript
const DisplayScene := preload("res://modules/score_display/score_display.tscn")
const ScoreDisplay := preload("res://modules/score_display/score_display.gd")

func attach_readout(parent: Node, changes: Signal, current_score: int) -> ScoreDisplay:
    var view := parent.get_node_or_null("ScoreDisplay") as ScoreDisplay
    if view == null:
        view = DisplayScene.instantiate() as ScoreDisplay
        view.prefix = "SCORE  "
        parent.add_child(view)
    if not changes.is_connected(view.show_value):
        changes.connect(view.show_value)
    view.show_value(current_score)
    return view
```

## 独立导入与实测

从版本目录将 `modules/` 原样复制到空白 Godot 4.5.1 工程根目录。保留字体和两份许可，先运行 `godot --headless --import`，再打开模块场景。字体槽来自官方 `2d/dodge_the_creeps/fonts/Xolonium-Regular.ttf`，对应 `hud.tscn` 的直属节点 `ScoreLabel`。不带开始按钮、消息计时或游戏规则。

若要复现实测，将 `modules/` 和 `example/` 复制到模板 `local04.godot.windows-gdscript@0.1.1` 的独立副本根目录，再次导入。从副本根目录运行 `godot --headless --script res://example/check_score_display.gd`。脚本把[最小宿主](../../example/score_host.tscn)挂于主场景的 `GameMount`。宿主重复提交 7，修改显示文字，另一个宿主配置 `HUD ` 前缀并重复连接，再从 7 改到 9。解绑后发送事件不再更新旧视图，重连刷新当前值，释放宿主时回收显示。

用 `godot --script res://example/check_score_display.gd -- capture` 在图形窗口把画面保存为 `user://score-7.png`。维护方可在本仓运行 `python kb/tool/local_kb_admin.py verify-score --godot-bin "$env:GODOT_BIN"`，记录位于 `kb/verifications/module/ui.score_display/0.1.0/`，对应本版 `SCORE  7`。请检查窗口中央的文字、字体、留白及遮挡。[官方参考图](https://github.com/godotengine/godot-demo-projects/blob/14fcc0e133d7eca12596bc6cc92b381d1fa622b1/2d/dodge_the_creeps/screenshots/dodge.png)仅展示源 HUD 的 8 分。

[源 Demo 许可](LICENSE-demo.txt) · [字体许可](fonts/LICENSE.txt) · [官方示例的资源来源](https://github.com/godotengine/godot-demo-projects/blob/14fcc0e133d7eca12596bc6cc92b381d1fa622b1/2d/dodge_the_creeps/README.md)
