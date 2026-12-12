---
title: 'Offline catalog snapshot and pinned open'
type: feature
ticket: 1
created: '2026-12-12'
status: built
baseline_revision: 'da539103b4c97a0420d4f925a28ca97e2f423d87'
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
followup_review_recommended: false
context:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - AGENTS.md
  - _bmad-output/initiative-local-04/tickets/epic-catalog-core-readonly-query/tickets/story-maintainer-snapshots-the-catalog-and-anyone-reopens-a-pinned.md
warnings: [oversized]
deferred: []
---

<intent-contract>

## Intent

**Traces:** E01-REQ-01, E01-REQ-02, E01-REQ-03, E01-REQ-04, E01-REQ-05, E01-REQ-06, E01-REQ-07, E01-REQ-08, E01-REQ-09, E01-REQ-18, E01-REQ-19, E01-REQ-20, E01-REQ-23, E01-REQ-24, E01-REQ-25, E01-REQ-27, OKR-1, OKR-3, INV-2, INV-3, INV-6, INV-7, INV-9, INV-10, INV-11, INV-16

**Problem:** Consumers lack reproducible offline archives and cannot tell a missing version from a corrupt copy.

**Approach:** Snapshot validated entries and their lifecycle, then reopen exact versions from canonical files through a read-only CLI.

## Boundaries & Constraints

**Always:** [INV-2, INV-3, INV-6, INV-7, INV-9, INV-10, INV-11, INV-16]. Enforce ADR-0033 and ADR-0034. Pin versions, validate every dependency, preserve retired originals, require explicit decisions, reject cross-root fixtures. Never fall back to current on a failed pin.

**Never:** Modify knowledge/, dev_cli, root project or export presets. Leave query and stats to 1.2, full golden cases to 1.3 and decision authoring, restoration and distribution to E07.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| E01-REQ-01 |  `kb/tool/tests/test_admin_validate.py`  | 合法条目；缺 `provenance`、缺固定修订、缺许可的三个变体 | 合法条目通过；三个变体各自失败并点名字段 | Fail closed |
| E01-REQ-02 |  `test_admin_snapshot.py`  | 在临时 kb 根上两次运行 `snapshot`（内容不变） | 同一 `kbs-<16hex>` 目录被复用；`current.json` 记录 `snapshot_id`、`catalog_version`、`catalog_sha256`；`index.json` 只追加 | Fail closed |
| E01-REQ-03 |  `test_open.py::test_uac_01_open_ok`  | `open` 夹具中完整条目 | `status: ok`，含相对 POSIX 路径、出处、逐文件 SHA-256、`lifecycle: candidate`；退出码 0 | Fail closed |
| E01-REQ-04 |  `test_open.py`  | 未登记 ID；已登记 ID 的未登记版本 | `id_missing` / `version_missing`，附已查范围，不返回近似版本；退出码 4 | Fail closed |
| E01-REQ-05 |  `test_open.py::test_uac_19_missing_original_lists_items`  | 归档文件缺失；摘要被改；依赖缺失；`archive_state: missing`；依赖成环；菱形依赖 | 前五者 `unavailable` 且 `missing` 逐项列出（含 ID 与版本）；菱形依赖 `ok` | Fail closed |
| E01-REQ-06 |  `test_snapshot_resolution.py`  | `--snapshot kbs-0000000000000000`（不存在），`current.json` 可用 | `snapshot_missing`，退出码 3，不读 `current.json` 指向的快照 | Fail closed |
| E01-REQ-07 |  `test_snapshot_resolution.py`  | `--kb-root kb/fixtures/empty`；损坏的 `current.json`；不存在的 kb 根 | `no_catalog`，退出码 3，与 `zero_hit` 不同 | Fail closed |
| E01-REQ-08 |  `test_request.py`  | `open foo`（无版本）；`--kind` 与注册种类不符；`--snapshot bad` | `invalid_request`，`reason` 分别为引用格式、`kind_mismatch`、`snapshot_id_malformed`；退出码 2 | Fail closed |
| E01-REQ-09 |  `test_open.py::test_uac_19_open_retired`  | 夹具中以 `DR-0001.json` 退役的完整条目 | `ok` + `lifecycle: retired` | Fail closed |
| E01-REQ-18 |  `test_result_contract.py`  | 任一 `open` 调用，控制台代码页 cp936 | stdout 为单个 UTF-8 JSON 对象，符合 result v1 Schema，无时间戳与绝对路径，结尾单个 `\n` | Fail closed |
| E01-REQ-19 |  `test_result_contract.py`  | 上述各状态 | 退出码 0/2/3/4 与 ADR-0033 一致 | Fail closed |
| E01-REQ-20 |  `test_entrypoint.py`  | 以 `sys.version_info < (3, 11)` 的模拟启动 | 退出码 5，stderr 有英文说明，stdout 为空 | Fail closed |
| E01-REQ-23 |  `test_admin_validate.py`  | 正式树放入 `fixture: true` 条目；夹具树放入非夹具条目 | `validate` 两次均失败并点名路径 | Fail closed |
| E01-REQ-24 |  `test_admin_snapshot.py::test_uac_16_registered_version_immutable`  | 快照后修改已登记 `present` 版本的 `body.md` | `snapshot` 拒绝并提示登记新版本 | Fail closed |
| E01-REQ-25 |  `test_admin_snapshot.py`  | 无决定记录的版本；有 candidate→retired 决定的版本；非法转移决定 | 前者 `candidate`，次者 `retired`；非法转移使 `snapshot` 失败 | Fail closed |
| E01-REQ-27 |  CLI + `test_knowledge_template_leakage.py` 仍绿  | 运行 `python -m unittest scripts.ci.tests.test_local_kb_suite`（或等效发现命令） | 桥接测试发现并通过全部 `kb/tool/tests`；桥接文件不含兄弟仓业务标识 | Fail closed |
| INV-10 |  `test_entrypoint.py` 静态导入检查  | 断网环境运行全部 `open` 用例 | 全部通过；读取器源码不导入 `socket`、`urllib`、`http` | Fail closed |
| INV-2, INV-3, INV-6 | Resolution | Missing snapshot and unknown reference | Resolve snapshot first | Exit 3 |
| INV-7, INV-9 | Decisions | Retired dependency | Flag retired dependency | Reject illegal transitions |
| INV-11, INV-16 | Validation | Unlicensed or mixed trees | Reject | Nonzero |
| OKR-1, OKR-3 | CI | Offline fixture tree | Run bridge and replay open | Fail on missing evidence |

