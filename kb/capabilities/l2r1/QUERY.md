# Local 04 · R5 双语机制检索

[English](QUERY.en.md) · [查询程序](query.py) · [18 个固定入口](../../releases/l2-query-v1.json) · [ADR-0070](../../../docs/adr/ADR-0070-r5-retrieval.md) · [ADR-0071](../../../docs/adr/ADR-0071-r5-fragment-evidence.md)

创作查询使用 `v2.14/author`。对应旧基线时可以选择 `v2.10/author` 的 R5 修订。v2.6 至 v2.14 都能用同一入口。每个版本有单独的创作与隔离身份。隔离模式不含 A2Z。检索只产生候选，不能代替 GDD 原文或 H1 签认。Local 01 当前默认入口保持原样。

## 查询示例

在 Local 04 根目录运行，使用 Python 3.12 和标准库。以下命令均只读。批量调用见下一节。

```powershell
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.14 --mode author --identity
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.14 --mode author --query "角色在空中还能再跳一次"
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.14 --mode author --query "Jump again while airborne." --channel definition
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.14 --mode author --query "取得第二线圈后可二段跳，接触地面或墙面重置次数。" --channel map --scope afterglow
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.14 --mode author --open definition.o:double_jump@0.1.1 --examples
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.14 --mode author --relations definition.g:boss-gated-progression@0.1.1 --kind prerequisites --direction in
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.10 --mode author --relations map.007-agent-under-fire/decoupled-aim-control@0.1.0 --kind depends_on --direction out
```

## 固定身份与批量读取

从已确认的[查询清单](../../releases/l2-query-v1.json)中选取一项，将 `reader_id` 固定在调用方。它绑定协议、读取程序、双语词表、基线版本、模式、原快照、过滤条件、回执与 R5 图。相同的定义 ID 可能出现在不同修订中，保存或重开时需同时使用完整修订身份。诊断命令 `--identity` 仅显示当前安装，不能代替调用方已经信任的身份。

向 `query.py --version v2.14 --mode author --request -` 的标准输入写入一份 UTF-8 JSON。Python 示例如下。实际部署时使用调用方保存的清单副本。一次进程只装载一个版本和模式。

```python
import json
from pathlib import Path
import subprocess
import sys

pins = json.loads(Path("kb/releases/l2-query-v1.json").read_text(encoding="utf-8"))
pin = pins["v2.14/author"]
request = dict(schema="local04.l2-query.request.v1", reader_id=pin["reader_id"], items=[
    dict(id="name", command="query", channel="definition", text="二段跳"),
    dict(id="case", command="query", channel="map", scope="afterglow",
         text="Second Coil unlocks a second jump that resets on ground or wall contact."),
    dict(id="rule", command="open", ref="definition.o:double_jump@0.1.1"),
    dict(id="links", command="relations", ref="definition.g:boss-gated-progression@0.1.1",
         direction="in", kind="prerequisites"),
])
cmd = [sys.executable, "-B", "-X", "utf8", "kb/capabilities/l2r1/query.py",
       "--version", pin["version"], "--mode", pin["mode"], "--request", "-"]
proc = subprocess.run(cmd, input=json.dumps(request, ensure_ascii=False).encode("utf-8"),
                      capture_output=True, check=False)
result = json.loads(proc.stdout.decode("utf-8"))
if proc.returncode or result.get("identity") != pin:
    raise RuntimeError(result["status"])
for item in result["items"]:
    print(item["id"], item["status"])
```

[请求结构](query.request.v1.schema.json)和[结果结构](query.result.v1.schema.json)约定如下。

- 请求最多 1 MiB，含 1 至 32 个唯一 `id`，按原序返回。文本长度为 1 至 1,024 字符。每项宜为一条完整规则或一段相连证据，保留原稿和定位。不要将模型生成的名称冒充原文。
- `query` 接受 `text`、可选 `channel`、`scope`、`limit`、`offset`、`map_limit`、`map_offset` 和布尔值 `examples`。默认每页 5 个定义，每个定义最多 3 个实例。两项页长各为 1 至 50。每批的两项页长乘积合计不超过 2,500。
- `open` 接受完整版本化 `ref`，可按需打开 L1 或 L2。启用 `examples` 时只从核验过的同版本同模式 ZIP 读取双语构造反例，无例时显示 `unknown`。原定义和实例的 `capabilities` 只列直接关联，`support_evidence` 保留原边。
- `relations` 接受 L2 的 `ref`、可选 `kind`、`direction`、`limit`、`offset`。默认 10 条，方向取 `in`、`out` 或默认 `both`。类型取 `depends_on`、`prerequisites`、`synergies`、`conflicts`、`related`。向定义查询定义间关系，向实例查询具体场景依赖。每次一跳，保留原边的起终点、方向、来源、位置及已有质量标记。零条关系不代表不存在项目依赖。
- `next_offset` 和每个定义的 `next_map_offset` 为下一页起点，空值表示结束。翻页保持身份、查询、范围和页长一致。命令行参数用连字符，如 `--map-limit`。
- 成功的批次退出码为 0。查询项的 `hit`、`multiple` 和 `zero_hit` 以分页前的候选数为准。重开或关系查询可返回 `ref_missing`。无匹配、缺少引用和目录错误必须分开处理。
- 请求错误、身份不符、快照缺失、内容损坏分别返回 `invalid_request`、`reader_mismatch`、`snapshot_missing`、`snapshot_corrupt`，退出码为 2，不返回部分项目，不切换版本。`--identity` 与 `--request -` 遇到 `concepts.psv` 缺失或格式损坏时，分别按 `snapshot_missing` 或 `snapshot_corrupt` 处理。

