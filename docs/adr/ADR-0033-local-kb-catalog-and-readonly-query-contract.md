---
ADR-ID: ADR-0033
title: Local 04 Catalog Entry, Lifecycle, Snapshot and Read-only Query Contract
status: Accepted
decision-time: '2026-12-11'
deciders: [Winston (BMad architect, unattended run), orchestrator acceptance on behalf of repository maintainer]
archRefs: [CH05, CH06, CH08]
verification:
  - path: kb/contracts/local-kb-result.v1.schema.json
    assert: Result status is the closed enum of ten values; no timestamp or absolute path fields
  - path: kb/contracts/local-kb-entry.v1.schema.json
    assert: Entry identity, kind enum, provenance, license, archive_state, and per-file SHA-256 are required
  - path: kb/tool/tests/
    assert: Every result status has at least one fixture test; 100 repeated runs are byte-identical; reader writes no file
impact-scope:
  - kb/
  - docs/architecture/ADR_INDEX_GODOT.md
tech-tags: [local-kb, catalog, snapshot, lifecycle, contract, determinism, read-only]
depends-on: [ADR-0019, ADR-0031, ADR-0034]
depended-by: [ADR-0035]
supersedes: []
---

# ADR-0033: Local 04 条目、生命周期、快照与只读查询契约

> 接受说明：本 ADR 在 BMad 无人值守运行中由编排方授权以 `Accepted` 落盘（2026-12-11）。维护者回来后可 supersede。

## Context

Local 04（简称 ④）需要一个固定版本、离线、可追溯出处的只读目录，供独立开发者、Local 01（简称 ①）与 Local 02（简称 ②）按 `id@version` 查询与重开（需求：`local-04-knowledge-prd-v0.1.md`；细化：`_bmad-output/initiative-local-04/prd-local-04/prd-local-04.md`；spec：`_bmad-output/initiative-local-04/initiative-local-04.md`，INV-1 至 INV-16）。

本仓已有 `knowledge/` 控制面与 `knowledge-locator-result.v3`。该契约服务仓库文档定位（消费者 `repository-session`、`chapter4-6`、`review`），状态只有 `matched`、`insufficient_match`、`blocked`，无法区分 `id_missing`、`version_missing`、`unavailable`、`no_catalog`、`snapshot_missing`（PRD RSK-6）。其发布链 `dev_cli knowledge-publish` 从 Git `main` 生成仓库文档目录，不含生命周期与管理员决定。同时，现有 `ADR-0031` 针对可变游戏运行时存档允许 `host-safe` 告警恢复，而 ④ 的只读目录与快照完整性受 `INV-3`、`INV-3a` 约束，必须严格失败关闭（fail closed）。

## Options

1. 扩展 `knowledge-locator-result` 为 v4 并把④条目纳入 `knowledge/` 发布链。代价：混合两种语义；Chapter 消费者会读到④条目；泄漏测试禁止 `knowledge/` 出现兄弟仓标识，而④出处必须写明来源仓库与修订。
2. 新建并列契约族 `local-kb.*.v1`，只借用既有发布链的“生成 + 原子指针 + 校验”模式。代价：多一组 schema 与校验代码。
3. 用 SQLite 或其他数据库保存目录。代价：二进制状态难审查，违背“Git 可审计、复制即分发”的诉求。

选择方案 2。

## Decision

### 1) 条目身份与内容不可变

