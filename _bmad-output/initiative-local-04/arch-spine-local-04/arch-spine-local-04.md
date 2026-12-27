---
title: "Local 04 模板内嵌知识库 架构骨干（Architecture Spine）"
template: arch-spine
label: "Architecture Spine"
version: 1.0.0
category: delivery
initiative: initiative-local-04
status: draft
created: "2026-12-11"
updated: "2026-12-27"
sources:
  - local-04-knowledge-prd-v0.2.md
  - local-04-knowledge-prd-v0.1.md
  - _bmad-output/initiative-local-04/initiative-local-04.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - AGENTS.md
  - README.md
  - docs/architecture/ADR_INDEX_GODOT.md
  - docs/workflows/local-01-kb-contract.md
  - docs/workflows/local-02-m00.md
  - docs/workflows/local-02-m00.json
  - docs/workflows/local-02-module-tracking.md
  - kb/README.md
  - kb/snapshots/current.json
  - kb/contracts/
  - kb/releases/README.md
  - kb/gdd/README.md
  - kb/mechanics/evidence.md
  - kb/tool/local_kb/
  - kb/tool/mechanic_evidence.py
  - assessments/mechanic-coverage/evidence.md
  - docs/adr/ADR-0020-contract-location-standardization.md
  - docs/adr/ADR-0031-security-profile-host-safe-default.md
adrs:
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - docs/adr/ADR-0036-local-kb-source-archives.md
  - docs/adr/ADR-0037-local-kb-consumer-baseline.md
  - docs/adr/ADR-0038-local-kb-archive-recovery.md
  - docs/adr/ADR-0039-local-gdd-isolated-views.md
  - docs/adr/ADR-0040-capability-views.md
  - docs/adr/ADR-0041-granularity-and-scope.md
  - docs/adr/ADR-0042-material-review.md
  - docs/adr/ADR-0043-query-evidence.md
  - docs/adr/ADR-0044-bounded-evidence.md
  - docs/adr/ADR-0045-definition-contrast.md
  - docs/adr/ADR-0046-managed-windows-template.md
  - docs/adr/ADR-0047-m00-publication-and-extensions.md
  - docs/adr/ADR-0048-mechanic-candidates.md
  - docs/adr/ADR-0049-mechanic-revision.md
  - docs/adr/ADR-0050-module-contract.md
  - docs/adr/ADR-0051-guide-expansion.md
  - docs/adr/ADR-0052-mechanics-depth.md
  - docs/adr/ADR-0053-mechanic-inference.md
  - docs/adr/ADR-0054-mechanic-adaptation.md
  - docs/adr/ADR-0055-mechanic-pairing.md
  - docs/adr/ADR-0056-mechanic-semantic.md
  - docs/adr/ADR-0057-mechanic-hybrid.md
  - docs/adr/ADR-0058-mechanic-review.md
  - docs/adr/ADR-0059-mechanic-document.md
  - docs/adr/ADR-0060-mechanic-precision.md
  - docs/adr/ADR-0061-mechanic-context.md
  - docs/adr/ADR-0062-mechanic-chains.md
  - docs/adr/ADR-0063-mechanic-roles.md
  - docs/adr/ADR-0064-mechanic-scope.md
  - docs/adr/ADR-0065-mechanic-evidence.md
---

# Local 04 模板内嵌知识库 架构骨干

