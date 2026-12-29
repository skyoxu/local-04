---
title: "Chinese definition catalog"
ticket: 12
status: built
interactive: true
review: "high"
baseline_revision: "c9a995a4874dbc7b4abcec9706fe937006718803"
---

# v2.14 中文定义与关联机制

[工单 9.12](story-chinese-definition-catalog.md) · [数据入口与回退](../../../../../kb/capabilities/v214/README.md) · [同语种复测](../../../../../kb/capabilities/v214/REVIEW.md)

## Verification & AC Proof

Windows，Python 3.12，基线为已推送的 v2.13（c9a995a4）。本轮技术候选的创作快照为 `kbc-ca262d823e2a2267c68102b8`，隔离快照为 `kbc-8455848da2951bf67dfdb435`。实现位置相对 `kb/capabilities/v214/`，测试文件在 `kb/tool/tests/`。本机回执在 `logs/kb/capability-v2.14/delivery/`。执行记录 txt 首行给出命令与进程结果，stream 保留原始输出。复核清单 `ledger.json` 的 SHA-256 为 `c5bdfcdd1e0b9729fe852aac6ec0653c1633419d2081aa3739c37130dbe635d1`。

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E09-REQ-01 | build214.py:47、95 | test_complete、test_directed_relations | 两模式原有 ID 集与各自父包完全一致，按方向、类型、依据与多重关系逐条核对 |
| E09-REQ-03 | build214.py:35、47、132 | test_complete、check | 原 506 条 0.1.0 和 9 条 0.1.1 各进一个补丁版本，错键、漏项、重复与错版拒绝 |
| E09-REQ-08 | build214.py:154、check214.py:47 | check、test_complete | 新引用反例可读，原件、父项与内容保留，未收录返回 unknown |
| E09-REQ-09 | build214.py:166、196、205 | rebuild、verify | 从两个同模式 v2.13 固定包复建，回执和归档逐字节匹配，登记的 36 包实开核验通过 |
| E09-REQ-10 | check214.py:47、89 | check、test_modes | 拒绝错模式、错快照、错过滤指纹、篡改和重封，创作专属内容未混入隔离包 |
| E09-REQ-11 | evaluate214.py:36、183 | fields、paired、proof | 固定样本、分语种索引，临时候选与登记路径两次完整评分文件一致 |
| INV-1 | check214.py:25 | check、compat | 临时目录实际调用双模式读取器。旧版的 60 项黑箱测试在新包上通过 |
| INV-2 | check214.py:47 | check | 原包与新包分别打开对应版本，错误版本、不可见 ID 不替换 |
| INV-4 | evaluate214.py:120、165 | paired、proof | 旧结果的候选顺序复现，当前固定输入重跑相同 |
| INV-10 | build214.py:166、check214.py:25 | rebuild、check | 仅用固定父包和本地条目重建，固定包可离线读取 |
| INV-11 | build214.py:47、95 | test_complete、test_directed_relations | 原条目除版本及摘要指纹外保留原字段，关系证据键及定位未变 |
| INV-17 | build214.py:35、95 | test_modes、check | 评测侧独立 491 条，排除 24 条创作专属定义，限时挑战未带入创作侧专属支持边 |
| INV-19 | build214.py:87、95 | test_terms、test_advisory、test_reader | 词目保留歧义，532 条建议保留条件，正文弱证据不自动成为强提示，未切换默认入口 |
| INV-20 | build214.py:196 | verify、test_algorithm_preserved | 发布目录包含两套独立固定包。无新增读取器依赖，模型与样本不入包 |
| OKR-1 | test_capability_v214.py:21、77 | suite0、proof | 本次 4 项验收要求逐条有证据，不代替全项目签认 |
| OKR-3 | check214.py:47、evaluate214.py:165 | check、paired | 区分缺失 ID、缺失版本和反例未知，验证固定输入一致性，未改变既有公共状态集合 |
| S12A | build214.py:22、95、132 | test_complete、test_directed_relations、proof | 中文四项 515/515，643 个别名，503 条支持边，2,015 条定义间关系。15 条两种直接关联都没有，保留机制说明 |
| S12B | check214.py:25、47、89 | test_terms、test_reader、check、compat | 1,144 个创作侧词目、1,060 个隔离侧词目，13 个歧义词保留多值。错版与反例拒绝符合预期 |
| S12C | evaluate214.py:86、137、152 | test_algorithm_preserved、check、paired、proof | 内容 68.8，配对两组前十各 11/14。原稿中文 6/7、英文 5/7。负控过滤后配对各 18/24 有候选，11 条英文定义无别名 |
| S12D | test_capability_v214.py:170、check214.py:89 | all、verify、proof | 全量 67 + 74 + 540 = 681 项均执行通过，未跳过，另有 60 项新包兼容回放。审核与边界见下文 |

## Review

