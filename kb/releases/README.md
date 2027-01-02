# Local 04 离线发布包

[R5 检索清单](l2-query-v1.json)按版本和模式固定 18 个只读入口。调用见[中文说明](../capabilities/l2r1/QUERY.md)或 [English](../capabilities/l2r1/QUERY.en.md)。清单绑定既有 R5 图与独立的检索规则。

修复逗号分句后，18 个 `reader_id` 已同步更新。新查询请显式选用当前清单。历史重放时，在保留原 R5 数据和基线包的隔离副本中按仓库相对路径展开对应归档，使用归档内的清单核对旧身份。

| 归档所处阶段 | 程序、双语说明和清单 | 压缩包 SHA-256 |
|---|---|---|
| 逗号分句修复前 | [1e0ed949783d0371.zip](l2-query-history/1e0ed949783d0371.zip) | `ba668ab833b555347f42f60bd163850cd7677f91ba0a46a09a870c3e8c924a83` |
| 片段证据修复前 | [6a9d2d18cac666f6.zip](l2-query-history/6a9d2d18cac666f6.zip) | `ba12146da2213b44f406576772b7b5d04105db36fde183e36e77aa921e3c5bbf` |

[L1、L2 与 L3 双语修订 R5](../capabilities/l2r1/README.md)使用[创作目录](l2-r5/author/)和[隔离目录](l2-r5/evaluation/)中的独立修订清单。以下 ZIP 和回执仍用于原版本重开。

数据随仓库版本保存。检索和复测从 Local 04 根目录下的 `kb/releases/<版本>/<模式>/` 直接读取 `bundle.zip` 和 `receipt.json`。清理日志不影响已发布的数据。克隆后无需还原构建缓存或下载源库。

| 版本 | author 创作包 | evaluation 隔离包 | 用途 |
|---|---|---|---|
| GDD v1 | [五源](gdd-v1/author/) | [A2Z100 整源隔离](gdd-v1/evaluation/) | Local 01 的独立 GDD v1 入口，使用 read_view.py |
| Capability v2.0 | [完整创作](v2.0/full/author/) | [完整评测](v2.0/full/evaluation/) | 读取器 reader.py。另存双模式[样例](v2.0/sample/)和[目录](v2.0/catalog/)供历史复验 |
| Capability v2.1 | [创作](v2.1/author/) | [评测](v2.1/evaluation/) | 粒度对照，使用 reader21.py |
| Capability v2.2 | [创作](v2.2/author/) | [评测](v2.2/evaluation/) | 覆盖对照，使用 reader22.py |
| Capability v2.3 | [创作](v2.3/author/) | [评测](v2.3/evaluation/) | 检索证据对照，使用 reader23.py |
| Capability v2.4 | [创作](v2.4/author/) | [评测](v2.4/evaluation/) | 标准机制扩充前的对照，使用 reader24.py |
| Capability v2.5 | [创作](v2.5/author/) | [评测](v2.5/evaluation/) | 扩充定义后的无新增反例对照，使用 reader25.py |
| Capability v2.6 | [创作](v2.6/author/) | [评测](v2.6/evaluation/) | 工作台候选，使用 reader25.py，反例另用 contrast.py |
| Capability v2.7 | [创作](v2.7/author/) | [评测](v2.7/evaluation/) | [中文检索候选](../capabilities/v27/README.md)，读取器仍为 reader25.py，需显式选择新快照和回执 |
| Capability v2.8 | [创作](v2.8/author/) | [评测](v2.8/evaluation/) | [关系及组合检索](../capabilities/v28/README.md)。候选版本，保留 reader25.py 和 v2 协议，按回执显式选用 |
| Capability v2.9 | [创作](v2.9/author/) | [评测](v2.9/evaluation/) | [检索上下文](../capabilities/v29/README.md)。Local 01 已使用创作包，保留 reader25.py 和 v2 协议，按回执显式选用 |
| Capability v2.10 | [创作](v2.10/author/) | [评测](v2.10/evaluation/) | [历史偏差与构造对照](../capabilities/v210/README.md)。仅显式选用，协议与运行入口不变 |
| Capability v2.11 | [创作](v2.11/author/) | [评测](v2.11/evaluation/) | [自然语言机制召回](../capabilities/v211/README.md)。离线候选，显式选用 |
| Capability v2.12 | [创作](v2.12/author/) | [评测](v2.12/evaluation/) | [图谱事件检索](../capabilities/v212/README.md)。离线候选，显式选用 |
| Capability v2.13 | [创作](v2.13/author/) | [评测](v2.13/evaluation/) | [文档结构与局部语义](../capabilities/v213/README.md)。离线候选，显式选用 |
| Capability v2.14 | [创作](v2.14/author/) | [评测](v2.14/evaluation/) | [中文定义与关系](../capabilities/v214/README.md)。离线候选，显式选用 |

