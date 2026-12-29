---
title: "Gameplay query context"
ticket: 15
status: built
interactive: true
review: high
baseline_revision: "b29fdeab8abc4a60fb2e0f83548689c61568c1ae"
---

# v2.18 单行玩法检索三批验证

[工单 9.15](story-gameplay-query-context.md) · [结果](../../../../../kb/capabilities/v218/REVIEW.md) · [复跑方法](../../../../../kb/capabilities/v218/README.md)

三批代码与计分脚本在 Local 04 本机维护端。首轮新增 24 稿的前十为 10/18，复审后同稿为 11/18。固定 72 稿保持 30/39，对照侵入由 5 降至 1。部分支持目标前十从 15/28 降至 14/28。24 条新稿玩法正例没有整句重合，2 条通用标题对照有重合。暂不更改生产默认配置。

## Verification & AC Proof

下表中全部脚本在 `kb/capabilities/v218`，专项测试行号指 `kb/tool/tests/test_gameplay_context.py`。本地回执根目录为 `logs/kb/capability-v2.18`，第一次复测在 `verified`，最终执行记录在 `final`。数据与模型未复制到工单。

| ID | 实现 | 已执行 | 结果 |
|---|---|---|---|
| E09-REQ-01 | context218.py:154 | 26、54、74 行及 measure-run | 四分支分别运行，按原稿语种固定索引，标签只用于评分 |
| E09-REQ-03 | context218.py:207，score218.py:16 | 131、244 行及 audit | 原行切片、定义 ID、原始证据与引用一致 |
| E09-REQ-06 | context218.py:104、165 | 54、74、100、236 行及 test_capability_v213.Documents.test_local | 单行保留原句首位与双路名额，另验原读取器局部关联 |
| E09-REQ-07 | context218.py:60、145 | 45、66、191、213、228 行及 test_continuation_limits | 无效输入失败，标题和技术说明有拒答路径，例外用例保留原句 |
| E09-REQ-09 | measure218.py:69 | cli-author-zh/en、cli-evaluation-zh/en、verify | 实查 515 和 491 条快照，36 个包通过 |
| E09-REQ-10 | trial218.py:25、65 | 258、285 行及 negative | 到时退出或非零退出不算完成，篡改、缺件和计时异常停止评分 |
| E09-REQ-11 | measure218.py:30、score218.py:107 | screen-sealed、query-overlap、score、comparison.csv | 固定 72 稿与新 24 稿分列，保留首测与同稿复测，工作集按进程统计 |
| INV-1 | context218.py:207 | 四组双模式 CLI | 查询只读。回执写入本机新目录 |
| INV-2 | score218.py:49 | test_open、audit | 重开异常按原合同处理，候选引用逐一匹配 |
| INV-4 | score218.py:43 | legacy217、audit | 固定组原句两路顺序、得分与融合均重现 |
| INV-10 | measure218.py:18 | missing-model、measure-run | 仅访问原有模型与本机资料。缺失不联网回退 |
| INV-11 | measure218.py:40 | screen-sealed、verify | 固定修订和许可随本机清单核查，包中出处未被改写 |
| INV-17 | score218.py:137 | bad-mode、isolation-package、verify | A2Z100 排除包重建字节相同。未进行工作台百稿业务验收 |
| INV-19 | context218.py:207 | 四组 CLI 及 audit | 只返回候选和引用，不自动采纳或改稿 |
| INV-20 | context218.py:207 | 发行包验证与 CLI | 查询不读取评测标注和日志。离线计分另需本机缓存 |
| OKR-1 | test_gameplay_context.py:26 | checks、all | 本项 29 个专项用例，全量 736 项。不外推项目级验收率 |
| OKR-3 | score218.py:161 | negative、wrong-language、bad-mode | 区分拒答、错误及未完成。未重做每快照 100 次的全项目确定性目标 |
| S15A | context218.py:60 | 26、37、159、191、228 行 | 验证标题、内联出处、安装向导和状态比较的区别 |
| S15B | context218.py:104 | 54、66、148、170、205、213 行 | 数值、符号、主体、例外和带标记条件已验 |
| S15C | context218.py:165 | 74、84、94、100、236 行 | 400 组随机与边界样例保留原文名额，前十提升至多两条，最多返回 30 条 |
| S15D | trial218.py:25、score218.py:161 | 旧版回放、measure-run、audit、negative、all | 三次各 768 个结果，复算与终端回执一致 |

## Review

按全局 review-delivery-workflow 及 BMAD 7.3，调用 bmad-agent-po REPLAN、bmad-agent-dev BUILD、bmad-review 边界审查、bmad-code-review high。选择当前会话同级的独立审查上下文，按可用槽位分批。只使用本次基线 `b29fdeab8abc4a60fb2e0f83548689c61568c1ae` 之后的工作树改动。代码不自动提交，用户验收状态保持不变。

1. 需求来源为用户增量要求与 Local 04 PRD v0.2 §2.1。保持 UJ-2、CAP-16、AD-3、AD-7、AD-11 和原分发契约，无新增公开字段。
2. 复用既有计划和架构，实验仅针对单行原稿。原文相邻行承接由现有组件复验。跨仓工作台、全稿采样和 H2 不在本次实施范围。
3. 核对 E09 规格的历史约束、复验边界和技术调用链。保持历史样本、既有分母与定义 ID，未用意图标签修改候选。
4. 架构沿用现有验证链，在独立入口执行。核对项目 22 项与 Epic 11 项要求，保留其他工单状态。
5. PO 在原 Epic 增加独立增量故事，细化时补足占位上限、证据偏移、原始分母、揭晓前锁定和 A2Z100 包与业务复验的区别。
6. 开发前先用旧版复现版本号返回 30 项、双动作只查一次。模块缺失首轮 8 项报错只作开发顺序证明。后续使用独立失败用例确认数值截断、标题判别和安装动作误判。旧输入丢失归档校验、正负号和局部分支边界经复审后修复。追加模型路径、验包脚本绑定、分组开销、超时、原子发布以及错误回执测试。
7. 按阶段 07 对照实际评测、双模式 CLI、全量回归和异常回执。复核材料位于 final/acceptance.md。该证据限技术交接，未代替用户验收。

首轮全量 723/724。v2.13 创作模式 test_uncertain_scope 报 reader_error，旧进程未保留底层异常。原样单测复跑两模式通过。首轮修订全量 733/733，最终全量 736/736，未改老脚本或选择器。未确认首次瞬时异常根因。临时装置的导入错误和缺件构造错误独立留档，均未作为检索失败证据。审核结果与结论详见本地七阶段记录。

## NOT VERIFIED

首次盲测后没有再抽取一组独立样本，未证明复测收益可外推。未测试真实线上并发、其他硬件、上游默认入口或游戏运行时。评分限于单行机制候选，不能替代整稿业务签认。
