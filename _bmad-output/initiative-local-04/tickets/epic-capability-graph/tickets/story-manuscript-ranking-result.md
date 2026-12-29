---
title: "Manuscript ranking"
ticket: 18
status: built
interactive: true
review: "high"
baseline_revision: "89faea6029548fb2ae04e8c5e8ada4f15c7d3439"
---

# 9.18 同语种整稿候选与证据

[工单](story-manuscript-ranking.md) · [评测与判断](../../../../../kb/capabilities/v221/REVIEW.md) · [复验步骤](../../../../../kb/capabilities/v221/README.md)

本机使用仓根目录和 Python 3.12 的 `-B -X utf8` 选项。代码位置相对 `kb/capabilities/v221/`，测试相对 `kb/tool/tests/`。表中任务名对应 `logs/kb/capability-v2.21/` 同名的 `.txt` 与 `.stream`，首行含参数、退出码和耗时。本轮仅验证 9.18 增量，历史 Epic 约束仍由对应存量工单负责。

## Verification & AC Proof

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E09-REQ-01 | worker221.py:12, contrast221.py:28 | anchors-final | 检索进程只接受查询字符串。双语各 152 条。原始标注与 supports 仅在计分端对账 |
| E09-REQ-03 | ranking221.py:117, manuscript221.py:51 | final-focus, comparison-final | 每行候选固定 30 个，版本映射覆盖换入及换出项。缺失或错配即拒绝 |
| E09-REQ-06 | ranking221.py:73 | documents-final | 120 份原稿按两种选行分组，最多各 24 行，每行至多三路。见报告中的实际调用量 |
| E09-REQ-07 | ranking221.py:138, compare221.py:33 | comparison-final | 独立原文、最多三个不同字面的投票，聚合损失与反向进入逐稿分列。无跨行合成 |
| E09-REQ-09 | assess221.py:111 | documents-final, comparison-final | 同语种 CLI 与两套固定发行包。创作及隔离模式分别重开 441 和 46 个不同引用 |
| E09-REQ-10 | assess221.py:59, contrast221.py:86 | final-focus, comparison-final | 回执、范围、文件与批次核对。错快照或错过滤拒绝，非完整批次拒绝通过 |
| E09-REQ-11 | compare221.py:115 | final-run, comparison-final | 固定 120 份、同稿反例 120 条与困难对照 64 条。结果、局限与退回旧入口见报告 |
| INV-1 | manuscript221.py:103 | documents-final | 原件摘要与分组逐一核实，未写入项目 |
| INV-2 | ../v214/check214.py:25、manuscript221.py:75 | check214、documents-final | 两模式旧版本和新版本逐一核对，过期引用返回 version_missing 或隔离包 id_missing，实际候选均保留固定引用 |
| INV-4 | assess221.py:44 | comparison-final | 两种原策略的选行、目标名次、前十证据及反例与历史回执逐项匹配 |
| INV-10 | assess221.py:111 | documents-final | 离线模式，固定本地模型与受信包，在临时目录实测发行读取器 |
| INV-11 | assess221.py:111 | comparison-final | 重开项与发行节点、出处顺序及原件摘要一致 |
| INV-17 | assess221.py:111 | documents-final | 两模式核验各自固定包及错误过滤拒绝。隔离模式中英各抽一份，仅作契约检查 |
| INV-19 | manuscript221.py:57 | final-focus | 无候选返回 unresolved。无自动采用、签认或写稿 |
| INV-20 | manuscript221.py:110 | documents-final | 整稿 CLI 显式接收文件、模式、语言与模型，无历史日志依赖。发行包独立重开 |
| OKR-1 | compare221.py:58 | final-run | 本工单四项有可复核证据，未重算全产品比例 |
| OKR-3 | manuscript221.py:57, assess221.py:111 | final-focus, comparison-final | 核对候选、未决与发行拒绝状态。全产品状态重复 100 次本轮 NOT VERIFIED |
| S18A | ranking221.py:44, test_manuscript_ranking.py:41 | final-focus | 括号标题、表头、正文、围栏、行内代码、参数、语言和章节名额均有覆盖 |
| S18B | ranking221.py:138, test_manuscript_ranking.py:79 | final-focus, documents-final | 字面重复不加权，证据可定位。固定原选行与章节选行分别比较两种聚合 |
| S18C | contrast221.py:57, compare221.py:19 | anchors-final, comparison-final | 前三、前十、前三十、进出、全量与直接反例分母、池外归因和重排顺序已核验 |
| S18D | assess221.py:130 | final-focus, final-run, comparison-final | 26 项专项及 808 项全量通过，无跳过。实际边界为本机 CLI |

## Review

使用 BMAD 7.3 开发高强度复核。未指定专用审查模型，使用独立同模型审查。两名审查者独立检查控制流和跨文件交互，另两名分别核对测试缺口和契约标准。修订后执行一次独立缺口复核。

通过技术复验。首轮确认并修复括号标题残留标记、行内代码误选、配额变动项缺固定引用、检索进程可读判分标注、原分区新聚合未覆盖重开、未实际查询原句、全量负例变动分母错误，以及聚合得失与重排顺序未单独核验。对照检索进程改为只接收字符串，核对每条摘要。独立复核又确认了三项，分别为跨进程向量未共检、带标签配置被当作标题和返回语句被当作动作。修订后 26 项专项、实测双模式、全量及回放通过。无驳回或延期的实质发现。

仅验证本机维护端。工作台默认接入、生产替换、创作者签认、新来源泛化检验均为 NOT VERIFIED。没有更改生产配置、兄弟仓、知识包或远端。
