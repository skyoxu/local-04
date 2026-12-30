# v2.25 逐块语义与证据关系实验

[实测和审核](REVIEW.md) · [工单 9.20](../../../_bmad-output/initiative-local-04/tickets/epic-capability-graph/tickets/story-semantic-trial.md) · [固定基线](../v221/REVIEW.md) · [上次对照](../v224/REVIEW.md)

本目录用于本机可行性验证。生产入口、发行包、正式知识库与既有排序均保持不变。停止调用本目录脚本即可回退。生成模型、原稿和运行回执不随库发布。

## 设计依据

[母文档 v0.4](../../../user-sandbox-refactor-discussion-v0.4.md) 要求项目知识能保存稳定定义与实例、机制范围、计划与实际绑定、版本化证据及采纳记录。A 路线在实际项目中积累了自然语言提取、二次核对和任务追溯。任务中的关系没有完整承担母文档要求的跨任务语义拓扑。B 路线把来源、独立审计和后续决策分开，实际任务效果需另验。

采用 [newrouge 的第三章来源清单与语义投影](https://github.com/skyoxu/newrouge/blob/47c8e1f02a3fd68af97fe2d218c066e7bcb79d11/workflow.md#L268-L309) 和 3A 的[来源准备](https://github.com/skyoxu/newrouge/blob/47c8e1f02a3fd68af97fe2d218c066e7bcb79d11/scripts/python/_b_route_sources.py#L346-L366)、[独立核对](https://github.com/skyoxu/newrouge/blob/47c8e1f02a3fd68af97fe2d218c066e7bcb79d11/scripts/python/_b_route_source_audit.py#L77-L102) 思路。只取第三章 3A。本地适配仅验证下列步骤，未运行原项目的全套 Skill、全源模型复核或正式采纳流程。标签 A、B 表示对照思路，不能用本实验代表原路线的实际能力。

1. 每个来源保留原始版本、行、字节及去首尾空白后的文字范围。第一路复用既有行为原子和绑定。第二路直接扫原文，另标触发、限制、变化、参数。两边都保留无结论。排除项、范围外、单路线索、未决和分歧各自计数。只在对账时把动作和效果映射到第二路的同一类别。
2. 以 v2.21 原分区、组合重排和证据排序为起点。每稿最多替换两条可事先确定仅一次调用的重复或弱行，同样只换入一次调用的行。优先未覆盖章节。最多 24 行，每行至多三路，池宽 30。逐稿断言实际调用数和行数相等。共同执行时只查各组行的并集，单独记录实际总成本。
3. 在相同顺序和候选上分别使用原聚合、按续述链与复述去重的聚合、以及次要证据权重减半。先按定义收集全部支持行，按续述链和相同原句、相同有效周期的复述做传递合并，再从每组取最强行。同分取较早的真实行，弱行即使没有单独获票也参与去重。计票时将 every turn、each turn 和 per turn 这类明确同频表达按次数和单位对齐，原始周期词、证据位置以及不同周期的区别均保留。否定、例外、主体切换、空行和范围变化会中止承接。局部关系只解释，不给排序加减分。

## 怎样回查

读取 `author-zh.jsonl` 或 `author-en.jsonl` 的每行 `data`。在 `cases` 下查看每一组选择、补入、挤出、调用次数和前列证据。按 `graph.definitions[定义ID]` 反查实际查询行，再以 `nodes[行号]` 回到原稿。`graph.assertions` 按逻辑文档键、语言和去首尾空白后的原句聚合多次出现。任务 ID 不参与身份。

- `bytes` 是原始文件的半开字节范围，包含行末符。UTF-8 BOM 单列在首个范围之前。`literal` 是去 BOM 后的文本码点范围。`atoms` 与 `independent` 均相对同一去空白原句。起点从零算，行号从一算。
- `revision_delta` 在稳定文档键之内比较两次图。位置移动且上下文不变可保留。祖先标题、上一行、表头、继承条件或快照改变时重新核对。单行标题加等号或短横线的 Setext 作用域与 ATX 标题按原文顺序共同计算。Setext 只影响版本上下文，保留原有块分类、选行和原文关联。改写记作旧主张退出与新主张加入。当前 CLI 以相对路径为文档键，文件改名或同义改写没有自动继承身份。
- `reason` 是原选行原因。`disposition=unresolved` 表示规则投影为 U 且独立扫描没有线索，未能确认语义。仅一路有线索或两路分歧时独立列项，不将选中当成语义结论。
- `parent` 保存明确续述。只把定义候选连到查询原文，已归为 `heading` 的标题仅留查询痕迹。`adoption`、`implementation`、`runtime` 均未填写。候选不具采纳或 H2 资格。未完成跨项目实例身份分配、运行结果回写或业务签认。
- `evaluation` 只演练受信的另一套包，模式分进程。检索进程接收原文和未标注的模型决策，标签由评分端读取。共用开发机权限，不构成 PRD 要求的正式隔离评测。开包和查询只证明本地契约可读。

## 历史样本和模型

沿用 [v2.20 的本地来源与反例](../v220/README.md)。按 prior、native、new、blind、fresh 各组内码点长度递增，每种语言依次取第 1、3、5、2、4 稿。两种语言各 5 份，结构分布见审核记录。保留旧稿件名称，只作回归。附加标注由本次实施者仅看原文完成，未获业务人员双标。

- 全文每稿 24 行的检索预算与模型抽样是两套独立逻辑。模型按位置在适长的非标题行中均匀取 24 块。第一轮生成 R 动作、C 条件、E 效果、N 限制、X 背景、U 不清楚。第二轮另开进程，从相同输入重新审计。抽样副本未保留完整邻文。两组分别给第一轮支持、双轮共同支持的可补位行增加同等优先级。两次使用同一模型，存在共同偏差。生成不得提供定义 ID。
- [22 个正例与 10 个干扰行](annotations.json) 衡量选段和前十证据出现情况。出现不保证定义正确。每稿另取抽样序列第 1、4、7、13、19 行作人工判断。精确角色与是否具有玩法线索分开计量，后者不含人工 U，模型 U 按未提取计。
- [带邻文的字段验证](field-spans.json) 每稿从前述正例中取一行，给模型前后各一行的最多 180 个码点。只允许引用焦点行。核对主体、条件、动作或效果、例外四项。精确命中要求与预先指定的位置相同。宽松覆盖另允许两端合计多 12 个码点，不能跨角色。空项、错位、重复、歧义或非原文内容均不补造。短语是人工指定的必要线索，不能枚举同句的所有合法解读。本组不改变检索排序。

## 回放步骤

本次收尾禁止运行本地模型。以下两组命令只读取历史候选、原稿和已封存的回执，重新构建证据图、计算排序、重开受信读取器。默认组核对创作模式 120 份和评测模式中英文各 1 份。加 `--sample` 核对历史生成子集 10 份，只比对权重、轮包、指定运行文件的摘要和旧输出。两组都不会发起推理。

在原 Windows 工作目录下执行。Python 3.12 解释器、脚本、原稿和模型目录的绝对路径须与历史进程回执相同。切换虚拟环境或移动工作区会使原命令绑定失效。输出目录须尚未存在，保留失败目录。任一步非零即停。再次核对已有输出只运行对应的 `--check`。

```powershell
$root = 'logs/kb/capability-v2.25'
$tool = 'kb/capabilities/v225/fixed_replay225.py'
python -B -X utf8 $tool $root "$root/replay-documents"
if ($LASTEXITCODE) { throw 'Document replay failed' }
python -B -X utf8 $tool $root "$root/replay-documents" --check
if ($LASTEXITCODE) { throw 'Document verification failed' }
python -B -X utf8 $tool $root "$root/replay-sample" --sample
if ($LASTEXITCODE) { throw 'Sample replay failed' }
python -B -X utf8 $tool $root "$root/replay-sample" --sample --check
if ($LASTEXITCODE) { throw 'Sample verification failed' }
python -B -X utf8 kb/capabilities/v225/sol_score225.py $root kb/capabilities/v225/sol-results.json --check
if ($LASTEXITCODE) { throw 'Archived Sol response verification failed' }
python -B -X utf8 -m unittest discover -s kb/tool/tests -t kb/tool -v
```

[固定回放](fixed_replay225.py) 只认 `release-check` 和 `sample` 的历史封存摘要，核对原采集时的选行、拓扑、生成和采集脚本版本，并另记本次实现摘要。每份稿件都重建原文块、查询次序、原有候选、引用与反向边。先按原标题规则逐行核对旧上下文摘要，再按原文重算包含下划线标题的上下文。其余节点字段、边、预算或原聚合有差异时整批拒绝，不回写旧图。仅重新比较 `grouped` 和 `capped` 的票、得分及顺序。原有密集检索结果来自历史观测，词法路径重新计算。输出 `complete.json` 中的 `before` 为旧成绩，`metrics` 为当前回放，`changed` 按稿件计排名明细变动，`baseline` 相对原分区和原排序统计得失。缺少本机证据时无法恢复完整实验，禁止绕过校验或回写历史封存。

### 恢复三轮历史答复

先核对[会话清单](REVIEW.md#会话对账)。在本机 `sol-high/handoff/` 中按原顺序保存 00 至 10 的 JSON 代码块正文，不含围栏与末尾换行。以相同编号另存 00 的 `sourceFinal` 和其余十份的 `text` 为 UTF-8 无 BOM 的 .txt，保留原字节、空格与换行。本机已有交接文件时只读复验。日志和原答复不入库。

[计分入口](sol_score225.py) 先核对导出对象、十份最终答复与 50 份输入的摘要，再对照历史全稿封存与原分区评分。第一轮仅在已测行并集中做等预算补位，第二轮只稳定重排前 30 项。第三轮字段沿用第一轮的原行。任何批次错绑均拒绝 Sol 报告。原答复缺件时返回非零并在标准错误流给出 `missing` 和缺少的文件名，保留已有报告。上方命令只读复算仓内[脱敏结果](sol-results.json)。其中 `source.responses` 用标识摘要关联轮次与输入，`languages` 记录探针、选择与命中，`fields` 分列两次独立作答。原始导出、指令范围、限制与差异见[评测记录](REVIEW.md)。

## 三类证据

| 类型 | 可验证内容 | 限制 |
|---|---|---|
| 历史本机实验 | [旧采集](measure225.py)、[旧核验](verify225.py)、[成本](profile225.py)、[字段](field_score225.py) 所对应的历史回执与代码摘要 | 接手前的推理及计时。成本和字段的旧报告绑定旧程序，修复后不得将其改签为新程序实测 |
| GPT-6.2 Sol High | [输入构造与行号校验](sol_inputs225.py) 生成的 48 份分块输入、2 份字段输入及历史锁定清单 | 三轮结果只认指定十个子会话最后的 `agentMessage`。输入、历史本机标签和固定候选均不能替代原答复 |
| 固定候选回放 | 上述两组回放步骤和真实读取器的重开、拒绝、离线边界 | 仅比较原有查询能覆盖的候选。不能推断未查行的召回，不计为新盲测、Sol 评分或新推理成本 |

历史检索以 [E5 固定版本](../v215/model.json) 和 [v2.14 两套受信包](../v214/README.md) 为准。历史生成使用 [Qwen2.5-0.5B-Instruct Q5_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/tree/9217f5db79a29953eb74d5343926648285ec7e67) 和 [llama-cpp-python 0.3.19](https://github.com/abetlen/llama-cpp-python/releases/tag/v0.3.19) 的 cp312 Windows CPU 轮包。历史记录为单线程、4096 上下文、贪心解码、种子 225，[历史程序](generator225.py) 核对权重、轮包以及其中 llama_cpp 目录下的 Python 和 DLL 文件。历史摘要没有覆盖 NumPy、Jinja2 等全部间接依赖，无法证明完整环境可复现。本轮仅核历史记录，不提供启动模型的收尾命令。

成本控制器先收齐同轮两种语言。成本与字段控制器均在后轮开始前，用 Windows 只共享读取的句柄保护已收齐的输出、诊断和回执，直至终验结束。读取仍可进行，其他进程不能经普通文件写入或重命名替换后再复原。无法取得保护、文件缺失、版本变化或摘要与规范化内容不符时，不接受整批结果。写入和只读复验走相同路径。异常退出时释放已取得的句柄。

本机验证环境为 Windows CPython 3.12。其他平台只做文件状态与内容复核，未验证同等的并发写保护。该机制不提供外部签名，也不证明接收前的文件保管历史。
