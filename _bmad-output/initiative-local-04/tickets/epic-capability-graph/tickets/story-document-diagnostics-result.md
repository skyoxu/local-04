---
title: "Document diagnostics"
ticket: 17
status: built
interactive: true
review: "high"
baseline_revision: "89faea6029548fb2ae04e8c5e8ada4f15c7d3439"
---

# v2.20 整稿检索与候选归因

[诊断与分数](../../../../../kb/capabilities/v220/REVIEW.md) · [复现与回退](../../../../../kb/capabilities/v220/README.md) · [本次要求](story-document-diagnostics.md)

交付范围为 Local 04 离线工具、固定配对和回归。以已推送的 89faea60 为基线。运行目录为仓根，代码位置相对 `kb/capabilities/v220/`，测试相对 `kb/tool/tests/`。本机命令记录统一在 `logs/kb/capability-v2.20/`。下表使用该目录中的回执名，各任务的 `.txt` 首行含实参、工作目录、退出码和运行耗时。脚本使用本机 Python 3.12 的 `-B -X utf8` 选项。

## Verification & AC Proof

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E09-REQ-01 | axes220.py:22 | final-axes | 16 对，双向同语种，对 64 条查询分机制与具体定义计数 |
| E09-REQ-03 | axes220.py:90 | v219-score、final-axes、checked-replay.json | 四组前 30 及融合重放与原排名一致，组合池外 9 条 |
| E09-REQ-06 | whole220.py:149、native220.py:59 | delivery-docs、native-signed | 各读 120 份原稿两遍，实验策略与正式视图分列 |
| E09-REQ-07 | document_score220.py:61、audit220.py:13 | delivery-docs-check、delivery-audit | 52,635 行逐行核对，直接目标未选入仍保留在 72 项分母内 |
| E09-REQ-09 | release220.py:152 | verify、delivery-wire | 36 个固定发布包，v2.14 双模式独立核对 |
| E09-REQ-10 | process220.py:12、progress220.py:7 | natural-green、v214-check、delivery-wire | 退出码、文件长度、模式、快照、回执、错误流和失败留痕均有检查 |
| E09-REQ-11 | audit220.py:31 | delivery-full、delivery-audit、delivery-wire | 两种快照分别留证。技术结论见报告 |
| INV-1 | whole220.py:21 | delivery-docs、delivery-audit | 原稿摘要一致，写入限本机测量目录 |
| INV-2 | release220.py:73、../v214/check214.py:25–58 | delivery-wire、v214-check、test_pinned_envelope | 正反版本均由 reader25.py 实测。v2.14 双模式重开 air_dash@0.1.0 返回 version_missing、@0.1.1 返回 ok。错目录版和错快照另验 |
| INV-4 | document_score220.py:33 | delivery-docs-check、checked-replay.json | 同语种两策略的共同原文与索引一致，未沿用过期回执 |
| INV-10 | whole220.py:170 | delivery-docs、bge-comparison | 固定本机权重和数据，离线执行 |
| INV-11 | inputs220.py:18、release220.py:73 | verify、delivery-wire | 复核既有原件和父节点摘要，无新来源 |
| INV-17 | release220.py:49 | isolated、delivery-wire | 创作 515 条、隔离 491 条，错过滤失败，隔离包单独验 |
| INV-19 | whole220.py:149、native220.py:16 | native-signed-check、delivery-docs-check | H2 保持关闭，正式视图要求人工确认 |
| INV-20 | release220.py:152 | delivery-wire、test_verify_registers_and_runs_both_modes | 在临时目录执行已发布读取器。实验所需本机模型不随包分发 |
| OKR-1 | test_document_contracts.py、test_document_diagnostics.py | natural-green、delivery-full | 本增量 35 项专项、782 项全量。未计算全项目验收百分比 |
| OKR-3 | document_score220.py:33、release220.py:97 | delivery-wire、test_canonical_cp936_and_replay | 区分候选、部分、未决、空命中和拒绝。未对每个快照重复 100 次 |
| S17A | axes220.py:49 | test_scoped_panel_and_unequal_sides、final-axes | 组合按机制仅命中目标 38/64，按具体定义 39/64，无拒答 |
| S17B | axes220.py:102 | test_diagnose_uses_last_route、final-axes | 组合命中 54、尾部 9、融合 4、截断 5，双路名次按实测重算 |
| S17C | audit220.py:31、release220.py:119 | delivery-audit、delivery-wire | 核实原行位置、稿件类型、两语种引用和字符边界 |
| S17D | native220.py:43、process220.py:12 | natural-green、delivery-full、delivery-wire | 错命令、截断、错摘要、超时和错误响应不能合并为成功 |

