# Local 04 首轮实施验证记录

本次范围是 [Local 04 v0.1](../../local-04-knowledge-prd-v0.1.md) 首轮交付。上游 §4 共 19 个编号，其中 14 分两行。下表沿用 [需求对账](requirements-reconciliation.md) 的编号和职责划分。对应的 137 条 Epic 需求可从该表追到 Story 的验收条件。

## 构建状态

BMAD 7.2.1 的 7 个 Epic 下共 20 张 Story，均为 `built`。没有阻塞、待复审或延期项。用户验收后的 `done` 和管理员发布是两项独立决定，本次均未代签。基线和提交指向本地 main。每张 Story 可打开对应的实施计划与检查记录。

| Story | 状态 | 基线 | 票据提交 | 审查 |
|---|---|---|---|---|
| [1.1](tickets/epic-catalog-core-readonly-query/tickets/story-maintainer-snapshots-the-catalog-and-anyone-reopens-a-pinned-plan.md) | built | `da539103` | `fa315ad9` | 逐票 Quick |
| [1.2](tickets/epic-catalog-core-readonly-query/tickets/story-query-returns-deterministic-explainable-read-only-candidates-plan.md) | built | `28014a6d` | `d50434e7` | 逐票 Quick |
| [1.3](tickets/epic-catalog-core-readonly-query/tickets/story-local-01-and-local-02-verify-the-contract-against-one-shared-plan.md) | built | `d50434e7` | `0bd5850c` | 逐票 Quick |
| [2.1](tickets/epic-gdscript-template-setup-guide/tickets/story-template-source-imports-and-passes-the-windows-headless-smok-plan.md) | built | `0bd5850c` | `9a8afc90` | 逐票 Quick |
| [2.2](tickets/epic-gdscript-template-setup-guide/tickets/story-maintainer-packs-verifies-and-registers-the-template-determi-plan.md) | built | `9a8afc90` | `5d06e620` | 逐票 Quick |
| [2.3](tickets/epic-gdscript-template-setup-guide/tickets/story-two-sibling-projects-and-a-sample-existing-game-export-and-l-plan.md) | built | `5d06e620` | `bb8d37db` | 逐票 Quick |
| [2.4](tickets/epic-gdscript-template-setup-guide/tickets/story-developer-reads-the-setup-and-single-project-gdd-guide-read-plan.md) | built | `bb8d37db` | `8684851f` | 跨票 Quick |
| [3.1](tickets/epic-capability-terms-visual-refs/tickets/story-local-01-and-local-02-compare-capability-terms-with-sources-plan.md) | built | `8684851f` | `05aa3cfd` | 跨票 Quick |
| [3.2](tickets/epic-capability-terms-visual-refs/tickets/story-visual-column-opens-a-sourced-visual-reference-plan.md) | built | `05aa3cfd` | `cb148739` | 跨票 Quick |
| [4.1](tickets/epic-modules-recipes/tickets/story-developer-opens-the-score-display-module-and-runs-its-minima-plan.md) | built | `cb148739` | `36330278` | 逐票 Quick |
| [4.2](tickets/epic-modules-recipes/tickets/story-developer-reopens-the-timer-score-recipe-and-local-02-checks-plan.md) | built | `59969a29` | `981a5497` | 逐票 Quick |
| [4.3](tickets/epic-modules-recipes/tickets/story-feedback-module-samples-animation-by-caller-clock-and-stays-plan.md) | built | `981a5497` | `677f30e6` | 逐票 Quick |
| [5.1](tickets/epic-skeletons-presets-type-guides/tickets/story-local-02-finds-the-24-type-guides-with-sources-and-known-gap-plan.md) | built | `677f30e6` | `1a180335` | 跨票 Quick |
| [5.2](tickets/epic-skeletons-presets-type-guides/tickets/story-local-02-queries-candidate-skeletons-and-light-presets-with-plan.md) | built | `1a180335` | `f664ef4d` | 跨票 Quick |
| [5.3](tickets/epic-skeletons-presets-type-guides/tickets/story-local-02-replays-h2-skeleton-decisions-against-a-synthetic-f-plan.md) | built | `f664ef4d` | `68a12398` | 跨票 Quick |
| [6.1](tickets/epic-tool-catalog-troubleshooting/tickets/story-local-02-filters-engine-tools-by-operation-and-environment-w-plan.md) | built | `68a12398` | `ed31699a` | 跨票 Quick |
| [6.2](tickets/epic-tool-catalog-troubleshooting/tickets/story-local-02-looks-up-official-troubleshooting-by-chinese-sympto-plan.md) | built | `ed31699a` | `bf548976` | 跨票 Quick |
| [7.1](tickets/epic-admin-maintenance-publish/tickets/story-admin-retires-or-publishes-an-entry-through-a-decision-recor-plan.md) | built | `95c4fea2` | `bff2743d` | 逐票 Quick |
| [7.2](tickets/epic-admin-maintenance-publish/tickets/story-admin-restores-a-missing-archive-once-and-exports-a-read-onl-plan.md) | built | `bff2743d` | `9b5eea8f` | 逐票 Quick |
| [7.3](tickets/epic-admin-maintenance-publish/tickets/story-all-delivered-gdscript-passes-the-full-host-boundary-scan-plan.md) | built | `9b5eea8f` | `9cb06e0d` | 逐票 Quick |

