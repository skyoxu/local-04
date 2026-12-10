---
type: initiative
title: Local 04 template-embedded knowledge base
okrs: [OKR-1, OKR-2, OKR-3, OKR-4]
sources:
  - local-04-knowledge-prd-v0.1.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - local-01-design-prd-v0.1.md
companions:
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
risk: high
---

<!-- Container contract: hold only the reconciled contract. Full PRD prose, journeys, acceptance traceability and upstream coverage stay in the PRD companion; load-bearing upstream details the PRD left implicit stay in upstream-load-bearing-details.md. -->

# Local 04 template-embedded knowledge base

## Description

本 initiative 完成时，本仓 `local04` 成为一个固定版本、可离线、可追溯出处的只读知识与模板仓：维护通用 GDScript 工程模板、Capability 词条、视觉参考、机制骨架与轻预设、Godot 原子模块、组合配方、引擎工具目录与官方排错索引，并提供按 `id@version` 精确重开的 `local-kb` 只读查询入口，供独立开发者、Local 01（①）与 Local 02（②）使用。需求来源为上游 [local-04-knowledge-prd-v0.1.md](../../local-04-knowledge-prd-v0.1.md)，细化见 [prd-local-04.md](prd-local-04/prd-local-04.md)。外部样例包与模板 ZIP 本机不可得，全部交付物在本仓重建。

## Outcome

只取得④的开发者、①与②可离线检索并按 `id@version` 重开固定版本条目，同一快照同一输入得到同一结论，各种失败状态可区分；首轮以 OKR-1 至 OKR-4 的 Passable 档为底线。

## OKRs

> 分档沿用 PRD，均为无人值守提议（见 Notes 中的 Assumption）。度量全部来自本仓可执行测试与 `logs/**` 证据。

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Children |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | ④侧验收覆盖：上游 §4 中归属④的验收部分（PRD Acceptance traceability）有自动化测试或记录证据的比例；分母不含“受 OQ-5 阻塞”或“延后”子项，这些子项单列 | 0 | 100% 的“④完整”行 | 100% 的“④完整”行 + 100% 的“④部分”行的④侧 | Good + 受阻与延后子项全部关闭，且①或②的一端以真实集成测试消费一致性夹具 | 每个 epic 关闭时汇总 `logs/` 证据 | E01-E07 |
| OKR-2 | 首轮目录规模：已入库且通过本仓校验的条目数（按种类） | 0 | 1 模板、1 模块、1 配方、5 排错、5 工具、24 类型指南（`docs/game-type-guides/` 中除 `README.md` 与 `game-types.csv` 外的 24 份）、2 候选骨架（卡牌战斗、格子探索）、6 Capability 词条、1 视觉参考 | Passable + 3 轻预设 + 12 Capability 词条 | Good + 3 个官方 Demo 模块（至少 1 个含动画或声音） | 目录校验 CLI 统计，epic 关闭时读 | E02-E06 |
| OKR-3 | 结果状态可区分：PRD 结果状态封闭枚举中每个状态有夹具测试的比例 | 0 | 100%，每种状态至少一条夹具 | 100%，且同一快照重复运行 100 次的规范化 JSON 输出（不含时间戳与绝对路径）逐字节一致 | Good + ①、②两端各有一条集成测试读取同一夹具 | 单元测试 + 确定性重复测试，每次 CI | E01、E07 |
| OKR-4 | Windows 4.5.1 验证深度：模板与模块在 Windows Godot 4.5.1 上通过的验证层级 | 上游仅 Linux 4.7.2 | 导入 + headless 冒烟（按下/释放/左击计数 1、1、2）通过 | Passable + 导出 PCK 并从包启动；两个同级工程依次导出各自可辨认 | Good + 导出 EXE、桌面交互复核、本版最小场景实拍截图 | Godot CLI 运行日志入 `logs/`，E02/E04 关闭时读 | E02、E04 |

反向指标：未经管理员决定记录而标为 `published` 的条目数为 0（INV-7）；仅凭上游声明或 Linux 结果记作“Windows 已验证”的条目数为 0（INV-12）。

## Capabilities

