# 整稿检索 1.6.0 与解析修订 1.5.3

[行为链规则](chains/rules.json) · [1.6.0 清单](chains/manifest.json) · [1.5.3 清单](parsing/manifest.json) · [ADR-0062](../../docs/adr/ADR-0062-mechanic-chains.md) · [逐稿对照](../../assessments/mechanic-coverage/chains.md)

在 Local 04 根目录使用 Python 3.11+ 标准库。输入为 UTF-8 文本或 Markdown，可带 BOM，最多 2,000,000 字节。无需网络、模型服务、日志或评测包。此命令供本地候选复核，跨仓只读入口仍为 `local-kb`。

```powershell
$reader = 'kb/tool/mechanic_retrieve.py'
$gdd = 'kb/mechanics/examples/late-controls.md'
python -B $reader review $gdd
python -B $reader review $gdd --expand
python -B $reader infer $gdd
python -B $reader --edition 1.5.3 infer $gdd
python -B $reader --edition 1.5.2 infer $gdd
python -B $reader check kb/mechanics/examples/platform-owner.json
python -B $reader list
```

默认 1.6.0。`review` 为规则视图，`review --expand` 与 `infer` 为混合视图，两种视图都使用行为链。若要对比未使用行为链的解析结果，明确指定 1.5.3。1.0.0 至 1.5.0 各 .0 版及 1.5.1、1.5.2 继续支持固定版本回放。历史 1.4.1 是 1.4.0 的 review 展示策略。可通过 `open` 和返回的固定引用查看条目。

## 怎样读结果

- 先记录 `inference_version`、`inference_sha256` 和仓库修订。检查 `gaps`、`ambiguous`、`document.withheld` 和 `retrieval.questions`。硬缺口会先阻断扩展、行为链、初始化和组合。旧版回放若有缺口，切勿使用遗留的附加项接线。
- `loops` 和 `guides` 各最多三项。沿用 77 套机制、56 个主项、13 个变体和 46 份指南。确认 `references`、`suggestions`、`pairings` 及控制权。H1 可零引用，H2 关闭。
- 1.5.3 用 `document.layout` 记录表头、次要内容、多义词等处理区间。`presentation.masked` 保留技术等屏蔽原因。对新增原文位置，去除 BOM、保留原始换行，按字符从 0 开始计数，右端不含。原版验证及开头规范化位置沿用[原有约定](context.md)。
- 1.6.0 的 `document.chains.matches` 给出命中项、链名、来源模式、语句范围和各项 `slot` 证据。配合 `document.promoted`、`weighting` 与 `scores` 解释最终排序。局部匹配未必能排入前三。分数不表示概率。`replaced_hints` 记录被强证据替换的混合类型提示。
- `review_only` 记录尚不能确认的行为。采集材料、存入仓库、升级基地可以引出 `confirm_site_choice`，需要核实玩家能否选择地块。固定建筑按钮不会由这条链自动推断为格子放置。

## 十组行为规则

| 语义 | 要核对的原文 | 候选或处理 |
|---|---|---|
| 身份鉴别 | 对象、观察、比对、判断 | deduction |
| 选择后果 | 选项、条件、后果 | branch_choice |
| 预算分配 | 周期、可用预算、花费、行动、结算 | allocation |
| 非音乐反应 | 提示、时间窗、输入、结果 | timing |
| 周期产出 | 周期、产出与入账对象 | production |
| 升级生产 | 生产者、购买或升级、速率、变化 | production |
| 市场交易 | 买卖、商品、报价、影响 | market |
| 相邻格探索 | 地图、移动、相邻关系、揭示 | grid_explore |
| 自主选址 | 建筑、位置、放置命令、扣费或占用 | grid_place |
| 经营建设 | 采集、材料、入库、升级、建筑 | 待确认选址 |

例如“每月重置精力。不同任务消耗的精力不同。”具备预算分配的五组依据。只有“游戏节奏较快”时不应认定为音游。规则允许同节短距离证据，未覆盖远距离指代、自由文本编程与多人配音投票等全部场景。人工选型时应回看原稿。
