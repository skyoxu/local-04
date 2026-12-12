# 计时、领取与分数显示

固定配方 `recipe.timer_score_display@0.1.0` 依赖 `ui.score_display@0.1.0`。适用于事件改变项目分数、HUD 显示整数的场景。仅改变接线顺序也需要新的配方版本。采用方同时记录这两个固定引用。

## 组装

1. 将模块条目里的整个 `modules/` 目录连同字体与许可，以及本条目里的 `recipe/` 复制到独立的 GDScript 模板根目录。以 Godot 4.5.1 和 `local04.godot.windows-gdscript@0.1.1` 为验证基线。先查找原有分数所有者和显示控件，已有接线应复用。
2. 实例化 [计时宿主](recipe/timer.tscn) 或 [领取宿主](recipe/pickup.tscn)，挂在 `GameMount`。两者共用 [宿主脚本](recipe/host.gd)，各自持有分数。先将 ScoreDisplay 这个 Label 挂到 Center。它只负责呈现，资源、接口与使用条件见固定模块的 `modules/score_display/CARD.md`。
3. 只连接一次 `score_changed(int)` 到 `show_value(int)`，显式显示初值 0。最后才启用来源。计时版启动 Godot Timer，每秒一次 `timeout` 由宿主加 1。领取版由项目调用 `pickup.emit("coin-1")` 传入非空事件标识，同一轮重复领取相同标识不再加分。展示函数不会改动分数。
4. `stop_round()` 停止来源，`reset_round()` 停表并清零，`start_round()` 重新启用。释放宿主会一并释放来源与视图。若项目使用长生命周期的外部来源，项目负责在替换前解绑、替换后重连。

## 复验

在组装好的工程中运行 `godot --headless --import`，再运行 `godot --headless --script res://recipe/check_recipe.gd`。[检查脚本](recipe/check_recipe.gd) 分别检查计时与领取从 0 到 1、重复接线与通知、停表、清零、重开、鼠标输入和释放。项目自己的节点路径、接线和任务验收留在项目仓。

来源为 Local 04 starter v0.1 的 `example/RECIPE.md` 和计时宿主演示。本版重写宿主并增加领取场景，验证记录独立保存。