- 引用格式：`id@MAJOR.MINOR.PATCH`；`id` 匹配 `^[a-z0-9]+([._-][a-z0-9]+)*$`；版本号遵循无前导零语义化版本 `(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)`。
- 同一快照内不同 `kind` 之间 `id` 必须全局唯一，不得重名。
- `kind` 封闭枚举：`capability`、`visual-ref`、`mechanic-skeleton`、`light-preset`、`type-guide`、`module`、`recipe`、`engineering-template`、`tool`、`troubleshooting`。
- 成熟度枚举：`guidance`、`reference-implementation`、`verified-component`。
- 每个版本目录 `kb/entries/<kind>/<id>/<version>/` 的 `entry.json` 必须与路径三元组 `(kind, id, version)` 一致，且目录内不得存在未在 `entry.json` 声明的游离文件（`.godot/`、`__pycache__/` 与 `artifacts/` 除外，与 ADR-0035 ZIP 排除列表一致）。
- `entry.json` 采用顶层字段固定的通用信封（`additionalProperties: false`），包含：`schema`、`id`、`version`、`kind`、`maturity`、`title`、`summary`、`aliases`（条目别称列表）、`provenance`（来源仓库或数据集、固定修订）、`license`（许可与署名）、`archive_state`（`"present"` 或 `"missing"`）、`visual_verification_required`（布尔值，默认 `false`；`visual-ref` 与视觉 `module` 为 `true`）、`files`（目录内其余相对路径与 SHA-256 哈希列表）、`dependencies`（固定 `id@version` 列表）、`facets`（扁平可筛选键，值为标量或字符串列表，供目录索引）、`details`（按 `kind` 扩展的结构化负载，由 E02-E06 各自细化），以及可选 `fixture` 布尔标记。
- `kind: engineering-template` 且 `maturity: guidance` 的条目（如 `local04.setup_guide@0.1.0`）必须设 `archive_state: "present"` 且 `files` 列出 `body.md` 哈希，不要求 `src/` 或 `.zip`。模板 `local04.godot.windows-gdscript@0.1.0` 等已知原件缺失的条目设 `archive_state: "missing"` 且 `files: []`。
- 生命周期状态与验证结论不得写入版本目录。
- 不可变冻结（INV-7b）：维护入口校验时比对 `kb/snapshots/` 下**所有历史快照的并集**（而非仅 `current.json`）。凡已进入任一快照且 `archive_state: "present"` 的版本，其 `entry.json` 整体 SHA-256 哈希与声明文件哈希永久冻结，禁止删除或修改。初始登记为 `"missing"` 的版本锁定其余元数据哈希（`metadata_sha256`，即去除 `archive_state` 与 `files` 后的 `entry.json` 规范哈希），仅允许通过管理员显式补档动作单次转为 `"present"`，之后永久冻结。

### 2) 生命周期与验证记录

- 状态枚举：`candidate`、`published`、`retired`，由 `kb/decisions/DR-<4 位以上数字>.json` 按解析后的**整数序号**升序推导（避免 `DR-10000` 字典序排在 `DR-9999` 前），并校验决定日期非递减（ISO `YYYY-MM-DD` `>=`）且 `from_status` 与当前推导状态一致；无决定的版本为 `candidate`。
- 合法转移仅 `candidate→published`、`candidate→retired`、`published→retired`（INV-7a）。维护入口必须拒绝同态重复转移、缺失或非数字编号、逆序日期、指向不存在条目或跨 kb 根条目的决定（正式树决定不得引用夹具条目，夹具根决定只得引用本根夹具条目），以及对 `archive_state == "missing"` 条目发起的 `candidate→published`。
- 决定记录必填：决定人、日期、条目引用、原状态、新状态、理由（INV-7）。
- 验证记录写入 `kb/verifications/<kind>/<id>/<version>/VR-<YYYYMMDD>-<2 位以上数字>.json`，只追加，不得修改或删除已入快照的记录或随附截图。每条记录独立标明 `engine_version`、`os`、`run_mode`、`evidence_level`（`upstream-claim`、`locally-installed`、`repo-verified`）、`result`（`pass`/`fail`）及附件清单；`evidence_level == "repo-verified"` 时必填相对 `logs/` 的 `raw_log` 路径（其余两级可选或为 `null`），`validate` 仅校验 `raw_log` 路径格式而不要求未入库的运行时 `logs/` 文件在全新检出后必须存在。

### 3) 快照与原子指针