## 如何解读候选

| 观察 | 含义 |
|---|---|
| `paths` 含 `definition` | 定义的标题、别名、正文或行为特征命中。独立定义可以没有实例或 L1。 |
| `paths` 含 `map` | 实例正文或已核对的实例行为命中，经原关联回到定义。相同标题不参与实例召回。 |
| `body_match=false` | 通过定义关联展示的场景，未命中实例正文。 |
| `same_fragment_match=true` | 定义和不同正文的 Curated 实例在同一输入片段都有匹配。只用于排序，不能证明语义等价。 |
| `comparison` | `related` 表示相关，`insufficient` 表示依据不足。只有核对过的具体效果或分支才能给出 `equivalent` 或 `different_effect`。例如背包容量无法决定溢出物品去向。 |
| `input_span` | 输入字符串中从零起算的字符区间，包含起点，不含终点。位置以原始输入的 Unicode 码点计。`signals` 和 `unmatched_roles` 展示命中线索和未匹配要素，供回看原文。 |
| `negated`、`question` | 分别表示该处受否定约束或处于疑问中。清单中的条目可共用前面的否定词，`input_span` 仍定位到命中片段。此类命中不参与联合加分。关联展示的实例可能没有输入片段。 |
| `comparison.fragments` | 同一引用命中多处时按原序列出各片段的判断，包含主证据。顶层只展示其中一条，优先选择依据充分的匹配，再按分数排序。 |
| `provenance`、`pointer` | 来源、修订、原件摘要、许可和可用的行段或 JSON 位置。9,969 条 GDI 实例沿用英文原件，`zh_title_source=definition` 标记借用的中文机制名，未将定义说明当成实例译文。 |

例如查询“禁止空中跳跃。获得羽毛后可以二段跳。”时，二段跳的主证据落在后一句。前一句保留 `negated=true` 和 `insufficient`，后一句为 `related`。这两个片段都应回到原始 GDD 核对。另起一句的疑问不会降低已陈述规则的证据强度。

“禁用疾跑，冲刺和二段跳”中的三项共用“禁用”。“默认禁止二段跳，升级后可以二段跳”包含两条规则，升级后的允许条件单独保留。

炮塔和其他动作分别提到的冷却不会合成炮塔效果。只有核对过的独立或共享冷却陈述才会直接产生 `reviewed` 命中。同一片段内的普通文字匹配仍可能返回 `insufficient`。背包处理分支的 `alternatives` 也带有对应完整句的 `input_span`。

`auto` 默认分别检索两条路径。`definition` 只按定义召回，仍可查看关联实例。`map` 只按实例召回。明确 `scope` 时先限定范围。定义命中时，从范围内的关联实例优先展示 Curated，缺少时回退到 Template。只从实例命中时，在正文匹配的实例中按同样规则选取。另一条没有匹配的 Curated 实例不会阻止查阅匹配的 Template。若项目没有库内同名场景，可将不带范围的定义查询和带范围的实例查询放在同一批。不要因某个场景没有实例便认定知识库没有该机制。

检索结合双语词项、字词重合、词频和行为要素。短词、复合规则、罕见同义词与未明确表达的条件仍需人工核对。可使用模型提取的机制名称补查，同时保留原句的查询结果。旧名称查询、历史图和迁移继续见[修订说明](README.md)。

## 复验

```powershell
python -B -X utf8 -m unittest kb.tool.tests.test_l2_query kb.tool.tests.test_l2_query_protocol kb.tool.tests.test_l2_query_evidence
python -B -X utf8 kb/capabilities/l2r1/verify_query.py --full
```

第二条在每个身份下先核验中文和英文各 7 条规则，再逐一核验全部 18 个身份、定义的双语名称与正文、各实例已有的正文、场景、来源及关系，并对每种不同的中英文实例正文复验无场景反查。命中原文仅证明回查路径完整，不衡量真实设计稿效果。`--print-pins` 只输出当前身份供发布方对照，不会修改清单。发布变更应保留旧版本及其固定身份，禁止在调用端静默换版。[历史读取器和清单](../../releases/l2-query-history/1e0ed949783d0371.zip)的使用方式见[发布说明](../../releases/README.md)。
