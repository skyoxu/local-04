---
id: 1
type: story
title: "Maintainer snapshots the catalog and anyone reopens a pinned entry offline"
parent: epic-catalog-core-readonly-query
covers: [E01-REQ-01, E01-REQ-02, E01-REQ-03, E01-REQ-04, E01-REQ-05, E01-REQ-06, E01-REQ-07, E01-REQ-08, E01-REQ-09, E01-REQ-18, E01-REQ-19, E01-REQ-20, E01-REQ-23, E01-REQ-24, E01-REQ-25, E01-REQ-27]
okrs: [OKR-1, OKR-3]
invariants: [INV-2, INV-3, INV-6, INV-7, INV-9, INV-10, INV-11, INV-16]
context:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
after: []
refined: true
hitl: false
risk: high
---

# Maintainer snapshots the catalog and anyone reopens a pinned entry offline

## Description

建立 `kb/` 树、`local-kb.*.v1` 契约、维护入口脚手架与只读读取器的 `open` 路径，证明最高风险的链路：维护者生成不可变快照，任何人离线按 `id@version` 重开并区分每种失败。本故事是全部其他故事的共同前置。

## Requirements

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

## Invariants & Boundaries

- Binding invariants: `INV-2`（精确版本）
- Binding invariants: `INV-3`（原件缺失可辨）；含 `INV-3a`（不回退快照）
- Binding invariants: `INV-6`（无目录可辨）
- Binding invariants: `INV-7`（发布权）；含 `INV-7a`（合法转移）；含 `INV-7b`（版本不可变）
- Binding invariants: `INV-9`（退役可重开）
- Binding invariants: `INV-10`（离线可用）
- Binding invariants: `INV-11`（出处固定）
- Binding invariants: `INV-16`（夹具隔离）
- Must not change: `knowledge/`、`dev_cli.py` 与 `knowledge-locator-result.v3`；`kb/tool/` 不导入 `scripts/python/**`（ADR-0034 §3）。
- Must not change: ADR-0033 冻结的 10 个结果状态与退出码映射；细分原因只写 `reason`。
- Must not change: 根 `project.godot` 与根 `export_presets.cfg` 对 `kb/` 的零引用。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E01-REQ-01 | 合法条目；缺 `provenance`、缺固定修订、缺许可的三个变体 | 合法条目通过；三个变体各自失败并点名字段 | `kb/tool/tests/test_admin_validate.py` |
| E01-REQ-02 | 在临时 kb 根上两次运行 `snapshot`（内容不变） | 同一 `kbs-<16hex>` 目录被复用；`current.json` 记录 `snapshot_id`、`catalog_version`、`catalog_sha256`；`index.json` 只追加 | `test_admin_snapshot.py` |
| E01-REQ-03 | `open` 夹具中完整条目 | `status: ok`，含相对 POSIX 路径、出处、逐文件 SHA-256、`lifecycle: candidate`；退出码 0 | `test_open.py::test_uac_01_open_ok` |
| E01-REQ-04 | 未登记 ID；已登记 ID 的未登记版本 | `id_missing` / `version_missing`，附已查范围，不返回近似版本；退出码 4 | `test_open.py` |
| E01-REQ-05 | 归档文件缺失；摘要被改；依赖缺失；`archive_state: missing`；依赖成环；菱形依赖 | 前五者 `unavailable` 且 `missing` 逐项列出（含 ID 与版本）；菱形依赖 `ok` | `test_open.py::test_uac_19_missing_original_lists_items` |
| E01-REQ-06 | `--snapshot kbs-0000000000000000`（不存在），`current.json` 可用 | `snapshot_missing`，退出码 3，不读 `current.json` 指向的快照 | `test_snapshot_resolution.py` |
| E01-REQ-07 | `--kb-root kb/fixtures/empty`；损坏的 `current.json`；不存在的 kb 根 | `no_catalog`，退出码 3，与 `zero_hit` 不同 | `test_snapshot_resolution.py` |
| E01-REQ-08 | `open foo`（无版本）；`--kind` 与注册种类不符；`--snapshot bad` | `invalid_request`，`reason` 分别为引用格式、`kind_mismatch`、`snapshot_id_malformed`；退出码 2 | `test_request.py` |
| E01-REQ-09 | 夹具中以 `DR-0001.json` 退役的完整条目 | `ok` + `lifecycle: retired` | `test_open.py::test_uac_19_open_retired` |
| E01-REQ-18 | 任一 `open` 调用，控制台代码页 cp936 | stdout 为单个 UTF-8 JSON 对象，符合 result v1 Schema，无时间戳与绝对路径，结尾单个 `\n` | `test_result_contract.py` |
| E01-REQ-19 | 上述各状态 | 退出码 0/2/3/4 与 ADR-0033 一致 | `test_result_contract.py` |
| E01-REQ-20 | 以 `sys.version_info < (3, 11)` 的模拟启动 | 退出码 5，stderr 有英文说明，stdout 为空 | `test_entrypoint.py` |
| E01-REQ-23 | 正式树放入 `fixture: true` 条目；夹具树放入非夹具条目 | `validate` 两次均失败并点名路径 | `test_admin_validate.py` |
| E01-REQ-24 | 快照后修改已登记 `present` 版本的 `body.md` | `snapshot` 拒绝并提示登记新版本 | `test_admin_snapshot.py::test_uac_16_registered_version_immutable` |
| E01-REQ-25 | 无决定记录的版本；有 candidate→retired 决定的版本；非法转移决定 | 前者 `candidate`，次者 `retired`；非法转移使 `snapshot` 失败 | `test_admin_snapshot.py` |
| E01-REQ-27 | 运行 `python -m unittest scripts.ci.tests.test_local_kb_suite`（或等效发现命令） | 桥接测试发现并通过全部 `kb/tool/tests`；桥接文件不含兄弟仓业务标识 | CLI + `test_knowledge_template_leakage.py` 仍绿 |
| INV-10 | 断网环境运行全部 `open` 用例 | 全部通过；读取器源码不导入 `socket`、`urllib`、`http` | `test_entrypoint.py` 静态导入检查 |

Verify: Run the open fixtures: ok, retired ok, id_missing, version_missing, unavailable, snapshot_missing, no_catalog and invalid_request each return their status and exit code.

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-catalog-core-readonly-query/epic-catalog-core-readonly-query.md, section Requirements
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md, section AD-1、AD-3、AD-4、AD-5、AD-6、AD-8、AD-10、AD-11、Contract index
- adr — docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md, section 1–3、5b、Review clarifications
- adr — docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md, section 1–4

## Notes

- Decision: 2026-12-11（无人值守）编排方授权以 refined: true 交付本故事，未经用户逐条审阅。
- Decision: 2026-12-11 `kb/.gdignore` 由本故事建立（空文件）；`.gitignore` 的 `kb/` 规则归 E02 故事 1。E02 故事 1 若先合入，保留其同内容 `kb/.gdignore` 即可。
- Assumption: 额外检查——用两份不同缩进的同内容 `catalog.json` 证明读取器拒绝非规范序列化（AD-5 第 5 条），并在 Windows 上模拟 `os.replace` 的 `PermissionError` 证明旧指针保留。
- Assumption: 可插拔校验的注册方式（按文件名发现或显式清单）由构建者决定并写入计划，只要后续 epic 新增种类无需改共享调度。
- Assumption: 代码与测试变更引用 ADR-0033、ADR-0034；新模块不超过 400 行、新函数不超过 80 行（AGENTS）。
