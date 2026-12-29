---
title: "Graph event retrieval"
ticket: 10
status: built
interactive: true
review: "high"
baseline_revision: "4497898a3c813e8e8dc4cb1426e282ada3c0581b"
---

# 图谱事件检索 v2.12

[实现与运行](../../../../../kb/capabilities/v212/README.md) · [三组对照与审查](../../../../../kb/capabilities/v212/REVIEW.md)

## Verification & AC Proof

本表实现位置相对 `kb/capabilities/v212/`。验证记录相对 `logs/kb/capability-v2.12/`。命令回执的首行包含实际参数、工作目录、退出状态和耗时。终版以 `freeze.json` 为准。公开入口和知识视图未更换。旧 48 稿参与过分析，新 24 稿候选封存后才对开发者开放。

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E09-REQ-05 | events212.py:156 | test_scopes、test_graph_pages_and_scope | 限定 D 档、L2 正文，来源筛选和分页验证通过 |
| E09-REQ-06 | schemas212.py:63、events212.py:112 | test_graph_roles、test_reselect_and_transition | 新路径使用同行原词，含独立有效后行。保留已有续述识别，未见原句仍有漏检 |
| E09-REQ-07 | events212.py:25、56、69、137 | test_shared_scope_and_actors、test_condition_and_voice、test_effect_direction | 两种模式已核并列否定、被动、先后约束、时限与减伤，其他语义误报见专项报告 |
| E09-REQ-08 | check212.py:11 | pairedC | 同模式对照未知状态保留，反例内容除快照绑定外相同 |
| E09-REQ-09 | build212.py:21、47 | rebuildC、verifyC | 双模式从 v2.11 实际复建，与登记摘要相同 |
| E09-REQ-10 | check212.py:11 | trustC、matrixC | 错模式、错快照、缺过滤摘要和错视图均拒绝，篡改归档和改本地回执均不能放行 |
| E09-REQ-11 | metrics212.py:12 | panel、reviewed、parity | 72 份分三组、两个版本和 518 次主评与补查输入，分开报告命中与强组有效率 |
| INV-1 | events212.py:156 | nineC | 白名单 01–06、08–10，仅只读复验，禁止扫描或项目事务 |
| INV-2 | build212.py:21 | matrixC | 固定引用、未知版本及原件缺失分开验证，未换包 |
| INV-4 | schemas212.py:63 | matrixC、test_graph_pages_and_scope | 固定快照同请求两次逐字节复测，分页总数和前缀稳定 |
| INV-10 | build212.py:27 | verifyC | 32 个版本与模式包离线实开通过 |
| INV-11 | check212.py:11 | pairedC | 原件、来源、节点与支持关系全部与同模式父包一致 |
| INV-17 | build212.py:21 | trustC、pairedC | 保持整源排除边界，错锚拒绝，无跨包借用 |
| INV-19 | events212.py:112 | test_graph_roles | 新增行为证据为 related，候选不作等价或签认 |
| INV-20 | build212.py:27 | verifyC、test_no_log_paths_in_release_or_build_tools | 正式读取路径脱离日志与维护端原件 |
| OKR-1 | check212.py:39 | unitC、history | 全量 614 项，另 19 项历史评测结果与基线一致 |
| OKR-3 | metrics212.py:5 | test_denominators、test_review_gap | 无触发返回未知准确率，缺审查不填分 |
| S10A | schemas212.py:37 | test_only_live_direct_edges、test_registered_routes | 28 个定义均有唯一直接绑定，错版本、歧义、无支持边不生成新入口 |
| S10B | events212.py:56 | unitC | 已知方向与分栏反例闭环，全文新增仍有 4 个明确误报与 6 个证据不足 |
| S10C | check212.py:39 | pairedC、nineC、matrixC、panel | 730 条历史对照、九稿离线输入一致性与固定重开通过。两组已见原句分别 13/24 和 1/24 |
| S10D | metrics212.py:12 | reviewed、panel、parity | 新中文 1/12、英文 0/12。综合 39.6，两版一致，未证明泛化提升 |

## Review

BMAD 开发内审 high，四个独立角色加一次独立终审补查，均由当前会话同级审查者执行。控制流、跨文件、测试与契约意见互有重合。有效问题按根因修订并复测。不存在因满分目标追加的条件。

- `red.txt` 记录旧包缺少新行为，部分旧候选缺乏行为行号。`preview.txt` 记录初次临时包错误，后续改用正式构建器。`pairedA.txt` 捕获范围攻击正例丢失，保留原断言。`redB.txt`、`redC.txt` 覆盖否定、首个无效候选抢占、选择者、减伤、维修、角色和中英文分栏。`conditionB.txt` 补查时序与主被动。
- `unitB.txt` 处于修订交叠期，不作为验收凭据。`rebuildB.txt` 原因是新输入与旧锚不匹配。`unitC.txt`、`pairedC.txt`、`rebuildC.txt`、`verifyC.txt` 绑定终版。确认冻结文件在测试后未改变。
- 初次评分启动失败保留在 `measure.txt`，另行提供 ZIP 读取函数，不改评分和候选。样本选择和旧公式继承上轮。强组复核限于原句和非机制对照。全文新增与移除单列。没有被否决的实质问题。无额外的发布决定。

## NOT VERIFIED

未切换 Local 01 默认包，未向 HTTP 或工作台部署。未重新人工标注所有未变候选。独立集为本地定向选择，含 22 份游戏级设计和两份较窄范围的资料。旧综合公式对小样本敏感。未验证未登记的历史曝光。未新增来源、Embedding、原子模块、H2 或 i18n。用户签认及采用决定保留。

代码行数相对上轮工作区统计，构建与运行 +421/-0，验证、指标和测试 +340/-2，未计入文档与数据包。