## 校验

在仓库根目录使用 Python 3.11 或更高版本。第一条验证全部 36 个包，后三条展示只验证单个版本或模式的方法。校验会从[受信任的清单](manifest.json)核对回执、归档、快照、模式和视图，随后在临时目录执行查询、原件重开和隔离检查。

```powershell
python -B kb/releases/verify.py all both
python -B kb/releases/verify.py gdd-v1 evaluation
python -B kb/releases/verify.py v2.0/full both
python -B kb/releases/verify.py v2.5 both
```

## Local 01 读取约定

- 工作台只用 author。历史回放固定原实验指定的版本，禁止自动升级或从另一模式回退。检索进程只提供本次核准的包和回执，不要把整个发布目录、源码仓库、历史缓存或评分材料挂给评测进程。
- GDD v1 两个包使用同一快照号。A2Z100 回执在 [gdd-v1/evaluation/receipt.json](gdd-v1/evaluation/receipt.json)，其 ZIP 摘要以 `dd54886e` 开头。早期 kb/gdd/frozen/evaluation.receipt.json 对应不同的过滤规则，不能与此包组合。
- v2.5 和 v2.6 的同模式定义快照相同，归档、回执和反例可用性不同。按版本、模式、快照、过滤摘要、ZIP 摘要区分缓存。请使用受信任提交里的固定摘要，不能从待校验归档反取信任锚。
- [GDD v1 协议](../gdd/README.md)、[v2.4 检索](../capabilities/v24/README.md)、[v2.5 定义](../capabilities/v25/README.md)、[v2.6 读取示例](../capabilities/v26/README.md) 保留了各自的历史实验说明。旧实验记录中的 logs 路径仅用于追溯当时的证据。运行时使用本页目录。

## 维护与清理

- v2.7 可直接从已发布的 v2.6 双包离线复建和对照，见[候选复测说明](../capabilities/v27/README.md)。旧版本复建链保持原有终点。

- 正式包和回执只读。v2.0 在版本与模式之间多一级批次。历史版本按固定版本重开，不进入默认工作台。v2.6 验证脚本直接就地读取，不再提供向旧目录安装的选项。
- 从仓库根执行 `python -B kb/capabilities/rebuild.py`，可从已发布的 v2.0 完整包及[整源排除策略](v2.0/policy.json)依次复建并对照 v2.1 至 v2.6。追加 `--through v2.4` 可在指定版本停下。各版会先生成随后验证所需的覆盖清单和回放结果，逐个比对当版发布 ZIP 和回执的字节摘要。直接运行某版维护命令前先完成前序步骤。
- `artifacts/kb/` 不入 Git，存放本机复建产物、模板打包及只读导出。下属 `gdd-v1/` 还存放维护端原始输入、核验库和独立评分材料，按[维护说明](../gdd/README.md#维护端复建)单独保管，不能整目录分发。只验证发布版本无需这些资料。
- `logs/` 仅保留审计、测试记录和临时验证现场。只读知识库从仓内台账、原件、附件和快照导出，清理日志无需恢复旧导出 ZIP。

## 资料范围

每个 ZIP 保留其原有 LICENSE 文件和来源信息。五源归属与加工说明见 [v2.6 来源与许可](v2.6/README.md#来源与许可)。评测包排除 A2Z 整源及其派生内容。原始下载缓存、评分包、逐题答案和预检产物不随本次发布。