Local 04 供给固定的原件、快照、离线包和只读工具。①决定设计证据与 H1 签认，②决定工程接收、接线、复验与采用。**当前 H1 允许零引用，H2 保持关闭。** 用开发仓复验时先核对[消费方固定版本](#consumer-pins)，再选择入口。

## Table of Contents

- [Context and inherited invariants](#context-and-inherited-invariants) · 需求基线与度量
- [Coupling radar](#coupling-radar) · 共享数据和失效范围
- [Design paradigm and boundaries](#design-paradigm-and-boundaries) · 写入权、读取链与[消费方固定版本](#consumer-pins)
- [AI and probabilistic boundaries](#ai-and-probabilistic-boundaries) · 证据、隔离和评测
- [Invariants and decisions](#invariants-and-decisions) · AD-1 至 AD-15 与增量约束
- [Consistency conventions](#consistency-conventions) · 名称、路径和回执
- [Stack](#stack) · 双语言环境与实测范围
- [Structural seed and operations](#structural-seed-and-operations) · 构建、恢复与验证
- [Contract index](#contract-index) · 契约与架构决策索引
- [Capability map](#capability-map) · E01 至 E15 的落点
- [Explicitly deferred decisions](#explicitly-deferred-decisions) · 分工与再议条件
- [Open questions](#open-questions) · 交接前限制

## Context and inherited invariants

以[产品需求 v0.2](../../../local-04-knowledge-prd-v0.2.md)为现行依据，联读[规格](../initiative-local-04.md)、[产品能力矩阵](../prd-local-04/prd-local-04.md#capabilities-matrix)及[验收映射](../prd-local-04/prd-local-04.md#acceptance-traceability)。[v0.1](../../../local-04-knowledge-prd-v0.1.md)及[上游细节](../upstream-load-bearing-details.md)保留原行号与仍适用的例子。首轮 E01–E07 与既有 AD 编号不变。E08–E15 将既有增量单独归属，不改历史票、快照或签认。无上级架构骨干。

按[本轮度量](../prd-local-04/prd-local-04.md#okrs)逐分支判读。下列 Passable / Good 数字只供核对首轮提议。未经创作者确认，不把分档或现有规模设为新增门槛。

| 目标 | 首轮提议对照 | 本轮核对与决策 |
| --- | --- | --- |
| OKR-1 验收 | ④完整行 100% / 再含部分行的④侧 100% | UAC-01 至 UAC-19（14 分两支）与 R02-01 至 R02-05 分列实测、样本和未验。AD-9、13、15 区分技术验证与签认 |
| OKR-2 目录 | 模板、模块、配方、视觉各 1，工具、排错各 5，指南 24，骨架 2，词条 6 / 另列 3 预设和 12 词条提议 | AD-1、AD-3、AD-4、AD-11 保留独立计数。[主目录](../../../kb/snapshots/kbs-b380cd49fe1cb66f/catalog.json)按版本共 73 行，3 已发布、70 候选。`stats` 按未退役且有原件的非夹具 ID 去重。六词条不能加上图实例来满足词条分档 |
| OKR-3 可重现 | 10 种状态各有夹具 / 同快照 100 次逐字节一致 | AD-5 至 AD-8、10、11、15 固定通用结果。专用包另核相同模式、版本、输入、顺序、理由及隔离，逐稿列得失 |
| OKR-4 Windows | 导入及按下、释放、点击计数 1、1、2 / PCK 启动并辨认两个同级工程 | AD-2、9、12、13、14 分离源与运行目录。M00 按语言核完整发行物，取证不能跨引擎、平台或运行方式抵用 |

[不变量](../prd-local-04/prd-local-04.md#invariants)中，INV-1/1a、10 约束离线只读，INV-2 至 INV-6（含 3a）限定精确版本和确定性，INV-7/7a/7b、8、9、11 限定生命周期与出处，INV-12 至 INV-16 约束分记、无模型、视觉、宿主及夹具。新增 INV-17 模式隔离、INV-18 宿主与状态、INV-19 建议与决定、INV-20 独立运行，分别由下列隔离规则、AD-8/14、AD-4/15、AD-9/11 承接。

## Coupling radar

| 共同依赖 | 生产方与使用方 | 变更时必须复核 |
| --- | --- | --- |
| 固定条目及快照行 | E01、E07 → E02–E06、E10–E12 | 版本、归档、发布决定和派生字段分开。新投影不能反填旧快照 |
| 固定源与有向关系 | E03、E08、E09 → E12、E15 | 先排除污染再构图。创作关联只进允许的对照路径，禁止进入隔离评测包 |
| 宿主、状态与时钟 | E02、E04、E10、E11、E13 | 声明、静态校验、真实接线各自验证。展示与玩法分开，组合与可执行配方分开 |
| 历史链与检索结果 | E05、E12 → E13 → E14 → E15 | 绑定清单、实际版本和读取器。候选变动须同步更新依赖、配对、指南和引用，保留未决条件 |
| 读取器和信任来源 | E01、E07、E08–E10 → ①、② | 同一目录版本仍可能因读取器摘要或仓库提交不符而被拒。固定用例与真实调用分别验证 |

## Design paradigm and boundaries

采用本地文件、独立读取进程和串行维护入口。箭头由调用者指向所用入口或文件。图中的写入均在维护方或调用方自己的边界内。

```mermaid
flowchart TD
    M["④维护者"] --> A["local_kb_admin.py"]
    A -->|校验与投影| S["entries / decisions / verifications"]
    A -->|登记与切换| C["snapshots / index / current"]
    A -->|新目录| X["通用只读导出"]
    M --> B["按来源和模式构建"]
    B -->|独立分发| V["GDD v1 与 Capability v2 各自的包和回执"]
    U["① / ② 受信适配器"] -->|通过版本与环境检查后| R["local_kb.py"]
    R -->|只读| C
    R -->|核对原件| S
    U -->|按用途固定的只读入口| V
    D["本地使用者"] --> P["mechanic_candidates.py / mechanic_evidence.py"]
    P -->|按版本核验| T["机制候选资料与规则清单"]
    E["隔离评测进程"] -->|仅核准视图或预测输入| F["独立受限副本"]
```

| 唯一写入责任 | 路径与调用链 | 约束 |
| --- | --- | --- |
| ④维护者登记原件，管理员决定发布、退役或补档 | [维护入口](../../../kb/tool/local_kb_admin.py) → [源校验](../../../kb/tool/local_kb/admin_sources.py) → [记录核对](../../../kb/tool/local_kb/admin_records.py) → [构建与激活](../../../kb/tool/local_kb/admin_snapshot.py) | 校验与统计不会发布。运行样例须显式调用对应验证命令 |
| ④维护者构建独立包 | [GDD 只读视图](../../../kb/gdd/README.md)、[能力资料](../../../kb/capabilities/README.md) → [离线分发](../../../kb/releases/README.md) | 排除表和参考答案留给维护者与评分者。调用方只接收核准文件 |
| ①保存原稿、提取、采纳和签认 | 先保存提取，后按原句、机制组或能力图核对。切换视角复用原段、语言、范围和来源 | A/B 保留差异及未决项。零引用重导不访问④。带引用按冻结件重导，附件缺口另列。升级另记，体验变化回设计端 |
| ②接收设计、预览和采用 | C–G 从工程预读、机制草稿、Flow 核词到装配、排错。每个目标仓各自保存来源项目、修订和独立接收件 | 单 Flow 需所属已确认 H4，项目修补需目标修订、Pn、受影响 Flow 与确认引用。纯导出可零 Flow，跨 Flow 字体共用批次。直接采用、适配、自建、只验证分记，④不写项目 |

### Consumer pins

以 Local 04 `f7630cfa`、① `26da677` 和②本地适配器文件为核对点。后续在① `1c5fc67` 复跑视觉、联合查询与消费端反例，结果相同，范围见[读取交接](../../../docs/workflows/local-04-reader-compatibility.md)。②本地 HEAD 无法解析，首轮按文件摘要绑定 `local02/kb.py`（`ecdd88e5…`）与 `local02/m01/terms.py`（`be9aad9e…`）。以下省略号表示摘要前缀，执行端必须比对完整值。后续默认入口的引文分段、目录隔离及[中文提示复验](../../../docs/workflows/local-04-reader-compatibility.md#中文提示专项)单列版本，未扩大信任范围。

| 实际调用 | 固定对象与信任校验 | 核对结果及恢复责任 |
| --- | --- | --- |
| ① `workbench/kb_reader.py::v1` → 临时暂存校验过的脚本和 Schema → `local_kb.py` 的 `query` 或 `open`（`--request -`） | `kb_reader_io.py` 默认 `kbs-07b076cddbbd05bd`。词义与视觉共用文件集合摘要 `ba8e4c5b…` | 本次开发仓集合为 `56bbbc7f…`，视觉请求返回 `reader_corrupt`，未进入目录检索。指定旧提交时已读到对应快照的 v1 响应。不能把拒绝算作零命中或把成功读取算作命中 |
| ① `kb_reader_gdd.py` 与 `kb_capabilities.py::author_batch` | [GDD v1](../../../kb/releases/gdd-v1/author/receipt.json) 固定模式与视图。[v2.6 创作包](../../../kb/releases/v2.6/author/receipt.json) 固定 `kbc-365d668d7e98551589fe43b8`，实际调用 `reader25.py` | 本次①机制组查询取得结果。读取器文件名不决定包版本。反例索引的存在不保证消费界面已展示 |
| ② `local02/kb.py::KB.template` → `KB.open` | 先核 `CHECKOUTS` 与读取器，独立导出另核 `DELIVERY_READER` 全树摘要。指引与 GDScript 用 `kbs-07b076cddbbd05bd`，C# 用 `kbs-5b1d01428c2e4b35`。适配器核对两版当时的 `candidate` | 当前提交两语言均返回 `publisher_checkout_required`。在认可的旧提交上两者均能取回模板。不能把当前开发树或任意新导出当作已获信任的分发件 |
| ② `local02/m01/terms.py` | `verified` 核对创作包回执 `57199c9b…` 和读取器，`auxiliary` 使用 GDD 回执 `f001d225…` | 本次核到 v2.6 创作快照，GDD 查询报告 `multiple`、`adopted=false`。仅证明部分读取，未覆盖同稿双项目、缺件恢复、重复接收和签认重导 |

两端通用读取对照采用独立副本 `3e97c760bf0bc4ac0dd83dab9832cdc8bc13046f`。这次对照只证明所试请求。恢复先重取原固定版本与对应文件。若要改用新版本，由消费方显式更新信任依据，复验拒绝路径、成功路径和旧版重开。④不降级检查或替换消费方配置。详见[首轮契约](../../../docs/workflows/local-01-kb-contract.md)、[M00 基线](../../../docs/workflows/local-02-m00.md)与[阶段对账](../../../docs/workflows/local-02-module-tracking.md)。

[消费端固定来源](../../../docs/workflows/local-04-reader-compatibility.md)列出复现步骤。初查时②会受继承的 `LOCAL_KB_ROOT` 干扰。06t 显式绑定核准路径并清除子进程覆盖，已通过[错误目录与缺档对照](../../../docs/workflows/local-04-reader-compatibility.md#默认入口技术复验)。

## AI and probabilistic boundaries

检索、版本、权限、兼容性和状态校验均由确定性规则执行。GDD 作为数据读取，文本不能选择进程、目录、模式或写入目标。词面与稀疏概念向量在本机计算，分值只用于排序。无模型服务、网络回退、计量调用或自动采用。外部解释和接线草案不能代替人工决定。

- **分包前隔离。** [GDD 清单与投影](../../../kb/gdd/projection.py)先沿来源分组、重复和依赖关系排除 A2Z 整源、派生与混合污染。普通资料保留来源、原件位置与修订。图只使用全部父项均可见的资料。无法证明来源、模式或排除闭包时停止相应评测。
- **读取前校验。** 从受信提交或独立固定摘要核对回执，再核 ZIP、模式、快照、过滤、视图、索引和读取器。创作用 `author`，隔离评测仅用 `evaluation`。禁止从待验包自取信任依据或回退通用目录。v2.5、v2.6 同模式可共用定义快照，不能共用结果。若调用方缓存，键至少区分版本、模式、快照、过滤及 ZIP 或索引摘要、完整引用和请求。
- **评分与预测分离。** GDD 隔离回归固定 100 份输入与分组。机制推导另锁读取器、规则投影、标签和正文，预测进程只见获准数据与正文，答案由评分进程持有。不得给评测进程挂载开发仓、创作包、旧缓存或评分材料。临时目录和子进程本身不证明系统权限隔离。
- **分组报告。** [逐稿评测](../../../assessments/mechanic-coverage/evidence.md)分列同稿、首次未见来源、自然组、机制分层组、自编、来源重叠、无适配标签与独立复标状态。核对可用性、首位与前三、辅助项、八维与空间适配、缺口冲突、误配、漏召及逐稿新增和丢失。保留首测与修后回放，已揭晓或用于调参的记录只作回归。

## Invariants and decisions

以下沿用 AD-1 至 AD-15 的原编号和裁定。增量按[决策索引](../../../docs/architecture/ADR_INDEX_GODOT.md)限定适用范围。接受架构规则不授予发布或签认权。

### AD-1 — ④数据与工具放在并列的 `kb/` 树

- **Binds:** all
- **Prevents:** 文档定位控制面误发游戏条目或携带兄弟仓资料。
- **Rule:** [ADOPTED] ④的条目、快照、夹具、证据摘要、JSON 契约与查询代码归 `kb/`。`knowledge/`、`dev_cli knowledge-*` 和 `Game.Core/Contracts/` 各守原职责。仅复用定位算法。指南原件留在 [docs/game-type-guides](../../../docs/game-type-guides/)，工程配套另立清单。

### AD-2 — 根工程隔离嵌套 Godot 工程

- **Binds:** E02、E04、E10、E11
- **Prevents:** 根 C# 工程导入嵌套场景、重复 UID 或向发行包混入样例。
- **Rule:** [ADOPTED] 保留 `kb/.gdignore`、根导出排除及 [Git 隔离规则](../../../.gitignore)。保存已登记 UID，排除引擎缓存和本机构建物。验证使用专用副本，根场景不得依赖 `kb/`。

### AD-3 — 条目身份与内容不可变

- **Binds:** E01–E07、E10–E12
- **Prevents:** 同名异类、同版异物或历史读取带入新字段。
- **Rule:** [ADOPTED] 固定 `id@MAJOR.MINOR.PATCH`，同 ID 跨版本保持同一类别。`entry.json` 登记来源、固定修订、许可、署名、文件摘要及固定依赖。任何已存正文、素材、依赖、默认值或配方接线顺序变化都升版。决定和验证独立追加。缺档只允许显式一次补档，核对预期摘要，原无预期时标记未证实。GDScript 0.1.0 已按 [DR-0001](../../../kb/decisions/DR-0001.json) 补回，旧缺档快照仍返回 `unavailable`。

### AD-4 — 生命周期只由决定记录驱动

- **Binds:** E01、E07、E10
- **Prevents:** 推荐、验证、补档或目标采用被误当发布。
- **Rule:** [ADOPTED] 管理端按 DR 整数序号重放，拒绝重复、日期倒退或起点不符。只允许 candidate → published、candidate → retired、published → retired。未决定时保持候选。缺档不得发布。按[M00 发布清单](../../../docs/workflows/local-02-m00.json)，DR-0002 至 DR-0004 仅发布指引及两语言模板。骨架、模块和配方未因此发布。

### AD-5 — 不可变快照与原子指针

- **Binds:** E01、E07、E10–E12
- **Prevents:** 新旧行混读、静默降级或未激活的决定混入分发。
- **Rule:** [ADOPTED] [目录验证器](../../../kb/tool/local_kb/catalog.py)按去除 `snapshot_id` 后的紧凑规范 JSON 摘要生成 `kbs-` 加前 16 位。落盘目录须为规范字节，同 ID 只复用完全相同内容。维护端串行登记再原子切换。显式指定先验格式，非法返回 `invalid_request`，不可用返回 `snapshot_missing`。省略时只认 [current.json](../../../kb/snapshots/current.json) 所指版本、ID 和完整摘要，不可用返回 `no_catalog`。不按目录时间或最大编号猜测。

### AD-6 — 只读结果契约 `local-kb.result.v1`

- **Binds:** E01、E03–E07、E10–E12、①、②
- **Prevents:** 把运行失败当无命中，或把专用包字段塞入共享协议。
- **Rule:** [ADOPTED] [通用读取器](../../../kb/tool/local_kb/reader.py)每次输出一个 UTF-8 JSON 对象，诊断写 stderr。退出 0 对应 `hit/multiple/zero_hit/ok`，2 对应 `invalid_request`，3 对应 `no_catalog/snapshot_missing`，4 对应 `id_missing/version_missing/unavailable`。启动环境不可用的 5 不要求结果 JSON。非空 `details` 纳入联调。适配器错误与专用包状态均不扩充十种结果。

### AD-7 — 确定性查询管线

- **Binds:** E01、E03–E06、E11、E12
- **Prevents:** 错误扩大可见范围、组合不同操作的条件或截断后误报唯一命中。
- **Rule:** [ADOPTED] [请求](../../../kb/tool/local_kb/request.py)校验后加载一个快照。[查询](../../../kb/tool/local_kb/query.py)依次限定可见范围、类别、退役状态、结构条件，再按精确 ID、别称及词元评分。同键任选、异键求交。工具硬筛选须在同一操作内成立，环境参数只标适用性。按分数降序、有原件优先、类别与 ID 升序、版本数值降序决胜。按截断前命中数判状态。零命中保留已查范围，不暴露不可见项。

### AD-8 — 可用性与生命周期是两个维度

- **Binds:** E01、E02、E04、E05、E10–E13
- **Prevents:** 缺档当退役、依赖有环仍交付，或误拒共享依赖。
- **Rule:** [ADOPTED] [精确重开](../../../kb/tool/local_kb/reopen.py)区分无 ID、类别不符和缺版本。核本版元数据、归档与传递依赖，区分当前访问路径和已完成节点。环或缺件返回 `unavailable` 与缺项。完整退役条目可开，并列退役依赖。固定打开不按查询范围筛选，受信边界必须在分发前落实。模块内字面资源图由维护端另行判环，不把跨条目检查当作模块内部检查。

### AD-9 — 验证记录独立于不可变内容

- **Binds:** E02–E07、E10–E15
- **Prevents:** 参考图冒充本版实拍、上游声明冒充实测或运行依赖日志。
- **Rule:** [ADOPTED] [验证记录](../../../kb/verifications/)按版本追加，分记引擎、系统、方式与证据级别。实拍须绑定条目、场景、输入或状态、附件与分辨率。缺本版通过记录时显示候选待验。读取只认快照摘要，后补附件须另出快照。原始日志、样本标签和开发缓存均不得成为分发件的启动或恢复依赖。

### AD-10 — 夹具是独立的完整 kb 根

- **Binds:** E01、E04、E05、E08、E15
- **Prevents:** 测试发布、模拟签认或评测答案流入正式结果。
- **Rule:** [ADOPTED] [契约及选型夹具](../../../kb/fixtures/)以 `--kb-root` 显式选择，夹具条目带标记，决定只在同根生效。`empty` 和 `game-project` 分别模拟无目录与目标仓。H2 夹具不产生正式资格。隔离评测另外执行分包、输入和进程权限限制。

### AD-11 — `local-kb` 是独立的标准库 Python 入口

- **Binds:** all
- **Prevents:** 查询带入维护能力、误写游戏或假定每个专用工具随通用目录交付。
- **Rule:** [ADOPTED] [local_kb.py](../../../kb/tool/local_kb.py) 与 Windows 包装调用 `query/open`。[open_recipe.py](../../../kb/tool/open_recipe.py) 固定配方重开，[lookup_debug.py](../../../kb/tool/lookup_debug.py) 固定排错检索。拒绝覆盖别名类别或空目标。按 `--kb-root`、`LOCAL_KB_ROOT`、脚本所在 kb 根依次解析。默认零写入，显式 `--log` 仅指向调用方批准的项目外证据路径。按[导出白名单](../../../kb/tool/local_kb/admin_readonly.py)分发。

### AD-12 — 模板源在仓内，ZIP 确定性构建

- **Binds:** E02、E10
- **Prevents:** 将原件重压、覆盖成派生包或用另一语言补缺。
- **Rule:** [ADOPTED] [模板构建器](../../../kb/tool/local_kb/admin_template.py)分验原件、源树和发行 ZIP。发行件固定时间与属性、按路径段排序、无压缩，内置 `template-manifest.json` 核对身份和其余全部文件摘要。原 ZIP 保留原字节。先验外包再验清单，拒绝链接、越界、重复名和大小写冲突，只解到空目录。保留直属 Node 型 GameMount，UI 自带 Control。配套独立校验，禁止追加到旧 ZIP。

### AD-13 — Windows 验证在 `logs/` 下的解压副本中进行

- **Binds:** E02、E04、E10、E11
- **Prevents:** 运行污染原件、复用旧产物或单看退出码误判交付。
- **Rule:** [ADOPTED] [维护端验证](../../../kb/tool/local_kb/admin_verify.py)在 `logs/kb/verify/` 的独立工程及独立用户目录运行。变异只作用于副本。核对按下、释放、点击、信号及界面，释放触发变异须在按下阶段失败。两个同级工程同构建名分别启动，核对日志、退出码及各自产物。实际 M00 分语言验证见下表。接管既有工程先预览，保留原场景、InputMap 和修改，用该工程自己的冒烟及目标包启动。

### AD-14 — 交付 GDScript 的宿主边界静态检查

- **Binds:** E02、E04、E07、E10、E11、E13
- **Prevents:** 越界加载、表现模块接管输入或重复结算。
- **Rule:** [ADOPTED] [静态边界检查](../../../kb/tool/local_kb/admin_boundary.py)按 ADR-0035 核已支持脚本与资源。宿主只用 `res://` 和 `user://`，外联受 HTTPS、`ALLOWED_EXTERNAL_HOSTS` 与 `GD_OFFLINE_MODE` 约束。禁止外部代码、进程启动和动态装包。全局输入、循环与时钟归宿主。控件只能处理自己的 GUI 意图，表现只写局部显示、音频和缓存。玩法字段须有唯一写入者。静态规则不证明任意动态行为，也不替代 C# 的独立校验。

### AD-15 — 跨仓通用读取只经 CLI JSON 交互

- **Binds:** E01–E06、E08–E15、①、②
- **Prevents:** 将私有 Python 模块视为公共 API，或以候选、夹具及读取成功替代采用。
- **Rule:** [ADOPTED] ①②按[固定入口](#consumer-pins)校验后通过子进程读取结果与退出码。GDD 和能力图分别按专用协议消费。机制工具仅作本地对照。H1 锁定一份完整提取，可含多个设计 ID，缺设计证据仍由①预审。工程主次只留草稿。查询、排错、评测和生成建议均不触发采纳、安装、改稿、发布、H2 或 H4 签认。

## Consistency conventions

| 事项 | 共同规则 |
| --- | --- |
| 版本选择 | 项目固定版本优先，其次是显式查询版本，最后是入口默认值。冲突先提示，调用方显式另建修订。重开保留快照、目录版本、完整引用、原件摘要及项目覆盖。推导另存基包与推导清单摘要、读取器修订及请求 |
| 路径和格式 | [路径检查](../../../kb/tool/local_kb/paths.py)要求 kb 相对路径使用正斜线，最长 120 字符，拒绝上跳、链接、重解析点及目录外文件。规范 JSON 使用 UTF-8、键排序和 LF。通用结果无易变时间戳和本机绝对路径，调用方按字节解码 |
| 共享契约 | [Schema 及受限校验器](../../../kb/tool/local_kb/contracts.py)约束通用信封。扩展数据通过 `facets` 和 `details` 传递。历史缺省字段保持原样。破坏性变化须另发版本与 ADR，先复验现有适配器 |
| 交付与权限 | 默认 `playable-ea`、`host-safe`，已有显式选择优先。单机文件权限和调用方固定值界定可见范围。无在线账户、常驻服务、运行时遥测或外部密钥需求。维护库需独立备份 |

## Stack

| 用途 | 本仓固定依据与限定范围 |
| --- | --- |
| 离线工具 | [Python 入口](../../../kb/tool/local_kb.py)要求 3.11+，本地核对环境为 3.12.10。标准库处理文件、ZIP、JSON、子进程与 unittest，无需运行根游戏项目 |
| M00 GDScript | [Windows 发行基线](../../../docs/workflows/local-02-m00.json)对应 Godot 4.5.1 标准版，保存同次 EXE 和外置 PCK。仓内 `verify-template`、`verify-exports` 与 `verify-module` 使用 4.5.1 mono 预检，须单列，不能替代标准版交付验证 |
| M00 C# | [独立工程](../../../kb/entries/engineering-template/local04.godot.windows-csharp/0.1.0/src/README.md)使用 Godot 4.5.1 .NET 与 net8.0。静态验档不执行 MSBuild 或 NuGet。隔离运行核还原、编译、程序集加载和含运行时及数据的完整 Windows 目录，防止长路径或残留产物掩盖失败 |

## Structural seed and operations

```mermaid
erDiagram
    ENTRY_VERSION }o--o{ ENTRY_VERSION : depends_on
    ENTRY_VERSION ||--o{ ARCHIVE_FILE : declares
    ENTRY_VERSION ||--o{ VERIFICATION_RECORD : has
    ENTRY_VERSION ||--o{ DECISION_RECORD : records
    SNAPSHOT ||--o{ SNAPSHOT_ROW : freezes
    SNAPSHOT_ROW }o--|| ENTRY_VERSION : indexes
    POINTER o|--|| SNAPSHOT : selects
```

### 发布与恢复

1. **单写入方。** 管理端以 `.snapshot.lock` 串行处理同根的决定、补档、快照与导出，争用即拒绝。校验原件、历史台账、决定和验证记录后写新目录，重读核对，再依次原子替换台账和当前指针。锁内替换遇占用有界重试，读取者不修改指针。
2. **中断。** 激活失败先保留旧指针并回滚未提交变更。若台账已登记而回滚被锁，按 `ActivationPending` 提示保留源、决定及快照，解除占用后用相同目录版本重试 `snapshot`。若台账已回滚而普通决定文件仍被占用，停写并对照原始请求、锁和完整决定文件，不能凭错误码断言已清除。排除残留或核准原决定后才可恢复。禁止重复决定或补档。物理断电需先比对备份、台账与实际目录，不能假定跨文件事务已自动恢复。
3. **导出。** `validate_delivery` 核默认目录、登记记录、决定摘要和模块、指南投影。`export-readonly` 只向源目录之外的新目标交付，临时构建后改名。含所需读取器、契约、历史快照、声明过的归档和验证附件。排除维护代码、决定原文、夹具、测试、机制候选工具、独立分发包与工程配套。按原版本分别找回缺件，禁止从日志拼装。
4. **回退。** 代码用对应修订，数据按固定快照或同版同模式受信包重开。清除错误派生缓存后重新校验。消费方恢复自己的原配置及采用记录，不重写已签结果。修复后另存新回执，旧失败与首次评测保留，不能把上版通过记录当成本次结果。

### 首轮 mono 导出环境的复现

[ADR-0035](../../../docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md) 所指的安装顺序保留在此，仅适用于首轮 Windows 4.5.1 mono 验证。[历史安装记录](../../../kb/verifications/engineering-template/local04.godot.windows-gdscript/0.1.1/VR-20261212-02.json)只证明当时机器的模板就绪。本轮未执行安装。

1. 维护者先核对编辑器版本和 `%APPDATA%/Godot/export_templates/4.5.1.stable.mono/` 内的 `windows_release_x86_64.exe` 与 `windows_debug_x86_64.exe`。已齐备时直接进入验证。缺件且获准联网安装时，在仓根把 `RUNNER_TEMP` 指向 `logs/tmp/export-templates/` 的绝对路径，创建并进入该目录。
2. 获取原版本的模板归档并在空目录检查内容。旧版 PowerShell 的 `Expand-Archive` 不接受该扩展名。

   ```powershell
   curl.exe -fL --retry 3 -o mono_export_templates.tpz https://github.com/godotengine/godot/releases/download/4.5.1-stable/Godot_v4.5.1-stable_mono_export_templates.tpz
   python -m zipfile -e mono_export_templates.tpz unpacked
   ```

3. 核对 `unpacked/templates/version.txt`（如有）与目标版本，按原路径将 `templates/` 内容置入对应版本目录。再核两份 EXE。仅登记已核实的安装状态，回到仓根后再单独执行 `verify-template` 和 `verify-exports`。安装记录不能代替包启动证据。

### 增量数据流

| 场景 | 输入、判定与输出 |
| --- | --- |
| E08、E09 原稿与能力图 | [GDD 入口](../../../kb/gdd/read_view.py)保留独立普通资料。能力图按轻预设、稳定能力、具体机制、规则明细分层。关联保持方向和原文定位，只展开一跳。项目确认与明确范围覆盖优先，重叠冲突留未决。作品名仅作反查与消歧。相邻两行须同对象、同范围且明确承接，遇否定、例外、换主语或空行停止。弱相关只给依据。①与②按组拼接引文须核原行号和范围。初查的空行丢失问题已在① `e953038` 与② 06t 复验关闭。无法证明相邻的引文不得作为连续行为的验收依据。v2.6 的可选反例绑定定义 ID、版本、摘要、来源或人工标记，区分行为不同、证据不足和可共存，缺失为未知，不改变排序 |
| E10 语言与配套 | [配套核验](../../../kb/tool/verify_m00_extensions.py)只认 v2。v1 由② `local02/blueprint.py` 的 `extension` 按原语言和摘要复验，未知清单拒绝。v1 保留显示示例，v2 另验独立计数器、重复挂载、解绑和原逻辑恢复。缺当前语言文件停止所选扩展，另一语言缺件不影响该组。配套随独立清单恢复，原发行件保持原字节 |
| E11 资源与宿主 | [投影器](../../../kb/tool/local_kb/module_contract.py)读取完整非夹具新模块的内置契约，仅两个旧 0.1.0 原件按摘要走迁移表。解析场景、脚本和资源的字面引用，忽略注释，保留路径大小写，按不区分大小写的后缀识别源码。复制前核对文件及其父目录是否冲突，拒绝自环、回边、缺档、越界、漏许可与目标冲突，允许共享无环依赖。再合并固定模块依赖闭包。筛选字段和复制清单来自同一契约。迁移前 `kbs-f328bb9082a962b0` 不回填，迁移后 `kbs-37d24b2a17e12684` 起同快照查询与打开一致 |
| E11 行为 | 宿主实例化、挂载、接线、补送初值，再启用输入。事件型不另开时钟，步进型由宿主给增量。`ui.score_display` 将 `score_changed` 接入 `show_value`，计时与领取各自持有分数。`ui.result_pulse` 按事件去重，用 `sample_at` 采样外部绝对秒数，倒退不重播音效或结算。静音仍可辨。清理先停输入、解绑、停音再释放。直接使用可省配方，选配方须核全部固定模块 |
| E12 八维资料 | [指南投影](../../../kb/tool/local_kb/guide_projection.py)保留原 24 份的 142 节和占位符，区分本仓新增 20 份与 Steam 11 主类型的编辑映射。固定包 4.0.0 含 39 骨架与 6 预设。空间、时间、输入、运动与物理、镜头、集成、循环、资源与规则各自区分 `unknown`、`not_applicable` 和 0。区分重开、重生、局部复位，恢复与保留集合不能交叠。114 条指南关联可双向查询，条件未满足不推荐，推导须另有项目依据。创作图关联不可进隔离包 |
| E13 组合与推导 | [16 套静态组合](../../../kb/tool/local_kb/composition.py)核固定成员与事件签名，仅可整体省略可选叶节点。依赖先初始化和结算，逆序释放。同阶段核输入、时基、镜头和独占槽，跨阶段核状态唯一写入。推导独立维护 77 套机制、46 份指南、13 个变体和 23 条策略。基础与变体不可重复。双成员控制权转交或阶段隔离保留原冲突与宿主确认条件，禁止串接多个草稿。冲突、歧义或缺前置时暂停相关装卸与结算 |
| E14 整稿复核 | [1.6.3 入口](../../../kb/tool/mechanic_evidence.py)核[清单链](../../../kb/tool/local_kb/evidence_source.py)后读至多 2,000,000 字节 UTF-8。`review` 默认规则，`--expand` 与 `infer` 查看展开。先核当前、规划、预留、可选与单机范围，再做等长屏蔽、章节与相邻行为检查。使用去 BOM 后的原文字符半开区间，分辨动作方、对象、条件、控制和结果。主项限循环角色。[精排](../../../kb/tool/local_kb/evidence_reader.py)排除弱命中后重建有效引用、指南及配对，仅明确控制链可恢复明细段被削减的分数。现行网络或设备缺口即使有单机候选也禁止配对、初始化、结算和销毁。无合格主项仍保持未决 |
| E15 回放 | [离线包校验](../../../kb/releases/verify.py)与[机制评测](../../../assessments/mechanic-coverage/evidence.md)分开。机制数据包按 `mechanic_candidates.py verify --package-version <原版>` 核对，整稿算法才以 `mechanic_evidence.py --edition <原版>` 交给已封存旧入口，保留实际版本、原条件与历史失败。新规则不能替换旧分数、旧参考或首次揭晓结果 |

### 验证选择

此表给出复验路径，执行结论以相应版本的原始回执为准。

| 分支 | 正向与失败检查 |
| --- | --- |
| R02-01 目录兼容 | [共享回放](../../../kb/tool/tests/test_shared_contract.py)核 18 用例、10 状态。旧模块开档不得补新字段，快照缺失不得读当前版。核前后文件树与 [Windows 桥接测试](../../../scripts/ci/tests/test_local_kb_suite.py) |
| R02-02 包与模式 | `python -B kb/releases/verify.py all both` 核历史链和双模式。错回执、错模式、混入排除源或摘要变化时停止 |
| R02-03 机制资料 | `python -B kb/tool/mechanic_candidates.py verify` 与[组合测试](../../../kb/tool/tests/test_depth.py)、[整稿测试](../../../kb/tool/tests/test_mechanic_evidence.py)核章节、依赖、错版、复位、错误宿主和筛除后的引用 |
| R02-04 模块接入 | [契约测试](../../../kb/tool/tests/test_module_contract.py)核外部时钟、计分信号、写宿主分数零命中，并检查签名、资源、状态和时钟反例。[verify-module](../../../kb/tool/local_kb/admin_modules.py)分别运行独立场景和固定模板宿主，要求退出成功及完整标记。视觉实拍和项目复验分列 |
| R02-05 工程兼容 | [发布门](../../../kb/tool/tests/test_publication_gate.py)核默认发布决定。按[M00 复验](../../../docs/workflows/local-02-m00.md)分别测试原快照、独立只读副本、两语言配套及缺件，另核实际消费方信任限制 |

## Contract index

| 边界 | 责任与现状 | 权威契约或实现 |
| --- | --- | --- |
| 通用数据 | E01、E07，v1 已有 | [条目](../../../kb/contracts/local-kb-entry.v1.schema.json)、[快照](../../../kb/contracts/local-kb-catalog.v1.schema.json)、[指针](../../../kb/contracts/local-kb-pointer.v1.schema.json)、[决定](../../../kb/contracts/local-kb-decision.v1.schema.json)、[补档](../../../kb/contracts/local-kb-restore.v1.schema.json)、[验证](../../../kb/contracts/local-kb-verification.v1.schema.json) |
| 通用调用 | E01，v1 冻结 | [请求](../../../kb/contracts/local-kb-request.v1.schema.json)、[结果](../../../kb/contracts/local-kb-result.v1.schema.json)、[共享用例](../../../kb/fixtures/contract-l01/cases.json) |
| 设计核对 | E08、E09、E15，独立包 | [GDD 请求](../../../kb/gdd/contracts/request.v1.schema.json)、[GDD 结果](../../../kb/gdd/contracts/result.v1.schema.json)、[能力请求](../../../kb/capabilities/request.v2.schema.json)、[能力结果](../../../kb/capabilities/result.v2.schema.json)、[离线清单](../../../kb/releases/manifest.json) |
| 工程交付 | E02、E10，三项已发布 | [发布基线](../../../docs/workflows/local-02-m00.json)、[ZIP 内清单校验](../../../kb/tool/local_kb/admin_template.py)、[配套 v1](../../../docs/templates/m00/engineering-extensions-1/manifest.json)、[配套 v2](../../../docs/templates/m00/engineering-extensions-2/manifest.json) |
| 模块与配方 | E04、E11，候选 | [接入契约](../../../kb/contracts/local-kb-module-contract.v1.schema.json)、[迁移表](../../../kb/contracts/module-bindings.v1.json)、[配方校验](../../../kb/tool/local_kb/kinds/recipe.py) |
| 机制材料和推导 | E12–E14，本地候选 | [八维 v4](../../../kb/contracts/local-kb-mechanic-profile.v4.schema.json)、[候选清单](../../../kb/mechanics/v4/manifest.json)、[推导清单](../../../kb/mechanics/evidence/manifest.json)、[命令语义](../../../kb/mechanics/evidence.md) |

### 决策适用范围

| 关联 Epic | ADR 与生效范围 |
| --- | --- |
| E01–E07 | [ADR-0033](../../../docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md) 条目与只读结果、[ADR-0034](../../../docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md) 目录和工具、[ADR-0035](../../../docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md) 打包与验证。[ADR-0036](../../../docs/adr/ADR-0036-local-kb-source-archives.md) 修订原件和挂点假设，[ADR-0037](../../../docs/adr/ADR-0037-local-kb-consumer-baseline.md) 固定首轮结果与实拍校验，[ADR-0038](../../../docs/adr/ADR-0038-local-kb-archive-recovery.md) 限定补档和只读导出 |
| E08、E09、E15 | [ADR-0039](../../../docs/adr/ADR-0039-local-gdd-isolated-views.md) 五源隔离、[ADR-0040](../../../docs/adr/ADR-0040-capability-views.md) 分层关系、[ADR-0041](../../../docs/adr/ADR-0041-granularity-and-scope.md) 粒度与作用域、[ADR-0042](../../../docs/adr/ADR-0042-material-review.md) 定义与实例证据、[ADR-0043](../../../docs/adr/ADR-0043-query-evidence.md) 作品消歧、[ADR-0044](../../../docs/adr/ADR-0044-bounded-evidence.md) 相邻行边界、[ADR-0045](../../../docs/adr/ADR-0045-definition-contrast.md) 定义与可选反例 |
| E10、E11 | [ADR-0046](../../../docs/adr/ADR-0046-managed-windows-template.md) C# 独立交付、[ADR-0047](../../../docs/adr/ADR-0047-m00-publication-and-extensions.md) 默认发布与配套、[ADR-0050](../../../docs/adr/ADR-0050-module-contract.md) 旧模块按原件摘要迁移及新模块接入 |
| E12、E13 | [ADR-0048](../../../docs/adr/ADR-0048-mechanic-candidates.md) 独立候选、[ADR-0049](../../../docs/adr/ADR-0049-mechanic-revision.md) 复位和旧包重开、[ADR-0051](../../../docs/adr/ADR-0051-guide-expansion.md) 双语与章节依据、[ADR-0052](../../../docs/adr/ADR-0052-mechanics-depth.md) 八维深化与组合 |
| E13、E15 | [ADR-0053](../../../docs/adr/ADR-0053-mechanic-inference.md) 同稿推导、[ADR-0054](../../../docs/adr/ADR-0054-mechanic-adaptation.md) 变体、[ADR-0055](../../../docs/adr/ADR-0055-mechanic-pairing.md) 双成员控制权与阶段草稿 |
| E14、E15 | [ADR-0056](../../../docs/adr/ADR-0056-mechanic-semantic.md) 短文本、[ADR-0057](../../../docs/adr/ADR-0057-mechanic-hybrid.md) 规则与概念向量、[ADR-0058](../../../docs/adr/ADR-0058-mechanic-review.md) 折叠与展开、[ADR-0059](../../../docs/adr/ADR-0059-mechanic-document.md) 整稿重排、[ADR-0060](../../../docs/adr/ADR-0060-mechanic-precision.md) 技术屏蔽、[ADR-0061](../../../docs/adr/ADR-0061-mechanic-context.md) 同句补证、[ADR-0062](../../../docs/adr/ADR-0062-mechanic-chains.md) 文档和行为链、[ADR-0063](../../../docs/adr/ADR-0063-mechanic-roles.md) 控制权、[ADR-0064](../../../docs/adr/ADR-0064-mechanic-scope.md) 范围、[ADR-0065](../../../docs/adr/ADR-0065-mechanic-evidence.md) 弱证据与控制结果 |

## Capability map

表中 AD 编号指向共享边界。专用包和推导仅沿用精确版本、确定性和失败不回退原则，排序、模式和结果封装分别服从各自协议。

| Epic | 能力 | 负责落点 | 约束 |
| --- | --- | --- | --- |
| E01 目录内核与只读查询 | CAP-1、CAP-2、CAP-3、CAP-14 | [通用读取](../../../kb/tool/local_kb/)、[契约夹具](../../../kb/fixtures/contract-l01/) | AD-1、3–8、10、11、15 |
| E02 GDScript 模板与建仓指引 | CAP-4、CAP-5 | [模板与指引](../../../kb/entries/engineering-template/) | AD-2、3、8、9、12–14 |
| E03 词义与视觉 | CAP-6、CAP-7 | [词条](../../../kb/entries/capability/)、[视觉](../../../kb/entries/visual-ref/) | AD-3、7、9、15 |
| E04 模块与配方 | CAP-8、CAP-9、CAP-14 | [模块](../../../kb/entries/module/)、[配方](../../../kb/entries/recipe/)、[配方夹具](../../../kb/fixtures/recipe-l02/) | AD-2、3、8–11、13–15 |
| E05 骨架、预设与指南 | CAP-10、CAP-14 | [候选骨架](../../../kb/entries/mechanic-skeleton/)、[预设](../../../kb/entries/light-preset/)、[指南](../../../kb/entries/type-guide/)、[H2 夹具](../../../kb/fixtures/h2-l02/) | AD-3、8、10、15 |
| E06 工具与排错 | CAP-11、CAP-12 | [工具](../../../kb/entries/tool/)、[官方排错](../../../kb/entries/troubleshooting/) | AD-3、7、11、15 |
| E07 管理员维护与发布 | CAP-13 | [决定](../../../kb/decisions/)、[交付校验](../../../kb/tool/local_kb/admin_snapshot.py) | AD-3–5、9–11、14 |
| E08 GDD 事后核对与隔离 | CAP-15 | [五源构建](../../../kb/gdd/build_views.py)、[固定视图](../../../kb/releases/gdd-v1/) | AD-10、11、15，INV-17、19、20 |
| E09 分层能力图与离线分发 | CAP-16 | [历史发布](../../../kb/releases/)、[对照及可选反例](../../../kb/capabilities/v26/README.md) | AD-3、7、11、15，INV-17、19、20 |
| E10 M00 双语言模板与配套 | CAP-17 | [模板交付](../../../docs/workflows/local-02-m00.md)、[配套](../../../docs/templates/m00/) | AD-2–5、9、12–15，INV-20 |
| E11 原子模块接入契约 | CAP-18 | [模块投影](../../../kb/tool/local_kb/module_contract.py)、[宿主验证](../../../kb/tool/local_kb/admin_modules.py) | AD-3、5–9、13、14，INV-18、19 |
| E12 双语指南与八维机制资料 | CAP-19 | [指南](../../../kb/tool/local_kb/guide_projection.py)、[深度参数](../../../kb/tool/local_kb/depth.py) | AD-3、5、7、8、15，INV-17、19 |
| E13 组合推导与兼容性 | CAP-20 | [静态组合](../../../kb/tool/local_kb/composition.py)、[配对策略](../../../kb/tool/local_kb/pairing.py) | AD-8、11、14、15，INV-18、19 |
| E14 整稿行为证据检索 | CAP-21 | [范围](../../../kb/tool/local_kb/scope_reader.py)、[精排](../../../kb/tool/local_kb/evidence_reader.py) | AD-7、11、15，INV-19、20 |
| E15 评测隔离与可复现性 | CAP-22 | [发布校验](../../../kb/releases/verify.py)、[逐稿评测](../../../assessments/mechanic-coverage/) | AD-9–11、15，INV-17、19、20 |

## Explicitly deferred decisions

| 事项 | 责任与重新核对条件 |
| --- | --- |
| 正式 H2、机制发布 | 管理员另作合法发布且②另获开放决定后，②才可据有效 H1 与 ADR 核唯一已发布、版本固定可解析的主项及零至多次项。辅助、预设、临时条目和夹具不可代替主项 |
| 真实项目接入 | ②在 M01 核接收与重导，在装配、试玩、恢复和发行阶段核目标场景、输入穿透、可见性、音频、授权、补丁与实际启动。M00、M14 基础的历史签认不外推。工程元数据待重构 |
| 扩展实现 | 有明确项目需求与独立证据后再定新增原子模块、跨语言适配或 3D 工程实物。当前不引入 Embedding、i18n。能力资料除可选反例外的七类统一字段继续暂缓，模块输出与生命周期仍为接入契约职责 |

## Open questions

- **分档审批。** [OQ-12](../prd-local-04/prd-local-04.md#deferred-decisions-and-risks) 由创作者在拟设发布门槛前决定。本次不追认历史提议。
- **消费方升级。** ①②如需接纳新的开发仓修订，由各自维护方决定信任值和升级时点。当前按原固定来源交接，M01 仅有部分路径的证据。
- **模块资源环。** 以 `f7630cfa` 为基线，模块内字面自引和回边可绕过原遍历。E11 实施需单独验证拒绝两种环、允许菱形共享并保持历史投影。修复结论以对应实施回执为准，此处不声明通过。