补充提交包括 `28014a6d` 原件校准、`59969a29` 离线来源校验、`95c4fea2` 跨票审查修复。数据类票据统一用 BMAD Code Review 的 Quick 视角复审。审查覆盖 24 个文件，七项已处理。修正操作名归一化、同一操作内的条件过滤、实拍版本与分辨率、PNG 解码和出处、别称与固定依赖、视觉统计断言及首版模式冻结。细节见 [ADR-0037](../../docs/adr/ADR-0037-local-kb-consumer-baseline.md) 和本地 `logs/kb/review/`。

## 逐项验证

| UAC | Story | Local 04 验证边界 | 自动化证据 |
|---|---|---|---|
| 01 | 1.1 / 2.1 / 4.1 | 固定版本检索、计分模块和独立宿主导入均有实测。 | [open](../../kb/tool/tests/test_open.py)、[score](../../kb/tool/tests/test_score.py)、[template_pack](../../kb/tool/tests/test_template_pack.py) |
| 02 | 2.4 | 读取前后目标仓一致。 | [setup_guide](../../kb/tool/tests/test_setup_guide.py) |
| 03 | 2.4 | 雾港与钟楼隔离，来源离线时保留 r12。 | [setup_guide](../../kb/tool/tests/test_setup_guide.py) |
| 04 | 1.2 / 1.3 / 3.1 / 3.2 | 共享输入、等义与新增行为、零命中及媒体重开均有覆盖。 | [capability](../../kb/tool/tests/test_capability.py)、[query](../../kb/tool/tests/test_query.py)、[result_contract](../../kb/tool/tests/test_result_contract.py)、[shared_contract](../../kb/tool/tests/test_shared_contract.py)、[visual_ref](../../kb/tool/tests/test_visual_ref.py) |
| 05 | 5.1–5.3 | H2 的主次数量、冲突、并列和不可解析由合成用例说明。 | [h2](../../kb/tool/tests/test_h2.py)、[mechanics](../../kb/tool/tests/test_mechanics.py) |
| 06 | 4.1 | 按固定提交和六问卡核对模块，保存本版 SCORE  7 实拍。 | [score](../../kb/tool/tests/test_score.py) |
| 07 | 4.2 | 配方正文和固定依赖可重开，缺件、缺版本与错误类别有独立结果。 | [recipe](../../kb/tool/tests/test_recipe.py) |
| 08 | 4.2 | 只提供任务范围回放输入和期望。项目任务规划和验证归 Local 02。 | [recipe](../../kb/tool/tests/test_recipe.py) |
| 09 | 4.1 / 4.2 | 重复输入 7 保持 7，从 7 到 9 只更新一次。 | [recipe](../../kb/tool/tests/test_recipe.py)、[score](../../kb/tool/tests/test_score.py) |
| 10 | 4.2 | 缺引用、未知版本和冲突有对照用例。 | [recipe](../../kb/tool/tests/test_recipe.py) |
| 11 | 4.2 | 计时和拾取两种宿主均执行重置、重放和释放。 | [recipe](../../kb/tool/tests/test_recipe.py) |
| 12 | 3.2 / 4.3 | 重复采样、暂停恢复、静音状态、回绕和无结算。 | [feedback](../../kb/tool/tests/test_feedback.py)、[visual_ref](../../kb/tool/tests/test_visual_ref.py) |
| 13 | 6.1 / 6.2 | 按操作和环境筛选工具，中文症状检索、未知和不可见情况可区分。 | [tools](../../kb/tool/tests/test_tools.py)、[troubleshooting](../../kb/tool/tests/test_troubleshooting.py) |
| 14a | 2.1 / 2.2 | 按下、释放、左击依次 1、1、2。反向变异在按下时失败。 | [template_source](../../kb/tool/tests/test_template_source.py) |
| 14b | 2.3 | 同级工程同名构建，PCK 与 EXE 分别启动并核对身份。 | [exports](../../kb/tool/tests/test_exports.py) |
| 15 | 2.3 | 只采用预设，样例原始场景、输入映射及工程摘要保持不变。 | [exports](../../kb/tool/tests/test_exports.py) |
| 16 | 1.1 / 4.1 | 两个独立宿主的参数和值互不影响。 | [admin_snapshot](../../kb/tool/tests/test_admin_snapshot.py)、[score](../../kb/tool/tests/test_score.py) |
| 17 | 1.2 / 4.1 | 查询给出条件和范围，项目自行选择适配或自建。 | [query](../../kb/tool/tests/test_query.py)、[score](../../kb/tool/tests/test_score.py) |
| 18 | 5.2 / 5.3 | 预设声明同范围取舍、依赖与冲突，项目负责设计裁决。 | [mechanics](../../kb/tool/tests/test_mechanics.py) |
| 19 | 1.1 / 1.2 / 7.1–7.3 | 退役保留原件和历史，补档前的不可用快照保持不变。 | [admin_archive](../../kb/tool/tests/test_admin_archive.py)、[admin_decide](../../kb/tool/tests/test_admin_decide.py)、[host_boundary](../../kb/tool/tests/test_host_boundary.py)、[open](../../kb/tool/tests/test_open.py)、[query](../../kb/tool/tests/test_query.py) |