| ID | Capability / Workstream | Owning Children | OKRs Moved |
| --- | --- | --- | --- |
| CAP-1 | 条目模型与固定归档：条目种类、`id@version`、来源与修订、发布状态、成熟度、归档内容 | E01 | OKR-2、OKR-3 |
| CAP-2 | 只读查询：按能力、别称、种类、机制范围、引擎版本、语言、输入/状态要求、环境筛选，稳定排序，返回理由、差异、已查范围 | E01 | OKR-3 |
| CAP-3 | 精确重开与缺失报告：`open id@version`、`id_missing`、`version_missing`、`unavailable`、退役标记 | E01 | OKR-3 |
| CAP-4 | 静态 GDScript 工程模板 `local04.godot.windows-gdscript@0.1.1`：可解压运行、逐文件 SHA-256 清单、冒烟、Windows 预设、两个同级工程导出 | E02 | OKR-1、OKR-2、OKR-4 |
| CAP-5 | 建仓与单项目 GDD 只读指引：`playable-ea` 默认、入口与检查顺序、元数据“待重构”、两份独立 GDD 约定 | E02 | OKR-1 |
| CAP-6 | Capability 词条：建议用语、别称、行为含义、范围、近义差别、来源；A2Z 设计问题 | E03 | OKR-1、OKR-2 |
| CAP-7 | 视觉与交互参考：媒体、出处、玩家感知线索、资源槽、视觉验证状态 | E03 | OKR-1、OKR-2 |
| CAP-8 | 原子模块卡：从官方 Demo 拆出、六问卡片、最小宿主、本版实拍 | E04 | OKR-1、OKR-2、OKR-4 |
| CAP-9 | 组合配方：配方 `id@version`、固定模块依赖、接线顺序、可替换点、`open_recipe` 别名 | E04 | OKR-1、OKR-2 |
| CAP-10 | 机制骨架、轻预设与类型指南：八个维度、默认值、作用域、依赖、冲突、主次角色资格 | E05 | OKR-1、OKR-2 |
| CAP-11 | 引擎工具目录：操作、版本、GDScript/.NET、运行方式、桌面条件的结构化筛选；区分可读/可安装/已安装；不触发安装 | E06 | OKR-1、OKR-2 |
| CAP-12 | 官方排错索引：中文症状、别称、适用环境、官方检查、复测建议，`lookup_debug` 别名 | E06 | OKR-1、OKR-2 |
| CAP-13 | 管理员核验、发布、退役：校验、决定记录、退役标记、快照原子切换 | E07 | OKR-1、OKR-3 |
| CAP-14 | 跨仓契约与一致性夹具：给①的查询/重开契约，给②的 H2 骨架与配方校验夹具 | E01、E04、E05 | OKR-1、OKR-3 |

验收追溯 UAC-01 至 UAC-19（含 UAC-14a/14b）与上游逐节去向见 PRD 的 Acceptance traceability 与 Upstream coverage check；PRD 未显式写出的上游细节见 [upstream-load-bearing-details.md](upstream-load-bearing-details.md)。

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
- **INV-9 — 退役可重开:** WHEN 按 `id@version` 打开已退役条目，`local-kb open` shall 返回原内容并附退役标记。
- **INV-10 — 离线可用:** `local-kb` shall 只用本机快照与固定归档完成查询与重开。
- **INV-11 — 出处固定:** 每个条目 shall 携带来源仓库或数据集、固定修订与许可/署名信息。
- **INV-12 — 验证分记:** 每条验证记录 shall 分别标明引擎版本、操作系统与运行方式。
- **INV-13 — 无模型决定:** `local-kb` shall 以确定性规则产生候选，不调用模型。
- **INV-14 — 视觉待验:** IF 视觉条目只有源 Demo 画面，THEN 条目 shall 显示“候选参考，当前版本视觉待验证”。
- **INV-15 — 宿主边界:** ④交付的全部 GDScript 工程、模块最小宿主与配方参考场景 shall 遵守 AGENTS 宿主边界（仅 `res://`/`user://`、仅 HTTPS、`ALLOWED_EXTERNAL_HOSTS`、`GD_OFFLINE_MODE`、禁止动态加载外部代码）。
- **INV-16 — 夹具隔离:** IF 条目属于一致性夹具快照，THEN 该条目 shall 带 `fixture` 标记且不进入正式目录快照。

