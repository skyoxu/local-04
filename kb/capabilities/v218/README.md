# v2.18 同语种单行玩法检索

[评测结果](REVIEW.md) · [9.15 工单](../../../_bmad-output/initiative-local-04/tickets/epic-capability-graph/tickets/story-gameplay-query-context.md) · [上一版](../v217/README.md)

这是维护端显式实验。v2.14 正式目录、分发包、定义 ID、默认读取器和跨仓契约保持原状。检索入口只需要本机既有 E5 和发行包。批量评测另需本机原稿。没有新语料、翻译查询、联网回退或运行时日志依赖。

## 用法

在仓库根目录执行以下 PowerShell 命令。每轮使用新的输出目录。

```powershell
$env:PYTHONPATH = (Resolve-Path 'artifacts/kb/e5-local213/deps').Path
$env:HF_HUB_OFFLINE = '1'
$env:TOKENIZERS_PARALLELISM = 'false'
python -B -X utf8 kb/capabilities/v218/context218.py author zh artifacts/kb/e5-local213 "若体力耗尽，玩家停止奔跑并恢复能量" --arm local
python -B -X utf8 kb/capabilities/v218/context218.py evaluation en artifacts/kb/e5-local213 "After a dodge, players recover energy" --arm facets
$run = Join-Path 'logs/kb/capability-v2.18' ([guid]::NewGuid().ToString())
python -B -X utf8 kb/capabilities/v218/trial218.py $run artifacts/kb/e5-local213
if ($LASTEXITCODE -eq 0) { python -B -X utf8 kb/capabilities/v218/score218.py $run }
```

| 分支 | 累计变化 |
|---|---|
| baseline | v2.17 原句保护融合。语义与词法各取至多 30 项 |
| gate | 输入校验通过后，判断标题、文档字段和技术说明。拒绝时 reason 有值，routes 和候选为空 |
| facets | 结合条件连接词、动作与效果谓词，最多补四条原文片段，保留次生效果 |
| local | 为并列分句、箭头和表格等再保留至多四条局部片段。仅按原文切片，无跨行补写 |

- 单行最多 8192 个字符。中文索引接受含汉字的中文句，英文索引不接受汉字。中文句中的纯英文片段跳过，缩写仍可留在原句中。该检查不具备任意语种识别能力。否定、例外和不确定边界尽量整句保留。分类是启发式判断，候选需人工复核。
- 每条 route 的 start、end 是 Python 字符位置，零起点、左闭右开。批量查询另有 offset。取原文件第 line 或 control 行的 [offset + start, offset + end) 即为实际输入。仅固定甲按旧协议裁掉行首尾空白。标签不传给检索器。
- 每片段只尝试其前三名中第一条可用的非原句前十候选。最多四个提升名额，其中至多两条进前十。首位固定原句向量第一。原句向量前五和词法前三留在前十，原句向量前 21 和词法前五留在前 30。保护项优先。无有效提升时沿用旧顺序。返回的相似分只对应各自语义通路。
- 每组每语种用新进程。单进程默认最多 1200 秒，可用 --timeout 指定秒数。八组回执验证后原子发布 complete.json，运行后绑定退出码、参数、模型、实现与结果摘要。重放校验原文、历史基线、分支跨度、词法、融合、引用和计时。完整计算语义分值还需独立重新编码。工作目录和 Python 解释器须与测量时一致。若失败，保留原目录并换新位置。
- 同语种正文来自固定目录的对应标题与摘要。定义 ID 和精确引用共用，固定 72 稿复用 [v2.17 清单](../v217/originals.json)。[新组清单](blind.json) 仅记录摘要、行位置与标注，另锁定[对照分类](controls.json)。固定甲、乙、丙和新增组分别对应 prior、native、new、blind。禁止将任一历史组再次标作独立盲测。
