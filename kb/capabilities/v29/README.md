# Capability v2.9 检索上下文候选

Local 04 维持 `local-capability.request.v2`、`reader25.py` 及五个可执行文件的边界，沿用 v2.8 的定义、出处、许可、关系及反例。目录版本仍为 `2026.12.7`。更改读取器后快照和回执重新固定。沿用 [11 个检查点](../v28/README.md#11-个固定检查点) 的语义范围。允许 H1 零引用，未启用 H2。

## 选包与回退

以仓内 [manifest.json](../../releases/manifest.json) 为可信起点，校验回执再验 ZIP、视图、读取器、模式与过滤摘要。完整身份见 [receipts.json](receipts.json)。运行只需仓内发布版本。不要在模式间替换快照或回执。

| 包 | 快照 | 回执 SHA-256 | L1 / L2 / L3 |
|---|---|---|---|
| [author](../../releases/v2.9/author/) | `kbc-e512daccd83ae0bc32954157` | `a4c05b69355ee381fc7a54e15d7aaa14c16c780da12b7707da798473a69d53bc` | 244 / 10662 / 172 |
| [evaluation](../../releases/v2.9/evaluation/) | `kbc-2d084fb43ecfbf83df75b494` | `4fe4391a69b5cf908b369720b6679606bc62645360029456b7080e28452536a2` | 241 / 10534 / 19 |

Local 01 默认仍用 v2.7，按请求显式选择 v2.8 或 v2.9 创作包。在已经核验事实的 `kb-review` 图查询中保留原项目与 `--focus-json`，加 `--action graph --catalog v2.9 --source-lines`。以 `--offset` 遍历原分页。去掉 `--source-lines` 恢复原碎片和既有分组路径。去掉两个新选项回到既有默认入口。错包应拒绝请求，回退须显式重选整包。

## 证据边界

- Local 01 独立核验项目、版本、事实结果、来源、修订和正文摘要，检查 Unicode 码点区间与原摘录。仅显式且可核验的事实可触发补查。按原始物理行去重，挂在首次出现的片段上再分页，已作为完整片段查过的行不再查。跨栏、错位、过长或含异常分隔符的输入按读取器和调用方各自规则处理。
- 原 `edges` 和补查 `source_lines` 分开。补查返回原文、触发事实与行级候选，只展示强相关结果。不能把整行的相关性归成每条事实的结论。既有 03 升级选择保留原分组验证。补查不跨请求拼接，所有候选均需调用方复核。
- Local 04 在 D 档 L2 正文检索中优先返回已有完整行为。无完整行为的紧凑中英文词组需要三个不重叠角色，且原文能逐字定位。短语只给 `context/reference` 和 `candidate_only`，不升级为行为。作品、精确标识、其他档位和来源限制继续走原契约。评测包排除 A2Z 及派生内容，只包含两种模式共有的出售返还短语。
- 对否定、作废、费用、保留与清除的相反宾语做单独校验。仅排除判断可以归一化分隔符。网格距离必须和移动动作对应，体力格与瞄准距离不能充当移动步数。支持受限的方向、相邻与移动力修饰。词表、语序与跨度均有边界，无法覆盖所有自然语言表述。

## 复验

在 Local 04 根目录使用 Python 3.12。构建从固定 v2.8 双包生成独立目录，核对本版预期摘要。不会修改已发布包。

```powershell
python -B kb/capabilities/v29/build29.py
python -B kb/capabilities/v29/check29.py kb/releases/v2.9
python -B kb/releases/verify.py all both
python -B -m unittest discover -s kb/tool/tests -t kb/tool -v
```

[九稿对照和七阶段记录](REVIEW.md) 另列持有冻结项目的本机复验条件。项目正文、请求、对照明细及临时审计记录均不作为检索依赖。
