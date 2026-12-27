# 整稿检索 1.5.2 · 技术语境

[规则清单](context/manifest.json) · [规则表](context/rules.json) · [ADR-0061](../../docs/adr/ADR-0061-mechanic-context.md) · [评测与限制](../../assessments/mechanic-coverage/context.md) · [1.5.1](precision.md)

在仓库根目录使用 Python 3.11+ 标准库。**接入 1.5.2 时使用 `kb/tool/mechanic_retrieve.py`。** 原有 `mechanic_search.py` 仍默认 1.5.1。本命令用于 Local 04 本地候选复核。正式跨仓入口仍为 `local-kb`，兄弟仓不应导入内部模块。输入是 UTF-8 文本或 Markdown，最多 2,000,000 字节。

```powershell
$reader = 'kb/tool/mechanic_retrieve.py'
$gdd = 'kb/mechanics/examples/late-controls.md'
python -B $reader review $gdd
python -B $reader review $gdd --expand
python -B $reader infer $gdd
python -B $reader --edition 1.5.1 infer $gdd
python -B $reader check kb/mechanics/examples/platform-owner.json
python -B $reader list
```

`review` 查看规则视图。`review --expand` 和 `infer` 返回相同的展开视图。可用 `open` 加候选返回的固定引用查看条目。可指定 1.0.0 至 1.5.0 各小版本的 .0 版、1.5.1 或 1.5.2。旧版操作能力按原命令执行。历史 1.4.1 指 1.4.0 的 review 展示策略。

## 怎样复核一个候选

- 先看 `inference_version` 和 `inference_sha256`，再看 `loops` 与 `guides`。复用 77 套机制、56 个可作主项的角色、46 份指南和 13 个变体。每个列表最多三项。对照 `document.context.prior_loops` 与 `prior_guides` 可见补充前的顺序。
- 例如“角色仅在落地时才允许执行 `jump`。”含有落地和执行两类正文依据，可补充 `platform_jump`。只有 `delay_rounds` 和文档路径时不会据此推出回合战斗。表格中命令、对象和结果需在同一行。代码块、路径或调试信息不能单独支持补充。
- 在 `document.context.added` 按机制键查看 `mode`、语句起止、`evidence` 和 `identifiers`。前者记录原文词与偏移，后者另记命令、条件及其区间。行为模式可没有标识符。新增位置以去除 BOM、保留换行的原文字符计数，从 0 开始，右端不含。技术屏蔽区间仍在 `presentation.masked`。原有排序和证据沿用 [1.5.1 约定](precision.md)。
- 若有 `document.context.reason`，`full` 表示三项已满，`constraints` 表示存在缺口或歧义。无新增也可能是同句证据不足、动作已入选或词表未覆盖。当前八组规则只涉及跳跃、单位指令、生存、瞄准闪避、射击和回合战斗。不会按项目名称或样本编号查表。
- 结合 `gaps`、`ambiguous`、`document.withheld`、`references`、`suggestions` 和 `pairings` 复核版本、依赖及控制权。宿主确认前不能自动接线。H1 零引用合法，H2 关闭。查询可离线运行，日志、样本及人工复标包均不参与检索。