## Done when

- `local-kb query/open` 对 PRD 结果状态封闭枚举的每个状态各有夹具测试通过，同一快照重复运行 100 次的规范化输出逐字节一致（OKR-3 Good；INV-2 至 INV-6、INV-13）。
- 目录校验 CLI 统计的已入库条目数达到 OKR-2 Passable，且全部条目带固定出处与许可信息（INV-11），`published` 条目均有管理员决定记录（INV-7）。
- 模板 `local04.godot.windows-gdscript@0.1.1` 与 `ui.score_display@0.1.0` 在 Windows Godot 4.5.1 上导入与 headless 冒烟通过，计数 1、1、2，“释放触发”变异在按下步骤失败，日志入 `logs/`（OKR-4 Passable；INV-12）。
- PRD Acceptance traceability 中全部“④完整”行有自动化测试或记录证据，受 OQ-5 阻塞子项单列状态（OKR-1 Passable）。
- 从一个夹具游戏项目目录运行 `local-kb` 后该目录无文件变化，全部交付 GDScript 通过 INV-15 静态检查（INV-1、INV-1a、INV-15）。
- 本仓既有硬检查 `run-local-hard-checks` 保持绿色。

## Boundaries

- Non-goal: 四个 `local02-*` skill 与 `local02 mechanics match/check`、`local02 recipe plan/check` CLI；本仓只交付其依赖的 `local-kb`、数据契约与一致性夹具（上游 §8.2、§8.3）。
- Non-goal: H1/H2/H4 签认、项目服务、网页工作台、`codex exec` 调用边界，归 ①/②。
- Non-goal: ④写目标游戏项目、保存项目采用记录或项目故障与修复历史（上游 §1、§3.5）。
- Non-goal: 交付后反馈征集、经验回收与自动回灌（上游 §3.5 暂缓）；§2.2a 项目元数据初始化仅标记“待按 v0.4 重构”。
- Non-goal: 以“通用/自定义”临时条目、候选首项或 Agent 生成条目充当已发布骨架（上游 §2.3）。
- Non-goal: 删除或扩展本仓继承的 Chapter 3-7、Taskmaster、Serena、旧 prototype lane、OpenAI bootstrap；④指引不引用它们（上游 §1.1）。
- Non-goal: 3D 条目、Capability 来源批量全量导入、带对照场景的完整镜头/物理资源配方（以后做，见 PRD Scope）。
- Non-goal: newrouge K3 C# 控件入模块目录；旧包断开回调 Debug 卡（上游 §6）。
- Touch point: Local 01 — 消费 `local-kb query/open` 与查询/重开契约，不依赖④签认 H1；owner: E01。
- Touch point: Local 02 — 消费 `local-kb`、静态模板、H2 与配方一致性夹具；owner: E01、E02、E04、E05。
- Touch point: 本仓 `scripts/python/_knowledge_locator_core.py`、`knowledge/contracts/**` — E01 复用内核，契约扩展、替代或并列由架构决定；owner: E01。

## References

- upstream — local-04-knowledge-prd-v0.1.md（全文，SSoT）
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, section Capabilities Matrix / Epic map / Acceptance traceability / Upstream coverage check
- companion — _bmad-output/initiative-local-04/upstream-load-bearing-details.md
- sibling — local-01-design-prd-v0.1.md（跨仓契约与 H1 冲突）
- adr — docs/architecture/ADR_INDEX_GODOT.md（ADR-0019、ADR-0020、ADR-0024、ADR-0031 可引用）

## Notes

