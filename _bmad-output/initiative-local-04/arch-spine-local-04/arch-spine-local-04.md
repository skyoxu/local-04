---
title: "Local 04 模板内嵌知识库 架构骨干（Architecture Spine）"
template: arch-spine
label: "Architecture Spine"
version: 1.0.0
category: delivery
initiative: initiative-local-04
status: draft
created: "2026-12-11"
updated: "2026-12-11"
view: offer
mode: freeform
sources:
  - _bmad-output/initiative-local-04/initiative-local-04.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - _bmad-output/initiative-local-04/.memlog.md
  - local-04-knowledge-prd-v0.1.md
  - AGENTS.md
  - project.godot
  - .gitignore
  - knowledge/contracts/
  - scripts/python/_knowledge_locator_core.py
  - scripts/python/knowledge_locator.py
  - scripts/python/publish_knowledge_catalog.py
  - scripts/python/dev_cli.py
  - scripts/python/local_hard_checks_support.py
  - scripts/python/_project_health_checks.py
  - scripts/ci/install_export_templates.ps1
  - scripts/ci/tests/test_knowledge_template_leakage.py
  - docs/adr/ADR-0020-contract-location-standardization.md
  - docs/adr/ADR-0025-godot-test-strategy.md
  - docs/adr/ADR-0031-security-profile-host-safe-default.md
  - docs/adr/ADR-0032-review-evidence-gate.md
adrs:
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
---

# Local 04 模板内嵌知识库 架构骨干

## Table of Contents

