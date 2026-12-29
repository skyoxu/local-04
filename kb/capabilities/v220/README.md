# v2.20 整稿诊断与候选池复验

[结果与限制](REVIEW.md) · [9.17 验收条件](../../../_bmad-output/initiative-local-04/tickets/epic-capability-graph/tickets/story-document-diagnostics.md) · [原句候选规则](../v219/README.md)

这组工具供维护者在本机定位检索损失。生产入口、签认、H2 状态、已发布包及历史样本不变。默认回退即停止实验，原有单行 CLI 可继续显式调用 v2.19。不要把新脚本注册成工作台默认。

## 从完整文件开始

在 Local 04 仓根使用 Python 3.12。使用仓内固定的 v2.14 发布包与本机已验证的 E5 依赖，不需要评测清单或日志。输入 UTF-8，可带 BOM，最多 2,000,000 字节。示例的两个输入路径替换为实际原稿。多个文件共享同一语言和模式，每份输出一行 JSON。退出非零时整批无效，已写行仅供排错。

```powershell
$model = 'artifacts/kb/e5-local213'
$env:PYTHONPATH = (Resolve-Path "$model/deps").Path
$env:HF_HUB_OFFLINE = '1'
$env:TOKENIZERS_PARALLELISM = 'false'
$src = 'kb/capabilities/v220'
python -B -X utf8 "$src/whole220.py" author zh $model "D:/drafts/中文稿.md"
python -B -X utf8 "$src/whole220.py" evaluation en $model "D:/drafts/english.md" --arm adaptive
```

1. `whole220.py` 读取整份文件。逐行检查结构和文字，不拼接、不用人工答案挑行。只在当前语言的正式标题和摘要索引检索，不内置翻译。沿用汉字和拉丁字母启发式判别，不能识别所有语种。
2. 按行序将整稿分成 24 个区间。优先从每个有合格行的区间选一行，余量按动作种类、条件和效果补足。单行上限 420 码点，最多 24 行，每行调用原句和零至两段局部上下文。未选原因和数量见 `counts`。忽略 HTML 注释跨越的整行，检测动作时屏蔽 ASCII 代码标识符及路径，保留自然语言里的斜线与引文。表头依紧邻的 Markdown 分隔行识别。中文行中的拉丁词数多于汉字数时记为 `mixed` 并跳过。中英混合的作品名或控制键可能被过滤。整稿扫描不等于对每一行都执行向量推理。索引拒绝超出模型编码上限的输入。
3. `selective` 保留 v2.18 的名次合并，`adaptive` 另加池内重排。每份稿的定义票按原文字面去重，最多取三个不同证据，权重 1、0.5、0.25，分别除以 10 加该行名次。相同得分按首次进入顺序。输出最多 30 个候选。位置按去除 UTF-8 BOM 后、保留原换行的 Unicode 码点计算，零起点半开区间，行号从 1 开始。没有可用依据保持未决，候选由人确认。

## 同语种复验

须有本机原稿缓存。旧标签、每条目标和原件位置沿用 v2.19。单行实验的回执目录需要与首次运行同路径、同解释器。每轮都使用新目录，保留已完成或中断的结果。每条命令成功后再执行下一条。

```powershell
$work = Join-Path 'logs/kb/capability-v2.20' ([guid]::NewGuid().ToString())
python -B -X utf8 kb/capabilities/v219/trial219.py "$work/legacy219" $model
python -B -X utf8 "$src/axes220.py" "$work/legacy219" $model "$work/axes.json"
python -B -X utf8 "$src/native220.py" "$work/manuscripts"
python -B -X utf8 "$src/native220.py" "$work/manuscripts" --check
python -B -X utf8 "$src/document_score220.py" "$work/documents" $model
python -B -X utf8 "$src/document_score220.py" "$work/documents" $model --check
python -B -X utf8 "$src/audit220.py" "$work/manuscripts" "$work/documents" $model "$work/line-audit.json"
python -B -X utf8 "$src/release220.py" "$work/documents" $model "$work/wire.json"
python -B -X utf8 -m unittest discover -s kb/tool/tests -t kb/tool -p "test_document_*.py" -v
```

- `pairs.json` 中的 `pairs` 每行包含类型、目标 A、中文 A、英文 A、目标 B、中文 B、英文 B。每个方向同时查正例是否命中、另一项是否侵入，均看前十。双命中分别计数。`definitions` 是离线计分用的具体定义子集，须全部隶属对应上层机制。正例和替代项按同一套定义集判定，另算具体目标是否出现且未带入对应具体反例。新口径和原有广义口径并列，不进入查询。候选中出现相关机制只代表区分度有限，未必意味着玩法结论错误。
- `axes220.py` 和整稿计分在输出旁创建 `.progress` 进度记录，保留中断位置。`axes220.py` 校验原回执，在完整索引复算名次并逐路核对截断结果。名次 0 表示该通道未出现，不能当作第一位。原句或分句任一通道能走得更远，就按最远到达的阶段归因。缺失目标不可推断成整个资料库缺乏资料。
- `native220.py` 运行既有 `kb/tool/mechanic_evidence.py review` 和 `review --expand`，核验 1.6.3 版本、实际字符数与人工确认标志。`release220.py` 在临时目录运行已验包的 `reader25.py`，检查 D 档 L2 查询、输入上限、错快照、错过滤和固定引用的原件。两者可能使用混合别名，均只计入口契约，不给同语种排名加分。
- `audit220.py` 复核两套回执、正式机制数据 4.0.0 和稿件类型。每篇的 `lines` 按原行顺序记录含换行的起止码点及处理原因。核对入选行时，CLI 输出的范围已去除行首尾空白。`release220.py` 在输出文件同级建立独用的 `.receipts` 目录，逐次记载命令、超时限制、退出状态和输入输出摘要。
- `document_score220.py` 调用新整稿 CLI。选择和检索过程只接收文件路径、模式、模型及语种。计分阶段读取既有标注，分别核对全文、目标原行、聚合候选背后的具体证据。保留未选中目标的分母。复验依赖同一份受信本机文件和代码，摘要不抵抗同时改写程序、证据及摘要。