- Decision: 2026-12-10 编排方指示采纳 `status: draft` 的 PRD 作为本 spec 来源；PRD 内 John 的无人值守假设随之继承，用户回来后可推翻。
- Decision: 2026-12-10 H1 冲突按 Local 04 上游执行（编排方裁定）：①可零条④引用签认 H1，主次骨架由②在 H2 从④已发布固定版本中选定；④不提供 H1 主机制锁定校验。Local 01 需修订其 H1 条件（OQ-6）。
- Decision: 2026-12-10（无人值守，OQ-1）重建模板沿用 `local04.godot.windows-gdscript@0.1.1`（上游 §1.3 明确“本次模板为 0.1.1”），条目来源标注“本仓重建”；0.1.0 在目录中登记，归档缺失，`open` 返回 `unavailable`，直至管理员补回原件。
- Decision: 2026-12-10（无人值守，OQ-3）首轮正式目录全部条目以 candidate 登记；任何 `published` 只由 GitHub 版管理员（用户）以决定记录发布（INV-7），不作为任何 epic 关闭条件；②的 H2 一致性测试只用夹具快照（INV-16）。依据上游 §3 第 2 步与 §5“样例不作为已在 GitHub 发布的主机制条目”。
- Decision: 2026-12-10（无人值守，OQ-8 政策部分）外部材料只在许可允许再分发时入库原文或素材，并在条目中写明许可与署名（godot-docs 摘录按 CC BY 3.0 署名）；许可不明或不允许再分发的来源只登记固定链接、修订与本仓自写摘要。逐源许可核验在对应 epic 登记条目前完成。
- Decision: 2026-12-10（无人值守，OQ-9）UAC-12 留在首轮：上游 §4 第 12 行属首轮验收。E04 增加一个含可采样动画与声音提示的最小反馈模块（拆自官方 Demo），排在 `ui.score_display` 与配方之后，其实测不阻塞 E04 其余验收。这改变 PRD 中“延后”标注，需在 PRD 下次修订时同步。
- Decision: 2026-12-10（无人值守，OQ-10 产品解释部分）本仓 `local04` 是 GitHub 版公共目录的维护仓；目标游戏仓从模板派生并携带只读目录快照副本（上游 §1 “GitHub 版本保存公共目录……本地使用者按需选择版本”、§1.2 “④所在单项目仓”）。快照分发方式与目录布局交架构（OQ-2）。
- Decision: 2026-12-10（无人值守，OQ-11）首轮不裁剪 epic：上游 §4 验收跨越全部七个 epic；E06 与主链路弱耦合，排序靠后以控制风险。
- Assumption: OKR-1 至 OKR-4 分档、以 E01 为首个 epic、PRD 的十一条无人值守假设均未经用户审阅，按 PRD 原文继承。
- Assumption: 首轮实测平台为本机 Windows + Godot 4.5.1 mono；上游 Linux 4.7.2 结论不作本仓证据（INV-12）。
- Assumption: OpenGame、GameASG-Bench 作 E02 设计方法参考，SWE-Game 作模板可复用性检验样本，均不在首轮完成判据内。
- Open question: OQ-2 承载位置——静态模板 ZIP、条目数据、夹具快照、CLI 在本 C# 模板仓中的目录布局；嵌套 `project.godot` 如何避免被根工程导入；④条目扩展、替代还是并列 `knowledge/contracts/`；目标游戏仓的快照分发方式。owner: Winston，E01/E02 开始前。
- Open question: OQ-4 ADR 门槛——条目/版本/退役契约与只读 CLI 契约的新 ADR（E01 前），模板打包 ADR（E02 前）；发布是否建在 `dev_cli knowledge-publish` 生成链之上；locator-result v3 能否表达 `id_missing`/`unavailable`/`no_catalog`（RSK-6）。owner: Winston，E01 开始前。
- Open question: OQ-5 导出模板——安装 4.5.1 mono 还是标准版导出模板，GDScript 模板是否改用非 mono 编辑器验证；安装需联网与用户许可。owner: Winston + 用户，E02 导出验证前。
- Open question: OQ-7 `local-kb` 命名——独立入口还是 `dev_cli.py` 子命令；`open_recipe`、`lookup_debug` 别名落点。owner: Winston，E01。
- Open question: OQ-6 Local 01 PRD 的 H1 主机制锁定条件需按本 initiative 修订。owner: Local 01 维护方，两仓联调前。
- Open question: OQ-8 逐源许可核验——四个 Capability 数据源、A2Z、Godot Demo 素材（字体、图像）、工具 README 摘录是否允许再分发。owner: E03、E04、E06，对应条目登记前。