- [Context and inherited invariants](#context-and-inherited-invariants) -- 来源、OKR 门槛、INV、本仓既有约束
- [Coupling radar](#coupling-radar) -- 跨 epic 共享的耦合信号
- [Design paradigm and boundaries](#design-paradigm-and-boundaries) -- 数据仓 + 只读读取器 + 维护入口；依赖方向
- [Invariants and decisions](#invariants-and-decisions) -- AD-1 至 AD-15
- [Consistency conventions](#consistency-conventions) -- 命名、格式、编码、路径、体量
- [Stack](#stack) -- 已在本机核实的版本
- [Structural seed and operations](#structural-seed-and-operations) -- 目录骨架、ERD、验证门、导出模板安装
- [Contract index](#contract-index) -- `kb/contracts/` 下的契约指针
- [Capability map](#capability-map) -- E01-E07 落点与所受 AD
- [Explicitly deferred decisions](#explicitly-deferred-decisions) -- 留给各 epic 的决定
- [Open questions](#open-questions) -- 尚未定的骨干问题
- [Assumptions and decisions made unattended](#assumptions-and-decisions-made-unattended) -- 无人值守期间的裁定

## Context and inherited invariants

- 驱动票：[initiative-local-04.md](../initiative-local-04.md)（commit `39bc420e`）；细化：[prd-local-04.md](../prd-local-04/prd-local-04.md)；上游承重细节：[upstream-load-bearing-details.md](../upstream-load-bearing-details.md)；SSoT：[local-04-knowledge-prd-v0.1.md](../../../local-04-knowledge-prd-v0.1.md)。
- 无上级 `arch-enterprise`。本骨干的规范性决定已写成三份已接受 ADR：[ADR-0033](../../../docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md)（条目、版本、生命周期、快照与只读结果契约）、[ADR-0034](../../../docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md)（仓内布局与工具栈）、[ADR-0035](../../../docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md)（模板打包与 Windows 验证）。
- 继承共享名词（只引用）：条目（entry）、条目种类（kind）、固定引用（`id@version`）、目录快照（catalog snapshot）、一致性夹具快照（fixture snapshot）、可见范围（visibility scope）、固定归档（archive）、查询结果（query result）、已查范围（searched scope）、验证记录（verification record）、决定记录（decision record）。

**OKR 门槛（只引用，不复述）**

| OKR | Passable | Good | 本骨干的承接点 |
| --- | --- | --- | --- |
| 验收覆盖（OKR-1） | 100% “④完整”行 | + 100% “④部分”行的④侧 | AD-9 验证记录、AD-13 证据路径 |
| 目录规模（OKR-2） | 1 模板、1 模块、1 配方、5 排错、5 工具、24 类型指南、2 候选骨架、6 词条、1 视觉参考 | + 3 轻预设 + 12 词条 | AD-3 条目种类、AD-11 `stats` 维护命令 |
| 状态可区分（OKR-3） | 每个结果状态至少一条夹具 | + 同一快照重复 100 次输出逐字节一致 | AD-6 规范化输出、AD-7 确定排序、AD-10 夹具 |
| Windows 4.5.1 深度（OKR-4） | 导入 + headless 冒烟 1、1、2 | + PCK 导出并启动；两个同级工程可辨认 | AD-12、AD-13 |

**INV 承接**：查询只读与默认零写入（INV-1、INV-1a）→ AD-11；精确版本、原件缺失、不回退快照（INV-2、INV-3、INV-3a）→ AD-5、AD-8；结果确定与零命中回显（INV-4、INV-5）→ AD-6、AD-7；无目录可辨（INV-6）→ AD-5；发布权、合法转移、版本不可变（INV-7、INV-7a、INV-7b）→ AD-3、AD-4；退役（INV-8、INV-9）→ AD-7、AD-8；离线（INV-10）→ AD-11；出处（INV-11）→ AD-3；验证分记（INV-12）→ AD-9；无模型决定（INV-13）→ AD-7；视觉待验（INV-14）→ AD-9；宿主边界（INV-15）→ AD-14；夹具隔离（INV-16）→ AD-10。

**从代码核实并采纳的本仓约定**

| 约定 | 证据 | 本骨干的处理 |
| --- | --- | --- |
| `knowledge/` 是仓库文档定位控制面（消费者 `repository-session`、`chapter4-6`、`review`），发布链从 Git `main` 生成 | `knowledge_locator.py`、`publish_knowledge_catalog.py`、`knowledge-locator-result.v3` | 不改动，④并列建设（AD-1） |
| 泄漏测试禁止 `knowledge/`、`scripts/python/`、`scripts/sc/` 出现兄弟仓业务标识 | `scripts/ci/tests/test_knowledge_template_leakage.py` | ④条目出处需写兄弟仓名与修订，因此数据与工具不放在这些目录（AD-1、AD-11） |
| 根 `project.godot` 是 C# 工程；`.gdignore` 已用于 `docs/`、`logs/`、`_bmad/` | 文件扫描结果 | `kb/.gdignore` 隔离嵌套工程（AD-2） |
| `.gitignore` 全局忽略 `*.uid` 与 `logs/*` | `.gitignore` | `kb/` 下 `.uid` 需反向放行；原始日志不入库，验证摘要入 `kb/verifications/`（AD-2、AD-9） |
| `dev_cli.py` 已 847 行，受棘轮规则约束 | 行数统计 | `local-kb` 不挂在 `dev_cli`（AD-11） |
| 本机 Python 无 `pytest`、无 `jsonschema`；既有 Python 测试用 `unittest` | 导入检查、`scripts/ci/tests/*` | 标准库实现与测试（AD-11） |
| 已有 mono 导出模板安装脚本，依赖 `RUNNER_TEMP` | `scripts/ci/install_export_templates.ps1` | 本地按 ADR-0035 的步骤调用（AD-13） |
| ADR-0020 的契约 SSoT 指游戏运行时 C# 契约 | ADR-0020 正文 | ④数据契约是工具/跨仓 JSON 契约，放 `kb/contracts/`，不进 `Game.Core/Contracts/`（ADR-0034 记载） |

## Coupling radar

扫描 PRD 各 epic 的 “Saved for this epic” 后，只保留跨 epic 信号：

| 信号 | 涉及 epic | 骨干处理 |
| --- | --- | --- |
| 所有种类共用一个 `id@version` 引用形状与一个结果结构 | E01、E03-E06 | AD-3、AD-6 |
| `open_recipe`、`lookup_debug` 是 `local-kb` 的薄别名，状态码相同 | E01、E04、E06 | AD-11 |
| 条目间多对多引用（配方依赖模块、预设引用模块）与依赖缺失即 `unavailable` | E01、E04、E05 | AD-8 |
| 生命周期状态与内容不可变分离；退役不改内容 | E01、E07 | AD-3、AD-4 |
| 发布写新快照后原子切换指针 | E01、E07 | AD-5 |
| 三套一致性夹具（①契约、②配方、② H2）共用同一夹具隔离机制 | E01、E04、E05 | AD-10 |
| 模板、模块最小宿主、反馈模块都需 Windows Godot 4.5.1 实测并分记环境 | E02、E04 | AD-9、AD-13 |
| 全部交付 GDScript 遵守宿主边界 | E02、E04、E07 | AD-14 |
| 外部材料许可与出处字段 | E03、E04、E06 | AD-3（字段必填），逐源核验留各 epic |

## Design paradigm and boundaries

**范式**：文件型不可变数据仓 + 无状态只读读取器 + 单独的维护入口。无服务、无数据库、无网络。目录数据就是 Git 中的 JSON、Markdown 与 Godot 文件；“发布”只是生成一个新的不可变快照并原子切换指针。

| 单元 | 位置 | 拥有 | 不得做 |
| --- | --- | --- | --- |
| 条目源（entry sources） | `kb/entries/<kind>/<id>/<version>/` | 条目正文、默认值、出处、随附素材与示例；登记后不可变 | 携带生命周期状态或验证结论 |
| 模板源 | `kb/entries/engineering-template/<id>/<version>/src/` 与同目录 ZIP | 静态 GDScript 工程与其 ZIP 归档 | 被根工程导入 |
| 决定记录 | `kb/decisions/` | 发布、退役的管理员决定 | 被读取流程（A-G）写入 |
| 验证记录 | `kb/verifications/<kind>/<id>/<version>/` | 正例、边界、反例、限制与环境三元组摘要 | 存放原始日志（原始日志在 `logs/`） |
| 目录快照 | `kb/snapshots/<snapshot-id>/catalog.json` + `kb/snapshots/current.json` | 某一时刻全部条目的索引、状态、摘要 | 发布后被修改 |
| 一致性夹具 | `kb/fixtures/<set>/`（各自是完整的 kb 根） | 合成快照，可含 `published` 夹具骨架 | 混入正式快照 |
| 契约 | `kb/contracts/*.schema.json` | 条目、快照、结果、记录的 JSON Schema | 引用 `knowledge/contracts/` 的旧版本形状 |
| 读取器 `local-kb` | `kb/tool/local_kb.py` + `kb/tool/local_kb/` 包 | `query`、`open`；别名 `open_recipe.py`、`lookup_debug.py` | 写任何文件（除调用方显式给出的 `--log` 路径） |
| 维护入口 | `kb/tool/local_kb_admin.py` | 校验、构建模板 ZIP、记录决定、补档、生成快照、切换指针、统计、Windows 验证 | 被 ①/② 的读取流程调用 |

```mermaid
flowchart TD
    Admin["local_kb_admin.py（管理员）"] -->|校验并生成| Snap["kb/snapshots/（不可变快照 + current.json）"]
    Admin -->|读| Entries["kb/entries/（不可变条目源）"]
    Admin -->|读写| Dec["kb/decisions/"]
    Admin -->|写摘要| Ver["kb/verifications/"]
    Admin -->|原始日志| Logs["logs/kb/**"]
    Reader["local_kb.py query/open（只读）"] -->|读| Snap
    Reader -->|读| Entries
    Reader -->|读| Ver
    Alias["open_recipe.py / lookup_debug.py"] --> Reader
    Contracts["kb/contracts/*.schema.json"] -.约束.-> Snap
    Contracts -.约束.-> Reader
    L01["Local 01"] -->|子进程调用，读 stdout JSON| Reader
    L02["Local 02"] -->|子进程调用，读 stdout JSON| Reader
    Fixtures["kb/fixtures/<set>/（完整 kb 根）"] -->|--kb-root| Reader
```

依赖方向只向下：维护入口与读取器共用 `kb/tool/local_kb/` 包，读取器不导入维护代码，`kb/tool/` 不导入 `scripts/python/**`。

**遥测与 OKR 度量钩子**：无运行时遥测。度量来自三处：`local_kb_admin.py stats` 的种类计数（OKR-2）、单元测试与确定性重复测试的结果（OKR-3）、`kb/verifications/` 的环境分记摘要与 `logs/kb/**` 原始日志（OKR-1、OKR-4）。

## AI and probabilistic boundaries

<!-- settled out: Local 04 严格无模型（INV-13）；Local 02 的 codex exec 边界属于 Local 02，不在本仓。 -->

## Invariants and decisions

### AD-1 — ④数据与工具放在并列的 `kb/` 树

- **Binds:** all
- **Prevents:** 把④条目塞进 `knowledge/` 控制面后触发兄弟仓标识泄漏测试，或让 Chapter 消费者读到④条目。
- **Rule:**
  1. 维护入口与读取器 shall 将全部④条目、快照、夹具、契约、决定、验证记录与 `local-kb` 代码放在仓库根 `kb/` 下。
  2. 本仓 shall 保持 `knowledge/`、`dev_cli knowledge-*`、`knowledge-locator-result.v3` 与 `docs/game-type-guides/` 原件不变；E05 将 24 份类型指南导入 `kb/entries/type-guide/` 并标注源目录路径与固定提交。
- **Why:** 两者语义不同：`knowledge/` 定位仓库文档并绑定 Git `main`；④是带生命周期的版本化条目目录。详见 ADR-0034。

### AD-2 — 根工程隔离嵌套 Godot 工程

- **Binds:** E02、E04
- **Prevents:** 根 C# 工程导入模板、模块最小宿主或配方场景中的 `project.godot`、脚本与资源，造成 UID 冲突或导出混入。
- **Rule:**
  1. 仓库根 `kb/.gdignore` shall 始终存在；模板、模块最小宿主与配方参考场景等嵌套 Godot 工程 shall 只位于 `kb/` 下。
  2. 根 `project.godot` 与根 `export_presets.cfg` shall 不引用 `kb/` 下任何资源。
  3. `.gitignore` shall 增加 `!kb/**/*.uid`、`kb/**/.godot/` 与 `kb/**/artifacts/`。

### AD-3 — 条目身份与内容不可变

- **Binds:** E01、E02-E07
- **Prevents:** 同一 `id@version` 在两台机器上内容不同，状态变更误作内容变更，或各种类扩展字段破坏 `E01` 模式校验。
- **Rule:**
  1. 条目引用 shall 采用 `id@MAJOR.MINOR.PATCH`；`id` shall 匹配 `^[a-z0-9]+([._-][a-z0-9]+)*$`；`kind` shall 取 10 个封闭值之一。
  2. 每个版本目录 shall 含 `entry.json`，其通用信封固定顶层字段（`additionalProperties: false`），通过 `facets`（扁平可筛选键）与 `details`（种类负载）向 E02-E06 开放扩展，并列明出处、固定修订、许可与署名、`archive_state`（`"present"` 或 `"missing"`）及目录其余文件相对路径与 SHA-256。
  3. `kind: engineering-template` 且 `maturity: guidance` 的条目（如 `local04.setup_guide@0.1.0`）shall 设 `archive_state: "present"`，仅含 `entry.json` 与 `body.md`，不要求 `src/` 或 `.zip`；原件缺失的模板 `local04.godot.windows-gdscript@0.1.0` shall 设 `archive_state: "missing"` 与 `files: []`。
  4. 生命周期状态与验证结论 shall 不写入版本目录。
  5. 维护入口 shall 拒绝已入任一快照且 `archive_state: "present"` 版本的任何摘要变化；`"missing"` 版本仅允许管理员单次显式补档转为 `"present"` 后永久冻结（任一快照已记 `present` 或已有补档决定即拒绝；缺失条目尽可能登记 `expected_archive_sha256`，无法比对时补档决定须标 `original_unverified: true`）。
  6. 同一 `id` 的 `kind` shall 在全部版本与快照中固定；信封 shall 含 `visibility`（可见范围名列表，缺省 `["public"]`）。
- **Why:** 状态与验证在登记后仍会变化；放进内容会破坏 INV-7b；显式信封阻止 E01 与 E02-E06 在模式严格度上冲突。

### AD-4 — 生命周期只由决定记录驱动

- **Binds:** E01、E07
- **Prevents:** 未经管理员决定出现 `published`，或出现重复/非法状态转移。
- **Rule:**
  1. 条目状态 shall 由 `kb/decisions/DR-<4 位以上数字>.json` 按解析后的整数序号升序推导（拒绝整数重复，如 `DR-0001` 与 `DR-00001`），校验日期非递减（同日合法）且 `from_status` 等于当前推导状态；未出现在任何决定中的版本为 `candidate`。
  2. 维护入口 shall 只接受 candidate→published、candidate→retired、published→retired，并拒绝同态重复转移与逆序编号。
  3. 每条决定记录 shall 含决定人、日期、引用、原状态、新状态与理由；首轮正式目录不写入任何 `published` 决定（initiative OQ-3）。

### AD-5 — 不可变快照与原子指针

- **Binds:** E01、E07
- **Prevents:** 查询读到新旧混合数据、静默回退快照，或 `snapshot_id` 自引用不可重算。
- **Rule:**
  1. 维护入口 shall 把快照写入新目录 `kb/snapshots/<snapshot-id>/catalog.json`，其中 `snapshot-id` 为 `"kbs-"` 加“去除 `snapshot_id` 字段后以紧凑形式 `separators=(",", ":")`、`sort_keys=True`、`ensure_ascii=False`、UTF-8 编码”的字节流 SHA-256 前 16 位十六进制（不同于落盘的两空格缩进形式，见 ADR-0033 §3），并收录该快照时刻的 `VR-*.json` 路径列表与验证摘要；同名目录已存在时字节相同即复用、不同即中止（视为碰撞）。
  2. 维护入口 shall 在新快照校验通过后以同目录临时文件加 `os.replace` 替换记录 `snapshot_id`、`catalog_version` 与完整 `catalog_sha256` 的 `kb/snapshots/current.json`（遇 Windows `PermissionError` 有界重试，失败则保留旧指针并以非零退出），保留旧快照目录，并在 `kb/snapshots/index.json` 只追加登记新快照 id；`validate` 发现已登记快照目录缺失即失败。
  3. 读取器 shall 按请求 `--snapshot` 优先：值不匹配 `^kbs-[0-9a-f]{16}$` 返回 `invalid_request`（`snapshot_id_malformed`）；格式合法但 kb 根不存在、快照缺失或校验失败一律返回 `snapshot_missing` 而不回退（即使 `current.json` 缺失）。
  4. 若未指定 `--snapshot`，读取器 shall 读取 `current.json` 并校验 `catalog_sha256` 与目标 `catalog.json`；kb 根不存在、缺失或损坏返回 `no_catalog`。
  5. 两条路径 shall 都要求 `catalog.json` 落盘字节等于其解析结果的规范缩进序列化（拒绝 BOM 与重排版）。

### AD-6 — 只读结果契约 `local-kb.result.v1`

2026-12-19 增量遵循 [ADR-0039](../../../docs/adr/ADR-0039-local-gdd-isolated-views.md)。AD-6 和 AD-11 的既有接口不变。GDD 维护端先冻结来源、依赖和排除策略，再导出分离的只读目录。消费进程只见选定目录，按外部固定摘要校验后查询或精确重开。评分资料独立存放，禁止回退创作目录。详见[数据流与复验](../../../kb/gdd/README.md)。

[ADR-0040](../../../docs/adr/ADR-0040-capability-views.md) 扩展独立 V2 路径。先复用旧原件投影，再按可见父项建图、建候选和译名。清单绑定模式、过滤摘要、内容版本与一跳关系，离线启动方核验单包回执。详见[增量规格](../capability-v2.md)。

- **Binds:** E01、E03-E06；Local 01、Local 02
- **Prevents:** ①与②对同一输入得到不同形状的结果，或把失败误读为零命中。
- **Rule:**
  1. `query` 与 `open` shall 向 stdout 输出一个符合 `kb/contracts/local-kb-result.v1.schema.json` 的 JSON 对象。
  2. `status` shall 取封闭枚举：`hit`、`multiple`、`zero_hit`、`ok`、`id_missing`、`version_missing`、`unavailable`、`no_catalog`、`snapshot_missing`、`invalid_request`；细分原因写入 `reason`，不新增状态。
  3. 输出 shall 不含时间戳与绝对路径，全部路径采用相对 kb 根的 POSIX 路径，并以 UTF-8、`sort_keys=True`、`ensure_ascii=False`、两空格缩进、结尾单个 `\n` 序列化。
  4. CLI 退出码 shall 为：0 = `hit`/`multiple`/`zero_hit`/`ok`；2 = `invalid_request`；3 = `no_catalog`/`snapshot_missing`；4 = `id_missing`/`version_missing`/`unavailable`。
- **Why:** 结果本身不含易变字段，OKR-3 Good 的“逐字节一致”无需额外规范化步骤；locator v3 只有 `matched`/`insufficient_match`/`blocked`，无法表达本枚举（RSK-6），详见 ADR-0033。

### AD-7 — 确定性查询管线

- **Binds:** E01、E03-E06
- **Prevents:** 不同实现给出不同候选顺序、跳过 `invalid_request` 顺序或引入模型判断。
- **Rule:**
  1. `query` shall 要求 `--kind`（支持单个或逗号分隔/重复枚举值）并支持 `--text`、`--filter key=value`、`--scope`、`--include-retired`、`--limit` 与 `--request -`（stdin JSON，符合 `local-kb.request.v1`，与其余查询参数互斥，混用或未知键即 `invalid_request`）；`--kind` 值拆分、去空白、去重并升序后回显；`--filter` 同键为或、异键为且，标量按字符串比较（布尔为 `true`/`false`），列表按成员匹配，条目无该键即不匹配；`--scope` 在快照加载后对照 `visibility_scopes` 校验（未知即 `invalid_request`/`unknown_scope`，回填 `snapshot_id`），条目归属由信封字段 `visibility`（缺省 `["public"]`）决定；`open` shall 要求 `<id>@<MAJOR.MINOR.PATCH>`，`--kind` 可选。
  2. 读取器 shall 按固定优先级执行：请求校验（`invalid_request`）→ 快照解析（`snapshot_missing`/`no_catalog`）→ 可见范围过滤 → `kind` 过滤 → 退役过滤（默认排除，`--include-retired` 包含）→ 结构化 `facets` 筛选 → 精确 `id` 匹配 → 别称与词元评分。
  3. 每个候选是一行 `id@version`，状态按候选行数判定；分数为整数（无浮点）；`--limit` 缺省为 20；同分决胜 shall 按分数降序、`archive_state == "present"` 优先、`kind` 升序、`id` 升序、版本数值三元组 `(MAJOR, MINOR, PATCH)` 降序；状态按截断前命中数判定（0/1/>1）；可见集合为空时，结果 shall 为 `zero_hit`、`candidates: []` 且不含任何计数。
  4. 环境兼容性（工具版本、语言、系统）shall 只做软评估并标注 `applicable`/`unmet_conditions`/`reference_only`/`needs_verification`，不因条件未满足而过滤（UAC-13）。
  5. 读取器 shall 不调用模型或网络；评分权重 shall 集中于常量模块并由测试锁定。
- **Why:** 词元规则沿用 `_knowledge_locator_core.tokens`（ASCII 词元 + 中文二元组），以复制并注明来源的方式复用，不跨目录导入（AD-11）。

### AD-8 — 可用性与生命周期是两个维度

- **Binds:** E01、E02、E04、E05
- **Prevents:** 把退役当成缺失，把缺失依赖的配方当成可用，或因依赖成环陷入死循环。
- **Rule:**
  1. `open` 查到 ID 后若传入 `--kind` 与注册种类不符，读取器 shall 返回 `invalid_request`（`kind_mismatch`）；ID 不存在返回 `id_missing`，版本未登记返回 `version_missing`。
  2. 对已登记版本，`open` shall 校验快照记录的 `archive_state == "present"`、版本目录内声明文件存在（拒绝 `..` 与软链接逃逸）与 SHA-256，并以 `active_stack`（判环）加 `done_set`（菱形 DAG 复用）递归校验 `entry.json` 声明的固定依赖 `id@version`；未声明的游离文件与快照后新增的 `VR-*.json` 被读取器忽略（快照为准，由 `validate` 拦截）。`open` 不受 `--scope` 约束（固定引用即显式授权）。
  3. 任一文件、摘要、状态（如模板 0.1.0 `archive_state: "missing"`）或依赖校验失败时，`open` shall 返回 `unavailable`（优先于 `ok`），在 `missing` 列出每一缺项且保留已知 `lifecycle`。
  4. 内容与依赖完整时，已退役版本 `open` shall 返回 `ok` 并附 `lifecycle: "retired"` 与依赖退役标记。

### AD-9 — 验证记录独立于不可变内容

- **Binds:** E02、E03、E04、E06、E07
- **Prevents:** 新增实测结果迫使条目改版本，破坏同快照可重复性，或把上游声明记作本仓实测。
- **Rule:**
  1. 维护入口 shall 将验证记录以只追加方式写入 `kb/verifications/<kind>/<id>/<version>/VR-<YYYYMMDD>-<序号>.json`，实拍截图等附件同目录存放。
  2. 每条记录 shall 分别含 `engine_version`、`os`、`run_mode`、`evidence_level`（`upstream-claim`、`locally-installed`、`repo-verified`）与相对 `logs/` 的原始日志路径。
  3. `run_mode` 封闭枚举 shall 为 `headless`、`desktop-interactive`、`visual-capture`、`export-launch`；最小验证记录形状（含该枚举）由 E01 先建。
  4. 读取器 shall 仅从所选快照冻结的验证摘要读取视觉状态（不扫描未入快照文件）；`visual_verification_required` 的条目若快照内不存在任一条 `evidence_level: repo-verified`、`result: pass` 且 `run_mode` 属 `desktop-interactive`/`visual-capture` 的记录，shall 输出“候选参考，当前版本视觉待验证”。

### AD-10 — 夹具是独立的完整 kb 根

- **Binds:** E01、E04、E05
- **Prevents:** 为通过②的 H2 测试而在正式目录发布条目，或夹具泄入正式快照。
- **Rule:**
  1. 每套夹具 shall 位于 `kb/fixtures/<set>/`，由 `--kb-root` 选用；完整 kb 根夹具含各自的 `entries/`、`decisions/`、`snapshots/`，`empty`（无快照）与 `game-project`（伪游戏目录）为非 kb 根夹具。
  2. 夹具条目 shall 带 `"fixture": true`；维护入口 shall 拒绝正式树中的夹具条目与夹具树中的非夹具条目；决定记录只可引用同一 kb 根内的条目（因此 `h2-l02` 可在夹具根内合法发布夹具条目）。
  3. 首轮夹具集 shall 包含 `contract-l01`（E01）、`recipe-l02`（E04）、`h2-l02`（E05）、`empty`（无快照）、`game-project`（INV-1 只读检测用的伪游戏目录）。

### AD-11 — `local-kb` 是独立的标准库 Python 入口

- **Binds:** all
- **Prevents:** 目标游戏仓因缺 `dev_cli` 或第三方包而无法查询，或读取流程误触维护写入。
- **Rule:**
  1. `local-kb` 与维护入口 shall 只用 Python 标准库（最低 Python 3.11），`dev_cli.py`（已 847 行，受棘轮约束）shall 不新增 `local-kb` 子命令。
  2. 读取器入口 shall 为 `python kb/tool/local_kb.py <query|open> ...`，并附 `kb/tool/local-kb.cmd`；别名 `open_recipe.py <ref>` 等价于 `open --kind recipe <ref>`，`lookup_debug.py <症状>` 等价于 `query --kind troubleshooting --text <症状>`。
  3. 读取器启动时 shall 将 stdout 与 stderr 重设为 UTF-8，不导入维护代码，`kb/tool/` 不导入 `scripts/python/**`。
  4. 读取器 shall 默认零写入（仅向显式 `--log <path>` 写日志），按 `--kb-root` > `LOCAL_KB_ROOT` > 脚本所在 `kb/` 解析根目录，目录不可用时返回 `no_catalog`（指定 `--snapshot` 时为 `snapshot_missing`）。
  5. 别名脚本收到调用方 `--kind` 或空目标 shall 返回 `invalid_request`（`kind_override`/`target_empty`）；`local-kb.cmd` 以 CRLF 提交（`.gitattributes` 增 `*.cmd text eol=crlf`），依次尝试 `py -3` 与 `python`，均不可用时退出码 5；读取器在 Python 低于 3.11 时以退出码 5 结束并写 stderr。退出码 5 不属结果契约，表示运行环境不可用。
  6. `--log` 位置由调用方负责；②不得指向目标游戏工程的受版本管理内容（INV-1）。
- **Why:** 整个 `kb/` 目录即可复制分发（见 ADR-0034）。

### AD-12 — 模板源在仓内，ZIP 确定性构建

- **Binds:** E02
- **Prevents:** 同一模板版本在两次构建中得到不同 ZIP，ZIP 与源树漂移，或换行符导致跨机哈希不一致。
- **Rule:**
  1. 模板源树 shall 位于 `kb/entries/engineering-template/local04.godot.windows-gdscript/0.1.1/src/`，ZIP 与之同目录；文本文件按 `.gitattributes` 保持 LF。
  2. 维护入口 shall 以 `ZIP_STORED`、固定时间 1980-01-01 00:00:00、POSIX 路径分段升序、仅文件条目（不写目录项）、固定属性（`create_system=3`、文件 `external_attr = 0o100644 << 16`）构建根目录即工程根的 ZIP，并排除 `.godot/`、`__pycache__/` 与 `artifacts/`；`src/` 文本文件含 CRLF 即拒绝。
  3. ZIP shall 内嵌 `template-manifest.json` 列出其余每个文件的 SHA-256（不含自身）；版本目录 `entry.json` shall 列出 `src/`（不含 `.godot/`）、`body.md`（若有）与该 ZIP 的 SHA-256。
  4. 维护入口 shall 从源树重建 ZIP 并与已登记 ZIP 逐字节比较，不一致即拒绝（INV-7b）。

### AD-13 — Windows 验证在 `logs/` 下的解压副本中进行

- **Binds:** E02、E04
- **Prevents:** 验证改动源树或把导出产物提交进 Git，或用 Linux 结论充当 Windows 证据。
- **Rule:**
  1. 维护入口 shall 把 ZIP 或模块宿主解压到 `logs/kb/verify/<run-id>/<project>/` 后运行 `--godot-bin` 或 `GODOT_BIN` 指定的 Godot，并在记录中写入 `--version` 原文；解压副本 shall 改写为含 `run-id` 的唯一 `config/name` 并启用 `use_custom_user_dir`，维护入口只可清理本次 `run-id` 对应的 `user://` 目录，不得触碰其他 `app_userdata`。
  2. “释放触发”变异 shall 只施加于解压副本；导出产物（`--export-pack` 与 `--export-release`）shall 写入解压工程的 `artifacts/windows/<build>/`。
  3. 首轮验证环境 shall 为本机 Godot 4.5.1 mono 编辑器与 4.5.1 mono 导出模板，验证记录如实写明 `mono`（PCK 通过 `--headless --main-pack` 复核）。

### AD-14 — 交付 GDScript 的宿主边界静态检查

- **Binds:** E02、E04、E07
- **Prevents:** 模板、模块或宿主引入外部路径、明文 HTTP、`OS.execute` 或运行期外部代码加载。
- **Rule:**
  1. 维护入口 `validate` shall 扫描 `kb/entries/**` 与 `kb/fixtures/**`（不含 `.godot/`；仅豁免 `kb/fixtures/<set>/negative/` 下的负向夹具）下全部 `.gd`、`.tscn`、`.tres`、`.cfg` 与 `project.godot`。
  2. 静态扫描 shall 拒绝 `res://` 与 `user://` 之外的文件路径（仅豁免 `export_presets.cfg` 的 `export_path=`）、`http://` 字面量、`OS.execute`/`OS.shell_open`/`OS.create_process`/`OS.create_instance`、`.gdextension`、`ProjectSettings.load_resource_pack`、对 `user://` 或外部路径中脚本与资源的加载，以及未受 `GD_OFFLINE_MODE` / `ALLOWED_EXTERNAL_HOSTS` 约束的网络请求；完整清单见 ADR-0035 §2。
- **Why:** 宿主边界规则的权威仍为 ADR-0019 与 ADR-0031。

### AD-15 — 跨仓只经 CLI JSON 交互

- **Binds:** E01、E04、E05；Local 01、Local 02
- **Prevents:** ①或②导入 `kb/tool` 内部模块后被内部重构破坏，或④被要求提供 H1 主机制门槛。
- **Rule:**
  1. ①与② shall 以子进程调用 `local-kb` 并解析 stdout JSON；`kb/tool/local_kb/` 的 Python 接口 shall 不作为跨仓契约。
  2. ④ shall 不提供 H1 主机制锁定校验；H2 主项 `published` 过滤由②按结果中的 `lifecycle` 字段自行执行。

## Consistency conventions

| Concern | Convention |
| --- | --- |
| 条目 ID | 小写点分，`<领域>.<名称>`，如 `ui.score_display`、`recipe.timer_score_display`；同一快照内不同 `kind` 也不得重名 |
| 版本 | 严格 `MAJOR.MINOR.PATCH`；内容任何变化（含配方仅改接线顺序）登记新版本 |
| 条目种类 | `capability`、`visual-ref`、`mechanic-skeleton`、`light-preset`、`type-guide`、`module`、`recipe`、`engineering-template`、`tool`、`troubleshooting` |
| 成熟度 | `guidance`、`reference-implementation`、`verified-component` |
| 生命周期 | `candidate`、`published`、`retired`（只来自决定记录） |
| 文件名 | 版本目录固定含 `entry.json`；正文 `body.md`；决定 `DR-<4 位以上序号>.json`；验证 `VR-<UTC YYYYMMDD>-<2 位以上序号>.json`（序号取 max+1 并独占创建）；`src/` 内文件名限 ASCII |
| JSON | UTF-8 无 BOM，`\n` 换行；读取用 `utf-8-sig` 容忍 BOM；写出用 AD-6 的序列化参数 |
| 路径 | 存储与输出一律相对 kb 根的 POSIX 路径；不出现盘符；单个文件相对 kb 根路径不超过 120 字符（为目标仓安装前缀与 `.godot/imported/` 预留 `MAX_PATH` 余量）；同目录禁止仅大小写不同的名称 |
| 控制台 | 读取器启动时把 stdout、stderr 重设为 UTF-8；①/② shall 以字节读取 stdout 后按 UTF-8 解码（或 `encoding="utf-8"`），不得依赖 cp936 默认值 |
| 异常 | 读取器顶层捕获全部异常，stdout 只输出合约 JSON：快照加载期失败映射 `no_catalog`/`snapshot_missing`，`open` 读取或解析条目失败映射 `unavailable`；`--log` 写入失败只在 stderr 告警、不改变结果；不得向 stdout 输出 traceback |
| 契约版本 | Schema 文件名 `<名>.v<N>.schema.json`，`schema` 字段 `local-kb.<名>.v<N>`；破坏性变化升 N 并新增或 supersede ADR |
| 日志与证据 | 原始日志写 `logs/kb/<verb>/<run-id>/`；Git 跟踪的结论写 `kb/verifications/` |
| 体量 | 新模块不超过 400 行，新函数不超过 80 行；`kb/tool/local_kb/` 按职责拆分（请求、快照、查询、重开、结果、模式校验、维护） |
| 代码语言 | 代码、注释、打印文本英文；条目正文与指引可中文；不使用 Emoji |
| 测试 | `unittest`；测试位于 `kb/tool/tests/`；每个测试文件可单独运行 |
| ADR 引用 | 代码与测试变更引用 ADR-0033、ADR-0034 或 ADR-0035 中至少一条 |

## Stack

| Name | Version | 核实方式 |
| --- | --- | --- |
| Godot（编辑器，验证用） | 4.5.1 stable mono（`4.5.1.stable.mono.official.f62fdbde1`） | 本机 `godot.cmd --version` |
| Godot 导出模板 | 4.5.1 stable mono（`Godot_v4.5.1-stable_mono_export_templates.tpz`） | 本机未安装；URL 取自 `scripts/ci/install_export_templates.ps1`，2026-12-11 以 HTTP HEAD 核实可达（1,276,830,924 字节）；E02 导出前安装 |
| 模板工程语言 | GDScript（Godot 4.5） | 上游 §1.3 |
| Python（CLI 与测试） | 最低 3.11；本机核实 3.12.10 | 本机 `python --version` |
| Python 依赖 | 仅标准库（`json`、`hashlib`、`zipfile`、`argparse`、`unittest`、`subprocess`） | 本机无 `pytest`、`jsonschema` |
| 测试框架 | `unittest`（标准库） | 与 `scripts/ci/tests/` 一致 |

选择 Python 而非 C# 的取舍见 ADR-0034：`Game.Core` 需要 .NET SDK，本机 `dotnet` 可能缺失，目标游戏仓（GDScript）也不保证有 .NET；Python 已是本仓工具链语言。

## Structural seed and operations

**部署与环境**：无服务与托管。单一环境为 Windows 本机；分发方式是复制 `kb/` 目录（含 `tool/`、`contracts/`、`snapshots/`、`entries/`、`verifications/`），②在目标游戏仓保存只读副本。正式分发裁剪（去掉 `fixtures/`、`tests/`、维护入口）留给 E07。

**运行包络**：无计量依赖，费用为 0。查询全程离线（INV-10）。唯一联网动作是一次性抓取上游原料（E03、E04、E06）与安装导出模板（E02），都由维护者在沙箱外执行。

**发布前验证门**

| 门 | 命令（形状） | 何时 |
| --- | --- | --- |
| 单元与契约测试 | `python -m unittest discover -s kb/tool/tests -t kb/tool` | 每次改动；E01 以 `scripts/ci/tests/test_local_kb_suite.py` 桥接进 `windows-quality-gate.yml`；若再接入 `run-local-hard-checks`，须同步放开封闭步骤 schema（ADR-0034 §4） |
| 确定性重复 | 同一夹具同一输入运行 100 次，比较字节 | 每次改动（OKR-3 Good） |
| 只读检测 | 在 `kb/fixtures/game-project/` 下运行 CLI，比较运行前后文件树摘要 | 每次改动（INV-1、INV-1a） |
| 目录校验 | `python kb/tool/local_kb_admin.py validate` | 生成快照前（INV-7b、INV-11、INV-15、INV-16） |
| 模板与模块实测 | `python kb/tool/local_kb_admin.py verify-template ...`（E02 定名） | 模板或模块登记、版本变化时（OKR-4） |
| 既有硬检查 | `python scripts/python/dev_cli.py run-local-hard-checks` | 每个 epic 关闭前 |

**导出模板安装（OQ-5 已决定，E02 导出前执行一次，需联网，`BypassSandbox`）**：

既有 `scripts/ci/install_export_templates.ps1` 在 Windows PowerShell 5.1 下对 `.tpz` 调用 `Expand-Archive` 会失败（仅接受 `.zip`），且向当前目录写 `godot/`，因此本地不直接调用它（E02 可顺带修复该脚本，修复后可改用）：

1. 建目录 `logs/tmp/export-templates/`，用 `curl.exe -fL --retry 3 -o logs/tmp/export-templates/mono_export_templates.tpz https://github.com/godotengine/godot/releases/download/4.5.1-stable/Godot_v4.5.1-stable_mono_export_templates.tpz` 下载。
2. 用 Python `zipfile` 解压到 `logs/tmp/export-templates/unpacked/`，把其中 `templates/*` 复制到 `%APPDATA%\Godot\export_templates\4.5.1.stable.mono\`（若 `templates/version.txt` 存在，核对其内容为 `4.5.1.stable.mono`）。
3. 确认 `%APPDATA%\Godot\export_templates\4.5.1.stable.mono\windows_release_x86_64.exe` 与 `windows_debug_x86_64.exe` 存在，并把安装结果写入一条验证记录（`evidence_level: locally-installed`），完成后清理 `logs/tmp/export-templates/`。

**最小目录骨架**

```text
kb/
  .gdignore
  contracts/            local-kb-*.v1.schema.json
  entries/<kind>/<id>/<version>/
    entry.json          identity, provenance, license, file digests, dependencies
    body.md             entry text (optional per kind)
    src/                engineering-template only: nested Godot project
    <id>-<version>.zip  engineering-template only
  decisions/            DR-0001.json ...
  verifications/<kind>/<id>/<version>/VR-*.json (+ screenshots)
  snapshots/
    current.json        atomic pointer
    <snapshot-id>/catalog.json
  fixtures/<set>/       full kb roots (contract-l01, recipe-l02, h2-l02, empty, game-project)
  tool/
    local_kb.py         read-only entry: query, open
    local-kb.cmd
    open_recipe.py      alias
    lookup_debug.py     alias
    local_kb_admin.py   maintenance entry
    local_kb/           shared stdlib package
    tests/              unittest suites
```

**核心实体 ERD**

```mermaid
erDiagram
    ENTRY_VERSION ||--o{ ENTRY_VERSION : "depends on"
    ENTRY_VERSION ||--o{ ARCHIVE_FILE : "declares"
    ENTRY_VERSION ||--o{ VERIFICATION_RECORD : "verified by"
    ENTRY_VERSION ||--o{ DECISION_RECORD : "lifecycle from"
    SNAPSHOT ||--|{ SNAPSHOT_ROW : "contains"
    SNAPSHOT_ROW }o--|| ENTRY_VERSION : "indexes"
    POINTER ||--o| SNAPSHOT : "current"
    FIXTURE_SET ||--|{ SNAPSHOT : "owns"
```

## Contract index

| Contract | Status | Owning epic | Canonical path |
| --- | --- | --- | --- |
| 条目元数据 `local-kb.entry.v1` | 待建（E01 定义通用字段；各种类正文字段由 E03-E06 扩展） | E01 | `kb/contracts/local-kb-entry.v1.schema.json` |
| 快照目录 `local-kb.catalog.v1` | 待建 | E01 | `kb/contracts/local-kb-catalog.v1.schema.json` |
| 快照指针 `local-kb.pointer.v1` | 待建 | E01 | `kb/contracts/local-kb-pointer.v1.schema.json` |
| 结果 `local-kb.result.v1`（含封闭状态枚举） | 待建，枚举已由 ADR-0033 冻结 | E01 | `kb/contracts/local-kb-result.v1.schema.json` |
| 查询请求 `local-kb.request.v1`（`--request -`） | 待建 | E01 | `kb/contracts/local-kb-request.v1.schema.json` |
| 决定记录 `local-kb.decision.v1` | 待建 | E07（E01 先建最小形状供推导状态） | `kb/contracts/local-kb-decision.v1.schema.json` |
| 验证记录 `local-kb.verification.v1` | 待建 | E02（E01 先建含 `run_mode` 封闭枚举的最小形状供视觉状态判定） | `kb/contracts/local-kb-verification.v1.schema.json` |
| 模板清单 `template-manifest.json` | 待建 | E02 | `kb/contracts/local-kb-template-manifest.v1.schema.json` |
| 仓库文档定位结果 `knowledge-locator-result.v3` | 既有，不变，④不使用 | 无（模板既有） | `knowledge/contracts/knowledge-locator-result.v3.schema.json` |

Schema 只用一个受限关键字子集（`type`、`required`、`properties`、`items`、`enum`、`const`、`pattern`、`additionalProperties`、`minItems`），由 `kb/tool/local_kb/` 内的标准库校验器执行（ADR-0033）。

## Capability map

| Epic | 能力 | 落点 | 所受 AD 与约定 |
| --- | --- | --- | --- |
| E01 目录内核与只读查询 | CAP-1、CAP-2、CAP-3、CAP-14（①） | `kb/tool/local_kb*`、`kb/contracts/`、`kb/snapshots/`、`kb/fixtures/contract-l01`、`empty`、`game-project` | AD-1、3、4、5、6、7、8、10、11、15 |
| E02 GDScript 模板与建仓指引 | CAP-4、CAP-5 | `kb/entries/engineering-template/local04.godot.windows-gdscript/{0.1.0,0.1.1}/`；建仓与单项目 GDD 指引登记为独立条目 `local04.setup_guide@0.1.0`（种类 `engineering-template`，成熟度 `guidance`）；`.gitignore` 调整 | AD-2、3、8、9、12、13、14 |
| E03 词条与视觉参考 | CAP-6、CAP-7 | `kb/entries/capability/`、`kb/entries/visual-ref/` | AD-3、7、9 |
| E04 模块与配方 | CAP-8、CAP-9、CAP-14（配方夹具） | `kb/entries/module/`、`kb/entries/recipe/`、`kb/fixtures/recipe-l02`、`open_recipe.py` | AD-2、3、8、9、10、11、13、14 |
| E05 骨架、预设、类型指南 | CAP-10、CAP-14（H2 夹具） | `kb/entries/{mechanic-skeleton,light-preset,type-guide}/`、`kb/fixtures/h2-l02` | AD-3、8、10、15 |
| E06 工具目录与排错 | CAP-11、CAP-12 | `kb/entries/{tool,troubleshooting}/`、`lookup_debug.py` | AD-3、7、11 |
| E07 维护与发布 | CAP-13 | `kb/tool/local_kb_admin.py`（`decide`、`snapshot`、`validate` 完整版）、`kb/decisions/` | AD-4、5、10、14 |

## Explicitly deferred decisions

| 决定 | 归属 | 再议触发 |
| --- | --- | --- |
| 各种类正文字段与扩展校验（词条近义差别、视觉资源槽、骨架八维度、工具结构化筛选字段、排错症状与别称） | E03、E04、E05、E06 各自的 `arch-epic` 或首个故事 | 该种类首个条目登记前；字段作为 `local-kb.entry.v1` 的 `facets` / `details` 填入，不改通用信封字段 |
| 评分权重与别称匹配细则 | E01 | E01 首个查询故事；权重以测试锁定后改动需新版本测试基线 |
| 模块最小宿主如何挂进模板（复制目录约定、`GameMount` 用法） | E04 | E04 切分时 |
| 模板内部文件、渲染器选择、`qa/smoke.gd` 写法 | E02 | E02 首个故事 |
| `verify-template` 子命令的参数与日志格式 | E02 | E02 冷烟故事 |
| 分发裁剪命令（排除 `fixtures/`、`tests/`、`local_kb_admin.py`） | E07 | ②首次在目标仓落只读副本前 |
| INV-15 扫描规则的完整清单与误报豁免方式 | E07（E02 先用最小规则自检模板） | E07 首个故事 |
| 标准版（非 mono）编辑器与导出模板的补充验证 | E02 | 追求 OKR-4 Excellent 或用户要求时 |
| 决定记录的签名或作者身份校验 | E07 | 出现多管理员时（首轮单一管理员，`host-safe` 口径不强制签名） |

## Open questions

- 首轮正式目录的 `catalog_version` 命名（建议 `YYYY.MM.N`）由谁确定——管理员（用户）；E07 前可先用 `2026.12.0`。不阻塞 E01。
- Local 01 是否也调用 `local-kb.cmd` 薄壳，还是直接 `python kb/tool/local_kb.py`——Local 01 维护方；两仓联调前。
- 上游样例命令形状 `python knowledge/open_recipe.py` 与本仓 `python kb/tool/open_recipe.py` 不同；是否需在 `knowledge/` 放转发薄壳——用户；默认不放（避免触发泄漏测试与语义混淆）。

## Assumptions and decisions made unattended

用户离开，以下由 Winston 依据上游、PRD、spec 与本仓代码裁定，用户回来后可推翻：

1. **需要架构**：OQ-2、OQ-4、OQ-5、OQ-7 阻塞 E01，且仓规要求代码前有已接受 ADR（编排方裁定）。
2. **ADR 状态 Accepted**：三份 ADR 以 `Accepted` 落盘，依据是编排方在无人值守模式下授权接受；ADR 内注明此点。
3. **并列而非扩展 `knowledge/`**（OQ-2、OQ-4）：理由见 AD-1；发布链不建在 `dev_cli knowledge-publish` 之上，只借用其“生成目录 + 原子指针 + 校验”的模式。
4. **locator-result v3 不足**（RSK-6）：新建 `local-kb.result.v1`；内核以“复制并注明来源”的方式复用词元规则，spec 的“复用内核”触点需改写为“复用算法”。
5. **`kb/` 作为根目录名**：短、无连字符，便于 Windows 路径；与上游 `knowledge/` 样例路径不同，已列为开放问题。
6. **导出模板选 mono**（OQ-5）：已安装编辑器是 mono，.NET 编辑器只认 mono 导出模板；一次安装同时服务根 C# 工程。验证记录如实标注 mono；标准版验证延后。
7. **工具读写分离**：读取器零写入，维护入口独立，A-G 流程不调用维护入口。
8. **采用方导出单个归档**：`local-kb open` 返回归档相对路径与逐文件摘要，复制由①/②执行；读取器不提供写出选项，以守 INV-1。
9. **首轮 `catalog_version`** 暂用 `2026.12.0` `[ASSUMPTION: 管理员可改]`。
10. **审查与修复**：2026-12-11 以 `bmad-review` 的 adversarial 与 edge-case-hunter 两个镜头审查本骨干与三份 ADR（编辑类镜头 structure/prose 未运行，优先实质问题）。必修项已修：骨干与 ADR 矛盾（`--snapshot` 格式错为 `invalid_request`、快照哈希字节形式、决定记录编号与日期、依赖菱形、INV-15 扫描范围、ZIP 属性、零命中 `candidates: []`）以及实现分叉点（可见范围归属字段、请求互斥与筛选语义、整数评分、单次补档与快照台账、异常映射、`.cmd` 换行、`user://` 隔离、路径长度预算）。规范性细节集中在 ADR-0033 “Review clarifications” 一节。
11. **导出模板安装方式**：不直接调用 `install_export_templates.ps1`（PowerShell 5.1 的 `Expand-Archive` 不接受 `.tpz`），改用 `curl.exe` + Python `zipfile`；联网下载已获编排方授权，在构建阶段执行。

[ADR-0041](../../../docs/adr/ADR-0041-granularity-and-scope.md) 在独立完整视图上拆分证据层次。local-scope v1 单独比较项目提供的范围，不进入候选索引或持久化。

## 2026.12.3 关系投影

每种模式独立从 2026.12.2 的同模式可信包派生。区分术语原始依据和实例适用证据。已生效的 supports 正反共用一条边，新增 basis、scope、definition、revision 和理由。保留旧引用、depends_on、uses_definition 和 v2 报文。检索词按当前可见关联展开，不能用于反推证据。

见 [v2.2 复审、回执与联调矩阵](../../../kb/capabilities/v22/README.md)和 [ADR-0042](../../../docs/adr/ADR-0042-material-review.md)。

## 作品与机制检索 v2.3

按同模式 v2.2 父包构建 2026.12.4，保留节点、边和原件。检索代码摘要参与快照。按作品、机制词、分句行为建立候选，先核对目标与效果再排序，query、open、relations 外层契约不变。新增匹配依据只进入 comparison。仅消费端执行同稿重放。

见 [v2.3 回执、场景对照与消费约定](../../../kb/capabilities/v23/README.md)和 [ADR-0043](../../../docs/adr/ADR-0043-query-evidence.md)。

## 同一对象的证据与弱相关参考 v2.4

根据 Local 01 的 kb-cd23-results.md，保留作品消歧，按中英文动作、作用对象、效果、频率、单位及生命周期检索。只在同一对象和范围有明确承接时跨相邻两行。换主语、否定、例外、范围变化或空行应停止关联。保留单行可独立成立的参考。检索强度和规则等价分开，弱相关仅展示来源和依据。不得自动签认、拦截编辑或按候选总数验收。

版本 2026.12.5 继承同模式 v2.3 视图的资料与决策，入口 reader24.py。L2 读取增加 evidence.py，comparison 可增补 strength、candidate_only 和 lines。按模式独立固定回执，保留 v2.3 读取器和快照。隔离侧排除 A2Z 整源及其派生，评测材料不进入包内。

未扩展 Capability 或八类模板字段。详见 [v2.4 交接与对照](../../../kb/capabilities/v24/README.md)和 [ADR-0044](../../../docs/adr/ADR-0044-bounded-evidence.md)。

## 机制质量增量 v2.5 和 v2.6

依据 Local 01 本地 e8ac0fc 更新本轮范围。v2.5 先复审五源，根据行为证据拆出可复用的 L2 候选并保留实例，补双语检索词和显式多对多关联。先冻结四源，再单独加入创作侧 A2Z 派生内容。不以新增数量、比例或覆盖率验收。

v2.6 仅启用可选 counterexamples，按稳定 ID 和版本绑定具体描述、相似点、判别依据及来源或构造标记。分别处理行为不同、信息不足和可以共存。其余七项继续暂缓。没有反例时保持未知，不新增必填、空占位或预审门槛。旧读取入口、历史包及签认保持原样。

两阶段同模式定义快照相同，第二阶段新增独立索引和读取工具。按过滤摘要、包摘要及完整 ref 隔离缓存，拒绝跨版本或跨模式回退。反例不改变检索排序。

见 [定义增量](../../../kb/capabilities/v25/README.md)、[反例交接](../../../kb/capabilities/v26/README.md)和 [ADR-0045](../../../docs/adr/ADR-0045-definition-contrast.md)。