</intent-contract>

## Code Map

- New kb/ tree under kb/.gdignore. No implementation to migrate. .gitattributes already sets *.cmd text eol=crlf.
- .github/workflows/windows-quality-gate.yml discovers scripts/ci/tests/test_*.py. Keep the bridge generic.
- docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md §§1–6 and Review clarifications define exact hashing and priority.

## Tasks & Acceptance

**Execution:**
- [x] kb/contracts/ and kb/tool/local_kb/ — implement the seven schemas and restricted validator using Python 3.11 standard library.
- [x] kb/tool/local_kb_admin.py and kb/tool/local_kb/ — validate sources, layout and lifecycle, build catalogs and atomically activate snapshots.
- [x] kb/tool/local_kb.py and kb/tool/local-kb.cmd — implement offline open with request validation, dependency graph, stale archive diagnostics and canonical output.
- [x] kb/fixtures/ and kb/tool/tests/ — cover the matrix including corrupt/reformatted catalogs, PermissionError retry exhaustion, version freeze, cycles and diamond.
- [x] scripts/ci/tests/test_local_kb_suite.py — run the complete suite via existing CI discovery.

**Acceptance Criteria:**
- **E01-REQ-01 — 条目信封校验:** IF 条目缺少出处、固定修订或许可字段，THEN 维护入口 `validate` shall 拒绝该条目。
- **E01-REQ-02 — 快照生成:** WHEN 管理员运行 `snapshot`，维护入口 shall 写入内容寻址的新快照目录并原子替换 `current.json`。
- **E01-REQ-03 (UAC-01) — 重开命中:** WHEN `open` 命中完整版本，`local-kb` shall 返回 `ok` 与原内容相对路径、出处、逐文件摘要及 `lifecycle`。
- **E01-REQ-04 — 未登记:** IF `id@version` 未在所选快照登记，THEN `local-kb open` shall 返回 `id_missing` 或 `version_missing` 及已查范围。
- **E01-REQ-05 (UAC-19) — 原件缺失:** IF 已登记版本的归档、摘要或固定依赖校验失败，THEN `local-kb open` shall 返回 `unavailable` 并逐项列出缺失。
- **E01-REQ-06 — 快照缺失:** IF 请求指定的快照不存在或校验失败，THEN `local-kb` shall 返回 `snapshot_missing` 且不读取其他快照。
- **E01-REQ-07 — 无目录:** IF 未指定快照且 kb 根、`current.json` 或目标目录缺失或损坏，THEN `local-kb` shall 返回 `no_catalog`。
- **E01-REQ-08 — 非法请求:** IF `query` 缺 `kind`、`kind` 未知或不符、引用格式错误或参数冲突，THEN `local-kb` shall 返回 `invalid_request` 与 `reason`。
- **E01-REQ-09 (UAC-19) — 退役重开:** WHEN `open` 命中已退役的完整版本，`local-kb` shall 返回 `ok` 并附 `lifecycle: retired`。
- **E01-REQ-18 — 输出编码:** `local-kb` shall 向 stdout 输出单个 UTF-8 编码的 `local-kb.result.v1` JSON 对象。
- **E01-REQ-19 — 退出码:** `local-kb` shall 按 0 正常结果、2 非法请求、3 无目录或快照缺失、4 条目不可得映射退出码。
- **E01-REQ-20 — 运行环境不可用:** IF Python 低于 3.11 或无可用解释器，THEN `local-kb` 入口 shall 以退出码 5 结束。
- **E01-REQ-23 — 夹具隔离校验:** IF 正式树含 `fixture: true` 条目或夹具树含非夹具条目，THEN 维护入口 `validate` shall 失败。
- **E01-REQ-24 (UAC-16) — 版本不可变:** IF 已入快照且 `archive_state: present` 的版本摘要变化，THEN 维护入口 shall 拒绝生成新快照。
- **E01-REQ-25 — 生命周期推导:** 维护入口 `snapshot` shall 只从 `kb/decisions/` 推导每个版本的生命周期。
- **E01-REQ-27 (OKR-1) — CI 桥接:** `scripts/ci/tests/test_local_kb_suite.py` shall 在 `windows-quality-gate.yml` 中运行全部 `kb/tool/tests`。
- **实现约束 — 目录骨架:** 本故事 shall 建立 `kb/.gdignore`、`kb/contracts/`、`kb/entries/`、`kb/decisions/`、`kb/verifications/`、`kb/snapshots/`、`kb/fixtures/`、`kb/tool/`（ADR-0034 §1）。
- **实现约束 — 契约文件:** 本故事 shall 在 `kb/contracts/` 写出 entry、catalog、pointer、result、request 五份 v1 Schema 及最小 decision、verification v1 Schema。
- **实现约束 — 最小验证形状:** `local-kb-verification.v1.schema.json` shall 把 `run_mode` 限定为 `headless`、`desktop-interactive`、`visual-capture`、`export-launch`。
- **实现约束 — 可插拔校验:** 维护入口 `validate` shall 从 `kb/tool/local_kb/kinds/<kind>.py` 与独立规则模块加载种类校验，新增种类只新增文件。
- **实现约束 — 夹具根:** 本故事 shall 建立 `kb/fixtures/empty/`（无快照）、`kb/fixtures/game-project/`（伪游戏目录）与覆盖 `open` 各状态的 `kb/fixtures/contract-l01/` 初版。
- **实现约束 — 入口与换行:** 本故事 shall 提交 CRLF 的 `kb/tool/local-kb.cmd`，并在 `.gitattributes` 增加 `*.cmd text eol=crlf`。

