---
type: initiative
title: Local 04 template-embedded knowledge base
okrs: [OKR-1, OKR-2, OKR-3, OKR-4]
sources:
  - local-04-knowledge-prd-v0.2.md
  - local-04-knowledge-prd-v0.1.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - docs/workflows/local-01-kb-contract.md
companions:
  - _bmad-output/initiative-local-04/reconciliation-73.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
risk: high
---

<!-- Container contract: hold only the reconciled contract. Full PRD prose, journeys, acceptance traceability and upstream coverage stay in the PRD companion; load-bearing upstream details the PRD left implicit stay in upstream-load-bearing-details.md. -->

# Local 04 template-embedded knowledge base

## Description

[v0.2](../../local-04-knowledge-prd-v0.2.md) 是生效需求。④提供通用离线目录、GDScript 与 C# 模板、GDD 与能力图双模式包和独立机制候选查询。版本和调用边界见 [PRD](prd-local-04/prd-local-04.md)。首轮编号由 v0.1 追溯，旧版要求与 v0.2 不同处按 v0.2 执行。

## Outcome

开发者能在对应版本查到来源、范围与缺件原因。①在提取后核对，②按受信任版本接收工程资料。候选、项目采用与正式签认分开判断。

## OKRs

> 下表沿用首轮分档提议，尚未批准为门槛。当前按 PRD 的 OKRs 逐条核对，增量归属见 Capabilities，运行回执与正式分发数据分开。

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Children |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | ④侧验收覆盖：上游 §4 中归属④的验收部分（PRD Acceptance traceability）有自动化测试或记录证据的比例；分母不含“延后”子项，这些子项单列 | 0 | 100% 的“④完整”行 | 100% 的“④完整”行 + 100% 的“④部分”行的④侧 | Good + 受阻与延后子项全部关闭，且①或②的一端以真实集成测试消费一致性夹具 | 每个 epic 关闭时汇总 `logs/` 证据 | E01-E07 |
| OKR-2 | 首轮目录规模：已入库且通过本仓校验的条目数（按种类） | 0 | 1 模板、1 模块、1 配方、5 排错、5 工具、24 类型指南（`docs/game-type-guides/` 中除 `README.md` 与 `game-types.csv` 外的 24 份）、2 候选骨架（卡牌战斗、格子探索）、6 Capability 词条、1 视觉参考 | Passable + 3 轻预设 + 12 Capability 词条 | Good + 3 个官方 Demo 模块（至少 1 个含动画或声音） | 目录校验 CLI 统计，epic 关闭时读 | E02-E06 |
| OKR-3 | 结果状态可区分：PRD 结果状态封闭枚举中每个状态有夹具测试的比例 | 0 | 100%，每种状态至少一条夹具 | 100%，且同一快照重复运行 100 次的规范化 JSON 输出（不含时间戳与绝对路径）逐字节一致 | Good + ①、②两端各有一条集成测试读取同一夹具 | 单元测试 + 确定性重复测试，每次 CI | E01、E07 |
| OKR-4 | Windows 4.5.1 验证深度：模板与模块在 Windows Godot 4.5.1 上通过的验证层级 | 上游仅 Linux 4.7.2 | 导入 + headless 冒烟（按下/释放/左击计数 1、1、2）通过 | Passable + 导出 PCK 并从包启动；两个同级工程依次导出各自可辨认 | Good + 导出 EXE、桌面交互复核、本版最小场景实拍截图 | Godot CLI 运行日志入 `logs/`，E02/E04 关闭时读 | E02、E04 |

反向指标：未经管理员决定记录而标为 `published` 的条目数为 0（INV-7）；仅凭上游声明或 Linux 结果记作“Windows 已验证”的条目数为 0（INV-12）。

## Capabilities

