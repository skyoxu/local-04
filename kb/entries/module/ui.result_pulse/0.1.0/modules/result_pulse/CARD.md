# 结果反馈 · ui.result_pulse@0.1.0

## 1. 哪些项目适用

Godot 4.5.1 起的 GDScript HUD 可用它提示确认或拒绝。宿主已经算出本次操作的结果，想让玩家在不开声音时也能分辨结果。示例按 800 × 450、兼容渲染器布局，视图占 260 × 56 像素，周围需为位移和缩放预留空间。

## 2. 如何驱动和配置

| 调用参数 | 类型和默认值 | 范围与含义 |
|---|---|---|
| event_id | String，必填 | 非空白。相邻相同 ID 对应同一结果，不重启音效。新事件使用新 ID |
| accepted | bool，必填 | true 显示 ACCEPTED，false 显示 REJECTED。当前事件的首次结果生效 |
| muted | bool，默认 false | true 停止当前提示音。同 ID 解除静音不会补播 |
| elapsed_s | float，必填 | 相对事件起点的绝对秒数。有限值截到 0 至 0.60，非有限值忽略。回放可倒退 |

## 3. 怎样装入和释放

将本条目的 modules/ 和 example/ 原样复制到独立工程根。只采用视图时仅需 modules/。宿主初始化一次，向已进入场景树的对象传值，无须连接额外信号。

```gdscript
const PULSE := preload("res://modules/result_pulse/pulse.tscn")

func _ready() -> void:
    var view = PULSE.instantiate()
    add_child(view)
    view.position = Vector2(270, 197)
    view.present("attempt-1", false, true)
    view.sample_at(0.12)
```

保留引用以便逐帧采样。暂停时保持同一时间，或停止采样。任意时刻可传入新事件覆盖旧提示。调用 clear() 隐藏、停音并清空当前 ID，用 queue_free() 释放整棵子树。

## 4. 哪些状态会改变

视图只改变文字、颜色、位置、缩放和播放状态。确认使用薄荷绿，上移 12 像素，提示音约 550 Hz。拒绝使用琥珀色，下移 8 像素，提示音约 352 Hz。字体在 120 毫秒处放大至 1.08 倍，随后回到原位，600 毫秒时隐藏。静音时两种文字和方向照常区分。动画采样不会触发声音或结算。事件音效随音频设备播放，独立于画面回放。

## 5. 依赖与出处

从 [Dodge the Creeps 固定修订](https://github.com/godotengine/godot-demo-projects/tree/14fcc0e133d7eca12596bc6cc92b381d1fa622b1/2d/dodge_the_creeps) 的 main.gd 中 game_over 调用、main.tscn 中 DeathSound，以及 hud.gd 与 hud.tscn 中的 MessageLabel 和 MessageTimer 提炼消息与声音的共同生命周期。保留 [KidsCanCode 的 MIT 许可](LICENSE-demo.txt)。

本版去掉结算、开始按钮与自动计时，改成调用方采样。必需文件为 pulse.gd 和 pulse.tscn。Label 使用引擎默认字体，可在项目副本替换主题。Cue 使用 Master 总线，音量为 −18 dB。音源为运行时生成的 22 050 Hz 单声道 16 位正弦波，原长 100 毫秒，音高系数分别为 1.25 和 0.8。未复制上游音频、字体或图片。

## 6. 怎样验证

在 local04.godot.windows-gdscript@0.1.1 的独立分发包根目录运行下列命令。第一条导入，第二条验证，第三条在桌面演示每 1.5 秒切换一次的确认和拒绝，后两次静音，四次循环。

```powershell
godot --headless --import
godot --headless --audio-driver Dummy --script res://example/check_pulse.gd
godot res://example/pulse_host.tscn
```

自动检查重复采样、倒回、暂停、静音、覆盖、无结算、鼠标穿透和释放。图形验证单独采集第 120 毫秒的静音拒绝状态。实际扬声器、其他平台与导出效果需在项目中另测。
