# Local 04 离线发布包

数据随仓库版本保存。检索和复测从 Local 04 根目录下的 `kb/releases/<版本>/<模式>/` 直接读取 `bundle.zip` 和 `receipt.json`。清理日志不影响已发布的数据。克隆后无需还原构建缓存或下载源库。

| 版本 | author 创作包 | evaluation 隔离包 | 用途 |
|---|---|---|---|
| GDD v1 | [五源](gdd-v1/author/) | [A2Z100 整源隔离](gdd-v1/evaluation/) | Local 01 的独立 GDD v1 入口，使用 read_view.py |
| Capability v2.4 | [创作](v2.4/author/) | [评测](v2.4/evaluation/) | 标准机制扩充前的对照，使用 reader24.py |
| Capability v2.5 | [创作](v2.5/author/) | [评测](v2.5/evaluation/) | 扩充定义后的无新增反例对照，使用 reader25.py |
| Capability v2.6 | [创作](v2.6/author/) | [评测](v2.6/evaluation/) | 工作台候选，使用 reader25.py，反例另用 contrast.py |

## 校验

在仓库根目录使用 Python 3.11 或更高版本。第一条验证全部八个包，后两条展示只验证单个版本或模式的方法。校验会从[受信任的清单](manifest.json)核对回执、归档、快照、模式和视图，随后在临时目录执行查询、原件重开和隔离检查。

```powershell
python -B kb/releases/verify.py all both
python -B kb/releases/verify.py gdd-v1 evaluation
python -B kb/releases/verify.py v2.5 both
```

## Local 01 读取约定

- 工作台只用 author。历史回放固定原实验指定的版本，禁止自动升级或从另一模式回退。检索进程只提供本次核准的包和回执，不要把整个发布目录、源码仓库、历史缓存或评分材料挂给评测进程。
- GDD v1 两个包使用同一快照号。A2Z100 回执在 [gdd-v1/evaluation/receipt.json](gdd-v1/evaluation/receipt.json)，其 ZIP 摘要以 `dd54886e` 开头。早期 kb/gdd/frozen/evaluation.receipt.json 对应不同的过滤规则，不能与此包组合。
- v2.5 和 v2.6 的同模式定义快照相同，归档、回执和反例可用性不同。按版本、模式、快照、过滤摘要、ZIP 摘要区分缓存。请使用受信任提交里的固定摘要，不能从待校验归档反取信任锚。
- [GDD v1 协议](../gdd/README.md)、[v2.4 检索](../capabilities/v24/README.md)、[v2.5 定义](../capabilities/v25/README.md)、[v2.6 读取示例](../capabilities/v26/README.md) 保留了各自的历史实验说明。历史文档中的 logs 路径只适用于维护机重建、日志与审计。运行时使用本页目录。

## 资料范围

每个 ZIP 保留其原有 LICENSE 文件和来源信息。五源归属与加工说明见 [v2.6 来源与许可](v2.6/README.md#来源与许可)。评测包排除 A2Z 整源及其派生内容。原始下载缓存、评分包、逐题答案和预检产物不随本次发布。
