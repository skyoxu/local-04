# M00 GDScript 可选配套资料 · 1.0.0

供 Local 02 新建工程时按需读取。对应 M00 修订 3 S03、Local 04 PRD 修订 7 §1.3，沿用 ADR-0033、0035 的固定归档约束。此目录可独立核验。原有 ZIP、只读包及条目均保持不变，使用配套资料无需增加新快照。

1. 以本次本地提交中的 [manifest.json](manifest.json) 为入口，先校验原始字节 SHA-256 `0b680a86320549c49aa2536253a1f9f73abaccdcd15e1f49ee7f0df26331eb57`。来源固定在 Local 04 提交 `7a27d1bc528454ca44616d963c2f0680913b1add`、快照 `kbs-07b076cddbbd05bd`、`local04.godot.windows-gdscript@0.1.1`。原件与发行物的 path 相对 entry_path 的父目录，files 中两项相对 manifest.json。
2. 只允许 [architecture.md](architecture.md) 和 [ADR-example.md](ADR-example.md) 两个正文文件。依次与清单比对，缺失、重名、摘要不符或版本错配时报告该项，保留既有工程和原始采用记录。不得从其他版本补齐。
3. 创作者选用后由 Local 02 在项目资料区预览，附清单摘要、来源提交、模板版本、文件摘要和许可。架构示例保留提议状态，已有项目决策优先。新建时未选用、单独接管或只补预设时均无需写入。模板原件和发行物的有效载荷仍分别为 9 和 8 个，另各有一份内部清单。
4. 本地复核已逐项比对模板元数据、两个 ZIP、历史目录与来源提交的字节，检查主场景、脚本、动作、挂点、日志、冒烟和预设。Windows Godot 4.5.1 标准版的 Moss 和 Reed 样本均通过，验证的是固定模板。配套资料进入目标项目的预览、采用与恢复由 Local 02 验收。

配套资料由 Local 04 编写，可供项目内部采用和改写，保留署名、来源及许可。未授予额外公开再分发权。模板上游参考为 [skyoxu/newrouge 47c8e1f0](https://github.com/skyoxu/newrouge/tree/47c8e1f02a3fd68af97fe2d218c066e7bcb79d11)。