- 01 需求与 02 PRD。根据用户指示，先核验 v2.13 主分支提交，再扩充同一批 515 条定义，复用 Local 04 v0.2、现行 PRD 的能力分层与候选约束。未重新生成整套需求。
- 03 规格及 04 架构。沿用 CAP-16、E09 与 ADR-0040、0042、0045。按同 ID、新补丁版、同模式可信父包、重绑反例和可回退旧快照落实。无新增公开命令。
- 05 票据。采用 BMAD 7.3 的 bmad-agent-po REPLAN、TICKETS，更新 E09、工单 12 与票据树。01–05 用 bmad-review 的 edge-case-hunter 复核，明确命中分母、全部有向边和英文别名缺项。原生 status 与 trace 复核无悬空项。
- 06 实施。bmad-agent-dev BUILD，高强度内审，commit=none，orchestrator=false。初始缺包红灯见上级 before.txt。first-tests.txt 指出模式差异，已针对限时挑战核对两侧各自支持边。初次评分加载结构片段时缺少 re，上级 paired.txt 留存失败，后按已有上下文加载。
- 初版把新词直接加入 translations。上级 compat-initial.txt 显示两模式对“吸收 0 点伤害”的错误强提示。改为原正文词集合不变，包内独立精确词目表，新增负例及有效吸收正例。内审补全建议关系依据、读取和篡改检查，修订首领弱点、失败线、感知边界及攀附条件，补上实测断言。此前草案、final 目录和断线未完成全量的 verified 目录不作为本轮终版证据。
- 复测使用相同协议与 24 份原稿。打分由两次本机推理和独立逐项复算核对，查询和原始出处不入库。旧测试类显式选择登记的新快照，在临时目录解包后调用原有命令。原版入口仅用于回归，计分来自独立同语种语料。

- 旧版译名没有独立中文别名栏。追加字段统计时对旧版直接访问新字段，scores 与 repeat 均遇到 KeyError，未用于计分。新版中文别名缺项为零，旧版中文以不适用返回。复核脚本初次加载漏定义证据目录变量，已补充。完整回归先核对原始冻结指纹，其后只变动独立评测程序的缺项统计。两个清单分别见 freeze.json 和 post-freeze.json。登记路径重跑同语种评测、边界与固定版本复验，独立核对新旧索引、可达数、名次、原稿组和负控。
- 07 本机技术核验。Windows 本机工作区，使用双模式真实离线包和命令行消费者，原始输入依赖上一轮许可缓存。此次未运行 Local 01 或 Local 02 业务验收。当前记录限定为本仓技术交付，未变更用户验收状态。

## Code Review

### 2026-12-29

**Code review complete.** 0 `decision-needed`, 6 `patch`, 0 `defer`, 0 rejected.

BMAD 7.3 bmad-code-review 高强度，change / sharded，基线 c9a995a4874dbc7b4abcec9706fe937006718803，审查本地未提交增量。审查选择 handoff，未从审查直接修改文件。实施侧接收后复验。复审未发现新增问题。内审和独立审查使用本会话同级模型，新上下文分批覆盖执行路径、跨文件依赖、验证缺口、需求解读、仓库规则、双模式完整性、跨目录调用及最终遗漏。报告只作审阅对象。

- [x] [Review][Patch] F1 移除旧版构建目录在导入阶段对创作材料的依赖 [kb/capabilities/v29/build29.py:23] [kb/capabilities/v210/build210.py:21]。修前在仅提供隔离输入的进程缺少 v2.9 词表，见上级目录的 verified/boundary-before.txt。指纹计算推迟至显式选择旧版输出目录时，两个旧版检查入口同步采用。boundaries、build29、build210 和 post-fields 已验证。
- [x] [Review][Patch] F2 补充语料组成、邻接排除、目标可达但未进入前十的测试 [kb/capabilities/v214/check_boundaries214.py:58]。proof 独立重算每个目标的可达性。
- [x] [Review][Patch] F3 核准评测文件路径与摘要 [kb/capabilities/v214/REVIEW.md:52]。当前指向 delivery 下的正式路径，旧目录不再作终版证明。
- [x] [Review][Patch] F4 标注当前回执中继承的历史审核文件，按 previous 核查 [kb/capabilities/v214/build214.py:189]。history 核对两个模式共 515、491 个原审核引用和 216、206 个台账定义。
- [x] [Review][Patch] F5 修正同时尝试移动、共同作用、轨道设计、格挡余伤等语义 [kb/capabilities/v214/shared.psv:5,57,66,139,208,220,253,483] [kb/capabilities/v214/ogm.psv:82]。双模式重建，正文触发集合保持原样。
- [x] [Review][Patch] F6 分开单独加入摘要及继续加入上层名称的对照 [kb/capabilities/v214/evaluate214.py:101]。与只看标题相比，两组只加摘要即各多命中 3 个前十目标。再加上层名称未继续增加前十总数。参见同语种复测。

## 阶段七独立复核

采用 bmad-review 的 edge-case-hunter 对照工单、验收结果、同语种报告和本轮 delivery 证据。独立复核无新增遗漏。核对 21 份实现及发布文件、46 份本机证据文件和两个冻结点，唯一后续代码差异是独立评分工具对旧口径的别名缺项处理。主回归 681 项均有唯一成功终态。登记版逐项复跑与独立副本的评分文件完全相同。E09 原生追溯中 9.12 的 missing_ids 与 missing_context 均为空，票据为 built，等待用户验收。

## NOT VERIFIED

同稿互译仅覆盖机制句和负控。样本沿用本地 24 份旧稿，未独立重标全稿、逐条进行外部人工语言签认或验证未见稿泛化。没有在正式读取器中启用模型，中文词目读取使用同 ID 的视图，未改变公开检索、排序或自动触发行为。未新增知识来源、解锁 H2、引入 i18n、切换其他仓库默认包或替代作者签认。
