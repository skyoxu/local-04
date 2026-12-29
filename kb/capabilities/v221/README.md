# v2.21 整稿检索对照

[实测与判断](REVIEW.md) · [验收条件](../../../_bmad-output/initiative-local-04/tickets/epic-capability-graph/tickets/story-manuscript-ranking.md) · [v2.20 基线](../v220/README.md)

这套维护工具用完整文件检查三个问题。哪些原行会进入检索，整稿前十是否保留该行的证据，增加词法候选名额是否补回池外目标。工具只在本机读取固定知识包和原稿，生产默认和 H2 均不受影响。停止运行实验脚本即可回退。

## 固定组件

- [Microsoft UniLM E5](https://github.com/microsoft/unilm/blob/master/e5/README.md) 提供向量模型系列。实测使用 [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small/tree/614241f622f53c4eeff9890bdc4f31cfecc418b3) 固定 ONNX 权重和分词器，见[模型校验值](../v215/model.json)。执行前准备好 [v2.13 的本机依赖](../v213/REVIEW.md)。不联网更新或下载模型。
- 仓内 [BM25 和倒数排名融合](../v215/hybrid215.py)、[前列保护](../v217/protected217.py)、[按需分句和组合重排](../v219/budget219.py) 提供基础排序。组合重排只用现成名次。[BGE 重排](../v216/README.md) 保留为先前的独立实验，本轮不加载。
- 同一语种只匹配同语种的标题和摘要，共用定义 ID。沿用受信的 [v2.14 两套包](../v214/README.md)。生产读取器的 D 档查询只验接口，不计入同语种排序。正式知识库、默认配置与签认流程不变。

## 完整文件入口

从仓根运行 Python 3.12。用实际本地文件替换示例稿。每次调用指定一种模式和一种语言，多个文件按输入顺序逐行输出 JSON。输入遵守 v2.20 的 UTF-8、最多 2,000,000 字节和保留原换行约束。

```powershell
$model = 'artifacts/kb/e5-local213'
$env:PYTHONPATH = (Resolve-Path "$model/deps").Path
$env:HF_HUB_OFFLINE = '1'
$env:TOKENIZERS_PARALLELISM = 'false'
$src = 'kb/capabilities/v221'
python -B -X utf8 "$src/manuscript221.py" author zh $model "D:/drafts/中文稿.md"
python -B -X utf8 "$src/manuscript221.py" evaluation en $model "D:/drafts/english.md"
```

每个策略分别展示按需分句 `selective` 和在同一候选池内重排的 `adaptive`。每个组合最多 24 行，每行含原句在内最多三次查询，每行至多 420 个码点。为对照而运行的进程只检索两套选行的并集，并集的实际行数和调用次数可以超过单组上限。外层 `calls` 表示实际查询次数，各组内的 `calls` 表示单独执行该组所需次数。均不含定义索引建库和读取器验包。

| 组名 | 如何选行 | 如何排整稿 | 候选池 |
|---|---|---|---|
| line | v2.20 原行分区 | v2.20 聚合 | 原 30 项 |
| line_evidence | 原行分区 | 加强单行证据 | 原 30 项 |
| chapter | 章节轮取 | v2.20 聚合 | 原 30 项 |
| evidence | 章节轮取 | 加强单行证据 | 原 30 项 |
| quota | 章节轮取 | 加强单行证据 | 调整 30 项中的名额 |

1. [章节轮取](ranking221.py) 继承原有结构过滤和语种检查。按井号、HTML 标题及独占整行的中文方括号标题切分，保留带正文的标签行。对于旧策略判为标题的标签行，先核对正文的语种、技术语境和动作或数值信号。通过后以带标签的原文整行检索一次。先屏蔽行内代码，再检查外部动作及对象或数值参数。仅扩展有原文信号的行。每章先取一条高分行，再取第二条，直至用完名额。字面重复只留第一处。保留规则表格内容，识别紧邻分隔行的表头。原文查询不拼行、不翻译、不截取前缀。标题和语言判别只是启发式，无法覆盖所有排版及语种。
2. 新排序把原句的向量和 BM25 两路前五共同命中的定义加权 1.5 倍，其余权重为 1。用权重除以 3 加行内名次。每个定义取最多三条不同原文，依次按 1、0.2、0.1 加总。相同分数保持首次进入顺序。得分只用于排序。证据行指向候选的检索来源，仍须人工判断是否贴合玩法。
3. 配额组保留组合重排前的原池前十、原句向量前十五和词法前十的并集，剩余位置按原池顺序补齐。按需组保留原前十，组合重排组在新池中重新排序。两者均不追加模型调用。
4. [整稿输出](manuscript221.py) 的 `records` 以原行号为键，路由范围相对该行去除首尾空白后的原文。`passages` 使用去除 BOM 的全文码点位置，起点包含、终点不含。`top[].lines` 是参与该项得分的原行号。`refs` 与候选按位对应。`bindings` 提供所有路由候选的 ID 到版本引用映射，包含配额组新进入的定义。没有证据时返回 `unresolved`。任一文件失败，全批输出无效。

## 维护端复验

完整评测另需 v2.19 本地原件缓存。单独使用整稿入口无需缓存评测集或历史日志。指定未使用的输出目录，每步退出码为零后再继续。

```powershell
$dest = "logs/kb/capability-v2.21/run-$(Get-Date -Format yyyyMMdd-HHmmss)"
New-Item -ItemType Directory -Path $dest -ErrorAction Stop
python -B -X utf8 "$src/assess221.py" "$dest/docs" $model
python -B -X utf8 "$src/contrast221.py" "$dest/controls" $model
python -B -X utf8 "$src/compare221.py" "$dest/docs" "$dest/controls" $model "$dest/comparison.json"
python -B -X utf8 -m unittest discover -s kb/tool/tests -t kb/tool -p test_manuscript_ranking.py -v
```

[评测](assess221.py) 从完整原稿启动子进程，核对原稿摘要、快照、语种、选中位置、路由、重排、证据及预算。在临时目录运行已验包的读取器，重开五组前十的去重引用及原件，按非空稿件抽取一行实际查询。[原句和反例](contrast221.py) 只把纯查询字符串列表交给[检索进程](worker221.py)，不传标注。计分进程核对每条查询摘要，保留候选进出项、版本映射及原排名。每种语言先按稿件顺序交替记录原句和反例，最后按固定配对顺序记录 32 个困难对照。

[比较程序](compare221.py) 自动执行两套检查。对未进原池的直接目标，另查两种选行方案中距离原行一至三行的现成证据，按原行号记录距离与名次。相邻行不替代原行，不作为得分。回放时需同一解释器、同一路径、同一版本。检查会重算词法和名次，验证记录的向量次序、分值和同一模式和语种下原句与整稿两次独立推理中相同文本的一致性，重跑真实读取器并核对回执。重新推理须在新目录重跑前两条评测命令。证据用于本机复核，不能防御同时改写程序、原始结果和全部摘要的行为。不可把旧轮次文件拼入新轮次。