- 快照文件：`kb/snapshots/<snapshot-id>/catalog.json`，收录全部状态的条目行（引用、种类、生命周期、`archive_state`、`visual_verification_required`、`entry_sha256`、`metadata_sha256`、`files` 哈希映射、`summary`、`facets`、该快照生成时已有的 `VR-*.json` 及附件相对路径与 SHA-256 列表、验证摘要），另含管理员给定的 `catalog_version` 与 `visibility_scopes` 定义。
- 避免自引用与跨实现哈希漂移：`snapshot_id` 为 `"kbs-"` 加规范化紧凑 JSON 字节流（对去除 `snapshot_id` 字段后的 `catalog` 对象执行 `json.dumps(..., ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")`）的 SHA-256 前 16 位十六进制。落盘时 `catalog.json` 采用 UTF-8 无 BOM、`LF` 换行、`sort_keys=True`、`ensure_ascii=False`、两空格缩进、结尾单个 `\n`。
- 原子指针：`kb/snapshots/current.json` 记录 `snapshot_id`、`catalog_version` 与完整 `catalog.json` 落盘字节的 `catalog_sha256`。维护入口在新快照校验通过后，于 `kb/snapshots/` 同目录（同卷）创建临时文件并以 `os.replace` 原子替换 `current.json`（避免 Windows 跨盘符 `WinError 17`），保留所有历史快照。
- 解析顺序（不回退，INV-3a、INV-6）：
  1. 若传入 `--snapshot`：校验格式匹配 `^kbs-[0-9a-f]{16}$`（否则 `invalid_request`）；读取对应 `catalog.json` 并校验目录名一致、重算 `snapshot_id` 哈希及 schema。若 `--kb-root` 目录不存在、快照缺失或校验失败，一律返回 `snapshot_missing`（即使 `current.json` 缺失也不改判 `no_catalog`）。
  2. 若未传入 `--snapshot`：读取 `current.json`，校验 `snapshot_id` 正则（防路径穿越）、目标 `catalog.json` 存在性、`catalog_sha256`、`snapshot_id` 与 `catalog_version` 一致性及 schema。任一缺失或失败一律返回 `no_catalog`。
- 确定性保证：读取器只消费所选快照锁定的条目哈希、`archive_state` 与 `VR-*.json` 列表/摘要，不动态扫描未入快照文件；新增 `VR-*.json` 或补档后通过生成新快照对外生效。

### 4) 只读结果契约 `local-kb.result.v1`

- `status` 封闭枚举：

| 命令 | 状态 |
| --- | --- |
| query | `hit`、`multiple`、`zero_hit` |
| open | `ok`、`id_missing`、`version_missing`、`unavailable` |
| 两者 | `no_catalog`、`snapshot_missing`、`invalid_request` |

- 细分原因写入 `reason`（如 `snapshot_corrupt`、`kind_mismatch`、`ref_malformed`、`unknown_kind`、`unknown_scope`、`archive_missing`、`dependency_missing`、`dependency_cycle`），不新增状态。“待核验”“无媒体”“视觉待验证”“适用”“条件未满足”“仅供参考”属于 `candidates` 条目或验证摘要中的字段值，而非顶层 `status`。
- 结果对象必含字段：`schema`、`command`、`status`、`request`（仅回显逻辑请求参数 `command`、`kind`、`text`、`filters`、`env`、`scope`、`include_retired`、`limit`、`ref`、`snapshot`，**严禁回显 `--kb-root`、`--log` 等主机文件系统路径**）、`snapshot_id`（`no_catalog`、`snapshot_missing` 或快照前请求错误时为 `null`；快照解析后出错如 `kind_mismatch` 时回填已解析 `snapshot_id`）、`catalog_version`（不可用时为 `null`）、`searched_scope`（快照、目录版本、可见范围、种类、筛选、是否含退役）。`query` 含 `candidates`（引用、种类、生命周期、匹配理由、差异、环境兼容性 `compatibility`/`readiness`、验证摘要）与可选 `truncated`；`open` 含 `entry`（原内容相对路径、出处、生命周期、退役标记、依赖退役标记、验证摘要）或 `missing`（排序后的缺失 `{ref, path, reason}` 清单，已知条目生命周期时同时保留 `lifecycle`）。
- 可见集合为空时：`zero_hit`，`candidates` 为 `[]`，且不附带任何总条目数或隐藏数量。
- 序列化与退出码：UTF-8 无 BOM、`LF`、`sort_keys=True`、`ensure_ascii=False`、两空格缩进、结尾单个 `\n`；不含时间戳与绝对路径；路径全部为相对 kb 根的 POSIX 路径。CLI 退出码：`0` = `hit`/`multiple`/`zero_hit`/`ok`；`2` = `invalid_request`；`3` = `no_catalog`/`snapshot_missing`；`4` = `id_missing`/`version_missing`/`unavailable`。自定义 `ArgumentParser` 错误处理，任何参数解析失败或 `--request -` JSON 解析失败均向 stdout 输出 `invalid_request` JSON 并以退出码 `2` 结束。

