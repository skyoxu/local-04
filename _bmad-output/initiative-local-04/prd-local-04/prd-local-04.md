---
title: "Local 04 模板内嵌知识库 Initiative PRD"
template: prd
label: "Initiative PRD"
version: 1.5.0
initiative: initiative-local-04
status: draft
created: "2026-12-10"
updated: "2026-12-10"
view: offer
mode: freeform
sources:
  - local-04-knowledge-prd-v0.1.md
  - local-01-design-prd-v0.1.md
  - AGENTS.md
  - docs/game-type-guides/
  - knowledge/contracts/
  - scripts/python/knowledge_locator.py
---

# Local 04 模板内嵌知识库 Initiative PRD

## Table of Contents

- [Problem and users](#problem-and-users) -- 谁在用④、要解决什么
- [OKRs](#okrs) -- 首轮交付如何分级评判
- [Scope and non-goals](#scope-and-non-goals) -- 本仓做什么、交给①/②什么、暂缓什么（含范围决定表）
- [Invariants](#invariants) -- 每个 epic 都不得打破的规则
- [Shared nouns and seams](#shared-nouns-and-seams) -- 共享名词、与①/②的跨仓契约、H1 冲突处理
- [Journeys](#journeys) -- 流程 A-G 与管理员流程
- [Capabilities Matrix](#capabilities-matrix) -- CAP 与上游章节、epic、OKR 的对应
- [Epic map](#epic-map) -- E01-E07 切分与首个 epic
- [Acceptance traceability](#acceptance-traceability) -- 上游 §4 全部 19 个验收场景
- [Upstream coverage check](#upstream-coverage-check) -- 上游逐节去向，确认无遗漏
- [Deferred decisions and risks](#deferred-decisions-and-risks) -- OQ 与风险
- [Assumptions and decisions made unattended](#assumptions-and-decisions-made-unattended) -- 无人值守期间的取舍

## Problem and users

读者：本仓后续的 PO（Sofia）、架构（Winston）、实施 Agent。唯一需求来源是 [local-04-knowledge-prd-v0.1.md](../../../local-04-knowledge-prd-v0.1.md)（下称“上游”，2026-12-10 修订）；兄弟仓需求见 [local-01-design-prd-v0.1.md](../../../local-01-design-prd-v0.1.md)。

**问题。** 本地游戏创作链路（① 设计工作台、② 工程实施）需要一个固定版本、可离线、可追溯出处的公共知识源。没有它时，①核对设计措辞只能凭模型记忆，②选机制骨架、复用 Godot 行为、接线、选工具、排错时没有可复核的固定引用，换项目后无法重开当时采用的内容。上游样例包与模板 ZIP 只存在于外部链接（本机不可取得），因此本仓必须重建全部交付物。

**这是什么。** Local 04（④）是一个只读知识与模板仓：维护通用 GDScript 工程模板、Capability 词条、视觉参考、机制类别骨架与轻预设、Godot 原子模块、组合配方、引擎工具目录、官方排错索引，并提供按 `id@version` 精确重开的只读查询入口（源: 上游开篇、§1、§2）。

**服务对象。**

| 使用者 | 任务 | 源 |
| --- | --- | --- |
| GitHub 版管理员 | 整理来源、核验条目、决定发布或退役 | §1、§3 |
| 独立使用④的开发者 | 按机制或能力查条目，读源码与示例，运行最小示例 | §1、§4 第 1 行 |
| Local 01（①） | 按需核对设计措辞、视觉与交互参考，离线重开已采用条目 | §2.2、§7.1-7.2 |
| Local 02（②） | 查模板、指南、预设、骨架、模块、配方、工具与排错；在 H2 选主次骨架 | §2.3-§3.5、§7.3-7.7 |

**非使用者。** ④不保存任何项目的 GDD 修订、H1/H2/H4 签认、采用记录或修复历史；这些由①、②或目标游戏项目保存（源: §1、§3.5）。

## OKRs

> 以下分档全部为无人值守期间 John 的提议 `[ASSUMPTION: 用户未审阅分档]`，度量方式均为本仓可执行的测试与 `logs/**` 证据。

**O1 — 只取得④即可自助。** 新开发者离线检索、打开、运行固定版本条目。

| ID | 度量 | 现状 | Passable | Good | Excellent | 如何测与何时读 | Epics |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **OKR-1 — ④侧验收覆盖** | 上游 §4 中归属④的验收部分（见 [Acceptance traceability](#acceptance-traceability)）有自动化测试或记录证据的比例；分母不含标为“受 OQ-5 阻塞”或“延后（OQ-9）”的子项，这些子项单列 | 0 | 100% 的“④完整”行 | 100% 的“④完整”行 + 100% 的“④部分”行的④侧 | Good + 受阻与延后子项全部关闭，且① 或 ② 的一端以真实集成测试消费一致性夹具 | 每个 epic 关闭时汇总 `logs/` 证据 | E01-E07 |
| **OKR-2 — 首轮目录规模** | 已入库且通过本仓校验的条目数（按种类） | 0 | 1 模板、1 模块、1 配方、5 排错、5 工具、24 类型指南（`docs/game-type-guides/` 中除 `README.md` 与 `game-types.csv` 外的 24 份）、2 候选骨架（卡牌战斗、格子探索）、6 Capability 词条、1 视觉参考 | Passable + 3 轻预设 + 12 Capability 词条 | Good + 3 个官方 Demo 模块（至少 1 个含动画或声音）| 目录校验 CLI 统计，epic 关闭时读 | E02-E06 |

**O2 — 查询结果可复核。** 同一快照、同一输入始终得到同一结论，各种失败可区分。

| ID | 度量 | 现状 | Passable | Good | Excellent | 如何测与何时读 | Epics |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **OKR-3 — 结果状态可区分** | [结果状态表](#结果状态封闭枚举) 中每个状态有夹具测试的比例 | 0 | 100%，每种状态至少一条夹具 | 100%，且同一快照重复运行 100 次的规范化 JSON 输出（不含时间戳与绝对路径）逐字节一致 | Good + ①、② 两端各有一条集成测试读取同一夹具 | 单元测试 + 确定性重复测试，每次 CI | E01、E07 |

**O3 — 目标环境实测。** 上游“待验证”的 Windows Godot 4.5.x 范围在本机关闭。

| ID | 度量 | 现状 | Passable | Good | Excellent | 如何测与何时读 | Epics |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **OKR-4 — Windows 4.5.1 验证深度** | 模板与模块在 Windows Godot 4.5.1 上通过的验证层级 | 上游仅 Linux 4.7.2 | 导入 + headless 冒烟（按下/释放/左击计数 1、1、2）通过 | Passable + 导出 PCK 并从包启动；两个同级工程依次导出各自可辨认 | Good + 导出 EXE、桌面交互复核、本版最小场景实拍截图 | Godot CLI 运行日志入 `logs/`，E02/E04 关闭时读 | E02、E04 |

**反向指标。**

- 保持 OKR-2 诚实：未经管理员决定记录而标为 `published` 的条目数必须为 0（对应 INV-7）。
- 保持 OKR-4 诚实：仅凭上游声明或 Linux 结果记作“Windows 已验证”的条目数必须为 0（对应 INV-12）。

## Scope and non-goals

### 范围决定表

依据：上游 §8.2 “以下是待建设的 Local 02 入口……④维护目录、固定归档和静态工程模板”；§3.3 “④建设、验证和发布通用组合配方。②读取配方，生成并维护当前项目的连接代码”；§3.5 “④本期范围到项目内的采用、绑定与复验引用为止”；§1 “②保存项目规划、实际代码、绑定和验证结果”。

| 上游条目 | 决定 | 本仓交付 | 理由与源 |
| --- | --- | --- | --- |
| 上游“一个④仓库只对应一个游戏项目”与“④所在单项目仓” | 按解释执行，待确认 | 本仓 `local04` 是公共目录的维护仓；游戏仓从模板派生并携带只读目录快照副本 `[ASSUMPTION: 见 OQ-10]` | §1.2、§1.3、产品名“模板内嵌”；两种读法都不改变 INV-1 |
| 静态 GDScript 工程模板 `local04.godot.windows-gdscript@0.1.1` | 本仓建设 | 版本化 ZIP（根目录即工程根）、内嵌 `template-manifest.json` 逐文件 SHA-256、`qa/smoke.gd`、Windows 预设、README；`open` 可返回该 ZIP 位置 | §1.3 “④直接维护一份可解压运行的静态 GDScript 工程” |
| 0.1.0 固定归档 | 本仓登记为缺失 | 目录中登记该版本，`open` 返回 `unavailable` 直至管理员补回原件 | 归档仅在外部链接；见 OQ-1 |
| 建仓指引（newrouge §1.2-§2.4 的本地化） | 本仓建设（只读文档） | 阅读顺序、待检查项、结果示例；`playable-ea` 默认档；元数据“待重构”标记 | §1.1；执行建仓属②（§1.1） |
| 单项目仓与两份独立 GDD 约定 | 本仓建设（约定 + 模板槽位） | 模板内 `docs/gdd/` 槽位与项目索引字段（来源项目、修订、H1 引用） | §1.2；GDD 内容与接收动作属项目/② |
| Capability 词条、视觉参考 | 本仓建设 | 条目结构、首批种子条目、查询筛选 | §2、§2.1、§2.2、§2.4 |
| §2.4 第 3 行“镜头、物理、角色与环境资源的配方” | 本仓部分建设 | 首轮作为 E05 轻预设“镜头”“运动与物理”维度的字段（Camera2D、碰撞层/掩码、单位与缩放、接入顺序）；带对照场景的完整资源配方放“以后做” | 首轮只有计分显示模块，无镜头/物理实物可验证 |
| 机制类别骨架、轻预设、24 份类型指南 | 本仓建设 | 指南入库、维度化预设、候选骨架；发布由管理员决定 | §2.3、§6 K1 |
| 原子模块卡、组合配方 | 本仓建设 | `ui.score_display@0.1.0`、`recipe.timer_score_display@0.1.0`、最小宿主、`open_recipe` 入口 | §3.1-§3.3 |
| 引擎工具目录、官方排错索引 | 本仓建设 | 5 工具卡（含可筛选结构化字段）、5 排错条目、`lookup_debug` 入口（与 `open_recipe` 一样只是 `local-kb` 的薄别名，共用同一结果结构与状态码） | §2.5、§3.5、§8.3 末段 |
| `local-kb query` / `local-kb open` | 本仓建设（核心） | 只读 CLI，复用本仓 `knowledge_locator` 内核 | §8.3 “④发布的只读查询程序”；§6 K2 |
| 管理员核验、发布、退役 | 本仓建设（最小维护入口） | 校验、发布状态变更、退役标记、决定记录 | §1、§3 第 2 步；§8.1 管理员维护入口 |
| `local02-kb-adapter`、`local02-knowledge-flow`、`local02-match-mechanics`、`local02-compose-recipe` | 交给 Local 02 | 本仓只交付它们调用的 `local-kb` CLI、数据契约与一致性夹具 | §8.2 明确为“Local 02 入口”；④只读边界（AGENTS“④对外只读”） |
| `local02 mechanics match/check`、`local02 recipe plan/check` | 交给 Local 02 | 契约字段（主次角色资格、作用域、冲突、配方依赖）与夹具：1 主 0 次、1 主多次、多主、并列、零命中、快照缺失、退役版、缺模块版本、未知配方版本、依赖冲突 | §8.3 标注“· ②”；校验写入 H2/项目记录，属②项目服务 |
| H1/H2/H4 签认、项目服务、网页工作台 | 交给 ①/② | 无 | §1、§7 各表“项目服务” |
| `codex exec` 调用边界 | 交给 Local 02 | 无（④结果中不含模型决定，见 INV-13） | §8.3 “在②的知识库流程中” |
| ji-mu-yun 原型/UI 提问项迁移 | 交给 ①/②；④只吸收“玩家看懂什么”字段 | 视觉参考卡字段 | §8.1 第 2 行 |
| 交付后反馈征集、经验回收、自动回灌 | 暂缓（本期不建） | 无 | §3.5 “暂缓建设” |
| 项目故障与修复历史库 | 永不（④侧） | 无 | §3.5 “④不另建项目经验回收库” |
| §2.2a 项目元数据初始化 | 暂缓（仅标记） | 指引中显示“待按 v0.4 重构” | §1.1 表 |
| Serena、旧 prototype lane、OpenAI bootstrap、Chapter 系列、Taskmaster 三联、章节门禁 | 不进入指引 | 指引不引用这些入口 | §1.1 末段 |
| newrouge K3 C# 控件（PrimaryButton/Modal/Toast） | 仅作接入参照 | 不入模块目录 | §6 K3 |
| 旧包断开回调 Debug 卡 | 移出 | 无 | §6 末段 |
| 上游 Linux Godot 4.7.2 实测结论 | 不复用为本仓证据 | 本仓在 Windows 4.5.1 重测 | §1.3 末段、§5；见 INV-12 |

### 现在做

- 上表“本仓建设”各行，首轮面向 Windows 单机、Godot 4.x、GDScript、2D（源: 上游开篇）。
- 本机已有 Godot 4.5.1 mono（Windows），上游标为“待目标环境验证”的 Windows 4.5.x 导入、冒烟、导出与桌面交互纳入计划（OKR-4）。导出依赖匹配的导出模板，本机当前未安装（见 RSK-1）。

### 以后做（及触发条件）

- 交付后反馈与经验回收：上游后续版本取消“暂缓”时再议。
- 3D 条目：有对应模块或工具在 3D 下实测通过时纳入（源: §2.3 末段）。
- 更多官方 Demo 模块、含动画/声音的视觉模块：OKR-2 Excellent 档，E04 之后按需追加。
- Capability 来源批量导入（四个数据源与 A2Z 全量）：种子条目验证结构后再按需扩充。

### 永不

- ④不写目标游戏项目，不签认 H1/H2/H4，不保存项目采用记录（源: §1、§3.5；AGENTS“④对外只读”）。
- ④不以“通用/自定义”临时条目、候选首项或 Agent 生成条目充当已发布骨架（源: §2.3 第 3 点）。
- 本 initiative 不删除本仓继承自模板的 Chapter 3-7 机制，也不扩展它们；只保证④指引不引用它们。

### 对现有仓库的影响

| 保持 | 变化 | 新增 | 不得改变 |
| --- | --- | --- | --- |
| `Game.Core`/`Game.Godot` C# 模板工程及其测试 | `knowledge/` 已有 `contracts/`（locator-result v3、publication-generation v1、frozen-context v2、consumption-decision-set v2、context-candidates v2、index-pointer v1）、`policies/`、`evaluation/queries.v1.json`，`catalogs/`、`indexes/`、`snapshots/` 为空；④条目是扩展、替代还是并列这些契约与 `dev_cli knowledge-publish` 生成链，由 OQ-2/OQ-4 决定 | 静态 GDScript 模板、条目数据、只读 CLI、一致性夹具 | 宿主边界（`res://`/`user://`、HTTPS、禁止动态加载外部代码）；现有本仓硬检查保持绿色 |

## Invariants

> 规则以中文书写并保留 EARS 关键字（WHEN / IF / THEN / shall），便于 `spec_lint` 检查。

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

## Shared nouns and seams

### 共享名词

| 名词 | 含义 | 主要状态 | 记录归属 |
| --- | --- | --- | --- |
| 条目（entry） | 一个可固定引用的知识单元；种类见下；另带成熟度属性：纯文字指导 / 参考实现 / 已验证可执行组件（源: §3 第 1 步） | candidate / published / retired | ④目录 |
| 条目种类（kind） | `capability`、`visual-ref`、`mechanic-skeleton`、`light-preset`、`type-guide`、`module`、`recipe`、`engineering-template`、`tool`、`troubleshooting` | -- | ④契约 |
| 固定引用（`id@version`） | 条目 ID 加精确版本；采用方只保存此引用 | 可解析 / `version_missing` / `unavailable` | 采用方保存，④解析 |
| 目录快照（catalog snapshot） | 某一时刻目录的不可变集合，含目录版本；收录 candidate、published、retired 全部条目并带状态字段。默认用本机最新快照，调用方可显式指定；退役标记以所选快照为准 | 可用 / 不可用 | ④ |
| 一致性夹具快照（fixture snapshot） | 只用于测试的合成快照，可含标为 published 的夹具骨架；不随正式目录发布（INV-16） | -- | ④（供①/②测试） |
| 可见范围（visibility scope） | 查询时可见的条目集合；首轮只有一个公共范围 `[ASSUMPTION: 是否复用 knowledge/policies/consumer-policies.v1.json 由 E01 决定]`；可见集合为空时不泄出候选或计数 | -- | ④ |
| 固定归档（archive） | 某版本条目的正文、默认值、来源与随附示例或素材；可用性与生命周期状态是两个独立维度 | 完整 / 缺失 / 校验失败 | ④ |
| 查询结果（query result） | 候选、匹配理由、差异、已查范围、所用快照 ID、结果状态 | 见[结果状态封闭枚举](#结果状态封闭枚举) | ④（只读返回） |
| 已查范围（searched scope） | 目录版本、来源范围、筛选条件 | -- | ④（随结果返回） |
| 验证记录（verification record） | 条目在声明环境的正例、边界、反例与限制 | 上游声明 / 本机已安装 / 本仓已实测 | ④ |
| 决定记录（decision record） | 管理员的发布或退役决定 | -- | ④（维护入口） |
| 采用记录（adoption record） | 项目采用某固定引用的事实 | -- | ① 或 ② 项目，④只定义引用形状 |
| H1 / H2 / H4 | 设计签认 / 工程规划签认 / Flow 可观察目标 | -- | ① / ② |

```mermaid
stateDiagram-v2
    [*] --> candidate: 管理员整理登记
    candidate --> published: 核验通过并有决定记录
    candidate --> retired: 拒绝发布并有决定记录
    published --> retired: 管理员决定退役
    retired --> [*]
    note right of retired: 退出默认候选，按 id@version 仍可重开
```

内容变更一律登记新版本（INV-7b）；上图之外的转移由维护入口拒绝（INV-7a）。默认查询返回 candidate 与 published 并显示状态，排除 retired；显式开关可包含 retired。②在 H2 只能以 published 骨架作主项（源: §2.3、§8.2），该过滤由②按状态字段执行。

### 结果状态封闭枚举

| 命令 | 状态 | 含义 | 对应规则 |
| --- | --- | --- | --- |
| query | `hit` | 恰好一个候选 | INV-4 |
| query | `multiple` | 多个候选并列，附差异，不自动选择 | INV-4 |
| query | `zero_hit` | 零命中，回显已查范围 | INV-5 |
| open | `ok` | 返回原内容、来源、状态与退役标记 | INV-9 |
| open | `id_missing` | ID 未登记，附已查范围 | INV-2 |
| open | `version_missing` | ID 已登记但该版本未登记，附已查范围 | INV-2 |
| open | `unavailable` | 版本已登记，但归档缺失、校验失败或固定依赖缺失 | INV-3 |
| 两者 | `no_catalog` | 本机无任何可用快照 | INV-6 |
| 两者 | `snapshot_missing` | 指定快照不存在，不回退 | INV-3a |
| 两者 | `invalid_request` | 缺 `kind`、`kind` 未知或与条目种类不符、`open` 缺 `@version` 或引用格式错误 | INV-2 |

“待核验”（工具条件未知）与“无媒体”“视觉待验证”是单个候选的字段，不是结果状态。

### 跨仓契约：Local 01 与 Local 04

源: 上游 §2.2、§3 第 2-3 步、§7.1-7.2；Local 01 PRD §2.6 附近“怎样查④”。

| 契约项 | ①发送 | ④返回 | 失败状态 |
| --- | --- | --- | --- |
| 查词条 | `kind=capability`、原句或别称或玩法关键词、可选快照与筛选 | 建议用语、别称、行为含义、适用范围、近义差别、来源、`id@version`、匹配理由 | `zero_hit`、`no_catalog`、`snapshot_missing`、`invalid_request` |
| 查视觉参考 | `kind=visual-ref`、关键词、媒体筛选 | 可打开的截图/短录像/示例、原始出处、“玩家通过哪种线索获知何种状态”、视觉验证状态 | 同上；缺媒体由候选字段标明（INV-14） |
| 重开 | `id@version`、可选快照 | 采用时的原内容、来源、随附示例、已知退役标记 | `id_missing`、`version_missing`、`unavailable`、`no_catalog`、`snapshot_missing`、`invalid_request` |
| 并列候选 | 同查词条 | `multiple`：并列与差异，不自动选择 | 同查词条 |

①与②使用同一只读 CLI 与同一结果结构（源: §4 第 4 行、§8.2 首段）。

### H1 冲突处理记录（给 Local 01 的跨仓说明）

- **冲突。** Local 01 PRD（第 3、41、196、255 行附近）要求①在签认 H1 前从④已发布骨架锁定唯一主机制。上游 Local 04 PRD（2026-12-10，本仓 SSoT）规定①可在零条④引用、零命中或无目录时签认 H1，主次骨架由②在 H2 选定（§1、§2.3、§4 第 5 行、§7.1 A5）。
- **处理。** 本仓按 Local 04 PRD 执行（编排方已裁定）。④的契约不提供“H1 主机制锁定”校验；骨架查询与 H2 一致性夹具面向②。
- **对 Local 01 的影响。** Local 01 需修订其 H1 签认条件与验收（其 §4“融合游戏签认与离线重开”行）。本条作为跨仓待办，见 OQ-6。

### 外部接缝

```mermaid
flowchart LR
    Admin["GitHub 版管理员"] -->|核验、发布、退役决定| KB["Local 04 目录与固定归档"]
    Up["上游来源: godot-demo-projects, godot-docs, 数据集, 工具仓"] -->|固定修订的原料| KB
    KB -->|local-kb query/open 只读结果| L01["Local 01 设计工作台"]
    KB -->|local-kb query/open + 契约 + 一致性夹具| L02["Local 02 工程实施"]
    KB -->|静态模板文件| L02
    L02 -->|复制或适配、接线、验证| Game["目标游戏仓"]
    L01 -->|H1| L02
```

| 接缝 | 交换内容 | 对侧归属 |
| --- | --- | --- |
| 上游来源 | 固定修订的 Demo、文档、数据集、工具 README | 各上游项目；抓取需联网 |
| Local 01 | 只读查询与重开结果 | Local 01（`C:\kaifa\local01`） |
| Local 02 | 只读查询、静态模板、契约、一致性夹具 | Local 02（四个 `local02-*` 入口） |
| 目标游戏仓 | 无直接写入；②复制模板与生成接线 | ② |

## Journeys

| ID | 人物与起点 | 获得 | 步骤（能力级） | 承载 epic | 源 |
| --- | --- | --- | --- | --- | --- |
| **UJ-1 — 只取④的开发者** | 独立开发者，只有本仓 | 打开模块源码、运行最小示例、读支持条件与已知缺口 | 查条目 → 打开固定版本 → 运行示例 | E01、E02、E04 | §1、§4 第 1 行 |
| **UJ-2 — ①核对措辞与反馈** | ①机制栏或视觉栏的作者 | 候选用语、差异、出处或零命中范围 | A1 选用途 → A2/A3 查询 → A4 展示 → A5 作者决定（①） | E01、E03 | §7.1 |
| **UJ-3 — ①离线重开旧 H1** | ①打开旧签认快照 | 当时采用条目的原内容与退役标记，或缺失清单 | B1（①）→ B2 按版本读 → B3（①）或 B4 报缺 → B5（①） | E01、E07 | §7.2 |
| **UJ-4 — ②采用工程模板** | ②面对空目录或已有工程 | 固定模板文件与 Windows 验证结果 | C1 核对版本 → C2-C4（②）→ C5 冒烟 → C6 导出 → C7（②） | E02 | §7.3 |
| **UJ-5 — ②在 H2 选主次骨架** | ②已接收 H1 与 ADR | 已发布骨架候选、默认值、冲突、已查范围 | D1（②）→ D2 查询 → D3-D6（②） | E05、E01 | §7.4 |
| **UJ-6 — ②核对 Capability** | ②细化 Flow | 词条比较与零命中保留项目用语 | E1（②）→ E2 查询 → E3-E6（②） | E03、E01 | §7.5 |
| **UJ-7 — ②选用模块或配方** | ②有确认 H4 或项目批次 | 模块卡/配方正文、依赖、媒体实测范围 | F0-F1（②）→ F2 查/开 → F3-F5（②） | E04、E01 | §7.6 |
| **UJ-8 — ②选工具或查排错** | ②提交操作目标或症状与环境 | 适用工具或官方排错条目，或已查范围 | G1（②）→ G2/G3 查询 → G4（②） | E06 | §7.7 |
| **UJ-9 — 管理员维护目录** | GitHub 版管理员 | 已核验、可发布或已退役的条目 | 整理候选 → 核验并记录 → 发布或退役 | E07 | §1、§3 |

```mermaid
flowchart TD
    Q["请求: kind + 原句/别称/id@version + 可选快照 + 筛选"] --> I{"请求合法?"}
    I -->|否| N1["invalid_request"]
    I -->|是| S{"快照可用?"}
    S -->|本机无快照| N0["no_catalog"]
    S -->|指定快照不存在| N2["snapshot_missing"]
    S -->|是| M{"open id@version?"}
    M -->|是| V{"登记与归档"}
    V -->|完整| R1["ok: 原内容 + 来源 + 状态 + 退役标记"]
    V -->|ID 未登记| R0["id_missing + 已查范围"]
    V -->|版本未登记| R2["version_missing + 已查范围"]
    V -->|归档或依赖缺失| R3["unavailable + 缺失清单"]
    M -->|query| F["可见范围过滤 + 别称检索 + 稳定排序, 默认排除退役"]
    F --> H{"命中数"}
    H -->|0| Z["zero_hit + 已查范围"]
    H -->|1| One["hit + 理由"]
    H -->|多| Many["multiple + 差异, 不自动选"]
```

## Capabilities Matrix

| ID | Capability | 源 | Owning Epics | OKRs Moved |
| --- | --- | --- | --- | --- |
| **CAP-1** | **条目模型与固定归档**：条目种类、`id@version`、来源与修订、发布状态、归档内容 | §2、§3 第 1-2 步、§3.2 | E01 | OKR-2、OKR-3 |
| **CAP-2** | **只读查询**：按能力、别称、种类、机制范围、引擎版本、语言、输入/状态要求、环境筛选，稳定排序，返回理由/差异/已查范围 | §2.2、§3 第 3 步、§8.3 | E01 | OKR-3 |
| **CAP-3** | **精确重开与缺失报告**：`open id@version`、`version_missing`、`unavailable`、退役标记 | §2.2、§3 第 2 步、§7.2 B2/B4 | E01 | OKR-3 |
| **CAP-4** | **静态 GDScript 工程模板**：可解压运行、SHA-256 清单、冒烟、Windows 预设、两个同级工程导出 | §1.3、§7.3 | E02 | OKR-1、OKR-2、OKR-4 |
| **CAP-5** | **建仓与单项目 GDD 指引**：`playable-ea` 默认、入口与检查顺序、元数据待重构、两份独立 GDD 约定 | §1.1、§1.2 | E02 | OKR-1 |
| **CAP-6** | **Capability 词条**：建议用语、别称、行为含义、范围、近义差别、来源；A2Z 设计问题 | §2、§2.1、§2.2 | E03 | OKR-1、OKR-2 |
| **CAP-7** | **视觉与交互参考**：媒体、出处、玩家感知线索、资源槽、视觉验证状态 | §2.2、§2.4 | E03 | OKR-1、OKR-2 |
| **CAP-8** | **原子模块卡**：从官方 Demo 拆出、六问卡片、最小宿主、本版实拍 | §3.1、§3.2 | E04 | OKR-1、OKR-2、OKR-4 |
| **CAP-9** | **组合配方**：配方 ID/版本、固定模块依赖、接线顺序、可替换点、`open_recipe` | §3.3 | E04 | OKR-1、OKR-2 |
| **CAP-10** | **机制骨架、轻预设与类型指南**：八个维度、默认值、作用域、依赖、冲突、主次角色资格 | §2.3、§6 K1 | E05 | OKR-1、OKR-2 |
| **CAP-11** | **引擎工具目录**：操作、版本、GDScript/.NET、运行方式、桌面条件的结构化筛选；调用方提交的已安装工具与桌面条件作为输入，用于区分可读/可安装/已安装；不触发安装 | §2.5、§7.7 G1、§8.3 末段 | E06 | OKR-1、OKR-2 |
| **CAP-12** | **官方排错索引**：中文症状、别称、适用环境、官方检查、复测建议 | §3.5 | E06 | OKR-1、OKR-2 |
| **CAP-13** | **管理员核验、发布、退役**：校验、决定记录、退役标记 | §1、§3 第 2 步、§8.1 | E07 | OKR-1、OKR-3 |
| **CAP-14** | **跨仓契约与一致性夹具**：给①的查询/重开契约，给②的骨架与配方校验夹具 | §2.2、§8.2、§8.3 | E01、E04、E05 | OKR-1、OKR-3 |

## Epic map

### E01: 目录内核与只读查询

- 拥有 CAP-1、CAP-2、CAP-3，并承担 CAP-14 中给①的契约部分。
- 交付 `local-kb query/open` 只读 CLI、条目与快照契约、[结果状态封闭枚举](#结果状态封闭枚举)、给①的一致性夹具；对象是①、②与独立开发者。
- 完成判据：每个结果状态有夹具，重复运行的规范化输出一致。
- 推动 OKR-3、OKR-2；不依赖其他 epic，其他 epic 依赖本 epic 的契约。开工前需 OQ-4 的 ADR 已接受。

Saved for this epic:
- 复用本仓 `scripts/python/_knowledge_locator_core.py` 与 `knowledge_locator.py`，补条目类型、别称和固定版本重开（源: §6 K2、§8.1 第 4 行）；注意 RSK-6。
- 先精确 ID、权限范围、版本/环境筛选，再别称检索与稳定排序（源: §8.3 表第 1 行）。
- 同分决胜键：分数降序、kind、id、版本升序 `[ASSUMPTION]`。
- 快照解析顺序：请求指定 > 本机最新；查询开始时固定快照 ID 并回显。
- 可见集合为空时不泄出候选（源: §8.1 末段三项检验）。
- 区分“真正零命中”与“快照不可用”（源: §7.1 A4）。
- 从一个夹具游戏项目目录运行 CLI，断言无文件变化（INV-1、INV-1a）。
- 采用方可导出单个 `id@version` 的归档副本随采用记录保存（源: §3 第 2 步）。

### E02: 通用 GDScript 工程模板与建仓指引

- 拥有 CAP-4、CAP-5。
- 交付 `local04.godot.windows-gdscript@0.1.1` 静态工程与建仓/单项目 GDD 只读指引；对象是②与独立开发者。
- 完成判据：Windows Godot 4.5.1 上导入与冒烟通过，计数 1、1、2，改为“释放触发”时测试在按下步骤报错。
- 推动 OKR-4、OKR-1、OKR-2。模板文件、冷烟、导出不依赖 E01，可并行；仅“登记为目录条目”一步等待 E01 契约。导出部分受 OQ-5 阻塞。

Saved for this epic:
- 模板内实物：`project.godot`、`scenes/main.tscn`、`scripts/main.gd`、`GameMount` 挂点、`[bootstrap] ready`、`[input]` 日志、`user://logs/godot.log`、InputMap `project_confirm`、信号 `confirmed(total)`、`qa/smoke.gd`、`export_presets.cfg`、`README.md`、`template-manifest.json`（源: §1.3 表）。
- 每个项目导出到本仓 `artifacts/windows/<构建版本>/`（源: §1.3、§7.3 C6）。
- 两个同级工程用同一构建名依次导出，分别启动仍可辨认（源: §4 第 14 行）。
- 已有游戏仅合入导出预设时保留原场景、节点、InputMap，用目标游戏自己的冒烟（源: §4 第 15 行、§7.3 C4-C5）。
- 职责参照 newrouge `project.godot` 与 `export_presets.cfg`，GDScript 独立编写，不带 Chapter 编排与商业配置（源: §1.3 候选来源表）。
- 指引阅读前后游戏仓内容一致（源: §4 第 2 行）。

### E03: Capability 词条与视觉参考

- 拥有 CAP-6、CAP-7。
- 交付首批词条与视觉参考条目及其筛选；对象是①（措辞与反馈）和②（Flow 核对）。
- 完成判据：查“背包满时不入包”同时得到等义改写与“销毁”新增规则的区分，各带出处；视觉栏可打开同一条目的参考。
- 推动 OKR-1、OKR-2；依赖 E01。

Saved for this epic:
- 建库来源：Game Design Index、Open Game Mechanics Dataset、GameGenres、GameLogicBench，另加 A2Z GameSpec-Bench（如 `bin_bit`），保留任务名、修订和出处（源: §2.1）。
- 公共词条与外部断言不能改写 H1/H4 或充当项目实测证据（源: §2.1 示例段）。
- 视觉参考字段：示例与来源、示范的玩家反馈、资源格式/尺寸、可替换条件、Theme/Font/Texture/StyleBox/Material 资源槽（源: §2.4）。
- 静音时仍能辨别关键状态的说明字段（源: §2.4、§4 第 12 行）。

### E04: 原子模块与组合配方

- 拥有 CAP-8、CAP-9。
- 交付 `ui.score_display@0.1.0`（拆自官方 Dodge the Creeps，修订 `14fcc0e`）、`recipe.timer_score_display@0.1.0`、最小宿主、配方重开入口，以及供② `recipe plan/check` 使用的配方夹具；对象是②与独立开发者。
- 完成判据：配方重开返回该版正文、候选状态与固定模块依赖；未知版本报告已查范围且不取近似版本。
- 推动 OKR-1、OKR-2、OKR-4；依赖 E01，E02 提供运行模板。

Saved for this epic:
- 重复传入 7 仍显示 7；单独改文字不改宿主分数；不复制原 HUD 的开始按钮与消息计时（源: §3.2 拆分实例）。
- 视觉交付以最小宿主显示 `SCORE  7` 时的本版画面为据（源: §3.2）。
- 接线顺序：先挂载 Label，再连 `score_changed(int)`，显示初值，最后启动 Timer（源: §3.3 表）。
- 演示宿主 7 改 9 时显示从 `HUD 7` 变 `HUD 9`，重放只连接一次（源: §4 第 9 行）。
- 两种项目接法（计时驱动、领取事件驱动）各有最小宿主（源: §4 第 11 行）。
- 可采样动画按绝对时间采样、调用方提供时钟；表现不能触发玩法结算（源: §3.2 契约段）。
- 配方夹具：漏填模块版本、省略配方或模块引用、未知配方版本、模块版本与配方声明不符（源: §4 第 9-10 行、§8.3）。
- 配方任一固定依赖缺失时 `open` 返回 `unavailable` 并列出缺失依赖；退役依赖带标记。

### E05: 机制骨架、轻预设与类型指南

- 拥有 CAP-10，并承担 CAP-14 中给②的 H2 夹具部分。
- 交付 24 份类型指南入库、八维度轻预设、候选骨架（卡牌战斗、格子探索），以及用合成夹具快照（INV-16）的 H2 一致性夹具；对象是②。
- 完成判据：夹具快照可让②复现 1 主 0 次、1 主多次可确认，0 主、多主、并列、临时条目、不可解析引用、退役版重开、快照缺失各有用例。
- 推动 OKR-1、OKR-2；依赖 E01。正式目录中的骨架发布依赖 E07 与 OQ-3，但不阻塞本 epic 关闭。

Saved for this epic:
- 本仓已有 `docs/game-type-guides/`（24 份指南加 `README.md` 与 `game-types.csv`），动作平台、卡牌等指南含问题与占位符，须整理（源: §6 K1）。
- 镜头与运动/物理维度字段吸收 §2.4 第 3 行：Camera2D、物理后端或参数、碰撞形状/层/掩码、角色挂点、单位与缩放、接入顺序。
- 维度：空间、时间、输入、运动与物理、镜头、集成约定、循环/阶段/转场、资源与规则边界（源: §2.3 表）。
- 单独“2D”或“实时”只描述维度，不能成为骨架（源: §2.3 首段）。
- 每项覆盖注明全项目、场景、对象或阶段；同范围冲突须写明取舍或共存条件（源: §2.3 末段）。

### E06: 引擎工具目录与官方排错索引

- 拥有 CAP-11、CAP-12。
- 交付 5 张工具卡（godot-mcp、godot-ai、godot-agent、Godot-MCP、godot-skill，固定提交）与 5 条官方排错条目（godot-docs `33e08e1`）；对象是②。
- 完成判据：按“创建场景”筛选、Godot 4.6+ 与 Python 3.13+ 时找到 aigengame/godot-agent，4.5 时显示版本限制；查“高速穿墙”打开官方条目与复测办法，未知症状返回已查范围。
- 推动 OKR-1、OKR-2；依赖 E01。

Saved for this epic:
- 推荐分别显示可读指导、可安装工具、已安装工具、本项目已验证操作；查询不安装工具（源: §2.5）。
- 未知条件返回“待核验”及原因（源: §8.3 末段）。
- Star 只用于辨认仓库，记录需求快照值与核对值（源: §2.5 表）。

### E07: 管理员维护与发布

- 拥有 CAP-13。
- 交付校验、发布、退役的维护入口与决定记录，并对全部交付 GDScript 做 INV-15 静态检查；对象是管理员。
- 完成判据：非法转移与已登记版本的内容改动被拒绝；退役条目退出默认候选，按版本重开显示退役标记。
- 推动 OKR-1、OKR-3；依赖 E01。E03、E04、E06 的条目在本 epic 前以 candidate 状态可查可开，不被阻塞。

Saved for this epic:
- 可参照 ji-mu-yun `maintain-knowledge-base` 的校验与 dry-run；A-G 读取流程不调用维护入口（源: §8.1 管理员行）。
- 项目交付无需触发发布（源: §3.5 末段）。
- 发布写新快照后原子切换当前快照指针，查询不读到新旧混合数据。
- 是否建在现有 `dev_cli knowledge-publish` 生成链之上，见 OQ-4。

**首个 epic：E01。** 所有其他 epic 依赖其条目与结果契约；E02 的模板、冷烟部分可与 E01 并行。最不确定的是 E02 的导出部分（RSK-1、OQ-5）与部署形态解释（OQ-10）。

## Acceptance traceability

上游 §4 全部 19 行（第 14 行按是否依赖导出拆为 UAC-14a/14b）。“④完整”= 本仓可端到端验证；“④部分”= 本仓验证④侧，其余由①/②验证；“交给②”= 本仓仅提供契约或夹具。

| ID | 上游场景（§4） | 归属 | ④侧可核对结果 | CAP | Epic |
| --- | --- | --- | --- | --- | --- |
| **UAC-01** | 新项目只取得④ | ④完整 | 检索固定版本、打开模块源码与说明、启动最小示例、读到支持条件与已知缺口 | CAP-1、2、3、4、8 | E01、E02、E04 |
| **UAC-02** | 只打开建仓指引 | ④完整 | 看到 `playable-ea`、入口与检查顺序、元数据“待重构”；阅读前后游戏仓一致 | CAP-5 | E02 |
| **UAC-03** | 雾港与钟楼、④仓用于雾港 | ④部分 | 模板入口只指向仓内 `docs/gdd/`；项目索引字段含来源项目与修订；①离线不影响读取 | CAP-5 | E02 |
| **UAC-04** | ①与②查询同一原句 | ④部分 | 同一 CLI 输入两端结果一致；区分等义改写与“销毁”；零命中返回目录版本、来源范围、筛选条件；视觉栏可开参考 | CAP-2、6、7、14 | E01、E03 |
| **UAC-05** | ①签认融合设计，②工程选型 | ④部分 | 快照与夹具支持②判定 1 主 0 次/1 主多次可确认、0 主/多主/临时/并列/不可解析不可确认；④不对 H1 设门槛 | CAP-10、14 | E05 |
| **UAC-06** | 从官方 Demo 拆一张模块卡 | ④完整 | 固定提交定位源码、节点、素材；独立场景配置、实例化、接线、释放；复制依赖后可导入；视觉状态标记正确 | CAP-8 | E04 |
| **UAC-07** | 配方版本可独立重开 | ④完整 | `open_recipe recipe.timer_score_display@0.1.0` 返回正文、候选状态、固定依赖；未知版本或模块 ID 报告已查范围 | CAP-3、9 | E04 |
| **UAC-08** | 交付前按任务范围接入 | 交给② | 无④侧行为；`scope=flow/project` 校验属 `local02 recipe plan/check` | CAP-14 | E04（配方夹具） |
| **UAC-09** | F3 直接采用单个模块 | ④部分 | 最小宿主演示 7→9 与只连接一次；夹具含“漏填模块版本” | CAP-8、14 | E04 |
| **UAC-10** | F3 采用组合配方 | ④部分 | 配方声明依赖；夹具含省略配方/模块引用、未知配方版本、依赖版本冲突 | CAP-9、14 | E04 |
| **UAC-11** | 同一配方两种项目接法 | ④部分 | 两个最小宿主各自持有分数与接线；每次有效事件只改一次数值 | CAP-9 | E04 |
| **UAC-12** | 有动画或声音的视觉反馈 | ④部分；实测延后（OQ-9） | 模块卡含时钟采样与静音辨识字段（首轮交付）；实测待首个含动画/声音的模块入库，是否拉入首轮由 OQ-9 决定 | CAP-7、8 | E04、E03 |
| **UAC-13** | ②查询工具或官方排错 | ④完整 | 见 E06 完成判据 | CAP-11、12 | E06 |
| **UAC-14a** | ②采用通用工程骨架（冷烟） | ④完整 | 空格按下、释放、左击逐步核对计数、信号、界面；释放触发变异须在按下步骤失败 | CAP-4 | E02 |
| **UAC-14b** | ②采用通用工程骨架（导出） | ④完整；受 OQ-5 阻塞 | 同一模板解压到两个同级工程，同一构建名依次导出并分别启动，可辨认各自游戏 | CAP-4 | E02 |
| **UAC-15** | 已有游戏仅采用导出预设 | ④部分；导出步骤受 OQ-5 阻塞 | 用一个样例既有游戏验证保留原场景/InputMap、导出 PCK 并启动；EXE 单独记录；真实合入属② | CAP-4 | E02 |
| **UAC-16** | 两个不同宿主采用同一条目 | ④部分 | 固定版本不可变；两宿主夹具各自改参数互不影响 | CAP-1、8 | E01、E04 |
| **UAC-17** | ②为同一需求选模块、适配或自建 | ④部分 | 查询返回适用条件与已查范围；选择、自建与取证属② | CAP-2、8 | E01、E04 |
| **UAC-18** | 预设冲突触及设计 | ④部分 | 预设条目带作用域、依赖、冲突字段；裁决与 H1/H2 处理属①/② | CAP-10 | E05 |
| **UAC-19** | 已采用条目退役与升级 | ④部分 | 退役出默认候选；按版本重开返回原内容与退役标记；原件缺失列出 ID 与版本；H1/H2 重开与重导属①/② | CAP-3、13 | E01、E07 |

## Upstream coverage check

| 上游节 | 去向 |
| --- | --- |
| 开篇、§1 所有权表 | Problem and users；INV-1、INV-7 |
| §1.1 建仓指引 | CAP-5 / E02；§2.2a 暂缓；移出项见范围表 |
| §1.2 单项目仓与两份 GDD | CAP-5 / E02；UAC-03 |
| §1.3 工程骨架、候选来源（newrouge、OpenGame、SWE-Game、GameASG-Bench） | CAP-4 / E02；OpenGame 与 GameASG-Bench 作设计方法参考，SWE-Game 作可复用性检验样本 `[ASSUMPTION: 作为 E02 后续加固，不在首轮完成判据内]` |
| §2 收录表六类条目 | CAP-6、7、8、9、10、11、12 |
| §2.1 Capability 来源与 A2Z | CAP-6 / E03 |
| §2.2 ①查询所得 | CAP-2、3、6、7；跨仓契约表 |
| §2.3 H2 主次骨架与维度 | CAP-10 / E05；H2 签认交给② |
| §2.4 视觉、听觉、资源 | 第 1-2 行→CAP-7 / E03；第 3 行（镜头、物理、角色与环境配方）→E05 维度字段，完整对照场景配方以后做；UAC-12 |
| §2.5 工具目录 | CAP-11 / E06 |
| §3 建设三步 | CAP-1、2、3、13 |
| §3.1 拆模块方法（GameBlocks、EdenGolem、awesome-ai-for-games） | CAP-8 / E04（方法参考） |
| §3.2 模块卡与共享约定 | CAP-8 / E04 |
| §3.3 组合配方 | CAP-9 / E04 |
| §3.4 ②任务中使用模块 | 交给②；④提供 CAP-8、9、14 |
| §3.5 排错索引与交付边界 | CAP-12 / E06；反馈回收暂缓 |
| §4 首轮验收 19 行 | UAC-01 至 UAC-19（UAC-14 拆为 a/b） |
| §5 下一轮富化 | 以后做；OKR-2 Excellent |
| §6 K1-K5 与提取包 | K1→E05，K2→E01，K3 仅参照，K4/K5→E07 与②；旧 Debug 卡移出 |
| §7.1 A1-A5 | A2-A4 → E01/E03；A1、A5 属① |
| §7.2 B1-B5 | B2、B4 → E01/E07；B1、B3、B5 属① |
| §7.3 C1-C7 | C1、C5、C6 的模板与证据 → E02；C2-C4、C7 属② |
| §7.4 D1-D6 | D2 → E01/E05；D1、D3-D6 属② |
| §7.5 E1-E6 | E2 → E01/E03；其余属② |
| §7.6 F0a-F5 | F2 → E01/E04；其余属② |
| §7.7 G1-G4 | G2、G3 → E06；G1、G4 属② |
| §8.1 复用判断 | 范围表；E01 复用 locator，E07 参照维护入口 |
| §8.2 四项 skill | 交给 Local 02；④交付 CLI、契约、夹具 |
| §8.3 CLI 与 Codex 边界 | `local-kb` → E01；`local02 *` 与 Codex → ② |

## Deferred decisions and risks

| ID | 决定或问题 | 负责方 | 何时需要 |
| --- | --- | --- | --- |
| **OQ-1 — 模板版本号** | 本仓重建的模板沿用 `0.1.1` 还是另起版本；0.1.0 原件能否补回 | 用户/GitHub 版管理员 | E02 开始前 |
| **OQ-2 — 承载位置** | 静态 GDScript 模板 ZIP、条目数据、夹具快照、CLI 在本 C# 模板仓中的目录布局；嵌套 `project.godot` 如何避免被根工程导入；④条目是扩展、替代还是并列现有 `knowledge/contracts/` 契约 | Winston（架构） | E01、E02 开始前 |
| **OQ-3 — 首批发布** | 谁以管理员身份把候选骨架、模块、配方设为 `published`；首轮是否只发候选（候选可查可开，不阻塞任何 epic 关闭） | 用户（GitHub 版管理员） | ②做真实 H2 之前 |
| **OQ-4 — ADR 门槛** | E01 开工前须接受新 ADR：条目/版本/退役契约与只读 CLI 契约；E02 前须接受模板打包 ADR。可引用的现有 ADR：ADR-0019（Godot 安全基线）、ADR-0020（契约位置）、ADR-0024（模板谱系）、ADR-0031（host-safe）。同时决定发布是否建在 `dev_cli knowledge-publish` 之上 | Winston | E01 开始前 |
| **OQ-5 — 导出模板** | 安装 4.5.1 mono 还是标准版导出模板；GDScript 模板是否改用非 mono 编辑器验证 | 用户 + E02 | E02 导出验证前 |
| **OQ-6 — Local 01 修订** | Local 01 PRD 的 H1 主机制锁定条件需按本 PRD 修订 | Local 01 维护方 | 两仓联调前 |
| **OQ-7 — `local-kb` 命名** | CLI 是独立入口还是挂在 `dev_cli.py` 下的子命令；`open_recipe`/`lookup_debug` 别名的落点 | Winston | E01 |
| **OQ-8 — 外部材料许可** | 四个 Capability 数据源、A2Z、Godot Demo 素材（字体、图像）、godot-docs 摘录（CC BY 3.0 须署名）、工具 README 摘录是否允许入库，如何署名 | 各归档 epic（E03、E04、E06） | 对应条目登记前（登记后受 INV-7b 约束） |
| **OQ-9 — UAC-12 延后** | 上游 §4 第 12 行属首轮验收；是否在首轮加入一个含动画/声音的最小模块完成实测，还是确认延后 | 用户 | E04 切分前 |
| **OQ-10 — 部署形态** | “一个④仓库只对应一个游戏项目”是指本仓被复制为游戏仓并内嵌目录，还是独立公共仓；影响 OQ-2 与快照分发方式 | 用户 + Winston | 架构开始前 |
| **OQ-11 — 首轮可缓的 epic** | 七个 epic 均为无人值守草拟。若需缩小首轮，候选为 E06（工具与排错，与主链路弱耦合）与 E03 的视觉部分；未做裁剪 | 用户 | PO 切分前 |

| ID | 风险 | 应对 |
| --- | --- | --- |
| **RSK-1 — 缺导出模板** | 本机 `%APPDATA%\Godot\export_templates` 为空，PCK/EXE 导出无法验证 | OKR-4 Passable 与 OKR-1 Passable 均不含导出子项（UAC-14b、UAC-15 导出步骤单列）；OQ-5 位于 E02 导出关键路径 |
| **RSK-2 — 原料需联网** | 官方 Demo、godot-docs、数据集、工具 README 的固定修订需联网抓取 | 抓取一次后存入固定归档，查询全程离线（INV-10） |
| **RSK-3 — 样例包不可得** | 上游样例包、ZIP 链接本机不可用 | 按上游正文重建，条目来源标注“本仓重建” |
| **RSK-4 — 仓库形态冲突** | 本仓根是 C# Godot 工程，④交付物是 GDScript 模板与数据 | OQ-2 由架构决定隔离方式 |
| **RSK-5 — 跨仓规则不一致** | Local 01 仍按旧 H1 规则实施会与④契约冲突 | OQ-6；契约文档写明 H1 不依赖④ |
| **RSK-6 — 复用 locator 前提** | 上游 §6 K2 记录正式 CLI 因受管来源变化返回阻塞；现有 locator-result v3 可能无法表达 `id_missing`/`unavailable`/`no_catalog` | E01 只复用内核，结果契约由 OQ-4 的 ADR 定版（新版本或扩展） |

**切分前的签认门槛。** PO 切分前用户须确认：OKR 分档、以 E01 为首、H1 裁定、OQ-10 的部署解释。未确认前本文保持 `status: draft`；无人值守编排可以按本文假设继续，但需在产物中引用这些假设。

## Assumptions and decisions made unattended

用户离开，以下由 John 依据上游决定并记录：

1. **范围：** 四个 `local02-*` skill 与 `local02 mechanics/recipe` CLI 不在本仓建设；本仓交付其依赖的 `local-kb`、契约与一致性夹具（依据 §8.2、§3.3、§3.5）。
2. **H1 冲突：** 按 Local 04 PRD，①可零引用签认 H1（编排方裁定），见跨仓说明。
3. **ID 规则：** 模板禁止 `FR`/`REQ` 前缀并把细粒度需求留给各 epic 的 `prd-epic`。本 PRD 以 `CAP-N`（能力，带“源”）与 `UAC-N`（上游 §4 验收）作稳定追溯 ID；细粒度条目以“源”标注存于各 epic 的 Saved for this epic。
4. **OKR 分档** 全部为提议，未经用户审阅。
5. **不变式写法：** 中文正文加 EARS 关键字。
6. **重建：** 外部链接中的样例与 ZIP 视为不可得，由本仓重建；0.1.0 以 candidate 状态登记、归档缺失，`open` 返回 `unavailable`。
7. **验证环境：** 上游 Linux 4.7.2 结论不作本仓证据；本仓以 Windows Godot 4.5.1 重测。
8. **交付档位：** `playable-ea`，安全档位 `host-safe`（上游 §1.1、AGENTS）。
9. **候选可见：** 快照收录全部状态，默认查询返回 candidate 与 published；②的 H2 只接受 published 主项。H2 夹具使用隔离的合成快照，以免为过测试而发布正式条目。
10. **夹具归属：** ①的契约夹具归 E01，配方夹具归 E04，H2 夹具归 E05；E07 只做维护与发布。
11. **审查：** 已运行 adversarial、edge-case 与 rubric/fresh-reader 三路审查并吸收必修项；详见提交说明。
