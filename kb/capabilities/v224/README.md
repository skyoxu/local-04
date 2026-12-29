# v2.22 至 v2.24 同语种整稿实验

[验收与评测](REVIEW.md) · [工单](../../../_bmad-output/initiative-local-04/tickets/epic-capability-graph/tickets/story-rule-retrieval.md) · [v2.21 基线](../v221/README.md)

维护者可以从完整 UTF-8 文件取得可追溯的原文证据、未选原因和候选对照。所有方案共享固定目录和检索上限。命令不会写游戏项目，也不会自动采用建议、开放 H2、切换工作台或更换知识包。停止调用实验脚本即可回退。未引入 i18n。

## 方法和来源

借用下列实现的设计思路。运行时不导入这些仓库，不需要访问网络。

| 步骤 | 参考实现 | 本仓取舍 |
|---|---|---|
| v2.22 原文登记 | [newrouge 原件台账](https://github.com/skyoxu/newrouge/blob/47c8e1f02a3fd68af97fe2d218c066e7bcb79d11/scripts/python/build_source_ledger.py)、[Docling 分块](https://github.com/docling-project/docling-core/blob/c652f3597282e03a82684064e890e57030d4b36a/docling_core/transforms/chunker/hybrid_chunker.py)、[LlamaIndex 句窗](https://github.com/run-llama/llama_index/blob/84453fa82764fb8053e4ab9e32d68be486f1230d/llama-index-core/llama_index/core/node_parser/text/sentence_window.py) | [逐行处理](../v222/blocks222.py) 保留原始行、标题、表头、列表及配置结构。只有明确同主体、同对象且无否定或边界的续述可回指上一行。检索始终使用单条原文。 |
| v2.22 选段 | [LangChain 最大边际相关性](https://github.com/langchain-ai/langchain/blob/a561b67a812d4c5d4fb6fc2a108e7da8d6a1c68e/libs/core/langchain_core/vectorstores/utils.py) | 相关性取自可见规则线索，扣除与已选行的最大词项二元组重叠，优先保留尚未覆盖的章节。这里只做廉价预选，避免先给全文逐行算向量。 |
| v2.23 复核及补选 | [newrouge 知识上下文](https://github.com/skyoxu/newrouge/blob/47c8e1f02a3fd68af97fe2d218c066e7bcb79d11/scripts/python/prepare_knowledge_context.py) | [行为扫描](../v222/atoms222.py) 独立于排序覆盖可分析的长尾行。[补选](../v223/evidence223.py) 在检索前预留最多三行，优先补充未覆盖的动作、结果、对象、范围或触发类型，缺少候选就按原顺序填回。分列两路共同覆盖、只选中和只扫描到的行及原因。 |
| v2.23 证据排序 | [Qdrant 分组](https://github.com/qdrant/qdrant/blob/59dc45d1027ff33546093a6448b28a53d719544b/lib/collection/src/grouping/group_by.rs)、[Elasticsearch DisMax](https://github.com/elastic/elasticsearch/blob/b546f443947e4b731d7c11bce6a58f931f5c32f9/server/src/main/java/org/elasticsearch/index/query/DisMaxQueryBuilder.java) | 同定义下按证据来源去重，保留一条最强依据和最多两条折扣依据。原文重复、可明确归一的同义复述和同一承接链不反复计票。比较数量保留百分比，续述保留时间限定和继承频率。 |
| v2.24 辨别 | [newrouge 行为绑定](https://github.com/skyoxu/newrouge/blob/47c8e1f02a3fd68af97fe2d218c066e7bcb79d11/scripts/python/_b_route_chapter4_binding_semantics.py)、[FlagEmbedding](https://github.com/FlagOpen/FlagEmbedding/blob/897baa67c0ffddbfccf4e6776ff55310d67809d4/FlagEmbedding/inference/auto_reranker.py)、[Sentence Transformers 困难负例](https://github.com/huggingface/sentence-transformers/blob/906dafe3c2945b638e85566e62e1b669b253862e/sentence_transformers/util/hard_negatives.py) | [行为核对](behavior224.py) 只在可解析的同一分句内比较参数，明确矛盾才降权。沿用既有困难对照和本地模型，真值从不放入候选池，不挖新语料或训练。 |

## 读懂输出

- [命令行](retrieval224.py) 直接读取原稿，限制沿用 v2.20 的两百万字节。文件摘要包括 BOM，位置使用去掉 UTF-8 BOM 后的 Unicode 码点和左闭右开区间。`ledger.raw` 包括行尾，`start/end` 标定去掉首尾空白的原文。`atoms` 的位置相对该段原文。隐藏内容、超长行和语言不符也进入清单，不强行建立语义。每份文件一行 JSON。
- `line` 保留 v2.21 的原分区对照，`diverse` 对应 v2.22，`supplement` 对应 v2.23 的补选。每组各至多 24 行，每行原文和至多两个局部查询，候选池宽 30。为同稿比较，物理查询取三个方案所需行的并集，每组成本另列在 `plans`，并集成本在 `calls`。对照不参与主结果状态。
- 同样的选段各跑四种聚合。`prior` 是 v2.21 的同字面去重，`max` 只看最强一条，`independent` 允许第二、第三条独立依据再贡献 20% 和 10%。`structure` 在独立聚合上对同时有动作或效果与触发、对象或条件的行加 20%，其中表格、参数或列表行再加 10%。`lines` 为实际计票证据，`corroborating` 保留已查的关联复述行，`unqueried` 只列未选的同义位置。主指标只计实际计票行。`refill` 表示预留位分配，`added` 和 `removed` 给出相对选段方案真正增加和退出的行。
- 在补选及结构加权保持不变时，`original` 为 v2.19 组合重排，`rules` 叠加行为调整，`bge` 只用歧义对的模型顺序调整，`combined` 两者都用。共 15 个整稿对照，主结果键为 `supplement/structure/combined`。证据不足的稿件返回 `unresolved`，候选经 `bindings` 固定到所在模式的版本。
- 行为比较保留动作方、受事、对象、谓词、条件、否定和范围。分句必须能解析出动作方和唯一谓词，后置条件中的角色不能充当动作受事。无主语的标题或祈使句不会获得行为加减分，仍可参加原始检索。显式冲突下调四个名次单位，匹配加分最高 2.5。仅当向量前两项差值不超过 0.04 且词法首位不同，或差值不超过 0.01 时才进入歧义候选。每稿取差值最小的至多两行，每行比较第 1–3、8–12 位，最多 16 对。两模型组复用同一批分值，按各区内名次差的 80% 调整。所有常数仅属于离线对照，未修改生产阈值。

## 本机复现

在 Local 04 仓根使用 Python 3.12。沿用 [v2.14 中英目录](../v214/README.md)、[E5 和 BGE 固定版本与依赖](../v216/README.md)，只读本机已核验文件。中稿选 `zh`，英稿选 `en`。同一进程只有一种语言和一个模式。两种包的摘要和定义索引从可信清单读取，禁止缺件回退。

```powershell
$env:PYTHONPATH = (Resolve-Path 'artifacts/kb/e5-local213/deps').Path
$env:HF_HUB_OFFLINE = '1'
$env:TOKENIZERS_PARALLELISM = 'false'
$e5 = 'artifacts/kb/e5-local213'
$bge = 'artifacts/kb/bge-local216'
$tool = 'kb/capabilities/v224'
python -B -X utf8 "$tool/retrieval224.py" author zh $e5 $bge .\design-zh.md
python -B -X utf8 "$tool/retrieval224.py" author en $e5 $bge .\design-en.md
```

示例文件名换成本机原稿。维护评测另需已有 v2.19 与 v2.20 的锁定原件、对照和判分材料。下列两处输出路径每次使用新目录。采集不完整时不能计分，也不覆盖上次回执。命令均应以 0 退出。

```powershell
$trial = 'logs/kb/capability-v2.24/replay-inputs'
$score = 'logs/kb/capability-v2.24/replay-score'
python -B -X utf8 "$tool/measure224.py" $trial $e5 $bge
python -B -X utf8 "$tool/verify224.py" $trial $e5 $bge $score
python -B -X utf8 "$tool/verify224.py" $trial $e5 $bge $score --check
```

[采集](measure224.py) 在开始前绑定检索和计分代码。原句、同稿负控和困难对照通过标准输入传入字符串，整稿只传文件名。按每个子进程 1,800 秒上限记录参数、输入、退出状态和输出摘要。[核验](verify224.py) 重建结构、行选择、词法排序、融合、证据、位置和计分，并将两种模式的候选分别交给实际发行读取器重开，检查负例。`--check` 再运行发行读取器并核对既有回执。它复用已记录的模型数值，独立重算模型需要重新采集。回执用来发现本地错配与未完成运行，未提供外部签名或操作系统权限隔离。

在普通 Python 环境执行专项及知识库全量回归。

```powershell
python -B -X utf8 -m unittest discover -s kb/tool/tests -t kb/tool -p 'test_rule_*.py' -v
python -B -X utf8 -m unittest discover -s kb/tool/tests -t kb/tool -v
```
