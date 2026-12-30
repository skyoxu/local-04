---
title: "Semantic trial"
ticket: 20
status: built
interactive: false
review: "high"
baseline_revision: "da20792b65c086e87f3329b75f443bc1255f79bd"
---

# 9.20 逐块语义与证据关系实验

[工单](story-semantic-trial.md) · [评测与复审](../../../../../kb/capabilities/v225/REVIEW.md) · [回放与只读复算](../../../../../kb/capabilities/v225/README.md#回放步骤) · [三轮脱敏结果](../../../../../kb/capabilities/v225/sol-results.json)

本票是维护实验，保留 v2.21 作为实验基线。Sol High 对小样本的字段复核宽松覆盖为 24/28，第二轮重排前十保留正确原行仍为 14/72。现有结果不支持替换生产默认。原交接回合和十份最终答复从用户指定的 Pages 导出包恢复。没有重复模型试验。

下文代码定位相对 `kb/capabilities/v225/`，测试相对 `kb/tool/tests/`。本机复验目录为 `logs/kb/capability-v2.25/handoff-recheck/`，命令记录首行是实际参数，第二行是退出码。原始导出只在同级 `sol-high/handoff/`。原稿、答复、模型及运行记录均不作为仓内交付。

## Verification & AC Proof

| 依据 | 实现位置 | 执行与实测 |
|---|---|---|
| E09-REQ-01、S20A | topology225.py:79、fields225.py:32、analysis225.py:29 | test_semantic_trial.py:12、29 和 test_semantic_fields.py:10、20、62 覆盖空白、BOM、原文位置、邻文、歧义和畸形字段。全稿重建中文 30,376 块、英文 22,259 块。历史生成按相同 10 稿另列 |
| E09-REQ-03 | topology225.py:39、100、128、154、175、191 | test_semantic_trial.py:37、51 及 test_semantic_replay.py:40、110、121、136 验证独立扫描、双向边和上下文变更。错误跨度或反向边被拒绝 |
| E09-REQ-06 | selection225.py:44、66、161 | test_semantic_trial.py:85 与逐稿预算断言。每组中文 2,230 次、英文 2,563 次，至多换 2 行。补入和挤出按稿成对记录 |
| E09-REQ-07、S20B | selection225.py:106、116、122、142 和 topology225.py:59 | test_semantic_receipts.py:21、33、50、58 以及 test_semantic_replay.py:101、194、239、251 验证跨链弱重复、异周期、传递、例外与范围。三行反例只留第 2 行，得分 0.25。原 120 稿共 1,080 套排名未变 |
| E09-REQ-09 | verify225.py:26、fixed_replay225.py:28、59 | 原封存、同语种、原 30 项及引用重建，重开创作 386、评测 21、子集 91 条引用。22 个标注正例和 10 个干扰行只作独立对照 |
| E09-REQ-10、S20D | profile225.py:13、47、52 和 field_score225.py:52、104、109 | test_semantic_receipts.py:89、154、216、253、288 的 test_field_receipt_cannot_change_during_audit 和 test_profile_receipt_cannot_change_during_audit 等用例，覆盖双语轮次顺序、输入改变、两入口各三类持久替换，写入和只读均拒绝。正常路径由相同用例先生成并复核受控回执，未启动推理 |
| E09-REQ-10、S20D 并发复验 | generate225.py:125、profile225.py:52、field_score225.py:109 | test_semantic_receipts.py:236、256、291、339 验证改写再还原、换文件再还原、共享读取与正常和异常退出释放。修复前 24 个子用例均误收，修复后逐一拒绝 |
| E09-REQ-10、S20D 补充 | generate225.py:95、measure225.py:68 | test_semantic_receipts.py:116、129、186 与 test_semantic_replay.py:69 分别覆盖生成体与退出回执成对替换、采集组替换、末次验证失败及封存写入错误。失败目录不报完成 |
| E09-REQ-10、S20C | sol_score225.py:33、53、69、95、111、135、175 | sol-confirm.txt 首次复算成功，最终验证见下。10 份答复身份与摘要、50 份输入一致，按原轮次独立计分。test_semantic_sol.py:16、52、71、78、89、99 覆盖缺件、错绑、格式、填充、排序和前后轮差异 |
| E09-REQ-11、OKR-1 | fixed_replay225.py:102、sol_score225.py:175 | 核过历史独立任务与产物摘要，固定 120 稿、10 稿子集和两份评测包演练。困难组沿用带版本的历史结果。全量回归和分阶段复审见下 |
| E09-REQ-11、OKR-3 | analysis225.py:43、62、87 与 REVIEW.md | 历史分语言成本和未决、三轮答复、分组回放各自列出。标注分母、字段必要位置、困难反例与未测资源分开，不把候选出现当作原行命中 |
| INV-1、INV-2、INV-4、INV-10 | fixed_replay225.py:28、45、102 和 sol_score225.py:53 | 只读既有来源与原包，摘要和重建结果一致才接受。test_semantic_replay.py:208、229 的 test_fixed_replay_rejects_another_batch_and_prevents_prior_drift 和 test_fixed_replay_must_keep_the_exact_selection 拒绝不同封存、旧排名或选行改变。读取器另核每批每模式 8 项边界 |
| INV-11、INV-17、INV-19、INV-20 | topology225.py:154、191、analysis225.py:104、trial225.py:17 | 反查回原稿，创作和评测分进程核验。test_semantic_trial.py:125、135、144 覆盖无采纳、范围限制和模型不创建定义。无外部项目写入、无运行签认 |

## Verification results

最终代码经 `python -B -X utf8 -m unittest discover -s kb/tool/tests -t kb/tool -v` 单进程运行，952 项全部通过，含原 922 项和新增 30 项。84 项相关测试为其中的子集。核对 `regression-5/suite.txt`、退出码、测试标识、执行前后代码摘要和 `guard-closure.json`，无跳过。较早的分组执行曾因共享快照锁冲突失败，独占重跑通过。完整对账见[复验索引](../../../../../kb/capabilities/v225/REVIEW.md#复验索引)。

`guard-sol-check.txt` 核对 10 份原答复。全稿与子集回放均按原版本的历史输入重算并再次只读打开，作者稿 1,080 套及子集 150 套排序与同策略旧结果一致。没有将历史模型成绩记为修复后推理。

## Review

在现有 main 和既有工作区续办，遵循 ADR-0040、0043、0044、0045、0065。未调整阈值、发布契约或采纳权限。保留上游 9.19 的历史状态。三轮恢复与重算、回执复验和阶段结论见[七阶段复审](../../../../../kb/capabilities/v225/REVIEW.md#七阶段复审)。

## NOT VERIFIED

未运行本地模型或发起第四轮。无 Sol 实测资源、正式隔离环境、业务双标或新项目端到端结论。第二轮只验证既有 30 项内的顺序，不能推断新候选召回。原答复的会话身份以用户指定的原会话导出包为准。

## Code Review

### 2026-12-30

相对 `da20792b65c086e87f3329b75f443bc1255f79bd` 的本地变更。独立复审按高强度执行，覆盖工单、实现和测试三组。另有开发阶段自检、跨组衔接检查和最后一次遗漏复核。文件级核对不采用新写的 REVIEW 作为上游规则。

| 编号 | 复审问题与修正 | 复验证据 |
|---|---|---|
| F1、F2 | 检索采集和生成采集都在每组返回时固定输出和回执，拒绝成对替换 | `test_collection_cannot_seal_replaced_earlier_panel`、`test_generation_cannot_reseal_an_earlier_body_and_exit_pair` |
| F3、F13 | 统一 Setext 与 ATX 的上下文层级。明确下划线标题保留原检索分类 | `test_underlined_title_invalidates_rule_until_next_peer`、`test_underlined_peer_removes_previous_explicit_ancestor` |
| F4、F5 | 先完成终验和封存，再记成功。逐轮复开后核对外层输入 | `test_failed_observation_seal_is_not_complete`、`test_late_generation_validation_failure_is_not_complete`、`test_outer_inputs_are_rechecked_after_reopening_receipts` |
| F6、F7 | 说明历史摘要覆盖范围和原解释器绝对路径约束，不放宽旧回执匹配条件 | README 的回放步骤、三类证据与真实回放 |
| F8、F10 | 空行断开两种聚合。按任务实际提交次序检验双语轮次，移除等待时长推断 | `test_blank_breaks_both_grouped_and_capped_votes`、`test_audit_cannot_start_before_both_extract_receipts_are_frozen` |
| F9 | 缺少原答复时拒绝生成和重开，在错误流标出缺件。不得沿用上次分数 | `test_missing_response_rejects_report_creation_and_check` 和归档逐份缺件断言 |
| F11、F12 | 修正验收表定位，绑定最后候选与原始执行记录 | 逐行核对文档链接和函数入口，核对代码、测试与报告摘要 |
| F14 | 对齐相同继承周期的计票键，保留原上下文，次数或单位不同仍分开 | `test_equal_inherited_periods_join_across_different_introducers` |

本票独立代码复审合并了 24 条重复或相关意见，归为 14 项修正。第 07 阶段另发现一项回执可在两次读取间改动并还原的问题。已加入 Windows 共享读取保护，复现与修复记录见 `lock-red.txt`、`lock-green.txt`、`guard-semantic.txt`。同一复审员已复核该问题的修复。没有待决、延期或驳回项。复审结果仅适用于本票的维护实验。
