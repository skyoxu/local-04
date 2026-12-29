---
title: "Rule retrieval"
ticket: 19
status: built
interactive: false
review: "high"
baseline_revision: "380be5d73111d9b2db8c5d7983a71bb89641bc77"
---

# 9.19 原文选段、证据汇总与相似机制辨别

[工单](story-rule-retrieval.md) · [评测与审核](../../../../../kb/capabilities/v224/REVIEW.md) · [方法和重跑步骤](../../../../../kb/capabilities/v224/README.md)

本次以 `380be5d7` 为基线。源文件定位相对 `kb/capabilities/`，测试定位相对 `kb/tool/tests/`。命令名对应本机 `logs/kb/capability-v2.24/` 的同名 `.txt`，其中首行记录参数、工作目录、耗时与退出码，后接 `.stream` 原文。使用 Python 3.12，启动参数为 `-B -X utf8`。以下核对 9.19 所涉及的增量，不改历史契约。

## Verification & AC Proof

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E09-REQ-01 | v222/atoms222.py:66, v224/behavior224.py:31, v224/retrieval224.py:129 | guard-green, measure-guarded | 逐分句记录主体、动作和限定条件。整稿检索只收文件及运行参数，单句只收文本。双语各 60 份、152 条，目标与一跳关系仅用于判分 |
| E09-REQ-03 | v224/retrieval224.py:63, v224/verify224.py:85 | guard-green, verify-validated-check | 非空行池 30 个，四种重排保留同一集合。核对引用、原件、位置和语种。错误版本和绑定拒绝 |
| E09-REQ-06 | v222/blocks222.py:64, v222/blocks222.py:88, v222/blocks222.py:170 | guard-green, measure-guarded | 相邻行明确承接才关联。原文位置可重建，三种选行每种上限 24 行、每行至多三路。强行为扫描与入选集合分开核对 |
| E09-REQ-07 | v223/evidence223.py:21, v223/evidence223.py:100, v224/behavior224.py:150 | guard-green, verify-validated | 跨主体、条件及否定不拼接。比较四种聚合、补选及四种重排，共 15 组整稿结果。未知条件保留，模型每稿不超过 16 对 |
| E09-REQ-09 | v224/measure224.py:29, v224/verify224.py:210 | v214-check, verify-validated-check | 固定两套 v2.14 包，实际读取器创作模式重开 505 项、隔离模式重开 33 项，各自重验 8 条边界 |
| E09-REQ-10 | v224/measure224.py:52, v224/verify224.py:36, v224/verify224.py:105 | guard-green, verify-validated-check | 校验完成状态、退出码、批次、正负输入及模型绑定。中途改版的 measure-final-trial 明确拒绝，另取 guarded 新目录复跑 |
| E09-REQ-11 | v224/verify224.py:155, v224/verify224.py:226 | regression-run, verify-validated-check | 历史 24 项命令与 v2.21 整稿、对照和比较复跑。120 份、120 条同稿负控、64 条困难对照按语种和模式记分，资源和得失见审核报告 |
| INV-1 | v224/retrieval224.py:129 | measure-guarded | 对原稿只读，前后核对既有输入。运行回执在维护目录，无目标项目写入路径 |
| INV-2 | v214/check214.py:25, v224/verify224.py:210 | v214-check, verify-validated-check | 实际读取器核对新旧固定版本。缺失、过期或模式不符不能以近似版本代替 |
| INV-4 | v224/verify224.py:85, v224/verify224.py:226 | comparison-baseline, verify-validated-check | 原分区按 v2.21 同条件逐稿对齐。复算词法、融合、顺序与证据，读取器回执逐文件一致。重放复用实测模型数值 |
| INV-10 | v224/measure224.py:29, v224/retrieval224.py:100 | measure-guarded | 使用本机固定目录、E5 与 BGE，推理离线，无外部知识源 |
| INV-11 | v224/verify224.py:210, v221/assess221.py:111 | v214-boundaries, verify-validated | 逐一对账固定引用、发行节点、来源和证据。未重新采集或变更许可 |
| INV-17 | v224/measure224.py:29, v224/verify224.py:210 | v214-check, verify-validated-check | 模式分开。错过滤、错快照或替换拒绝，隔离包中英文各一稿只作契约检查 |
| INV-19 | v224/retrieval224.py:40, v224/retrieval224.py:63 | guard-green, measure-guarded | 无依据返回 unresolved，主结果与对照分开，所有输出 H2 关闭，无自动写稿、采纳或签认 |
| INV-20 | v224/retrieval224.py:129, v224/verify224.py:210 | measure-guarded, verify-validated-check | 检索命令仅需本地包、模型与输入。重开在临时目录。历史判分材料只用于维护评测 |
| OKR-1 | v224/verify224.py:226 | regression-run | 本票四项验收有执行证据。全产品验收覆盖率 NOT VERIFIED |
| OKR-3 | v224/retrieval224.py:63 | guard-green, verify-validated-check | 已验候选、未决、读取器拒绝与回放。全产品所有状态逐一重复 100 次 NOT VERIFIED |
| S19A | v222/blocks222.py:88, test_rule_retrieval.py:14, test_rule_checks_evaluation.py:89 | guard-green, measure-guarded | 混排、坐标、重复、隐藏内容、边界和满额选行均有覆盖。逐稿清点原始位置和遗漏 |
| S19B | v223/evidence223.py:52, test_rule_checks.py:112, test_rule_checks_evaluation.py:220 | guard-green, verify-validated | 复述可追溯但不多投票。补位名额、实际换入和命中分别统计 |
| S19C | v224/behavior224.py:117, test_rule_checks.py:153, test_rule_checks_evaluation.py:14 | guard-green, verify-validated-check | 校验否定、作用范围、未解析对象、近义差别、四组实际顺序与分歧门控 |
| S19D | v224/verify224.py:226, test_rule_checks_evaluation.py:137 | guard-green, regression-run, verify-validated-check | 70 项专项与 878 项全量通过，零跳过。实测 CLI 与两种发行读取器，拒绝封存后变更和错序 |

