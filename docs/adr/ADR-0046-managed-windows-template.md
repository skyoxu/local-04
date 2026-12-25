# ADR-0046 · 本地 C# 最小工程的固定交付与复核

2026-12-25 · 已接受，适用本地候选。扩展 ADR-0033、0034、0035 和 0036 的独立模板流程。原 GDScript 引用及消费协议保持不变。

## 依据与范围

Local 04 PRD 修订 7 §1.3 与 Local 02 M00 修订 3 S03、AC01a/b 要求分别重开两种语言的模板。根游戏工程不参与静态交付。此决定只登记 C# 样例，不授权远端发布、写入其他项目、确认机制骨架或认定跨语言配方合格。

## 选择

- 以 `local04.godot.windows-csharp@0.1.0` 登记本地自建源档。源档额外含空的 artifacts/.gdignore。只读方按条目指向的发行文件读取。来源与授权范围见 LICENSE.txt。引擎和包源按接收环境准备。
- 管理端沿用 ADR-0035 的独立路径校验、确定性 ZIP 和逐文件清单，分别固定 C# 原件与发行物的完整 SHA-256。注册时逐项比对解包内容和 src，再按原有规则重建发行包。禁止使用本机产物、替代语言或其他版本。包内仅有已评审源码、工程与文档，清单列自身以外的所有条目。目录外层同时固定两个 ZIP、各源码文件及验证记录。
- 托管源码、项目文件和解决方案走整包固定摘要校验。校验工具不加载 MSBuild、不运行 NuGet、也不执行归档内代码。核准的维护者在隔离副本上完成引擎验证。换源码或依赖时需新版本、新摘要和重新验证。
- `python -B kb/tool/local_kb_admin.py build-template --ref local04.godot.windows-csharp@0.1.0` 重建已登记的 C# 发行 ZIP。省略参数保留 GDScript 默认行为。原 verify-template、verify-exports 验证的是 GDScript。C# 自检命令、程序集边界与 Windows 完整发布目录见条目 src/README.md。两套验证记录不能混用。

## 本机接收

在仓根运行 `python -B kb/tool/local_kb.py open local04.godot.windows-csharp@0.1.0 --snapshot kbs-5b1d01428c2e4b35`。目录版本为 2026.12.8。快照中的 candidate 表示已登记，可在授权环境复核。在线发布状态未变。原目录 kbs-07b076cddbbd05bd 仍能独立重开 GDScript。

还原、Debug 编译、程序集加载、输入与反例、独立导出启动分别记录在 kb/verifications/engineering-template/local04.godot.windows-csharp/0.1.0。导出使用隔离的包缓存，关闭编译服务复用，进程输出直接写文件。首次试导出的管道等待超时不作为通过证据。正式复验使用新解包副本。无窗口启动仅验证程序与模拟输入，真实桌面操作由接收方另验。原始日志可清理，不参与重开。
