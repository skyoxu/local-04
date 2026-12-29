---
title: "Context budget"
ticket: 16
status: built
interactive: false
review: medium
baseline_revision: "b29fdeab8abc4a60fb2e0f83548689c61568c1ae"
---

# v2.19 按需分句与限池重排

[工单 9.16](story-context-budget.md) · [同语种对照和计分](../../../../../kb/capabilities/v219/REVIEW.md) · [命令与回退](../../../../../kb/capabilities/v219/README.md)

组合方案在固定 96 稿上保留 41/57 条前十直接命中，新稿从 12/15 升至 13/15。120 条正例推理从 370 次降至 196 次。仅按需分句同样节省推理，前十与原版持平。建议先继续验证按需模式。保留生产默认值。

Ruling: 以锁定玩法单行和同稿对照为评测单位。中文新稿选用含真实规则的设计规格、手册及示例，英文用 GDD。单句和异质资料无法证明整稿效果和语言优劣。保留旧分句的 local 与 rerank 作对照，修正只影响按需模式的分句和新 CLI 初始化。

## Verification & AC Proof

下列代码行号位于 `kb/capabilities/v219/`。专项测试位于 `kb/tool/tests/test_context_budget.py`。回执根目录为 `logs/kb/capability-v2.19/`，同稿复测在 `verified/`。执行命令和退出码记录在相应 txt 文件首行。全量回归使用 unittest 发现 `kb/tool/tests`，顶层为 `kb/tool`，按发现清单分三组执行。

| ID | 实现 | 已执行检查 | 结果 |
|---|---|---|---|
| E09-REQ-01 | measure219.py:48 | trial、score、deltas | 每轮双语各四组，推理次数、CPU、墙钟和峰值分列 |
| E09-REQ-03 | budget219.py:51、score219.py:16 | audit、property | 核对候选、引用、语义与词法名次，未引入池外项 |
| E09-REQ-06 | budget219.py:16 | 专项 30、41、133 行 | 先查原句，分歧时最多再查同一硬分隔区间的两处 |
| E09-REQ-07 | budget219.py:24、109 | 专项 52、146、156 行及 cold-author、cold-evaluation | 否定和例外保护，冷启动拒答无需模型，错语种和换行失败 |
| E09-REQ-09 | measure219.py:14、score219.py:50 | cli-author、cli-evaluation、audit | 同语种两模式核验，旧版原顺序与引用可重现 |
| E09-REQ-10 | measure219.py:22 | screen、overlap、controls_check | 旧 96 稿保留，新增各 12 稿，所有新正例无整句重合。标题对照含重复 |
| E09-REQ-11 | budget219.py:51、score219.py:84 | property、deltas、comparison.csv | 每次保留原句首位与名额，直接/部分与对照分列 |
| INV-1 | budget219.py:84 | 双模式双语 CLI | 只读检索，输出在独立目录 |
| INV-2 | score219.py:16 | audit、全量回归 | 逐项核原始区间与对应引用 |
| INV-4 | score219.py:50 | check_archive、property | 重放固定结果，重复排序稳定 |
| INV-10 | budget219.py:109 | missing-model、cold-author | 玩法缺模型时失败，拒答不加载权重 |
| INV-11 | measure219.py:22 | screen、overlap | 许可和发布修订锁定，核对 3550 份历史对象 |
| INV-17 | budget219.py:109 | cli-evaluation-zh/en | 491 条隔离视图，未改发行包，未跑工作台百稿业务验收 |
| INV-19 | budget219.py:84 | CLI 和 audit | 只返回候选及出处，无自动采纳 |
| INV-20 | budget219.py:109 | cold-evaluation、CLI | 运行入口不依赖日志和标注 |
| OKR-1 | test_context_budget.py:30 | scoped、all | 本轮 11 项专项，747 项全量，未计算全项目验收比例 |
| OKR-3 | trial219.py:65 | negative、bad-mode | 14 个异常回执与计时变体拒绝，未重复全项目每快照 100 次测试 |
| S16A | budget219.py:16、109 | 专项 30、41、52、133、146、156 行 | 一致时不加查，歧义最多两段，冷启动拒答可用 |
| S16B | budget219.py:51 | 专项 69、82、115 行及 1000 组固定种子样例 | 三十项集合守恒，保留首位、名额、证据及稳定次序 |
| S16C | trial219.py:25、score219.py:145 | 两轮 trial、audit、negative 与两模式入口 | 每轮 960 条逐项吻合，旧稿和新稿、首测和复测分别报告 |
| S16D | test_context_budget.py:30 | 首测与复测 all、独立双轮审查 | 744 项与 747 项分别通过，复审修订留档，可显式切回 local |

## Review

BMAD 7.3 medium。两名独立审查者按检索和跨模块计分分工执行双轮检查。未指定其他模型，使用本会话模型。两份意见中重复的跨句问题合并。全部确认项已处理。

1. CLI 拒答前先建索引。改为先判别，拒答只核验目录。两模式均可在没有模型目录时拒答，正例缺模型仍报错。
2. 可能跨句取动作与效果。第二处按首选片段所属硬边界筛选，复测不对跨句命中记额外收益。
3. 英文例外短语可能拆散。按需模式对多空格做规范化判断，保守保留含 but 的原句。代价是部分转折句也不分段。
4. Epic 追踪表缺失 S16，已补齐。对照重复和样本类型局限已写入报告。

`before-review-fixes` 留有修订前失败回执。首轮与复测使用相同标签。复测不增加盲测分母。未切换生产配置，不涉及界面或其他仓库。本次没有提交和推送。