### 5) 查询、重开与状态优先级语义

#### 5a) `query` 确定性管线

- 请求校验：`--kind` 必填（支持单个值、逗号分隔多个值或多次重复传入 `--kind`）；缺 `--kind` 或含未知值返回 `invalid_request`。支持 `--text`、`--filter <key>=<value>`（可重复，校验非空键与 `=`）、`--scope`（默认 `"public"`，在快照加载后对照 `visibility_scopes` 校验，未知值返回 `invalid_request`/`unknown_scope` 并回填 `snapshot_id`）、`--include-retired`、`--limit`（正整数 `>= 1`）、环境上下文参数（`--godot-version`、`--language`、`--os`、`--desktop`、`--installed-tool`）以及 `--request -`（stdin JSON，对齐 `knowledge_locator.py` 并完整承接 CAP-2/CAP-11 多条件输入）。
- 管线顺序：请求校验（`invalid_request`）→ 快照解析（`snapshot_missing`/`no_catalog`）→ 可见范围过滤（可见集合为空即返回 `zero_hit`）→ `kind` 过滤 → 退役过滤（默认排除，`--include-retired` 包含）→ 结构化 `facets` 硬筛选（精确/列表成员匹配；机制覆盖范围使用 `coverage_scope`，不与可见范围 `--scope` 混用）→ 精确 `id` 匹配（给予固定加分，不短路跳过其余命中）→ 条目别称（`aliases`）与词元评分（若省略 `--text` 或分词为空则跳过 `coverage < 0.5` 阈值，保留已通过筛选的条目按得分 0 排序）→ 环境兼容性软评估（对 `tool` 等条目比对调用方环境条件，标注 `applicable` / `unmet_conditions` / `reference_only` / `needs_verification` 与可读/可安装/已安装状态，不因版本条件未满足而直接过滤掉条目，以支持 UAC-13）。
- 同分决胜与状态判定：按得分降序、`archive_state == "present"` 优先于 `"missing"`、`kind` 升序、`id` 升序、版本三元组 `(MAJOR, MINOR, PATCH)` 降序排列。依据截断前的总命中数判定状态：`0` → `zero_hit`、`1` → `hit`、`> 1` → `multiple`（截断时设 `truncated: true`）。
- 视觉状态判定（INV-14）：当 `visual_verification_required == true` 且快照内该版本不存在 `evidence_level == "repo-verified"`、`result == "pass"` 且 `run_mode` 属实拍模式（`desktop-interactive` / `visual-capture`）的验证记录时，输出标记 `"候选参考，当前版本视觉待验证"`。
- 无模型、无网络（INV-10、INV-13）。词元规则沿用 `scripts/python/_knowledge_locator_core.py` 的 `tokens()` 做法，复制到 `kb/tool/local_kb/` 并注明来源，不跨目录导入。

#### 5b) `open` 查找与状态优先级