## Implementation Notes

ADR-0033/34. Read-only modules import only shipped contracts. Snapshot roots use a numeric decision sequence, an append-only manifest and atomic replacement. Per-kind and independent validators resolve within the tool package. No change needed to existing CMD attributes or CI discovery.

## Plan Change Log

## Review Triage Log

### 2026-12-12 — Review pass
- verdicts: 6 findings — high 2, medium 4, low 0, false 0, maybe-false 0
- findings:
  - [medium] [patch] Mutable Git expressions accepted as revisions. Restrict to commit hashes and version identifiers, test HEAD~1 and origin/release-2026.
  - [medium] [patch] Source path traversal or absolute URL values could be echoed. Require safe relative paths and HTTPS URLs at ingestion.
  - [medium] [patch] The valid ID artifacts was skipped. Exclude generated artifacts only under version directories.
  - [high] [patch] A mixed-case Decisions directory could lose retirement status on Windows. Validate reserved root component spelling before indexing.
  - [high] [patch] Concurrent writers could lose an index update. Guard the whole transaction with an exclusive per-root directory and exercise competing CLI writers.
  - [medium] [patch] Full fixture roots erroneously inherited the parent path length budget. Validate relative to each root, including a 110-character path.

## Design Notes

Use one trusted per-kind validator at kb/tool/local_kb/kinds/<kind>.py and discover independent admin rules in kb/tool/local_kb/rules/. Only import shipped modules, never modules from --kb-root. Store file digests as a list of path and sha256 objects in entries and as a mapping in snapshot rows. Keep the reader separate from admin code and disable bytecode before imports. Write explicit UTF-8 LF bytes, never rely on Windows console defaults.

## Verification

- python -m unittest discover -s kb/tool/tests -t kb/tool
- python -m unittest scripts.ci.tests.test_local_kb_suite scripts.ci.tests.test_knowledge_template_leakage
- python kb/tool/local_kb_admin.py validate
- python kb/tool/local_kb_admin.py snapshot --catalog-version 2026.12.0

## Auto Run Result

Status: built

- Implemented offline validation, immutable snapshot activation and exact reopening under ADR-0033 and ADR-0034.
- kb/contracts/ contains the seven v1 JSON schemas. kb/tool/ contains the reader, Windows wrapper, maintenance commands and regression tests. kb/fixtures/ holds isolated archive and game cases. kb/snapshots/ holds the initial empty formal catalog. scripts/ci/tests/test_local_kb_suite.py runs the tests through the existing CI discovery command.
- Quick review produced six patches (2 high, 4 medium), zero deferred and zero rejected. See Review Triage Log. Each reported path now has a passing regression test, including the competing writer and mixed-case decision tests. No remaining unverified review finding. Follow-up review recommended: false.
- After repair, 40 tools tests and 2 CI bridge and leakage checks passed. Validation succeeded. Repeated activation of catalog 2026.12.0 returned kbs-61cb8f6e90338d26. See logs/kb/story-1.1/tests.txt for the local run.
- Operational limit: a process forcibly terminated during snapshot creation can leave .snapshot.lock. Writers intentionally refuse to proceed until a maintainer verifies no writer is active and clears the stale guard. No real entries are published. Query and stats remain separate work.