## Review

BMAD 7.3.0 的 PO 变更评估和 Dev BUILD 使用现有能力图 Epic，实施复核采用 high，commit 为 none。Dev 内建复核分别检查控制流、跨文件调用、测试与标准，整改后做一次补漏。另按七阶段流程对固定变更执行独立 bmad-code-review high，归并的 13 项见下。无指定专用审查模型，使用同模型独立上下文。

复验以 `guard-candidate.json` 和 `freeze-guarded.json` 为准。修订前 `review-first-red`、`cross-red`、`synonym-red`、`sweep-verify-red`、`review-time-red` 等暴露的反例和新增断言纳入 `guard-green` 及全量回归。资料和接口边界见[评测报告](../../../../../kb/capabilities/v224/REVIEW.md)。对修复交接另做独立边界复核。F1、F2、F3 仍有五类反例，F5 缺少两种困难负控断言。`handoff-red` 在旧代码复现五项失败。修订后的 `handoff-guard` 和实际工作区 `guard-green` 均为 70 项通过。技术移交仅限本机维护实验。新来源泛化、生产性能、工作台默认接入与创作者签认均为 NOT VERIFIED。

修订后的证据位置如下。C 代表 `test_rule_checks.py`，E 代表 `test_rule_checks_evaluation.py`。均包含在专项及全量中。

| 原项 | 复验范围 | 位置 |
|---|---|---|
| F1 | 未知受事、缺主语标题不得产生极性冲突，条件主体不移作攻击受事 | C39、153、162、174、206、212 |
| F2、F3 | 列表标记、限定词、先后顺序、不同动作、数量、百分比、继承频率和续述根 | C112、140、145、149、158、168、178、193、199、221、228、235，E245 |
| F4、F12 | 封存失败、终态及回执内容变化 | C123，E59、137、157 |
| F5 | 正负顺序和困难对照，含仅干扰项、无关非空与空结果 | E107、203 |
| F6、F10 | 重复查询、输入顺序和模型分值绑定 | E14、96、176 |
| F7、F8、F9 | 补位与实际替换、满额多样性、词法首位同异及缺失 | C185，E79、89 |
| F11、F13 | 四种顺序进入整稿聚合与判分，未查询重复行只留位置 | E14、220 |

## Code Review

### 2026-12-30

**Code review complete.** 0 `decision-needed`, 13 `patch`, 0 `defer`, 0 rejected.

BMAD 7.3 独立高强度变更审查。基于 `380be5d73111d9b2db8c5d7983a71bb89641bc77` 的未提交候选，分三个目录审核 16 个文件。审查自身只读，包含控制流、依赖、测试缺口、需求、约束、交接及边界与一次补漏。工作目录为本机仓根，无专用模型，使用相同模型独立会话。审核工具没有执行修复和测试。33 条原始意见按重复与根因归并，明细见本机 `logs/kb/capability-v2.24/triage.json`。以下行号指修订前候选，代码相对 `kb/capabilities/`，测试相对 `kb/tool/tests/`。

- [x] [Review][Patch] F1 明确区分未解析受事、名词和肯定谓词 [v224/behavior224.py:100]
- [x] [Review][Patch] F2 去重保留时序、限定词及不同动作，略过有序列表前缀 [v222/blocks222.py:121]
- [x] [Review][Patch] F3 续述核对动作、数量和频率，重复中间项继承同一组 [v222/blocks222.py:55]
- [x] [Review][Patch] F4 保存封存结果后再标记完成 [v224/measure224.py:70]
- [x] [Review][Patch] F5 依据原件核对正反样本顺序与困难对照 [v224/verify224.py:101]
- [x] [Review][Patch] F6 复核相同输入和有序候选的模型分数 [v224/verify224.py:87]
- [x] [Review][Patch] F7 单列预留名额和实际新增行 [v224/verify224.py:170]
- [x] [Review][Patch] F8 检验满额时多样性选取的结果 [test_rule_retrieval.py:27]
- [x] [Review][Patch] F9 分开检查词法首位相同、不同与缺失 [test_rule_retrieval.py:147]
- [x] [Review][Patch] F10 绑定非空原文对与模型分数 [v224/retrieval224.py:32]
- [x] [Review][Patch] F11 四组分别核对整稿排名与原行依据 [v224/verify224.py:125]
- [x] [Review][Patch] F12 封存完成后检查进度、回执变化 [v224/verify224.py:36]
- [x] [Review][Patch] F13 未选重复行保留位置且不重复计票 [v224/verify224.py:134]

无驳回、延期或需创作者裁决的技术项。