| ID | Capability / Workstream | Owning Children | OKRs Moved |
| --- | --- | --- | --- |
| CAP-1 | 条目模型与固定归档：条目种类、`id@version`、来源与修订、发布状态、归档内容 | E01 | OKR-2、OKR-3 |
| CAP-2 | 只读查询：按能力、别称、种类、机制范围、引擎版本、语言、输入/状态要求、环境筛选，稳定排序，返回理由/差异/已查范围 | E01 | OKR-3 |
| CAP-3 | 精确重开与缺失报告：`open id@version`、`version_missing`、`unavailable`、退役标记 | E01 | OKR-3 |
| CAP-4 | 静态 GDScript 工程模板：可解压运行、SHA-256 清单、冒烟、Windows 预设、两个同级工程导出 | E02 | OKR-1、OKR-2、OKR-4 |
| CAP-5 | 建仓与单项目 GDD 指引：`playable-ea` 默认、入口与检查顺序、元数据待重构、两份独立 GDD 约定 | E02 | OKR-1 |
| CAP-6 | Capability 词条：建议用语、别称、行为含义、范围、近义差别、来源；A2Z 设计问题 | E03 | OKR-1、OKR-2 |
| CAP-7 | 视觉与交互参考：媒体、出处、玩家感知线索、资源槽、视觉验证状态 | E03 | OKR-1、OKR-2 |
| CAP-8 | 原子模块卡：从官方 Demo 拆出、六问卡片、最小宿主、本版实拍 | E04 | OKR-1、OKR-2、OKR-4 |
| CAP-9 | 组合配方：配方 ID/版本、固定模块依赖、接线顺序、可替换点、`open_recipe` | E04 | OKR-1、OKR-2 |
| CAP-10 | 机制骨架、轻预设与类型指南：八个维度、默认值、作用域、依赖、冲突、主次角色资格 | E05 | OKR-1、OKR-2 |
| CAP-11 | 引擎工具目录：操作、版本、GDScript/.NET、运行方式、桌面条件的结构化筛选；调用方提交的已安装工具与桌面条件作为输入，用于区分可读/可安装/已安装；不触发安装 | E06 | OKR-1、OKR-2 |
| CAP-12 | 官方排错索引：中文症状、别称、适用环境、官方检查、复测建议 | E06 | OKR-1、OKR-2 |
| CAP-13 | 管理员核验、发布、退役：校验、决定记录、退役标记 | E07 | OKR-1、OKR-3 |
| CAP-14 | 跨仓契约与一致性夹具：给①的查询/重开契约，给②的骨架与配方校验夹具 | E01、E04、E05 | OKR-1、OKR-3 |
| CAP-15 | GDD 事后核对与隔离 | E08 | OKR-1、OKR-3 |
| CAP-16 | 分层能力图与离线分发 | E09 | OKR-1、OKR-3 |
| CAP-17 | M00 双语言模板与配套 | E10 | OKR-1、OKR-4 |
| CAP-18 | 原子模块接入契约 | E11 | OKR-1、OKR-4 |
| CAP-19 | 双语指南与八维机制资料 | E12 | OKR-1、OKR-2 |
| CAP-20 | 组合推导与兼容性 | E13 | OKR-1、OKR-3 |
| CAP-21 | 整稿行为证据检索 | E14 | OKR-1、OKR-3 |
| CAP-22 | 评测隔离与可复现性 | E15 | OKR-1、OKR-3 |

