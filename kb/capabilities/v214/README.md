# v2.14 中文机制定义

沿用 [v2.13](../v213/README.md) 的图和读取行为，对应 E09 工单 12、[ADR-0040](../../../docs/adr/ADR-0040-capability-views.md) 与 [ADR-0045](../../../docs/adr/ADR-0045-definition-contrast.md)。[同语种复测与限制](REVIEW.md)单独记录。候选包不切换 Local 01 默认入口，H1 允许零引用，H2 关闭。

| 模式 | 固定快照 | L2 定义 | 中文别名数 | 中文词目数 | 直接支持 L1 的边 | 定义间的有向边 |
|---|---|---:|---:|---:|---:|---:|
| [创作](../../releases/v2.14/author/) | `kbc-ca262d823e2a2267c68102b8` | 515 | 643 | 1,144 | 503 | 2,015 |
| [隔离](../../releases/v2.14/evaluation/) | `kbc-8455848da2951bf67dfdb435` | 491 | 583 | 1,060 | 485 | 2,015 |

## 按统一 ID 读取

同一条定义只占用一个 ID。通过同一份已验证的 `view.json`，凭版本化引用读取 `nodes[ref]` 的英文原条目及 `definitions_zh[ref]` 的中文信息。沿用老版 `translations` 的正文触发范围。把“护盾”等普通短词当作强证据会导致误召回，新增中文词目只用于精确查阅和同语种离线评测。

在本目录执行下面的 Python 示例。遇到歧义保留所有引用，两种模式各有 13 个词目对应多个引用。先选定模式，全程只用该包的数据。

```python
from build214 import RELEASES, trusted, verified

mode = "author"
_, view = verified(RELEASES / "v2.14" / mode, trusted(mode))
for ref in view["definition_terms_zh"].get("空中突进", []):
    row = view["definitions_zh"][ref]
    print(ref, row["title"], row["summary"], row["aliases"], row["mechanism"])
    print(row["links"])
    for i in row["outgoing"] + row["incoming"]:
        link = view["relations_zh"][i]
        edge = view["edges"][link["edge"]]
        print(edge["from"], edge["kind"], edge["to"], link["description"])
```

“空中突进”可查到 `definition.o:air_dash@0.1.1` 的“空中冲刺”。其 `links` 中有 `motion.dash@0.1.0`（冲刺）。按固定版本重开时，旧引用 `@0.1.0` 仍需 v2.13 原包。新引用不替代旧签认件。回退时一起恢复原模式、快照、回执与过滤指纹。

- [共用定义](shared.psv)和[仅供创作的定义](author.psv)每行依次为原引用、中文标题、别名、摘要和机制说明，以竖线分隔。说明提取摘要中的条件、效果或边界。合并原译名后去重并排除标题自身。原定义 ID、英文和出处不改，补丁版本递增。`previous` 标明父引用，`definition_sha256` 绑定同包节点，整个中文数据由视图和包的摘要保护。
- `links` 只列当前模式实际存在的直接支持关系，值取 L1 的中文建议词。创作包有 76 条无此关系，其中 15 条也没有定义间边，隔离包分别为 69 和 8。空映射或空数组表示没有该类已录关系。可读机制说明，不能据此推测新关系。
- 定义间关系逐条保留原方向、种类和证据。每包包含配合 1,185、前置 556、相关 244、冲突 28、引用 2。按[关系模板](relations.json)展开描述，[OGM 建议](ogm.psv)以原依据文本的 SHA-256 为键，用 531 条说明覆盖 532 条关系，保留条件和建议语气。原始证据仍见对应边。没有把双向关系、同一对定义的不同关系合并。
- [可信锚点](receipts.json)与[发布清单](../../releases/manifest.json)共同固定双模式。创作包增加的 24 条定义不出现在隔离包中。按模式从各自父包独立重建。`timed_challenge` 在隔离模式不含创作专用的 `input.timed_sort`。反例按新引用和节点摘要重绑，未收录仍返回未知。

## 历史审核与复验

回执的 `audit_reference` 标明 `review_sha256` 和 `ledger_sha256` 对应 v2.8 的历史文件。v2.13 一直沿用其定义版本。查阅时，用 `definitions_zh[ref]["previous"]` 在同模式旧 `review.json` 的 `reasons` 中读取理由。按旧引用核对原 `ledger.json`，不能用现版引用直接查旧台账。台账只覆盖涉及的条目。指定两个模式的 v2.8 原始审核目录后，运行 `python -B -X utf8 kb/capabilities/v214/check_boundaries214.py --history <目录>` 可核对历史摘要及新旧引用。创作和隔离的历史审核分别覆盖 515、491 个定义，历史台账引用分别涉及 216、206 个定义。历史文件仅用于核查原审核，不参与本版日常读取或复建。

v2.9 和 v2.10 维护脚本在需要旧版构建输出路径时才计算输入指纹。旧缓存路径的指纹随脚本改变。以前的构建目录仍可显式传给对应的旧版检查命令。旧版登记包保持原样。独立模式测试在全新进程中只提供评测父包和共用输入。

## 维护端复验

在仓库根目录执行。重建输出到本机 `artifacts/kb/`，无需模型、原稿缓存或日志即可重建和读取正式条目。受信任的固定包位于 `kb/releases/`。

```text
python -B -X utf8 kb/capabilities/v214/build214.py
python -B -X utf8 kb/capabilities/v214/check214.py
python -B -X utf8 kb/capabilities/v214/check_boundaries214.py -v
python -B -X utf8 kb/releases/verify.py all both
python -B -X utf8 -m unittest discover -s kb/tool/tests -t kb/tool -v
```
