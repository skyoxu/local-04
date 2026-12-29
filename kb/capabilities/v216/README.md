# 同语种检索对照实验

v2.15 提供 [E5 与 BM25 融合初选](../v215/hybrid215.py)。v2.16 提供 [可选 BGE 重排与查询命令](rerank216.py)。两个版本共用 [v2.14](../v214/README.md) 定义和原有固定包。维护人可以用两者判断候选与时延是否值得交换。生产读取器、发行清单和默认选择保持不变。停用实验命令即可回退。无需迁移知识包。

## 适用范围

- 命令接受一段机制文本，输出参考候选。调用方显式选择 `author` 或 `evaluation` 和语种。程序校验同模式回执、归档和快照。创作包含 515 条定义，排除 A2Z 的评测包含 491 条。目录版本、快照、模式、原 ID 和按最终顺序排列的固定版本引用一同返回。
- 固定输入使用中文 GDD 与中文数据、英文 GDD 与英文数据。索引只拼接同语种标题和摘要。中文原稿可含英文术语。程序用汉字有无检查分组，无法仅凭文字识别所有语种。英文检索要求至少有一个英文或数字词项。空白、语种不符、超过 8192 字符、E5 或 BGE 超过 512 词元均失败，不截断后继续。
- E5 对全部定义打分，按余弦相似度稳定取前 30。BM25 使用英文小写字母数字词、中文连续汉字的单字和相邻双字，查询词项去重，参数 k1 为 1.2，b 为 0.75。只取实际匹配的前 30。两个有序表按 1/(60+名次) 求和，保留 30 个 ID。同分先保留稠密检索次序，再按词项次序。零词项命中时不投票。
- BGE 只读取初选中的 30 个文本。按实际词元长度分批，每批最多 6 对，得分还原到原初选位置。按原始 logit 降序排列，同分保持初选顺序。`similarities` 对应 `dense`，`logits` 对应 `pre`，`refs` 对应 `final`，`picks` 是最终前十。分数仅在各自方法内排序，不用作采纳置信度。
- 工具未提供拒答、整稿切分、自动改稿、工作台接入或签认能力。没有用样本编号、金标或来源选择检索规则。未增加知识来源，未改 H2、原子模块和界面语言。

## 本机复现

使用 Python 3.12，NumPy 2.2.6、ONNX Runtime 1.22.1 和 tokenizers 0.21.4。仅 CPU，每个模型的算子内线程数为 3。两模型目录各放置指定修订的 `tokenizer.json` 及 `onnx/model.onnx`，后者在本机按文件名放成 `model.onnx`。E5 取自 [intfloat/multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small/tree/614241f622f53c4eeff9890bdc4f31cfecc418b3)，版本和摘要见 [本地清单](../v215/model.json)。重排取自 [BAAI/bge-reranker-base](https://huggingface.co/BAAI/bge-reranker-base/tree/2cfc18c9415c912f9d8155881c133215df768a70)，版本和摘要在 [加载程序](rerank216.py) 中。模型、推理依赖、原稿和逐行结果只留本机。

在仓库根目录执行以下 PowerShell 命令。实验依赖仅在当前进程设置。单次查询无需原稿或历史评测结果。

```powershell
$e5 = 'artifacts/kb/e5-local213'
$bge = 'artifacts/kb/bge-local216'
$env:PYTHONPATH = "$e5/deps"
$env:HF_HUB_OFFLINE = '1'
$env:TOKENIZERS_PARALLELISM = 'false'
$src = 'kb/capabilities/v216'
python -B -X utf8 "$src/rerank216.py" hybrid-bge zh $e5 evaluation '选择一件物品' --bge $bge
python -B -X utf8 "$src/rerank216.py" hybrid en $e5 author 'Choose an item'
```

[单组运行器](benchmark216.py) 使用与 [v2.14 实验](../v214/REVIEW.md) 相同的本地输入和历史结果。[汇总程序](compare216.py) 复核输入身份、运行环境、候选与分值后重新计分。保留原始进程退出记录。中断或失败后换新目录运行，不覆盖原件。缺少本机冻结样本时只能进行单次检索和无模型测试。

```powershell
$evidence = 'logs/kb/capability-v2.13'
$baseline = 'logs/kb/capability-v2.14/delivery/paired.json'
$dest = "logs/kb/capability-v2.16/replay-$(Get-Date -Format yyyyMMddHHmmss)"
New-Item -ItemType Directory -Path $dest -ErrorAction Stop
function Invoke-RecordedPython([string]$label, [string[]]$parameters) {
    python -B -X utf8 @parameters *> "$dest/$label.txt"
    $status = $LASTEXITCODE
    @($parameters, $status) | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 "$dest/$label.exit"
    if ($status -ne 0) { throw "$label failed ($status)" }
}
foreach ($step in 'repeat','measure') {
    Invoke-RecordedPython $step @("$src/trial216.py", $step, $dest, $e5, $bge, $evidence, $baseline)
}
Invoke-RecordedPython 'score' @("$src/compare216.py", $dest, $evidence, $baseline, "$dest/results.json")
Invoke-RecordedPython 'audit' @("$src/check216.py", $dest, $evidence, $baseline, "$dest/results.json", "$dest/fusion.json")
Invoke-RecordedPython 'regression' @('-m','unittest','discover','-s','kb/tool/tests','-t','kb/tool','-v')
Invoke-RecordedPython 'verify' @('kb/releases/verify.py','all','both')
```

[批量入口](trial216.py) 通过子进程记录命令、进程实例、原生退出码和结果摘要。独立复跑两组重排方案的中英文共四次，再单独测量八组。复跑不纳入性能统计。汇总要求 E5 各组前 30 分值一致，v2.14 留存的首分误差不超过百万分之一、前十 ID 顺序一致。两次 BGE 的全部原始分数及对应顺序须完全一致。[独立验收](check216.py) 将实测与复跑的运行条件、原始回执摘要和汇总结果逐个对照，按词频复算 BM25，按两路原始名次重建 RRF 得分并输出 fusion.json。只采用全部步骤成功的结果。运行期间保持结果目录静止。记录用于本机核对，无法证明机器负载一致。保持本地模型目录静止，避免推理期间同步或替换文件。
