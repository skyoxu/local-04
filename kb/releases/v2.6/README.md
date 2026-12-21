# Capability v2.6 离线数据包

克隆仓库后即可读取。两种模式均包含固定视图、原件、许可说明、读取器和可选双语反例。目录版本为 `2026.12.6`。本次分发沿用已验证的候选快照，不改变工作台配置或签认状态。

| 模式 | 下载 | 适用范围 | L1 | L2（含图谱实例） |
|---|---|---|---:|---:|
| author | [完整包](author/bundle.zip) · [回执](author/receipt.json) | 五源创作与查阅 | 244 | 10,651 |
| evaluation | [隔离包](evaluation/bundle.zip) · [回执](evaluation/receipt.json) | 排除 A2Z 整源和派生内容 | 241 | 10,533 |

## 从仓库根目录验证

用 Python 3.11 或更高版本，无需安装依赖。任选一条。脚本按[受信回执](../../capabilities/v26/receipts.json)核对文件，再在临时目录中实际查询、重开原文、读取关系和反例。默认不向仓库写入文件。

```powershell
python -B kb/releases/v2.6/verify.py author
python -B kb/releases/v2.6/verify.py evaluation
```

## 接入现有 Local 01

直接读取时使用本目录对应模式下的两个文件。Local 01 当前的 Capability 工作台入口仍查找 Local 04 下的 `logs/kb/capability-v2.6/author/`。在新克隆的 Local 04 根目录运行以下命令可校验并复制创作包到该位置。已有文件完全相同时跳过，缺失或冲突时不覆盖已有目录。

```powershell
python -B kb/releases/v2.6/verify.py author --install
```

隔离复测仅向被测进程提供 evaluation 包、对应回执和请求。不要挂载整个仓库、创作包、评分资料或其他模式缓存。旧版 GDD v1 读取器使用另一套归档。v2.5 无反例对照和本地复验日志不在本目录内。

参见 [读取示例、已知限制与对照结果](../../capabilities/v26/README.md)。使用精确引用和快照重开。反例只辅助人工核对，不能自动签认。目录中包含来源作品实例，L2 数量不能视作不同的通用机制数量。

## 来源与许可

保留各 ZIP 内的 `LICENSE-*` 说明和回执中的来源修订。Game Design Index 来自 Blazium Games，A2Z 来自 KRAFTON，均附 MIT 许可。Open Game Mechanics 来自 Thaelith，附 CC0 声明。GameGenres 仅使用 Lab TecnoSocial 的元数据与链接。GameLogicBench 题面来自 NJU-LINK 和 GameLogicBench 作者，按 CC BY 4.0 标注，详见 `LICENSE-glb`。Local 04 对资料做了提取、归类、翻译、关系标注和示例编写，保留原件和出处。