严格按下列顺序判定：
1. **请求校验**：`<ref>` 必填且严格匹配 `<id>@<MAJOR>.<MINOR>.<PATCH>`，否则 `invalid_request`（`ref_malformed`）；若传入 `--kind`，先校验单个合法枚举值（`open` 拒绝多值 `--kind`）。
2. **快照解析**：按 §3 返回 `snapshot_missing` 或 `no_catalog`。
3. **条目与种类查找**：在快照中按 `id` 查找；不存在则返回 `id_missing`。若传入 `--kind` 且与快照中注册 `kind` 不符，返回 `invalid_request`（`kind_mismatch`，带已解析 `snapshot_id`）。再按精确 `version` 查找；未登记则返回 `version_missing`（不近似回退，INV-2）。
4. **不可变校验与依赖递归（`unavailable` vs `ok`）**：
   - 检查快照记录的 `archive_state == "present"`（历史快照即使后来被补档，按旧快照打开仍依快照当时记录的 `archive_state` 返回 `unavailable`）。
   - 校验版本目录 `entry.json` 文件哈希与快照 `entry_sha256` 一致，校验所有声明文件存在且 SHA-256 一致，同时执行大小写精确段校验（`os.listdir`）、Windows 重解析点/软链接拒绝及路径穿越拒绝。
   - 递归校验 `dependencies`（采用 `active_stack` 检测环、复用 `done_set` 支持菱形 DAG），要求所有传递依赖均已登记且完整。
   - 任一失败时返回 `unavailable`（优先于 `ok`），`missing` 按 `(ref, path, reason)` 排序列出每一缺项；若条目已知退役，结果保留 `lifecycle: "retired"`。
   - 全部完整时返回 `ok`，附 `lifecycle`、`retired` 布尔标记及 `retired_dependencies` 列表（INV-9）。

### 6) 边界与校验约束

- **夹具隔离（INV-16）**：夹具位于 `kb/fixtures/<set>/`，分为完整 kb 根夹具（含 `entries/`、`decisions/`、`snapshots/`、可选 `verifications/` 与 `contracts/`）与非 kb 根夹具（如空目录 `empty`、伪游戏目录 `game-project`）。夹具条目必须带 `"fixture": true`，维护入口拒绝正式树中的夹具条目与夹具树中的非夹具条目，也禁止跨 kb 根的依赖引用；首轮至少包含 `contract-l01`、`recipe-l02`、`h2-l02`、`empty`、`game-project`。
- **跨仓边界**：①与②以子进程调用 CLI 并解析 stdout JSON，Python 内部接口不作跨仓契约。④不提供 H1 主机制锁定校验；②按结果 `lifecycle` 字段过滤 H2 主项。
- **Schema 校验子集**：`kb/contracts/*.schema.json` 只使用关键字子集：`type`（支持单字符串或含 `"null"` 的原始类型列表）、`required`、`properties`、`items`、`enum`、`const`、`pattern`、`additionalProperties`（布尔值或平铺 schema 对象）、`minItems`。校验由 `kb/tool/local_kb/` 标准库实现执行，不引入 `jsonschema` 依赖。

## Review clarifications（2026-12-11，bmad-review adversarial + edge-case 修复，规范性）

