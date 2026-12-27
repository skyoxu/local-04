# Local 04 需求与实现对账 · BMAD 7.3

2026-12-27 · 工作区候选，基于 `f7630cfa61b3010165958524ba728d70fadfc966`。本记录用于复核和交接。没有变更正式目录指针、采纳、签认或消费者的信任清单。

## 核对范围

依据 [v0.2](../../local-04-knowledge-prd-v0.2.md) 和后续批准的增量。按 [v0.1](../../local-04-knowledge-prd-v0.1.md) 原表及[原流程图](../../local-04-knowledge-flows.pdf)保留 19 个场景。第 14 项拆为冒烟与导出两行。母文档与早期 Local 01 副本保留作来源追溯。实际接入以本机消费端与[固定来源记录](../../docs/workflows/local-04-reader-compatibility.md)为准。

沿 [PRD](prd-local-04/prd-local-04.md) 的验收编号查 [规格](initiative-local-04.md) 和 [架构](arch-spine-local-04/arch-spine-local-04.md)，再看[票据索引](tickets/tickets.toml)及下表。保留[首轮对账](requirements-reconciliation.md)和[交付记录](delivery-report.md)。历史 7 个 Epic、20 个 Story 和 137 条要求原样追溯。新增 8 个 Epic、18 个 Story、64 条要求。共 22 项能力、15 个 Epic、38 个 Story、201 条要求。

新增票据用于记录已有实现及后续复验。只有 [11.1 本次修复](tickets/epic-module-integration/tickets/story-resource-closure-result.md)在本轮进入 BUILD。其余 17 张保留 backlog，不能据此推断产品未实现。旧票不补写历史执行记录，built 与创作者签认分别统计。OQ-12 的分档仍是提议。

## 原始场景和验收证据

下表链接到具体测试文件，测试通过范围以文末执行记录为限。④提供方、①设计端和②工程端分别判定。