## Review

增量统计为离线 Python 工具 +976/-0，评测配对数据 +252/-0，测试 +473/-0。测试复现命令为 `python -B -X utf8 -m unittest discover -s kb/tool/tests -t kb/tool -v`，本轮全量以 `python -B -X utf8 logs/kb/capability-v2.20/delivery/suite.py` 对同一发现清单分为三组执行。详情见 `verified-actions.json`。

BMAD 7.3 高强度开发复核与独立 `bmad-code-review` 均使用本会话同级审查者，按可用并发分批核查。前五阶段核需求到工单的映射，第六阶段查代码、实际命令和回执，第七阶段核业务结论及未测边界。独立审查 28 条记录归并为 17 项修订，包括文档和测试。已复查具体条件、跨文件调用、实际消费者和覆盖缺口。未采纳 R7 的依据见下文。

正式读取复验中，创作模式合并重开 372 个固定引用，隔离模式重开 20 个。D 档创作 120 次查询中 112 次零命中，隔离抽查两次均零命中。两种模式的重开与自行检索分别记录。

全量发现时旧版 `reader` 同名导入导致两个专项出错。真实目录夹具现用独立 Python 进程核对 `v23/reader.py` 和原有可信包。正常程序不改变导入路径。初版路径识别又误伤中文选项和引用规则，补测后只按 ASCII 路径与标识符屏蔽。保留 `suite-context`、`suite-context-fixed`、`natural-red` 与 `natural-green`。

**NOT VERIFIED** 未新增盲测，未验证 Local 01 默认工作台端到端流程，未进行人工签认、部署或跨仓修改。仅确认本增量的本机检索与命令行契约。未将任何旧分数解释成完整产品验收。

## Code Review

### 2026-12-30

**Code review complete.** 0 `decision-needed`, 17 `patch`, 0 `defer`, 1 rejected.
High · change / sharded · 本机工作树 · 基线 `89faea6029548fb2ae04e8c5e8ada4f15c7d3439`。原始分项与复核依据见本机 `logs/kb/capability-v2.20/review-record.json`。本次独立审查只交接问题，修订和测试由后续实施完成。

- [x] [Review][Patch] HTML 注释内的例句进入检索 [whole220.py:68]
- [x] [Review][Patch] 单项响应未核对信封 [release220.py:49, release220.py:84, release220.py:18]
- [x] [Review][Patch] 混合语种行的检索范围 [whole220.py:35]
- [x] [Review][Patch] 交叉核验复读的摘要 [audit220.py:32]
- [x] [Review][Patch] 标识符路径计作玩法 [whole220.py:47]
- [x] [Review][Patch] 感知条件误标主体 [pairs.json:48]
- [x] [Review][Patch] 一跳关系范围较宽 [axes220.py:42]
- [x] [Review][Patch] 整稿未单列无绑定 [document_score220.py:71]
- [x] [Review][Patch] 校验异常的独立证据 [axes220.py:115]
- [x] [Review][Patch] 双向统计缺少不对称用例 [axes220.py:53]
- [x] [Review][Patch] 缺少仅末分句命中的归因断言 [axes220.py:107]
- [x] [Review][Patch] 未通过调用者核对语种计数 [release220.py:119]
- [x] [Review][Patch] 未独立核对退出码 [process220.py:21]
- [x] [Review][Patch] 未扰动落盘回执 [native220.py:50]
- [x] [Review][Patch] 同语种跨策略缺统一重放 [document_score220.py:117]
- [x] [Review][Patch] 表格列名误入检索 [whole220.py:47]
- [x] [Review][Patch] 交付报告待落盘 [README.md:3]

#### Rejected

- R7 冻结输入的上游在 measure218.py:51 调用 validate_text，context218.py:14,147 已拒绝 U+2028，无法构成本轮合法锚点。
