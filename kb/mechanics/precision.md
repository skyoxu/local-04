# 整稿检索精度修订 1.5.1

[清单](precision/manifest.json) · [ADR-0060](../../docs/adr/ADR-0060-mechanic-precision.md) · [评测结果](../../assessments/mechanic-coverage/precision.md) · [1.5.0 说明](document.md)

从 Local 04 根目录运行。使用 Python 3.11+ 标准库。输入为 UTF-8 纯文本或 Markdown，限 2,000,000 字节。输出为供人选择的候选。调用方需要显式采用 `mechanic_search.py`。旧命令的默认版本保持原样。

```powershell
$reader = 'kb/tool/mechanic_search.py'
$gdd = 'kb/mechanics/examples/late-controls.md'
python -B $reader review $gdd
python -B $reader review $gdd --expand
python -B $reader infer $gdd
python -B $reader --edition 1.5.0 infer $gdd
python -B $reader check kb/mechanics/examples/platform-owner.json
python -B $reader list
```

- **查看预测。** review 先给出规则视图。review --expand 与 infer 都返回展开视图。最终按 `loops`、`guides`、`references`、`suggestions` 和 `pairings` 读取。保留 `inference_version` 与 `inference_sha256`。可选 1.0.0 至 1.5.0 各小版本的 .0 版，按原命令能力回放。历史 1.4.1 指 1.4.0 的 review 展示策略。
- **检查过滤。** `presentation.masked` 中 `reason=technical` 标记行内代码、技术字段或链接目标等区间。区间以去除 BOM、保留换行的 Python 字符计数，左闭右开。旧规则的规范化位置仍按[旧版约定](document.md)解释。整稿扫描与开头检索共用过滤文本。技术说明中的显式联机等前置条件继续检查。
- **检查重排。** `document.weighting` 展示各整稿命中的角色和调整前后的整稿分。core 指核心玩法，objective 和 outcome 指目标或结果，control、detail、optional 指局部控制、条目明细和可选行为。other 是未分类。最终还要结合开头证据和既有优先规则，综合分见 `document.scores`。分数不表示概率。
- **核对依据。** 查看 `document.prior_loops`、`document.displaced` 及 `document.promoted`。若某行同时包含说明与代码，检查候选是否有独立的自然语言依据。例如，只有字段和文件名时不应推断回合战斗。明确写出每回合如何行动、对什么对象操作、如何结算，有助于复核。
- **处理缺口。** 当 `gaps`、`ambiguous`、`withheld` 或 `local_alternatives` 非空时，核对原稿、目标版本和控制权。技术任务若只用行内标识符表达规则，1.5.1 可能漏检，可按上方命令用 1.5.0 对照。禁止据首位自动签认、自动接线或解锁 H2。正常查询不依赖日志、评测包及模型服务。