| 原编号 | 初始 Story | 增量 Story | 回归入口 | 结论与边界 |
|---|---|---|---|---|
| UAC-01 新项目只取得④ | [1.1](tickets/epic-catalog-core-readonly-query/tickets/story-maintainer-snapshots-the-catalog-and-anyone-reopens-a-pinned.md)、[2.1](tickets/epic-gdscript-template-setup-guide/tickets/story-template-source-imports-and-passes-the-windows-headless-smok.md)、[4.1](tickets/epic-modules-recipes/tickets/story-developer-opens-the-score-display-module-and-runs-its-minima.md) | [10.1](tickets/epic-m00-languages/tickets/story-pinned-templates.md)、[11.2](tickets/epic-module-integration/tickets/story-host-control.md) | [open](../../kb/tool/tests/test_open.py)、[score](../../kb/tool/tests/test_score.py) | 固定重开、计分实机与模块投影通过。①视觉已核准固定检出。②模板已核准固定检出及由它生成的独立导出 |
| UAC-02 只打开建仓指引 | [2.4](tickets/epic-gdscript-template-setup-guide/tickets/story-developer-reads-the-setup-and-single-project-gdd-guide-read.md) | [10.1](tickets/epic-m00-languages/tickets/story-pinned-templates.md) | [setup_guide](../../kb/tool/tests/test_setup_guide.py) | 建仓指引回归，保留待重构标识 |
| UAC-03 雾港与钟楼、④仓用于雾港 | [2.4](tickets/epic-gdscript-template-setup-guide/tickets/story-developer-reads-the-setup-and-single-project-gdd-guide-read.md) | [10.1](tickets/epic-m00-languages/tickets/story-pinned-templates.md) | [setup_guide](../../kb/tool/tests/test_setup_guide.py) | ④只提供项目指引。M01 有实作，双项目接收与离线完整重导未在本轮重跑 |
| UAC-04 ①与②查询同一原句 | [1.2](tickets/epic-catalog-core-readonly-query/tickets/story-query-returns-deterministic-explainable-read-only-candidates.md)、[1.3](tickets/epic-catalog-core-readonly-query/tickets/story-local-01-and-local-02-verify-the-contract-against-one-shared.md)、[3.1](tickets/epic-capability-terms-visual-refs/tickets/story-local-01-and-local-02-compare-capability-terms-with-sources.md)、[3.2](tickets/epic-capability-terms-visual-refs/tickets/story-visual-column-opens-a-sourced-visual-reference.md) | [8.1](tickets/epic-gdd-postcheck/tickets/story-reopen-gdd.md)、[8.2](tickets/epic-gdd-postcheck/tickets/story-exclude-a2z.md)、[9.1](tickets/epic-capability-graph/tickets/story-layer-graph.md)、[9.2](tickets/epic-capability-graph/tickets/story-query-behavior.md) | [shared_contract](../../kb/tool/tests/test_shared_contract.py)、[capability](../../kb/tool/tests/test_capability.py)、[gdd_views](../../kb/tool/tests/test_gdd_views.py)、[visual_ref](../../kb/tool/tests/test_visual_ref.py) | 18 例、视觉三态及辅助词条。T08 有效配对数另列，①②默认入口的跨段反例与相邻正例已复验 |
| UAC-05 ①签认融合设计，②工程选型 | [5.1](tickets/epic-skeletons-presets-type-guides/tickets/story-local-02-finds-the-24-type-guides-with-sources-and-known-gap.md)、[5.3](tickets/epic-skeletons-presets-type-guides/tickets/story-local-02-replays-h2-skeleton-decisions-against-a-synthetic-f.md) | [8.1](tickets/epic-gdd-postcheck/tickets/story-reopen-gdd.md)、[12.1](tickets/epic-guide-profiles/tickets/story-bilingual-guides.md)、[12.2](tickets/epic-guide-profiles/tickets/story-profile-links.md)、[13.1](tickets/epic-mechanic-composition/tickets/story-compose-plan.md)、[13.2](tickets/epic-mechanic-composition/tickets/story-pairing-policy.md)、[14.1](tickets/epic-document-behavior/tickets/story-hybrid-rank.md)、[14.2](tickets/epic-document-behavior/tickets/story-passage-chains.md)、[14.3](tickets/epic-document-behavior/tickets/story-control-scope.md) | [h2](../../kb/tool/tests/test_h2.py)、[mechanics](../../kb/tool/tests/test_mechanics.py) | 零引用合法，设计证据仍必需。H2 仅隔离夹具，未解锁 |
| UAC-06 从官方 Demo 拆一张模块卡 | [4.1](tickets/epic-modules-recipes/tickets/story-developer-opens-the-score-display-module-and-runs-its-minima.md) | [11.1](tickets/epic-module-integration/tickets/story-resource-closure.md)、[11.2](tickets/epic-module-integration/tickets/story-host-control.md) | [score](../../kb/tool/tests/test_score.py)、[module_contract](../../kb/tool/tests/test_module_contract.py) | 计分最小宿主、复制、引擎采集通过。未新增原子模块 |
| UAC-07 配方版本可独立重开 | [4.2](tickets/epic-modules-recipes/tickets/story-developer-reopens-the-timer-score-recipe-and-local-02-checks.md) | 沿用首轮 | [recipe](../../kb/tool/tests/test_recipe.py) | 固定配方、缺档及版本校验通过 |
| UAC-08 交付前按任务范围接入 | [4.2](tickets/epic-modules-recipes/tickets/story-developer-reopens-the-timer-score-recipe-and-local-02-checks.md) | [11.2](tickets/epic-module-integration/tickets/story-host-control.md) | [recipe](../../kb/tool/tests/test_recipe.py) | 交给②。④仅核验配方引用，未验 H4 或批次执行 |
| UAC-09 F3 直接采用单个模块 | [4.1](tickets/epic-modules-recipes/tickets/story-developer-opens-the-score-display-module-and-runs-its-minima.md)、[4.2](tickets/epic-modules-recipes/tickets/story-developer-reopens-the-timer-score-recipe-and-local-02-checks.md) | [11.2](tickets/epic-module-integration/tickets/story-host-control.md) | [recipe](../../kb/tool/tests/test_recipe.py)、[score](../../kb/tool/tests/test_score.py) | 实测分数 7→9，重复连接只留一条。②项目采用另验 |
| UAC-10 F3 采用组合配方 | [4.2](tickets/epic-modules-recipes/tickets/story-developer-reopens-the-timer-score-recipe-and-local-02-checks.md) | [11.1](tickets/epic-module-integration/tickets/story-resource-closure.md)、[11.2](tickets/epic-module-integration/tickets/story-host-control.md) | [recipe](../../kb/tool/tests/test_recipe.py)、[module_contract](../../kb/tool/tests/test_module_contract.py) | 计时配方通过，拒绝缺版本、环和路径冲突 |
| UAC-11 同一配方两种项目接法 | [4.2](tickets/epic-modules-recipes/tickets/story-developer-reopens-the-timer-score-recipe-and-local-02-checks.md) | [11.2](tickets/epic-module-integration/tickets/story-host-control.md) | [recipe](../../kb/tool/tests/test_recipe.py) | 实跑配方；两个真实项目如何接入由②验收 |
| UAC-12 有动画或声音的视觉反馈 | [3.2](tickets/epic-capability-terms-visual-refs/tickets/story-visual-column-opens-a-sourced-visual-reference.md)、[4.3](tickets/epic-modules-recipes/tickets/story-feedback-module-samples-animation-by-caller-clock-and-stays.md) | [11.2](tickets/epic-module-integration/tickets/story-host-control.md) | [feedback](../../kb/tool/tests/test_feedback.py) | 无头回放、静音和重复采样。未做本轮真人听感与画面验收 |
| UAC-13 ②查询工具或官方排错 | [6.1](tickets/epic-tool-catalog-troubleshooting/tickets/story-local-02-filters-engine-tools-by-operation-and-environment-w.md)、[6.2](tickets/epic-tool-catalog-troubleshooting/tickets/story-local-02-looks-up-official-troubleshooting-by-chinese-sympto.md) | 沿用首轮 | [tools](../../kb/tool/tests/test_tools.py)、[troubleshooting](../../kb/tool/tests/test_troubleshooting.py) | 工具目录、官方来源与排错查询通过 |
| UAC-14a ②采用通用工程骨架（冷烟） | [2.1](tickets/epic-gdscript-template-setup-guide/tickets/story-template-source-imports-and-passes-the-windows-headless-smok.md)、[2.2](tickets/epic-gdscript-template-setup-guide/tickets/story-maintainer-packs-verifies-and-registers-the-template-determi.md) | [10.1](tickets/epic-m00-languages/tickets/story-pinned-templates.md)、[10.2](tickets/epic-m00-languages/tickets/story-extensions.md) | [template_source](../../kb/tool/tests/test_template_source.py)、[managed_template](../../kb/tool/tests/test_managed_template.py) | 两语言固定来源实际可读。模板指针与冒烟负例复测，工程实跑沿用发行记录 |
| UAC-14b ②采用通用工程骨架（导出） | [2.3](tickets/epic-gdscript-template-setup-guide/tickets/story-two-sibling-projects-and-a-sample-existing-game-export-and-l.md) | [10.1](tickets/epic-m00-languages/tickets/story-pinned-templates.md) | [exports](../../kb/tool/tests/test_exports.py) | 自动测试覆盖导出顺序和错误状态。本轮未新做双工程 EXE 交付 |
| UAC-15 已有游戏仅采用导出预设 | [2.3](tickets/epic-gdscript-template-setup-guide/tickets/story-two-sibling-projects-and-a-sample-existing-game-export-and-l.md) | [10.1](tickets/epic-m00-languages/tickets/story-pinned-templates.md)、[10.2](tickets/epic-m00-languages/tickets/story-extensions.md) | [exports](../../kb/tool/tests/test_exports.py) | 受控更新用例通过，既有用户工程接收另验 |
| UAC-16 两个不同宿主采用同一条目 | [1.1](tickets/epic-catalog-core-readonly-query/tickets/story-maintainer-snapshots-the-catalog-and-anyone-reopens-a-pinned.md)、[4.1](tickets/epic-modules-recipes/tickets/story-developer-opens-the-score-display-module-and-runs-its-minima.md) | [11.2](tickets/epic-module-integration/tickets/story-host-control.md) | [admin_snapshot](../../kb/tool/tests/test_admin_snapshot.py)、[score](../../kb/tool/tests/test_score.py) | 版本固定、双宿主隔离，未测试新的目标工程 |
| UAC-17 ②为同一需求选模块、适配或自建 | [1.2](tickets/epic-catalog-core-readonly-query/tickets/story-query-returns-deterministic-explainable-read-only-candidates.md)、[4.1](tickets/epic-modules-recipes/tickets/story-developer-opens-the-score-display-module-and-runs-its-minima.md) | [11.2](tickets/epic-module-integration/tickets/story-host-control.md) | [query](../../kb/tool/tests/test_query.py)、[score](../../kb/tool/tests/test_score.py) | 检索和适用范围可查。②选择和采用记录未签认 |
| UAC-18 预设冲突触及设计 | [5.2](tickets/epic-skeletons-presets-type-guides/tickets/story-local-02-queries-candidate-skeletons-and-light-presets-with.md)、[5.3](tickets/epic-skeletons-presets-type-guides/tickets/story-local-02-replays-h2-skeleton-decisions-against-a-synthetic-f.md) | [12.2](tickets/epic-guide-profiles/tickets/story-profile-links.md)、[13.1](tickets/epic-mechanic-composition/tickets/story-compose-plan.md)、[13.2](tickets/epic-mechanic-composition/tickets/story-pairing-policy.md)、[14.2](tickets/epic-document-behavior/tickets/story-passage-chains.md)、[14.3](tickets/epic-document-behavior/tickets/story-control-scope.md) | [mechanics](../../kb/tool/tests/test_mechanics.py)、[h2](../../kb/tool/tests/test_h2.py) | 保留设计冲突与候选，工程裁决和真实 H1 重签分属②① |
| UAC-19 已采用条目退役与升级 | [1.1](tickets/epic-catalog-core-readonly-query/tickets/story-maintainer-snapshots-the-catalog-and-anyone-reopens-a-pinned.md)、[1.2](tickets/epic-catalog-core-readonly-query/tickets/story-query-returns-deterministic-explainable-read-only-candidates.md)、[7.1](tickets/epic-admin-maintenance-publish/tickets/story-admin-retires-or-publishes-an-entry-through-a-decision-recor.md)、[7.3](tickets/epic-admin-maintenance-publish/tickets/story-all-delivered-gdscript-passes-the-full-host-boundary-scan.md) | [9.3](tickets/epic-capability-graph/tickets/story-offline-bundles.md) | [admin_archive](../../kb/tool/tests/test_admin_archive.py)、[admin_decide](../../kb/tool/tests/test_admin_decide.py)、[open](../../kb/tool/tests/test_open.py) | 发布、退役、缺件和历史重开回归。改版须显式选择，未重签外部交付件 |

## v0.2 的五项重点回归