## 证据与复现

- BMAD 规格检查共 27 份，零告警。initiative 与七个 Epic 的追踪均通过。任务看板显示 20 项待验收，零项待启动。首轮目录版本暂用 `2026.12.0`，固定快照为 `kbs-07b076cddbbd05bd`。各条目的稳定标识使用 `id@version`，可复现性使用快照 ID。
- OKR-1 的 Local 04 职责均有证据。UAC-08 只提供消费方夹具。实仓集成不计为已通过。
- OKR-2 满足首轮规模。52 个版本、51 个不同 ID。含一个双版本工程模板、一份建仓指引、6 个词条、1 条视觉参考、2 个模块、1 份配方、24 份指南、2 套骨架、3 条预设、5 个工具和 5 条排错资料。未以多版本、合成夹具或指南占位内容充数。
- OKR-3 的 18 条共享用例覆盖全部 10 种结果，100 次重复请求一致。解压只读包回放 14 个快照共 310 组对照命令，输出逐字节一致，原库、副本与临时游戏仓的内容不变。
- OKR-4 已实测 Windows 导入、计数冷烟、变异失败、同级工程和既有样例的 PCK、EXE 启动。只读包重新解压后在同一独立工程合并两个模块与配方，导入与三项检查均通过。见[计分画面](../../kb/verifications/module/ui.score_display/0.1.0/local04-c0ad4ab33b8c-score-7.png)和[静音画面](../../kb/verifications/module/ui.result_pulse/0.1.0/local04-1d312aad0121-pulse.png)。
- 0.1.0 原件按 [补档记录](../../kb/decisions/DR-0001.json) 导入，摘要匹配。旧快照 `kbs-beb6720e79f76439` 保持不可用，新快照可重开。文件锁故障经模拟，未做断电试验。20 份宿主边界反例均被静态检查拒绝，静态检查无法证明任意运行时行为。
- 复验命令见[根目录说明](../../README.md)。仓库硬检查 `playable-ea` 通过。健康页仍提示上游模板缺少 Taskmaster 任务三联，该流程已由本地需求排除。模板内依赖旧任务文件或缺失语义配置的检查按原逻辑跳过。
- 本机证据包括 `logs/kb/planning/final-validation.json`、`logs/kb/acceptance/ci-final.log`、`logs/kb/delivery/9cb06e0d-9b38f/probes/results.json`、`logs/ci/2026-12-12/local-hard-checks-3df5ea11be14478d9983d76729ce1c8e/summary.json`。只读包 SHA-256 为 `ff5e3ce538c368ff1a7391e4e00ebf385aedc390244201a9a4b839c7c8af267e`。

## 联调边界

- Local 04 为 Local 01 和 Local 02 提供同一离线 CLI。可从 [18 个共享样例](../../kb/fixtures/contract-l01/cases.json)、[装配夹具](../../kb/fixtures/recipe-l02/cases.json) 和 [H2 夹具](../../kb/fixtures/h2-l02/cases.json) 开始。消费方接入与端到端验收另行跟踪。
- 2026-12-18 更新。按 Local 01 本地实现核对后关闭 OQ-6。H1 零引用合法。Local 02 在 H2 确认唯一已发布主骨架。见[联调基线与复验](../../docs/workflows/local-01-kb-contract.md)。
- Godot 验证限 Windows 4.5.1 mono。桌面回放采用自动输入，音频用 Dummy 驱动，实际扬声器听感和其他平台未验。模板的导出结果不代表每个模块或新游戏的导出结果。工具卡的安装状态由调用者声明。
- 候选参考和项目实测分别记录。任何项目端采用、重新签认、重导或升级仍由对应项目决定。