UAC-01 至 UAC-19（含 14a、14b）与 R02-01 至 05 见 [PRD 验收表](prd-local-04/prd-local-04.md#acceptance-traceability)。[首轮对账](requirements-reconciliation.md)保留原条件。

## Invariants

- **INV-1 — 查询只读:** `local-kb` 查询入口 shall 不写入目标游戏项目的任何文件。
- **INV-1a — 默认零写入:** `local-kb` shall 默认不写任何文件，日志只写入调用方显式指定的路径。
- **INV-2 — 精确版本:** IF 请求的 `id@version` 在所选快照中未登记，THEN `local-kb open` shall 返回 `id_missing` 或 `version_missing` 并附已查范围，不返回近似版本。
- **INV-3 — 原件缺失可辨:** IF 该版本已登记但归档缺失、校验失败或固定依赖缺失，THEN `local-kb open` shall 返回 `unavailable` 并列出缺失项。
- **INV-3a — 不回退快照:** IF 请求指定的快照不存在，THEN `local-kb` shall 返回 `snapshot_missing` 而不改用其他快照。
- **INV-4 — 结果确定:** `local-kb` shall 对相同快照与相同输入返回相同候选及相同顺序，并在结果中回显所用快照 ID。
- **INV-5 — 零命中回显:** IF 查询零命中，THEN `local-kb query` shall 返回目录版本、来源范围与筛选条件。
- **INV-6 — 无目录可辨:** IF 本机无可用快照，THEN `local-kb` shall 返回与零命中不同的无目录状态。
- **INV-7 — 发布权:** IF 一次 `published` 或 `retired` 状态变更缺少管理员决定记录，THEN 维护入口 shall 拒绝该变更。
- **INV-7a — 合法转移:** IF 状态转移不属于 candidate→published、candidate→retired、published→retired，THEN 维护入口 shall 拒绝该转移。
- **INV-7b — 版本不可变:** IF 已登记 `id@version` 的正文、默认值、依赖或随附素材的摘要发生变化，THEN 维护入口 shall 拒绝该变更并要求新版本。
- **INV-8 — 退役出默认:** IF 条目已退役，THEN `local-kb query` shall 把该条目排除出默认候选。
- **INV-9 — 退役可重开:** IF 所选快照的退役版本及依赖完整可用，THEN `local-kb open` shall 返回该版内容及当时的退役标记。
- **INV-10 — 离线可用:** `local-kb` shall 只用本机快照与固定归档完成查询与重开。
- **INV-11 — 出处固定:** 每个条目 shall 携带来源仓库或数据集、固定修订与许可/署名信息。
- **INV-12 — 验证分记:** 每条验证记录 shall 分别标明引擎版本、操作系统与运行方式。
- **INV-13 — 无模型决定:** `local-kb` shall 以确定性规则产生候选，不调用模型。
- **INV-14 — 视觉待验:** IF 视觉条目只有源 Demo 画面，THEN 条目 shall 显示“候选参考，当前版本视觉待验证”。
- **INV-15 — 宿主边界:** ④交付的全部 GDScript 与 C# 模板工程、模块最小宿主与配方参考场景 shall 遵守 AGENTS 宿主边界（仅 `res://`/`user://`、仅 HTTPS、`ALLOWED_EXTERNAL_HOSTS`、`GD_OFFLINE_MODE`、禁止动态加载外部代码）。
- **INV-16 — 夹具隔离:** IF 条目属于一致性夹具快照，THEN 该条目 shall 带 `fixture` 标记且不进入正式目录快照。
- **INV-17 — 模式隔离:** IF 模式不符、回执或摘要不可信、评测包混入 A2Z 整源、派生数据或污染关联，或隔离不可证，THEN 读取器 shall 停止相应读取或评测，禁止换包或回退通用目录。
- **INV-18 — 宿主与状态:** 宿主 shall 控制全局输入、主循环、时钟和玩法字段的唯一写入权，表现模块的写入范围限于本地表现、音频与缓存。
- **INV-19 — 建议与决定:** 查询、评测与推导入口 shall 只返回参考及依据，不自动采纳、发布、改稿、指定主项或签认。
- **INV-20 — 独立运行:** 已分发内容的读取、启动与固定重开 shall 独立于 `logs/`、评测集及开发缓存。

## Done when

以下前六项保留首轮验证口径。OQ-5 已关闭。分档按 OQ-12 保留为提议，不作为本次发布门槛。当前结论与复验范围见[逐项对账](reconciliation-73.md)。

- `local-kb query/open` 对 PRD 结果状态封闭枚举的每个状态各有夹具测试通过，同一快照重复运行 100 次的规范化输出逐字节一致（OKR-3 Good；INV-2 至 INV-6、INV-13）。
- 维护入口 `python kb/tool/local_kb_admin.py stats` 统计的已入库条目数达到 OKR-2 Passable，且全部条目带固定出处与许可信息（INV-11），`published` 条目均有管理员决定记录（INV-7）。
- 模板 `local04.godot.windows-gdscript@0.1.1` 与 `ui.score_display@0.1.0` 在 Windows Godot 4.5.1 上导入与 headless 冒烟通过，计数 1、1、2，“释放触发”变异在按下步骤失败，日志入 `logs/`（OKR-4 Passable；INV-12）。
- PRD Acceptance traceability 中全部“④完整”行有自动化测试或记录证据，需消费方或创作者确认的子项单列状态（OKR-1 Passable）。
- 从一个夹具游戏项目目录运行 `local-kb` 后该目录无文件变化，全部交付 GDScript 通过 INV-15 静态检查（INV-1、INV-1a、INV-15）。
- `python -m unittest discover -s kb/tool/tests -t kb/tool` 经 `scripts/ci/tests/` 桥接在 CI 中通过，本仓既有硬检查 `run-local-hard-checks` 保持绿色（ADR-0034 §4）。

- E08–E15 通过各自正反例验证，分列 UAC 与 R02、消费者调用、待验范围及版本差异。创作和隔离包分别复验，旧版结果不重写。

## Boundaries

- Non-goal: 暂缓 H2、Embedding、原子模块扩充和 i18n。双语术语与工程模板仍按现行协议读取。
- Touch point: Local 01 旧视觉读取与 Local 02 M00 采用独立 3e97c760 检出。E08、E10 交接根目录，E09 按 v2.6 与 GDD v1 回执供数。消费端信任清单由①②各自维护。

- Non-goal: 四个 `local02-*` skill 与 `local02 mechanics match/check`、`local02 recipe plan/check` CLI；本仓只交付其依赖的 `local-kb`、数据契约与一致性夹具（上游 §8.2、§8.3）。
- Non-goal: H1/H2/H4 签认、项目服务、网页工作台、`codex exec` 调用边界，归 ①/②。
- Non-goal: ④写目标游戏项目、保存项目采用记录或项目故障与修复历史（上游 §1、§3.5）。
- Non-goal: 交付后反馈征集、经验回收与自动回灌（上游 §3.5 暂缓）；§2.2a 项目元数据初始化仅标记“待按 v0.4 重构”。
- Non-goal: 以“通用/自定义”临时条目、候选首项或 Agent 生成条目充当已发布骨架（上游 §2.3）。
- Non-goal: 删除或扩展本仓继承的 Chapter 3-7、Taskmaster、Serena、旧 prototype lane、OpenAI bootstrap；④指引不引用它们（上游 §1.1）。
- 2026-12-19 CAP-6 增量纳入[五源检索与隔离](gdd-integration.md)。首次提取后只读，普通资料不得自动转为 Capability。评测按固定分组及派生关系先隔离再检索，无法证明时停止评测。v1 兼容性与 H1 规则不变。
- CAP-6 / E03 增补[能力目录与机制查询 V2](capability-v2.md)。新快照按版本、出处、关系和摘要验证，旧快照独立重开。
- Non-goal: 3D 工程实物扩充、带对照场景的完整镜头/物理资源配方（候选参数仍可描述 3D，后续范围见 PRD Scope）。
- Non-goal: newrouge K3 C# 控件入模块目录；旧包断开回调 Debug 卡（上游 §6）。
- Touch point: Local 01 — 以子进程调用 `python kb/tool/local_kb.py query/open`（或 `kb/tool/local-kb.cmd`），读 stdout UTF-8 JSON（`local-kb.result.v1`）与退出码，不依赖④签认 H1；owner: E01。
- Touch point: Local 02 — 同一 CLI 与结果契约，外加静态模板、H2 与配方一致性夹具（`kb/fixtures/**`，经 `--kb-root` 选用）；owner: E01、E02、E04、E05。
- Touch point: 本仓 `scripts/python/_knowledge_locator_core.py` — E01 复用算法（复制词元规则并注明来源，不跨目录导入）；新契约族 `local-kb.*.v1` 放 `kb/contracts/`，不扩展 `knowledge-locator-result.v3` 与 `knowledge/`；owner: E01。
- Touch point: 根 `export_presets.cfg` 与 `.gitignore`、`.gitattributes` — 只追加 `kb/` 隔离与换行规则（`exclude_filter` 增 `res://kb/**`、`!kb/**/*.uid`、`*.cmd text eol=crlf`）；owner: E01（`.gitattributes`）、E02（其余）。

## References

- upstream — local-04-knowledge-prd-v0.2.md（生效），local-04-knowledge-prd-v0.1.md（首轮追溯）
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, section Capabilities Matrix / Epic map / Acceptance traceability / Upstream coverage check
- companion — _bmad-output/initiative-local-04/upstream-load-bearing-details.md
- sibling — [Local 01 联调契约](../../docs/workflows/local-01-kb-contract.md)（按最新本地实现核对 H1）
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md, section Invariants and decisions（AD-1 至 AD-15）/ Contract index / Capability map
- adr — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md（条目、生命周期、快照、结果契约）
- adr — docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md（`kb/` 布局、工具栈、入口与分期）
- adr — docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md（模板打包、INV-15 扫描、Windows 验证、导出模板）
- adr — docs/architecture/ADR_INDEX_GODOT.md（ADR-0019、ADR-0020、ADR-0024、ADR-0031 可引用）

- architecture — docs/architecture/ADR_INDEX_GODOT.md，ADR-0036 至 ADR-0065，各增量 Epic 分别绑定所用决策。

## Notes

- Decision: 2026-12-10 编排方指示采纳 `status: draft` 的 PRD 作为本 spec 来源；PRD 内 John 的无人值守假设随之继承，用户回来后可推翻。
- Decision: 2026-12-10 按 Local 04 上游，①可零条④引用签认 H1。②在 H2 从④已发布固定版本中选定主次骨架。④不提供 H1 主机制锁定校验。
- Decision: 2026-12-10（无人值守，OQ-1）重建模板沿用 `local04.godot.windows-gdscript@0.1.1`（上游 §1.3 明确“本次模板为 0.1.1”），条目来源标注“本仓重建”；0.1.0 在目录中登记，归档缺失，`open` 返回 `unavailable`，直至管理员补回原件。
- Decision: 2026-12-10（无人值守，OQ-3）首轮正式目录全部条目以 candidate 登记；任何 `published` 只由 GitHub 版管理员（用户）以决定记录发布（INV-7），不作为任何 epic 关闭条件；②的 H2 一致性测试只用夹具快照（INV-16）。依据上游 §3 第 2 步与 §5“样例不作为已在 GitHub 发布的主机制条目”。
- Decision: 2026-12-10（无人值守，OQ-8 政策部分）外部材料只在许可允许再分发时入库原文或素材，并在条目中写明许可与署名（godot-docs 摘录按 CC BY 3.0 署名）；许可不明或不允许再分发的来源只登记固定链接、修订与本仓自写摘要。逐源许可核验在对应 epic 登记条目前完成。
- Decision: 2026-12-10（无人值守，OQ-9）UAC-12 留在首轮：上游 §4 第 12 行属首轮验收。E04 增加一个含可采样动画与声音提示的最小反馈模块（拆自官方 Demo），排在 `ui.score_display` 与配方之后，其实测不阻塞 E04 其余验收。这改变 PRD 中“延后”标注，需在 PRD 下次修订时同步。
- Decision: 2026-12-10（无人值守，OQ-10 产品解释部分）本仓 `local04` 是 GitHub 版公共目录的维护仓；目标游戏仓从模板派生并携带只读目录快照副本（上游 §1 “GitHub 版本保存公共目录……本地使用者按需选择版本”、§1.2 “④所在单项目仓”）。快照分发方式与目录布局交架构（OQ-2）。
- Decision: 2026-12-10（无人值守，OQ-11）首轮不裁剪 epic：上游 §4 验收跨越全部七个 epic；E06 与主链路弱耦合，排序靠后以控制风险。
- Assumption: OKR-1 至 OKR-4 分档、以 E01 为首个 epic、PRD 的十一条无人值守假设均未经用户审阅，按 PRD 原文继承。
- Assumption: 首轮实测平台为本机 Windows + Godot 4.5.1 mono；上游 Linux 4.7.2 结论不作本仓证据（INV-12）。
- Assumption: OpenGame、GameASG-Bench 作 E02 设计方法参考，SWE-Game 作模板可复用性检验样本，均不在首轮完成判据内。
- Decision: 2026-12-11（无人值守，编排方指示）采纳 draft 状态的架构骨干与 Accepted 的 ADR-0033/0034/0035 为 companions；用户回来后可推翻。
- Decision: 2026-12-11 OQ-2 关闭——④全部数据、快照、夹具、契约与 `local-kb` 代码放并列顶层 `kb/`，`kb/.gdignore` 隔离嵌套 Godot 工程；目标游戏仓复制 `kb/` 只读副本（ADR-0034 §1、§5；spine AD-1、AD-2）。
- Decision: 2026-12-11 OQ-4 关闭——新契约族 `local-kb.*.v1` 放 `kb/contracts/`，不建在 `dev_cli knowledge-publish` 之上；locator-result v3 不能表达结果枚举（RSK-6）（ADR-0033；spine AD-6）。
- Decision: 2026-12-11 OQ-5 关闭——导出用已装 4.5.1 mono 编辑器加 4.5.1 mono 导出模板，E02 导出前联网安装一次（`BypassSandbox`，编排方授权），验证记录如实标 mono；标准版验证延后至 OKR-4 Excellent（ADR-0035 §4）。
- Decision: 2026-12-11 OQ-7 关闭——读取器为独立入口 `python kb/tool/local_kb.py` 加 `kb/tool/local-kb.cmd`，不挂 `dev_cli`；别名 `kb/tool/open_recipe.py`、`kb/tool/lookup_debug.py`；维护入口 `kb/tool/local_kb_admin.py`。上游样例 `python knowledge/open_recipe.py` 在本仓对应 `python kb/tool/open_recipe.py`（ADR-0034 §3）。
- Decision: 2026-12-11 epic 范围按架构增补——E01：`local-kb.request.v1`、最小 `local-kb.verification.v1`（含 `run_mode` 封闭枚举）与最小 `local-kb.decision.v1` 形状、5 套夹具根（`contract-l01`、`empty`、`game-project` 由 E01 填充，`recipe-l02`、`h2-l02` 由 E04、E05 填充）、`scripts/ci/tests/` 桥接测试、`.gitattributes` 的 `*.cmd text eol=crlf`；E02：导出模板联网安装、mono 变体记录、`locally-installed` 验证记录、根 `export_presets.cfg` 排除 `res://kb/**`；E07：`decide`、`restore-archive`、`export-readonly`、完整 INV-15 `validate`（ADR-0034 §3、ADR-0035）。
- Decision: 2026-12-11 跨仓说明给 Local 01/02——以子进程调用 `local-kb`，按字节读 stdout 并以 UTF-8 解码 JSON；退出码 0 = `hit`/`multiple`/`zero_hit`/`ok`，2 = `invalid_request`，3 = `no_catalog`/`snapshot_missing`，4 = `id_missing`/`version_missing`/`unavailable`，5 = 运行环境不可用（不属结果契约）；`kb/tool/local_kb/` 的 Python 接口不作跨仓契约（spine AD-6、AD-11、AD-15）。
- Decision: 2026-12-18 OQ-6 已关闭。Local 01 本地实现锁定一份完整提取结果，可含多条机制。历史 PRD 副本不参与验收。只读查询接入与采纳持久化另行联调。
- Decision: 2026-12-12 OQ-8 已核实。E03、E04、E06 已按本次实际入库范围核实外部材料来源与许可，逐条见 entry.json 及随附许可文件。新增材料需单独核实。

- Decision: 2026-12-12 更新 OQ-1，三份原件已核验。采用 ADR-0036 保留原 ZIP 和 Node 挂点，0.1.0 从已知摘要的缺档快照显式补回。正式快照按 Story 串行生成。

- Decision: 2026-12-27 按上游 v0.2 和用户授权吸收 E08–E15。保留原 20 份实施计划，依赖按实际输入指定，不重开旧票；旧版 0.1.0 补档和反馈模块按已有决定执行。
- Decision: 2026-12-27 目录按版本指针读取，旧视觉适配通过 Python 子进程使用固定副本，关闭早期命名与入口问题。
- Assumption: OKR 分档仅追溯。OQ-12 由创作者在设发布门槛前决定。
- Decision: 2026-12-27 已区分首轮衡量提议与当期验收，澄清固定复验、安全失败及消费端来源。历史 OQ-5 已关闭，OQ-12 仍待决定。
