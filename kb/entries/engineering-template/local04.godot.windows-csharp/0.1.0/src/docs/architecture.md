# 场景、状态与构建

`project.godot` 指向 scenes/main.tscn。Main 持有 ConfirmationCount，GameMount 是空的游戏子树挂点。Status 只显示状态，忽略鼠标输入。InputMap 的 project_confirm 对应物理空格与鼠标左键。Main 在 _Ready 取到 Status，在 _UnhandledInput 只处理首次按下，先累加、更新文本、写日志，再发出 confirmed(total) 并消费事件。重复与释放不改变状态。离开后创建新场景实例从零开始。

LocalGame.sln 中只有一个 LocalGame 程序集。LocalGame.csproj 显式编入 scripts 和 qa/Smoke.cs，不引用仓根、服务或插件。Godot 源生成器为 partial 脚本产生信号绑定。还原后构建 Debug，再导入资源并运行。Windows Desktop 发布使用 ExportRelease 和 win-x64 依赖，完整目录要求见 README。不要靠编辑器缓存或 PATH 中的其他工程程序集完成验证。

自检传入 --self-test 才创建 Smoke。它在 _Ready 订阅信号，在 _ExitTree 解绑，通过 Input.ParseInputEvent 走实际 InputMap。它同时检验状态、显示、累计信号与回调当时的值。业务代码无需调用测试入口。集成 C# 模块时在 GameMount 下 AddChild，场景销毁时解除所有外部订阅。跨语言调用方可按 Godot 信号名 confirmed 订阅整数参数，不直接写托管属性。首版只验证了同程序集 C# 订阅。现有 GDScript 模块与配方、跨语言接线、其他平台、迁移版本均须另验。
