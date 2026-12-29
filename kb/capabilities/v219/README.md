# v2.19 按需分句与候选重排

[评测结论](REVIEW.md) · [需求与验收](../../../_bmad-output/initiative-local-04/tickets/epic-capability-graph/tickets/story-context-budget.md) · [既有分句与保护规则](../v218/README.md)

维护端离线实验。原有产品入口、数据包、跨仓接口、H2 状态和定义 ID 均保持原样。单次调用只读取 v2.14 的固定模式目录和本机已有 E5。输入文档只作文本。批量评测另需本地缓存与锁定的标注。运行时不读取历史日志。

## 从仓库根目录复验

以下 PowerShell 示例使用本地 Python 3.12 与已有依赖。每次评测提供一个不存在的输出目录。计分时保留原目录、环境与解释器。

```powershell
$env:PYTHONPATH = (Resolve-Path 'artifacts/kb/e5-local213/deps').Path
$env:HF_HUB_OFFLINE = '1'
$env:TOKENIZERS_PARALLELISM = 'false'
python -B -X utf8 kb/capabilities/v219/budget219.py author zh artifacts/kb/e5-local213 "当玩家跳跃，敌人攻击，队友恢复生命，拾取护盾。" --arm selective
python -B -X utf8 kb/capabilities/v219/budget219.py evaluation en artifacts/kb/e5-local213 "When the player jumps, enemies attack, allies gain health, collect a shield." --arm adaptive
$dest = Join-Path 'logs/kb/capability-v2.19' ([guid]::NewGuid().ToString())
python -B -X utf8 kb/capabilities/v219/trial219.py $dest artifacts/kb/e5-local213
python -B -X utf8 kb/capabilities/v219/score219.py $dest
python -B -X utf8 -m unittest discover -s kb/tool/tests -t kb/tool -p test_context_budget.py -v
```

## 四组对照

| 策略 | 局部推理 | 最终顺序 |
|---|---|---|
| local | v2.18 全部合格片段 | v2.18 合并结果 |
| selective | 按需，最多两段 | 原合并规则 |
| rerank | 同 local | 只重排 local 的 30 项 |
| adaptive | 同 selective | 只重排 selective 的 30 项 |

- 新脚本默认演示 adaptive。用 `--arm local` 可回退到上一轮排序。原 v2.18 命令与返回格式不变。
- 中文只查中文版，英文只查英文版。沿用单行、原文字区间、拒答与边界判断。语种检查基于字符，不负责识别所有外语。多行或跨语种输入会报错。拒答时结果、证据、引用均为空。命令行先判别再初始化模型，拒答仍核验目录。批量评测会预建索引，预热与逐条查询分开计时。
- 按需模式先查原句。没有合格片段时直接结束。原句向量首位在词法前三，或两路前五至少重叠两项时，跳过局部推理。多空格例外和单独的英文 but 依保守策略保持原句。其余情况只在首选片段所在的硬分隔区间补查第二处。优先保留可识别的玩法片段，按信号种类数及角色多样性选择，按原文顺序查询。两路一致仍可能共同出错。
- 重排采用倒数名次，每路贡献 1 / (10 + 名次)。原句两路相加，局部只加最强片段两路和的一半，避免相似片段重复投票。沿用原池顺序打破平分。首位锁定原句向量首位，前十保留向量前五与词法前三。每次只在各自分句策略生成的池内排序。更改分句策略本身可能改变候选池。
- `decision` 说明分句选择。各 `routes` 保留原句及分句、分数、名次。原文件中的取证位置为行内零起点半开区间 `[offset + start, offset + end)`。仅首批沿用去首尾空白的约定。`pool` 为重排前的顺序，`final` 为最终顺序，`refs` 与后者一一对应。
- 96 稿沿用 v2.18 的全部标注和原件摘要，另锁 24 稿。每稿取一行玩法和一行对照。固定组含此前称为 blind 的一组，本轮留出使用 fresh。四组各用两个独立进程。退出码、目录摘要、代码、输入、位置和引用不一致即拒收。复验 v2.18 时也逐项核对固定组归档的向量、相似度、词法、顺序与引用。摘要用于检出意外变化，不能抵抗有写权限的人同时替换数据和程序。
