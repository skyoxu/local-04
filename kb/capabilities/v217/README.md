# v2.17 同语种检索实验

[实施工单](../../../_bmad-output/initiative-local-04/tickets/epic-capability-graph/tickets/story-protected-fusion.md) · [实测记录](REVIEW.md) · [原有基线](../v216/README.md)

维护端通过显式命令装载固定的 v2.14 快照和本地 E5。实验脚本依赖同一工作树里的 v2.14 至 v2.16 工具。正式读取器和现有发布流程不调用本目录。停用实验时回到原有入口即可。

## 四个对照组

| 参数 | 行为 |
|---|---|
| dense | 仅 E5 向量，沿用 v2.14 标题与摘要视图 |
| hybrid | v2.15 双路前 30，BM25 只取正分，RRF 常数 60 |
| leader | 在相同融合顺序上将 E5 首条置顶 |
| protected | 首位保护加两级名额限制，为本实验命令的默认选项 |

每路最多提供 30 个不同定义。同分沿用 E5 在先、各路原名次在先的顺序。保护模式先保留语义首位，再在完整并集上选出前 30，至少包含 E5 的前 25 和 BM25 的前 5。接着从这 30 条中选出前十，至少包含 E5 的前 5 和 BM25 的前 3。两级都用已有交集同时满足两路要求，按融合顺序补齐剩余名额，词法不足时只取实有结果。前十选定后其余 20 项保持相对顺序。词法无证据时保持纯语义顺序。没有重排模型、按样本定制的词条或采纳逻辑。

## 本机验证

从仓库根目录运行。Python 3.12 使用已校验的本地 E5、ONNX Runtime 1.22.1、tokenizers 0.21.4 和 NumPy 2.2.6。保持源文件、模型与输入稳定。输出目录每轮使用新路径。以下变量只影响命令所在进程。

```powershell
$env:PYTHONPATH = (Resolve-Path 'artifacts/kb/e5-local213/deps').Path
$env:TOKENIZERS_PARALLELISM = 'false'
$env:HF_HUB_OFFLINE = '1'
python -B -X utf8 kb/capabilities/v217/protected217.py author en artifacts/kb/e5-local213 "Use a shield to block an attack"
python -B -X utf8 kb/capabilities/v217/protected217.py evaluation zh artifacts/kb/e5-local213 "受到攻击时用盾牌格挡"
python -B -X utf8 -m unittest discover -s kb/tool/tests -t kb/tool -p test_protected_fusion.py -v
$run = Join-Path 'logs/kb/capability-v2.17' ([guid]::NewGuid().ToString())
python -B -X utf8 kb/capabilities/v217/trial217.py $run artifacts/kb/e5-local213
if ($LASTEXITCODE -eq 0) { python -B -X utf8 kb/capabilities/v217/score217.py $run }
```

单次检索不需要评测集。批量复测需要本机原稿缓存和原有模型，不下载数据。originals.json 保存内容摘要、相对位置、行号、同语种标记与计分标签，不含原稿正文。计分读取 3 批各 24 份原稿，每份一条机制和一条对照。首批按原有协议去掉行首尾空白，其余两批保留行内及行首尾原始字符。全程保留既有 ID，目标不进入排序函数。

每组每语种用独立进程，顺序启动。工作进程正常退出后记录回执，八组全部成功后才生成完整清单。缺档、错版、输入变化或回执失配应中止该轮，保留失败证据并另用新目录。摘要用于本机一致性校验，不能为不受信任的第三方测量背书。评分环境与测量环境须一致。比较质量时还需复查原始排序和负控，不能把首位保留等同于首位正确。