- **信封补充**：`entry.json` 信封增加 `visibility`（可见范围名列表，缺省 `["public"]`，取值必须在快照 `visibility_scopes` 中）与可选 `expected_archive_sha256`（`archive_state: "missing"` 时记录已知原件摘要）。同一 `id` 的 `kind` 在全部版本与快照中固定。
- **单次补档**：`restore-archive` 在任一快照已记该版本 `present` 或已有补档决定时拒绝；登记了 `expected_archive_sha256` 则必须一致，否则补档决定必须标 `original_unverified: true` 并在结果出处中透出。
- **快照台账**：`kb/snapshots/index.json` 只追加登记每个生成的 `snapshot_id`；`validate` 发现已登记快照目录缺失即失败（守住“历史快照并集”冻结）。生成时同名目录已存在：字节一致即复用，不一致即中止（视为前缀碰撞）。`os.replace` 遇 Windows `PermissionError` 时有界重试，失败则保留旧指针、清理临时文件并非零退出；读取器以单次短打开读取 `current.json`。
- **落盘规范形式**：两条解析路径都要求 `catalog.json` 落盘字节等于其解析结果的规范缩进序列化（拒绝 BOM、CRLF 与重排版），否则分别判 `snapshot_missing` / `no_catalog`。kb 根存在但无 `snapshots/` 视同快照缺失。
- **请求规范化**：`--request -` 符合 `local-kb.request.v1`，与其余查询参数互斥（混用、未知键即 `invalid_request`/`request_conflict`）。`--kind` 拆分、去空白、拒绝空项、去重并升序后回显。`--filter` 同键为或、异键为且；标量按字符串比较（布尔序列化为 `true`/`false`，数字用 `json.dumps`），列表按成员匹配，条目缺该键即不匹配（不报错）。`--limit` 缺省 20。
- **评分与计数**：每个候选是一行 `id@version`，状态按候选行数判定；分数与覆盖率一律用整数（覆盖率以百分数整数表示，阈值 50），精确 `id` 匹配不受覆盖率阈值影响；公式与权重写在常量模块并由测试锁定。
- **结果形状**：快照未解析时 `searched_scope` 各字段为 `null`；`missing` 项的 `path` 对条目级原因（`archive_missing`、`dependency_missing`、`dependency_cycle`）为空串 `""`，且包含传递依赖的缺项。
- **open 边界**：`open` 不受 `--scope` 约束（固定引用即显式授权）。读取器以快照为准：版本目录中未声明的游离文件与快照后新增或改动的 `VR-*.json` 被忽略（由 `validate` 拦截），已声明文件摘要不符则 `unavailable`。
- **视觉状态**：`run_mode` 封闭枚举 `headless`、`desktop-interactive`、`visual-capture`、`export-launch`；快照内任一条合格记录（`repo-verified` + `pass` + 实拍模式）即解除“视觉待验证”。最小 `local-kb.verification.v1` 由 E01 先建。验证记录文件名用 UTC 日期，序号取 max+1 并以独占创建写入。
- **异常与编码**：读取器顶层捕获全部异常，stdout 只输出合约 JSON（快照加载期→`no_catalog`/`snapshot_missing`；`open` 读取或解析条目失败→`unavailable`；其余→`invalid_request`/`internal_error` 原因）。`--log` 写入失败只在 stderr 告警。`--help` 与 Python 版本不足（3.11 以下）不属结果契约，前者退出 0，后者退出 5。①/②必须按 UTF-8 解码 stdout；`contract-l01` 至少含一条中文结果。`--log` 位置由调用方负责，只读测试含指向夹具外 `--log` 的用例。
- **夹具**：读取器始终用工具自带 `kb/contracts/` 校验，忽略夹具根内的 `contracts/`。`empty` 夹具以 `.keep` 占位文件入库。

## Consequences

- ①与②得到同一结构、可区分全部失败的状态契约；OKR-3 逐字节一致由契约本身保证，无需后处理归一化。
- 新增 `local-kb.*.v1` 契约族需独立维护，文档中需区分 `kb/` 目录与 `knowledge/` 仓库文档控制面。
- 将 `entry_sha256`、`archive_state` 与 `VR-*.json` 列表/哈希锁进 `catalog.json` 后，同一快照的历史重放与 `0.1.0` 单次补档得以共存且完全可验证。
- 破坏性契约变化必须升级版本号并新增或 supersede 本 ADR。

## Verification

- 每个结果状态至少一条夹具测试（OKR-3 Passable）。
- 同一快照同一输入重复运行 100 次，stdout 字节流完全一致（OKR-3 Good）。
- 在 `kb/fixtures/game-project/` 下运行 CLI，前后文件树哈希一致（INV-1、INV-1a）。
- 维护入口拒绝非法状态转移、逆序决定、缺失决定记录、已入快照版本哈希篡改、游离文件及跨树夹具污染。

## References

- `_bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md`
- ADR-0019、ADR-0031（宿主边界与 host-safe 口径）、ADR-0034（布局与工具）、ADR-0035（模板打包）