| 编号 | 相关增量票据 | 结果与限制 |
|---|---|---|
| R02-01 | [11.2](tickets/epic-module-integration/tickets/story-host-control.md) | 计分条目原件摘要均为 `89e947ad…faf49`。旧快照无新投影，迁移后投影存在，未回填。 |
| R02-02 | [8.2](tickets/epic-gdd-postcheck/tickets/story-exclude-a2z.md)、[9.1](tickets/epic-capability-graph/tickets/story-layer-graph.md)、[9.2](tickets/epic-capability-graph/tickets/story-query-behavior.md)、[9.3](tickets/epic-capability-graph/tickets/story-offline-bundles.md)、[15.1](tickets/epic-assessment-integrity/tickets/story-frozen-pairs.md)、[15.2](tickets/epic-assessment-integrity/tickets/story-blind-strata.md) | 20 份包离线校验，v2.5 和 v2.6 的 author 快照相同，仍按各版回执分开。② 分别核准 v2.6 与 gdd-v1，见[协议、用途、模式及回执](../../docs/workflows/local-04-reader-compatibility.md#消费端版本和正式包身份)。隔离包禁止 A2Z 来源和派生内容。 |
| R02-03 | [12.1](tickets/epic-guide-profiles/tickets/story-bilingual-guides.md)、[12.2](tickets/epic-guide-profiles/tickets/story-profile-links.md)、[13.1](tickets/epic-mechanic-composition/tickets/story-compose-plan.md)、[13.2](tickets/epic-mechanic-composition/tickets/story-pairing-policy.md)、[14.3](tickets/epic-document-behavior/tickets/story-control-scope.md) | 44 份指南、39 个骨架与 6 个轻预设、114 条关联和 16 种组合。检索推导不产生正式主项。 |
| R02-04 | [11.1](tickets/epic-module-integration/tickets/story-resource-closure.md)、[11.2](tickets/epic-module-integration/tickets/story-host-control.md) | 资源循环、脚本追溯、同一字体与许可、间接依赖、复制冲突和宿主接线分别验证。实机验两模块。 |
| R02-05 | [10.1](tickets/epic-m00-languages/tickets/story-pinned-templates.md)、[10.2](tickets/epic-m00-languages/tickets/story-extensions.md) | 固定检出及其独立导出均可读取。② 的 `origin.lifecycle` 保留历史 `candidate`，`origin.publication_evidence` 另核 `kbs-f328bb9082a962b0` 的发布决定。两语言各验配套 v1、v2，仅恢复该语言的文件，四组缺件和错误摘要均停止。当前独立导出自检可读，②按既有白名单拒绝。 |

## 增量需求逐条追溯

每个章节从 v0.2 位置和能力编号进入 Epic，再逐条定位 Story、正反例和实物。E11 的授权范围是补齐现有模块的检查。测试中的变体均在临时目录。

### [E08 GDD 事后核对与隔离](tickets/epic-gdd-postcheck/epic-gdd-postcheck.md)

CAP-15 · v0.2 §2.1、2.2、8.1 · 从已保存原段查明资料出处，独立重开创作或评测视图

[8.1 原稿核对与视觉回查](tickets/epic-gdd-postcheck/tickets/story-reopen-gdd.md) · UAC-04 UAC-05 · [ADR-0037](../../docs/adr/ADR-0037-local-kb-consumer-baseline.md)、[ADR-0039](../../docs/adr/ADR-0039-local-gdd-isolated-views.md)

实物见 [read_view.py](../../kb/gdd/read_view.py)、[reopen.py](../../kb/tool/local_kb/reopen.py)。回归见 [shared_contract](../../kb/tool/tests/test_shared_contract.py)、[result_contract](../../kb/tool/tests/test_result_contract.py)、[gdd_views](../../kb/tool/tests/test_gdd_views.py)、[visual_ref](../../kb/tool/tests/test_visual_ref.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E08-REQ-01 | 提交原稿中拒收物品的句子 | GDD 读取器返回带来源的候选 | 核对拒收与销毁差异，不改变调用方原句 |
| E08-REQ-02 | 按历史快照打开视觉引用 | 只读入口按固定条目返回来源或缺件状态 | 重开版本与请求一致，旧快照不附新投影 |
| E08-REQ-03 | 指定快照缺失 | 读取器报告 snapshot_missing | 退出码 3，未使用当前快照 |
| E08-REQ-04 | 回放 18 个共享样例 | 复验程序逐例比对十类状态及退出码 | 检查清单及重复运行结果，无自动刷新 |

[8.2 全源清点和派生隔离](tickets/epic-gdd-postcheck/tickets/story-exclude-a2z.md) · UAC-04 R02-02 · [ADR-0039](../../docs/adr/ADR-0039-local-gdd-isolated-views.md)

实物见 [projection.py](../../kb/gdd/projection.py)、[verify_a2z.py](../../kb/gdd/verify_a2z.py)。回归见 [gdd_views](../../kb/tool/tests/test_gdd_views.py)、[offline_releases](../../kb/tool/tests/test_offline_releases.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E08-REQ-05 | 按固定修订清点五源 | 维护端按来源记录原始分母、排除与保留理由 | 对照冻结清单和出处，不把压缩包数当任务数 |
| E08-REQ-06 | 直接或传递来源包含 A2Z | 隔离构建在生成评测视图、索引和打分前排除污染项 | 核对排除整源、重复、传递和混合关系后才建索引、打分、排序和截断 |
| E08-REQ-07 | 过滤依据缺失或错误 | 读取器停止隔离评测 | 拒绝错误过滤摘要，不能改查作者包 |
| E08-REQ-08 | 比较两个交付视图 | 校验器分别检查快照和过滤摘要 | 创作仍含五源，隔离结果只含四源 |


### [E09 分层能力图与离线分发](tickets/epic-capability-graph/epic-capability-graph.md)

CAP-16 · v0.2 §2.1、2.2、6、8.1 · 从词条追到层级、适用范围与可比较的行为证据

[9.1 分层、作用域与出处反查](tickets/epic-capability-graph/tickets/story-layer-graph.md) · UAC-04 R02-02 · [ADR-0040](../../docs/adr/ADR-0040-capability-views.md)、[ADR-0041](../../docs/adr/ADR-0041-granularity-and-scope.md)、[ADR-0042](../../docs/adr/ADR-0042-material-review.md)

实物见 [layers.py](../../kb/capabilities/layers.py)、[scopes.py](../../kb/capabilities/v21/scopes.py)、[reader22.py](../../kb/capabilities/v22/reader22.py)。回归见 [capability_v2](../../kb/tool/tests/test_capability_v2.py)、[capability_v21](../../kb/tool/tests/test_capability_v21.py)、[capability_v22](../../kb/tool/tests/test_capability_v22.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E09-REQ-01 | 同一容器内存在不同触发或拒绝条件 | 分层视图按行为证据区分独立定义和实例 | 反查定义、实例和原文位置，原键可找回 |
| E09-REQ-02 | 局部作用域与全局默认值重叠 | 范围读取器保留明确选择的依据 | 缺失作用域不默许替换，冲突留待决定 |
| E09-REQ-03 | 目标定义或证据版本不匹配 | 核验器拒绝引用 | 断链、重复键与旧版本替代均不可通过 |
| E09-REQ-04 | 复核 v2.2 物料 | 复审台账保留 424 个原键的核对结论，逐模式核直接证据、有效继承和去重并集 | 按 v22/README.md 的固定口径核对。引用并集 8054/9969，有关联图 1388/1401。排除无依据继承，按图去重 |

[9.2 区分作品名、行为证据与反例](tickets/epic-capability-graph/tickets/story-query-behavior.md) · UAC-04 R02-02 · [ADR-0043](../../docs/adr/ADR-0043-query-evidence.md)、[ADR-0044](../../docs/adr/ADR-0044-bounded-evidence.md)、[ADR-0045](../../docs/adr/ADR-0045-definition-contrast.md)

实物见 [ranking.py](../../kb/capabilities/v23/ranking.py)、[evidence.py](../../kb/capabilities/v24/evidence.py)、[contrast.py](../../kb/capabilities/v26/contrast.py)。回归见 [capability_v23](../../kb/tool/tests/test_capability_v23.py)、[capability_v24](../../kb/tool/tests/test_capability_v24.py)、[mechanism_quality](../../kb/tool/tests/test_mechanism_quality.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E09-REQ-05 | 仅给出作品名 | 查询入口把作品反查与机制命中分开 | 显式查作品保留来源，标题不证明规则等价 |
| E09-REQ-06 | 相邻两行有相同对象和明确承接 | 行为读取器关联可追溯的动作、频率与效果 | 检查单位与生命周期，弱相关只展示证据 |
| E09-REQ-07 | 换主语、否定、例外、空行或范围改变 | 读取器停止跨行合并 | 不以另一对象的周期补足持续效果 |
| E09-REQ-08 | 定义缺少可选反例 | 反例查询返回未知 | 有记录才区分行为不同、证据不足、可共存，构造例有标记 |

[9.3 离线重开双模式固定包](tickets/epic-capability-graph/tickets/story-offline-bundles.md) · UAC-19 R02-02 · [ADR-0045](../../docs/adr/ADR-0045-definition-contrast.md)

实物见 [verify.py](../../kb/releases/verify.py)、[check25.py](../../kb/capabilities/v25/check25.py)、[check26.py](../../kb/capabilities/v26/check26.py)。回归见 [offline_releases](../../kb/tool/tests/test_offline_releases.py)、[mechanism_quality](../../kb/tool/tests/test_mechanism_quality.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E09-REQ-09 | 请求固定版本与模式 | 分发校验器按可信清单逐层核验回执、包和读取器 | 两个模式使用各自摘要，删除运行日志不影响分发读取 |
| E09-REQ-10 | 错模式、重封包或反例绑定失效 | 校验器拒绝该输入 | 不静默改选其他版本、模式或通用目录 |
| E09-REQ-11 | 独立验包 | 复验记录区分版本、模式及快照 | 验证 gdd-v1、v2.0 三种规模到 v2.6 的双视图 |


### [E10 M00 双语言模板与配套](tickets/epic-m00-languages/epic-m00-languages.md)

CAP-17 · v0.2 §1.1–1.3、5、8.1 · 在可信输入中选择 GDScript 或 C# 的工程模板和独立配套

[10.1 按语言核验原件与 Windows 交付](tickets/epic-m00-languages/tickets/story-pinned-templates.md) · UAC-01 UAC-02 UAC-03 UAC-14a UAC-14b UAC-15 R02-05 · [ADR-0046](../../docs/adr/ADR-0046-managed-windows-template.md)、[ADR-0047](../../docs/adr/ADR-0047-m00-publication-and-extensions.md)

实物见 [admin_template.py](../../kb/tool/local_kb/admin_template.py)、[local-02-m00.json](../../docs/workflows/local-02-m00.json)。回归见 [managed_template](../../kb/tool/tests/test_managed_template.py)、[m00_release](../../kb/tool/tests/test_m00_release.py)、[exports](../../kb/tool/tests/test_exports.py)、[template_source](../../kb/tool/tests/test_template_source.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E10-REQ-01 | 打开发布快照 kbs-f328bb9082a962b0 | 目录仅将指引与两种模板列为已发布 | 旧快照仍为候选，GDScript 0.1.1 与 C# 0.1.0 不串用 |
| E10-REQ-02 | 校验 C# 发行件 | 维护者核对 .NET 4.5.1、net8.0 和完整发行目录 | 单 PCK 不足，核对编译、启动、日志与实际产物 |
| E10-REQ-03 | ZIP 与内部路径或摘要不符 | 维护校验器拒绝该发行件 | 不能把构建缓存、重名或替换的原件当有效模板 |
| E10-REQ-04 | 核查 Windows 交付 | 验证记录分列两种语言的实际运行证据 | 计数 1/1/2 与变异、同级工程、仅补预设各核其宿主，不用模拟代替实机 |

[10.2 分语言接收独立工程配套](tickets/epic-m00-languages/tickets/story-extensions.md) · UAC-14a UAC-15 R02-05 · [ADR-0047](../../docs/adr/ADR-0047-m00-publication-and-extensions.md)

实物见 [verify_m00_extensions.py](../../kb/tool/verify_m00_extensions.py)、[manifest.json](../../docs/templates/m00/engineering-extensions-2/manifest.json)。回归见 [m00_extensions](../../kb/tool/tests/test_m00_extensions.py)、[m00_release](../../kb/tool/tests/test_m00_release.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E10-REQ-05 | 指定一种语言 | 配套校验器核对所选文件与模板身份 | 未选语言缺件不影响本次核验，v1 可独立重开 |
| E10-REQ-06 | 所选语言的配套缺失或错误 | 配套校验器拒绝接收 | 不借用另一语言资源，不改原件 |
| E10-REQ-07 | 读取可信版本 | 对账记录分别标出接收方固定版本与提供方发布版本 | 用已登记修订核两种模板，当前副本的拒绝单列 |


### [E11 原子模块接入契约](tickets/epic-module-integration/epic-module-integration.md)

CAP-18 · v0.2 §3.1–3.4、8.3 · 让宿主能按驱动、时钟和状态筛选模块，复制完整资源并验证接入

[11.1 拒绝资源环并保留共享依赖](tickets/epic-module-integration/tickets/story-resource-closure.md) · UAC-06 UAC-10 R02-04 · [ADR-0050](../../docs/adr/ADR-0050-module-contract.md)

实物见 [module_contract.py](../../kb/tool/local_kb/module_contract.py)、[admin_modules.py](../../kb/tool/local_kb/admin_modules.py)。回归见 [module_contract](../../kb/tool/tests/test_module_contract.py)、[score](../../kb/tool/tests/test_score.py)、[feedback](../../kb/tool/tests/test_feedback.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E11-REQ-01 | 脚本直接引用自身或经场景返回起点 | 维护端在生成模块投影前拒绝资源环 | 自环、场景回边和非根环均报资源环，未写入目录 |
| E11-REQ-02 | 场景和脚本共同引用同一字体 | 投影提供唯一的资源复制项 | 保留两条引用路径，复制清单只含一份字体 |
| E11-REQ-03 | 缺少字体或许可、路径越界、间接依赖缺档、目标冲突或新版本无独立契约 | 维护端拒绝不完整或冲突的复制 | 拒绝 ../ 越界和借用旧契约，列出缺失的间接版本或冲突路径 |
| E11-REQ-04 | 重新核验两个既有模块 | 维护校验保留原件及历史快照身份 | 确认 UI 计分与结果反馈投影仍通过，旧快照字段不变 |

[11.2 核对宿主接线、时钟与写入范围](tickets/epic-module-integration/tickets/story-host-control.md) · UAC-01 UAC-06 UAC-08 UAC-09 UAC-10 UAC-11 UAC-12 UAC-16 UAC-17 R02-01 R02-04 · [ADR-0050](../../docs/adr/ADR-0050-module-contract.md)

实物见 [matching.py](../../kb/tool/local_kb/matching.py)、[reopen.py](../../kb/tool/local_kb/reopen.py)、[local-kb-module-contract.v1.schema.json](../../kb/contracts/local-kb-module-contract.v1.schema.json)。回归见 [module_contract](../../kb/tool/tests/test_module_contract.py)、[recipe](../../kb/tool/tests/test_recipe.py)、[feedback](../../kb/tool/tests/test_feedback.py)、[score](../../kb/tool/tests/test_score.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E11-REQ-05 | 筛选外部绝对时间或 score_changed 信号 | 查询器按同键任选和跨键相交返回模块契约 | 绝对采样匹配反馈，信号匹配计分，检索与重开一致 |
| E11-REQ-06 | 模块接管全局输入、游戏循环或宿主分数 | 模块检查拒绝越权行为 | 含写 host.score 的检索结果为空，重复写与错误信号签名被拒绝 |
| E11-REQ-07 | 在两个独立宿主复用模块 | 宿主验证记录保留接线与复位结果 | 计时与领取单次更新，重复显示不改分，暂停倒退同刻同姿态，静音不结算 |


### [E12 双语指南与八维机制资料](tickets/epic-guide-profiles/epic-guide-profiles.md)

CAP-19 · v0.2 §2.3、4.1、8.1 · 按类型、章节和工程约束双向定位固定版本的候选资料

[12.1 从中英文术语定位指南与依据](tickets/epic-guide-profiles/tickets/story-bilingual-guides.md) · UAC-05 R02-03 · [ADR-0051](../../docs/adr/ADR-0051-guide-expansion.md)

实物见 [guide_projection.py](../../kb/tool/local_kb/guide_projection.py)、[matching.py](../../kb/tool/local_kb/matching.py)。回归见 [guide_expansion](../../kb/tool/tests/test_guide_expansion.py)、[type_guides](../../kb/tool/tests/test_type_guides.py)、[query](../../kb/tool/tests/test_query.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E12-REQ-01 | 按中英文主类型或登记别名查询 | 目录返回命中指南及实际筛选范围 | 策略与 Strategy 对照，查询不修改 24 份原始资料 |
| E12-REQ-02 | 省略条数限制查询 44 份指南 | 入口返回前 20 条并标明截断 | 显式 limit=50 可检查完整集合，不承诺 Steam 全部标签 |
| E12-REQ-03 | 已选范围无匹配 | 目录返回空结果及范围 | 无扩大后的默认候选，空可见范围不泄露计数 |
| E12-REQ-04 | 按主目录版本复核指南 | 对账表区分原始 24 份与后补 20 份 | 当前快照可按独立 ID 核对 44 份，历史快照维持原值 |

[12.2 按固定引用反查八维资料及关联](tickets/epic-guide-profiles/tickets/story-profile-links.md) · UAC-05 UAC-18 R02-03 · [ADR-0048](../../docs/adr/ADR-0048-mechanic-candidates.md)、[ADR-0049](../../docs/adr/ADR-0049-mechanic-revision.md)、[ADR-0051](../../docs/adr/ADR-0051-guide-expansion.md)、[ADR-0052](../../docs/adr/ADR-0052-mechanics-depth.md)

实物见 [expanded_candidates.py](../../kb/tool/local_kb/expanded_candidates.py)、[mechanic_profile.py](../../kb/tool/local_kb/mechanic_profile.py)、[manifest.json](../../kb/mechanics/v4/manifest.json)。回归见 [mechanic_candidates](../../kb/tool/tests/test_mechanic_candidates.py)、[mechanic_revision](../../kb/tool/tests/test_mechanic_revision.py)、[guide_expansion](../../kb/tool/tests/test_guide_expansion.py)、[depth](../../kb/tool/tests/test_depth.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E12-REQ-05 | 核对骨架及轻预设 | 校验器检查空间、时间、输入、运动与物理、镜头、集成、循环与资源规则 | 逐维检查取值约束、作用域与拒绝条件，重生不冒充复位 |
| E12-REQ-06 | 给定指南或骨架的固定引用 | 候选入口双向定位对应章节和角色资格 | 指南与预设不能占主项，资料关联不成为执行依赖 |
| E12-REQ-07 | 关联断裂、摘要变化或版本错误 | 校验器停止该版本读取 | 不使用新包替换历史值，保留主目录的发布状态 |
| E12-REQ-08 | 验证 v4 候选包 | 核验输出分别报告资料类型 | 39 骨架加 6 预设构成 45 份参数，核 114 条关联和 16 组合，不与检索变体累加 |


### [E13 组合推导与兼容性](tickets/epic-mechanic-composition/epic-mechanic-composition.md)

CAP-20 · v0.2 §2.3、7、8.1 · 用固定成员与约束解释可组合、存在冲突或尚不能确定的原因

[13.1 核对组合成员及生命周期](tickets/epic-mechanic-composition/tickets/story-compose-plan.md) · UAC-05 UAC-18 R02-03 · [ADR-0052](../../docs/adr/ADR-0052-mechanics-depth.md)

实物见 [depth.py](../../kb/tool/local_kb/depth.py)、[depth.md](../../kb/mechanics/depth.md)。回归见 [depth](../../kb/tool/tests/test_depth.py)、[mechanic_revision](../../kb/tool/tests/test_mechanic_revision.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E13-REQ-01 | 重开 arena_run@0.1.0 | 组合入口给出必要成员、可选叶节点与固定依赖 | 单删可选项撤接线与生命周期。缺必选或混删拒绝整个计划，无计划输出。核正反查一致 |
| E13-REQ-02 | 宿主、状态写入、复位或事件签名不相容 | 组合器拒绝冲突方案 | 不得用覆盖次序隐藏冲突，不分配项目采纳结论 |
| E13-REQ-03 | 检查有效组合的接线 | 核验输出注明输入与时钟所有者 | 对照初始化与逆序拆卸，确认所有 16 套例子都有固定依据 |

[13.2 从原段推导变体并解释兼容性](tickets/epic-mechanic-composition/tickets/story-pairing-policy.md) · UAC-05 UAC-18 R02-03 · [ADR-0053](../../docs/adr/ADR-0053-mechanic-inference.md)、[ADR-0054](../../docs/adr/ADR-0054-mechanic-adaptation.md)、[ADR-0055](../../docs/adr/ADR-0055-mechanic-pairing.md)

实物见 [composition.py](../../kb/tool/local_kb/composition.py)、[adaptation.py](../../kb/tool/local_kb/adaptation.py)、[pairing.py](../../kb/tool/local_kb/pairing.py)。回归见 [inference](../../kb/tool/tests/test_inference.py)、[adaptation](../../kb/tool/tests/test_adaptation.py)、[pairing](../../kb/tool/tests/test_pairing.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E13-REQ-04 | 同一原段有多种可能的实现 | 推导器保留可追溯的主次候选和歧义 | 复查变体固定版本、输入、状态和资源，不以顺序选定唯一主项 |
| E13-REQ-05 | 拓扑不支持或存在未决硬约束 | 兼容检查阻止产生可执行装配 | 不得给出可执行的初始化、结算或销毁顺序 |
| E13-REQ-06 | 按历史版本重开同一请求 | 回放程序分版本核对候选及策略 | 旧版本结果不随新变体改变，未知机制不强行归类 |


### [E14 整稿行为证据检索](tickets/epic-document-behavior/epic-document-behavior.md)

CAP-21 · v0.2 §2.3、7、8.1 · 从中英文 GDD 的局部证据解释候选、原文位置、排序和未决限制

[14.1 合并确定性与词面证据](tickets/epic-document-behavior/tickets/story-hybrid-rank.md) · UAC-05 · [ADR-0056](../../docs/adr/ADR-0056-mechanic-semantic.md)、[ADR-0057](../../docs/adr/ADR-0057-mechanic-hybrid.md)、[ADR-0058](../../docs/adr/ADR-0058-mechanic-review.md)

实物见 [semantic.py](../../kb/tool/local_kb/semantic.py)、[hybrid.py](../../kb/tool/local_kb/hybrid.py)、[mechanic_review.py](../../kb/tool/local_kb/mechanic_review.py)。回归见 [semantic](../../kb/tool/tests/test_semantic.py)、[hybrid](../../kb/tool/tests/test_hybrid.py)、[mechanic_review](../../kb/tool/tests/test_mechanic_review.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E14-REQ-01 | 中英文同一行为分别查询 | 读取器保留确定性依据及补充证据位置 | 复核精确命中、跨句行为与原始顺序 |
| E14-REQ-02 | 仅有美术描述或重复名词 | 复核器抑制无行为依据的主项 | 重复词不冒充独立动作，否定和无关段落不补证 |
| E14-REQ-03 | 同一稿件以固定模式重复检索 | 回放程序分列原始与展开视图 | 候选与坐标可重现，展开不改原始请求 |

[14.2 在整稿中区分行为链和技术语境](tickets/epic-document-behavior/tickets/story-passage-chains.md) · UAC-05 UAC-18 · [ADR-0059](../../docs/adr/ADR-0059-mechanic-document.md)、[ADR-0060](../../docs/adr/ADR-0060-mechanic-precision.md)、[ADR-0061](../../docs/adr/ADR-0061-mechanic-context.md)、[ADR-0062](../../docs/adr/ADR-0062-mechanic-chains.md)

实物见 [document_passages.py](../../kb/tool/local_kb/document_passages.py)、[context_evidence.py](../../kb/tool/local_kb/context_evidence.py)、[chain_reader.py](../../kb/tool/local_kb/chain_reader.py)。回归见 [document](../../kb/tool/tests/test_document.py)、[precision](../../kb/tool/tests/test_precision.py)、[technical_context](../../kb/tool/tests/test_technical_context.py)、[gameplay_layout](../../kb/tool/tests/test_gameplay_layout.py)、[behavior_chains](../../kb/tool/tests/test_behavior_chains.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E14-REQ-04 | 关键操作位于长文后段或同节相邻行 | 读取器保留可回查的全文证据位置 | 校验中文偏移、表格、箭头、数字范围和主循环权重 |
| E14-REQ-05 | 仅有路径、标识符或代码 | 读取器排除技术文本造成的玩法命中 | 纯技术输入零命中，不跨无关章节补证 |
| E14-REQ-05 正例 | 同句另有独立自然操作，且无阻断、有空位 | 允许仅按自然操作补入 | 核原文坐标和依据 |
| E14-REQ-06 | 遇到否定、话题切换或不满足动作条件 | 证据组合停止延伸 | 共享名词不足以证明行为，设备缺口仍优先 |
| E14-REQ-07 | 重放 GLB 与五份历史漏检 | 对照报告保留每稿得失和未解决项 | 分别检查 1.5.1 精度、1.5.2 恢复和 1.5.3 至 1.6.0 的结果 |

[14.3 核对控制权、现行模式和结果证据](tickets/epic-document-behavior/tickets/story-control-scope.md) · UAC-05 UAC-18 R02-03 · [ADR-0063](../../docs/adr/ADR-0063-mechanic-roles.md)、[ADR-0064](../../docs/adr/ADR-0064-mechanic-scope.md)、[ADR-0065](../../docs/adr/ADR-0065-mechanic-evidence.md)

实物见 [role_reader.py](../../kb/tool/local_kb/role_reader.py)、[scope_reader.py](../../kb/tool/local_kb/scope_reader.py)、[evidence_reader.py](../../kb/tool/local_kb/evidence_reader.py)、[evidence_filter.py](../../kb/tool/local_kb/evidence_filter.py)。回归见 [action_relations](../../kb/tool/tests/test_action_relations.py)、[control_roles](../../kb/tool/tests/test_control_roles.py)、[role_boundaries](../../kb/tool/tests/test_role_boundaries.py)、[mode_scope](../../kb/tool/tests/test_mode_scope.py)、[reactivated_scope](../../kb/tool/tests/test_reactivated_scope.py)、[scope_evidence](../../kb/tool/tests/test_scope_evidence.py)、[mechanic_evidence](../../kb/tool/tests/test_mechanic_evidence.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E14-REQ-08 | 玩家手动移动且系统只辅助攻击 | 复核器把手动操控保留为独立证据 | 自动攻击不独占主项，驾驶需要驾驶对象和操作，背景音乐不等于节拍输入 |
| E14-REQ-09 | 同稿含未来联机及当前允许的单机路径 | 模式读取器单列现行约束 | 规划、预留和可选不冒充当前要求。Paper Star 属当前双模式，在下一条另验 |
| E14-REQ-10 | 存在现行联机或设备硬缺口 | 候选检查阻止待决组合的执行步骤 | Paper Star 保留projectile 首位、offline、partial 与 network_authority。缺口优先，不生成配对或生命周期计划 |
| E14-REQ-11 | 原主项因证据不足被移除 | 结果生成器重新核定所有派生引用 | 主次引用、指南、组合与生命周期无悬空项，旧版回放独立 |


### [E15 评测隔离与可复现性](tickets/epic-assessment-integrity/epic-assessment-integrity.md)

CAP-22 · v0.2 §2.1、2.3、6、8.1 · 按同稿、同条件和冻结口径解释算法收益、损失和不可判定项

[15.1 同稿基线与跨来源分母](tickets/epic-assessment-integrity/tickets/story-frozen-pairs.md) · R02-02 · [ADR-0053](../../docs/adr/ADR-0053-mechanic-inference.md)、[ADR-0056](../../docs/adr/ADR-0056-mechanic-semantic.md)、[ADR-0057](../../docs/adr/ADR-0057-mechanic-hybrid.md)、[ADR-0065](../../docs/adr/ADR-0065-mechanic-evidence.md)

实物见 [replay.py](../../assessments/mechanic-coverage/replay.py)、[transfer.py](../../assessments/mechanic-coverage/transfer.py)、[design_holdout.py](../../assessments/mechanic-coverage/design_holdout.py)。回归见 [reader_assessment](../../kb/tool/tests/test_reader_assessment.py)、[inference](../../kb/tool/tests/test_inference.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E15-REQ-01 | 重算固定 100 稿和跨来源测试 | 评测器核对输入及标注身份 | 相同原文、分组、目录、限制和版本，报告逐稿差异 |
| E15-REQ-02 | 某一维没有可判定标签 | 计分器从该维分母排除该稿 | 其他维度独立计分，不把未知算命中或失败 |
| E15-REQ-03 | 核对 T08 与机制评测 | 报告分列整稿、片段以及未通过核验的数量 | 不把 Local 01 输入总数当有效配对数，历史样本不重复计作未见来源 |

[15.2 分列自然组、分层组与已知回归](tickets/epic-assessment-integrity/tickets/story-blind-strata.md) · R02-02 · [ADR-0064](../../docs/adr/ADR-0064-mechanic-scope.md)、[ADR-0065](../../docs/adr/ADR-0065-mechanic-evidence.md)

实物见 [blind_gdd.py](../../assessments/mechanic-coverage/blind_gdd.py)、[evidence_replay.py](../../assessments/mechanic-coverage/evidence_replay.py)、[evidence-reader.json](../../assessments/mechanic-coverage/evidence-reader.json)。回归见 [reader_assessment](../../kb/tool/tests/test_reader_assessment.py)。

| 编号 | 触发 | 期望 | 复核方法 |
|---|---|---|---|
| E15-REQ-04 | 首次计分前确定样本 | 评测记录保留来源修订、许可、正文摘要及预标身份 | 分层组排除自然组及既往项目，分开记录中英文和未定项 |
| E15-REQ-05 | 正文重复、标签或程序身份偏移 | 复验工具拒绝不相符的批次 | 保留错误尝试和旧结果，不覆盖原回执 |
| E15-REQ-06 | 重放已封存的 24 份自然样本和 12 份分层材料 | 报告分别记录首位、前三和损失 | 区分任一可接受主项与指定机制，重放不算新盲测，不合并重叠口径 |

## 七阶段复核与复验

本轮使用本机 BMAD Method 与 Core Tools 7.3.0，以及全局 review-delivery-workflow 的 Local 规则。原生调用的证据仅适用于本轮，不对早期执行方式作倒推。以下区分技术结果、回归覆盖与未签认项。

| 阶段 | 范围与方法 | 实际结论 |
|---|---|---|
| 01 原始来源 | 读取原流程图 A 至 G、v0.1、v0.2、增量交接、ADR 及本机实际读取端。独立边界复查 | 19 项场景加 5 项回归。H1 零引用合法。H2、Embedding、原子模块扩充和 i18n 暂缓 |
| 02 产品 | PM 调用 bmad-facilitate 更新 PRD，保留 Acceptance traceability。逐项比对来源、成功与失败分支 | 历史材料与当前交付分开。签认和版本信任归属不变，OQ-12 不作为已批准门槛 |
| 03 规格 | PO 使用 SPEC、REPLAN 和 VALIDATE 对照 CAP、要求、不变量及衡量目标 | 主干新增 CAP-15 至 CAP-22。修复 E12 缺失的目标映射，不改旧票 |
| 04 架构 | Winston 通过 bmad-facilitate 更新 arch-spine，再与调用方和失败处理核对 | 保留 AD-1 至 AD-15。补固定检出、配套 v1 和 v2 的不同核验入口、引文与读取环境边界 |
| 05 拆票 | PO 使用 TICKETS、pull、REFINE 与逐层 status、trace。两组独立复核 | 核对所有实际 Story 文件和正文声明。修正快照缺失分支、跨票依赖和真实宿主条件，保留外部未验范围 |
| 06 实施 | Amelia 通过 DEBUG、BUILD 处理 11.1，内建 high 与单独 bmad-code-review high 分开执行 | [验证与审查记录](tickets/epic-module-integration/tickets/story-resource-closure-result.md)。当前交付补丁覆盖维护端与测试、指南检索说明。没有更换公共只读协议 |
| 07 联调 | 重跑本仓入口、固定来源与当前开发仓对照、原算法回放、真实宿主和仓库硬检查 | 见下文。只确认已跑到的读取和宿主行为。未重签 T09、M00、M01 或 H1 |

### 实测与限制

- 共享接口保持原 Schema 和 18 例、10 状态。固定版 `ui.score_display@0.1.0` 在 `kbs-f328bb9082a962b0` 和 `kbs-37d24b2a17e12684` 均可打开，只有后一版带契约。当前主目录 73 条。默认指南上限为 20。
- 在仓根运行 `python -B kb/releases/verify.py all both`，20 份离线包均成功。运行 `python -B kb/tool/mechanic_candidates.py verify` 核对 v4 数据，`python -B kb/tool/verify_m00_extensions.py` 核对 10 个 v2 配套文件。对应实测未改变发布清单。
- 使用 [1.6.3 复现说明](../../assessments/mechanic-coverage/evidence.md)内相同封存材料。history、fresh、fresh --strata 本轮三个输出 SHA-256 分别为下表所列，与原报告逐字节一致。旧样本重放不计新来源或新的独立盲测。不得据此证明预测进程无法接触其他文件。

| 复验范围 | 本轮 SHA-256 |
|---|---|
| 17 组历史、24 份对照 | `c3bf585ffa6b7fd208da7e33277b7928b87dbdc28bfb55ca4791cef431762158` |
| 24 份自然组 | `c12f4f680527004d9c49ae560cdc97cc99fb9175897dcac5008f2fd3fd13433f` |
| 12 份分层组 | `4b8726787c3e00b50c900c4605486dec563bfd256914283a45524bf00a68b129` |

- [跨仓读取步骤](../../docs/workflows/local-04-reader-compatibility.md)记录旧程序的精确固定版本和拒绝结果。①本机 `26da677`。随后在 `1c5fc67` 重跑四组读取探针，结果一致。②工作区无可解析 HEAD，按文件摘要追溯。当时未改两端仓库。消费端后续修订见文末交接结果。
- ①历史 T08 以其 `docs/workflows/kb-evaluation-results.md` 为准。100 稿中完整有效配对 3 份，14 份超限，83 份拒绝。另按① `docs/workflows/kb-cd24-results.md` 统计局部引文，77 份可统计、75 份可查、1,984 个机制组、24,590 条明细。局部统计与整稿配对分列。T09 沿用历史证据，未重跑浏览器签认。④的 100 稿机制回放另计。
- ② M00 固定来源两语言查询成功，当前开发版独立导出在②为 `delivery_digest`。M01 的能力核词和 GDD 辅助查询可用。初查发现两端分组跨空行误拼，以及②因错误环境目录误报缺档。原反例保留，修复与复验见[默认入口技术复验](../../docs/workflows/local-04-reader-compatibility.md#默认入口技术复验)。同稿双项目接收、隔离和签认重导另验。
- 初次回归中 Windows 包装器无法从长达 32,073 字符的 PATH 找到 Python，包装器本身和 18 例各失败一次。仅在子进程内限定工具目录后复跑。未改系统 PATH 或生产读取器。
- 本机回执根为 `logs/kb/reconcile73/`。包括 red11 系列、green11 系列、两端实际查询、原始 Godot 输出、回放摘要和逐层 status、trace。这些文件用于复验，不参与读取、分发或授权。

## 双向追溯核查

以 `_bmad/method/scripts/tickets.py --project-root <仓根> status <目录>` 和同一入口的 `trace` 分别读取 Initiative 与每个 Epic。再对比正文、索引、磁盘、跨票依赖及验收归属。首轮文件名中带 plan 的历史记录按文件类型排除，`story-compose-plan.md` 是实际 Story。

| Epic | 能力 | 要求数 | Story |
|---|---|---:|---|
| [E01 目录内核与只读查询](tickets/epic-catalog-core-readonly-query/epic-catalog-core-readonly-query.md) | CAP-1、CAP-2、CAP-3、CAP-14 | 28 | [1.1](tickets/epic-catalog-core-readonly-query/tickets/story-maintainer-snapshots-the-catalog-and-anyone-reopens-a-pinned.md)、[1.2](tickets/epic-catalog-core-readonly-query/tickets/story-query-returns-deterministic-explainable-read-only-candidates.md)、[1.3](tickets/epic-catalog-core-readonly-query/tickets/story-local-01-and-local-02-verify-the-contract-against-one-shared.md) |
| [E02 通用 GDScript 工程模板与建仓指引](tickets/epic-gdscript-template-setup-guide/epic-gdscript-template-setup-guide.md) | CAP-4、CAP-5 | 27 | [2.1](tickets/epic-gdscript-template-setup-guide/tickets/story-template-source-imports-and-passes-the-windows-headless-smok.md)、[2.2](tickets/epic-gdscript-template-setup-guide/tickets/story-maintainer-packs-verifies-and-registers-the-template-determi.md)、[2.3](tickets/epic-gdscript-template-setup-guide/tickets/story-two-sibling-projects-and-a-sample-existing-game-export-and-l.md)、[2.4](tickets/epic-gdscript-template-setup-guide/tickets/story-developer-reads-the-setup-and-single-project-gdd-guide-read.md) |
| [E03 Capability 词条与视觉参考](tickets/epic-capability-terms-visual-refs/epic-capability-terms-visual-refs.md) | CAP-6、CAP-7 | 12 | [3.1](tickets/epic-capability-terms-visual-refs/tickets/story-local-01-and-local-02-compare-capability-terms-with-sources.md)、[3.2](tickets/epic-capability-terms-visual-refs/tickets/story-visual-column-opens-a-sourced-visual-reference.md) |
| [E04 原子模块与组合配方](tickets/epic-modules-recipes/epic-modules-recipes.md) | CAP-8、CAP-9、CAP-14 | 25 | [4.1](tickets/epic-modules-recipes/tickets/story-developer-opens-the-score-display-module-and-runs-its-minima.md)、[4.2](tickets/epic-modules-recipes/tickets/story-developer-reopens-the-timer-score-recipe-and-local-02-checks.md)、[4.3](tickets/epic-modules-recipes/tickets/story-feedback-module-samples-animation-by-caller-clock-and-stays.md) |
| [E05 机制骨架、轻预设与类型指南](tickets/epic-skeletons-presets-type-guides/epic-skeletons-presets-type-guides.md) | CAP-10、CAP-14 | 14 | [5.1](tickets/epic-skeletons-presets-type-guides/tickets/story-local-02-finds-the-24-type-guides-with-sources-and-known-gap.md)、[5.2](tickets/epic-skeletons-presets-type-guides/tickets/story-local-02-queries-candidate-skeletons-and-light-presets-with.md)、[5.3](tickets/epic-skeletons-presets-type-guides/tickets/story-local-02-replays-h2-skeleton-decisions-against-a-synthetic-f.md) |
| [E06 引擎工具目录与官方排错索引](tickets/epic-tool-catalog-troubleshooting/epic-tool-catalog-troubleshooting.md) | CAP-11、CAP-12 | 14 | [6.1](tickets/epic-tool-catalog-troubleshooting/tickets/story-local-02-filters-engine-tools-by-operation-and-environment-w.md)、[6.2](tickets/epic-tool-catalog-troubleshooting/tickets/story-local-02-looks-up-official-troubleshooting-by-chinese-sympto.md) |
| [E07 管理员维护与发布](tickets/epic-admin-maintenance-publish/epic-admin-maintenance-publish.md) | CAP-13 | 17 | [7.1](tickets/epic-admin-maintenance-publish/tickets/story-admin-retires-or-publishes-an-entry-through-a-decision-recor.md)、[7.2](tickets/epic-admin-maintenance-publish/tickets/story-admin-restores-a-missing-archive-once-and-exports-a-read-onl.md)、[7.3](tickets/epic-admin-maintenance-publish/tickets/story-all-delivered-gdscript-passes-the-full-host-boundary-scan.md) |
| [E08 GDD 事后核对与隔离](tickets/epic-gdd-postcheck/epic-gdd-postcheck.md) | CAP-15 | 8 | [8.1](tickets/epic-gdd-postcheck/tickets/story-reopen-gdd.md)、[8.2](tickets/epic-gdd-postcheck/tickets/story-exclude-a2z.md) |
| [E09 分层能力图与离线分发](tickets/epic-capability-graph/epic-capability-graph.md) | CAP-16 | 11 | [9.1](tickets/epic-capability-graph/tickets/story-layer-graph.md)、[9.2](tickets/epic-capability-graph/tickets/story-query-behavior.md)、[9.3](tickets/epic-capability-graph/tickets/story-offline-bundles.md) |
| [E10 M00 双语言模板与配套](tickets/epic-m00-languages/epic-m00-languages.md) | CAP-17 | 7 | [10.1](tickets/epic-m00-languages/tickets/story-pinned-templates.md)、[10.2](tickets/epic-m00-languages/tickets/story-extensions.md) |
| [E11 原子模块接入契约](tickets/epic-module-integration/epic-module-integration.md) | CAP-18 | 7 | [11.1](tickets/epic-module-integration/tickets/story-resource-closure.md)、[11.2](tickets/epic-module-integration/tickets/story-host-control.md) |
| [E12 双语指南与八维机制资料](tickets/epic-guide-profiles/epic-guide-profiles.md) | CAP-19 | 8 | [12.1](tickets/epic-guide-profiles/tickets/story-bilingual-guides.md)、[12.2](tickets/epic-guide-profiles/tickets/story-profile-links.md) |
| [E13 组合推导与兼容性](tickets/epic-mechanic-composition/epic-mechanic-composition.md) | CAP-20 | 6 | [13.1](tickets/epic-mechanic-composition/tickets/story-compose-plan.md)、[13.2](tickets/epic-mechanic-composition/tickets/story-pairing-policy.md) |
| [E14 整稿行为证据检索](tickets/epic-document-behavior/epic-document-behavior.md) | CAP-21 | 11 | [14.1](tickets/epic-document-behavior/tickets/story-hybrid-rank.md)、[14.2](tickets/epic-document-behavior/tickets/story-passage-chains.md)、[14.3](tickets/epic-document-behavior/tickets/story-control-scope.md) |
| [E15 评测隔离与可复现性](tickets/epic-assessment-integrity/epic-assessment-integrity.md) | CAP-22 | 6 | [15.1](tickets/epic-assessment-integrity/tickets/story-frozen-pairs.md)、[15.2](tickets/epic-assessment-integrity/tickets/story-blind-strata.md) |

### 复验条件与证据定位

本轮本地 Windows，Python 3.12.10，Godot 4.5.1 mono f62fdbde1。代码审查重新定位本地 Git 差异。BMAD 的 diff-in 模式将补丁标成 NO_VCS，实际对比起点见首段。六文件复核后，最终遗漏检查补入 Demo 许可校验和参数用例。所有功能修改均在维护端。

| 输入文件 | 交付候选 SHA-256 |
|---|---|
| `kb/tool/local_kb/admin_template.py` | `bc52e5dd8d7b5851b9f16f2f0a46e87cc649a51016266d8510730e8fe3f9a87c` |
| `kb/tool/local_kb/admin_boundary.py` | `e3b0ea69ec2bf7c17650db96caa43d9eb09ac2d3ba90e6cd4098ba1ff30e6c73` |
| `kb/tool/local_kb/module_contract.py` | `6f24a6bfbef21e106458c9337e9043963485f27b2b45745aaad9ce3e37a10707` |
| `kb/tool/tests/test_host_boundary.py` | `8d115cf1ce0ff1bc14ff3db4dfd8c0f3b4c0a2202f34f5b346f551490006f347` |
| `kb/tool/tests/test_module_contract.py` | `bb6edf0b388bbec8a755cbf8688ade680c0983f24c4b3881dff4b38c15a6734d` |
| `kb/README.md` | `bea162959183a87b2f86ce59843ca5b73324958926cbd11db215ea8e2ccc51eb` |

| 核查项 | 入口与结果 | 本机证据 |
|---|---|---|
| 规划 | PM 的原生模板 9/9，7 个保留附录。架构模板 12/12。25 行主责编号与增量票一致 | final-sections-pm、final-sections-arch、pass73-matrix.json、finish73-matrix.json |
| 现场验证 | `local_kb_admin.py validate` 73 项。两个 `verify-module` 均实际完成独立导入和固定模板接线。计分从 7 到 9，重复连接为 1，释放成功。反馈可暂停、倒退、静音、隔离和释放 | proof-catalog、proof-score、proof-pulse |
| 维护回归 | 19 项模块、7 项宿主检查。分别删除 Demo 和字体许可、清点后修改脚本、两份许可或字体都阻断激活 | sweep-red、proof-module_contract、proof-host_boundary |
| 分发与交接 | 20 份离线包复验。固定提交与新独立导出均能自读原件和 ZIP，②仅信任固定来源。两语言两版本的 12 种恢复结果一致 | releases、consumer-receipts.json、`independent-*`（导出）、`detached-*`（自读）、`consumption-*`（固定检出）、`extern-pin-*` 与 `extern-new-*`（②接入）、recovery-m00.json |
| 消费端反例 | 两端组引文保留 1、3 行号却压成一个换行，原稿零命中变为一条持续伤害。②的目录变量污染触发 snapshot_missing | consumer-hazards、visual-pinned、visual-head、joint-current、joint-pinned、`repeat-*`、consumer-final-pins.json |
| 算法复现 | 复用 1.6.3 原来源和封存材料，核三份输出摘要，未下载新数据 | history.json、natural.json、strata.json |
| 仓库硬检查 | `python scripts/python/dev_cli.py run-local-hard-checks` 两轮均退出 0。后一次 23 项中 15 项执行、8 项跳过、0 失败。项目健康告警含旧任务文件缺失及引擎环境变量，实跑通过参数明确传入引擎。模板 .NET、GdUnit 与 headless 冒烟通过 | hard-sealed/summary.json、hard-sealed/hard/summary.json |

仓库硬检查完成后另补了已知 Demo 的许可摘要。最终全量知识库与两模块实机复验以表内文件摘要为准。按原验证命令生成的临时登记件、截图和引擎导入记录已移至本轮回执目录，不进入任何固定包。当前没有操作消费端仓库或用户项目。

### 回归批次与最终候选

在仓根运行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -v` 与 `python -B assessments/mechanic-coverage/test_blind_gdd.py -v`。后者检验评测工具，独立于历史材料的重放。

| 本机回执 | 结果与适用范围 |
|---|---|
| full | 500 项中 19 项失败。过长的 PATH 影响 Windows 包装器，见上文。仅调整测试进程环境 |
| full-final、regression、delivery | 修复过程中的三次完整运行分别通过 501、505、506 项 |
| stable73、blind-stable73 | 507 和 8 项通过。此后补了 Demo 许可摘要和用例，此轮只作中间记录 |
| final-candidate、blind-final-candidate、aliases-isolated | 507 项中历史导出用例遇到快照锁，报 `snapshot already in progress for this root`。评测工具 8 项通过，导出用例单独重跑通过。保留原始错误和互斥机制 |
| acceptance-full、acceptance-blind | 分开执行导出与整轮测试，507 项知识库回归与 8 项评测工具测试全部通过。运行前后核对以上 6 个文件的 SHA-256，完全一致 |

独立复核指出的四处交接说明已校正，分别覆盖历史来源与发布证据、两端的固定来源边界、协议及回执身份、各类读取的实际证据入口。原生 BUILD 仅将 11.1 标记为 built。随后对主干和 15 个 Epic 分别重跑 status 与 trace，16 个目录的检查均通过。工具把 built 计入 review，最终共 21 张 review、17 张 backlog。创作者签认单列。

### 交接结果与待验范围

1. **P1 已关闭。** ① `e953038` 与② 06t 默认入口各通过 12 项引文检查。空行和跨范围未误拼，同范围相邻正例保留。①另验 HTTP 与 CLI，②另验 F7。
2. **P2 已关闭。** ② M00 固定检出及认可导出分别核对两语言和两版配套。8 组错误目录与清洁对照结果相同，来源不符或缺少快照仍拒绝。详见[复验范围与原例](../../docs/workflows/local-04-reader-compatibility.md#默认入口技术复验)。本机原始回执位于 `logs/kb/default-reader-89fd2c35/`，不作为运行时输入。
3. **中文提示已复验。** ① `9bad818` 的 HTTP 和 CLI 在同一受控样稿中均移除了跨两个 U+2028 的抽牌误提示。② 06h 的 45 组固定输入、6 组同句归因与 6 组三动作复验均通过，补充边界单列，详见[出处与断行](../../docs/workflows/local-04-reader-compatibility.md#中文提示专项)。本机回执位于 `logs/kb/default-reader-followup-89fd2c35/`。
4. **外部待验。** ①的全量 T08 业务配对、②的 M01 双项目接收与历史签认重导继续按原编号验证。H2 继续关闭。当前没有新的签认请求。
