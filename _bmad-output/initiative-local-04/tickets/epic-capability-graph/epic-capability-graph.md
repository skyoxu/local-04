---
type: "epic"
title: "E09 分层能力图与离线分发"
parent: "initiative-local-04"
covers: ["CAP-16"]
okrs: ["OKR-1", "OKR-3"]
invariants: ["INV-1", "INV-2", "INV-4", "INV-10", "INV-11", "INV-17", "INV-19", "INV-20"]
sources: ["_bmad-output/initiative-local-04/initiative-local-04.md", "_bmad-output/initiative-local-04/prd-local-04/prd-local-04.md", "local-04-knowledge-prd-v0.2.md", "docs/adr/ADR-0040-capability-views.md", "docs/adr/ADR-0041-granularity-and-scope.md", "docs/adr/ADR-0042-material-review.md", "docs/adr/ADR-0043-query-evidence.md", "docs/adr/ADR-0044-bounded-evidence.md", "docs/adr/ADR-0045-definition-contrast.md"]
companions: ["_bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md"]
after: []
refined: true
risk: "high"
---

# E09 分层能力图与离线分发

## Description

从词条追到层级、适用范围与可比较的行为证据。依据 [v0.2](../../../../local-04-knowledge-prd-v0.2.md) §2.1、2.2、6、8.1。

## Outcome

目录内六个样例独立保留。反例以外的七类统一字段暂缓，不按条数评价设计。

## OKRs

按 [PRD 的当期读法](../../prd-local-04/prd-local-04.md#okrs) 核对。原分档仅作首轮历史提议，不是本次发布门槛。

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
|---|---|---|---|---|---|---|---|
| OKR-1 | ④侧验收覆盖：上游 §4 中归属④的验收部分（PRD Acceptance traceability）有自动化测试或记录证据的比例；分母不含“受 OQ-5 阻塞”或“延后”子项，这些子项单列 | 0 | 100% 的“④完整”行 | 100% 的“④完整”行 + 100% 的“④部分”行的④侧 | Good + 受阻与延后子项全部关闭，且①或②的一端以真实集成测试消费一致性夹具 | 每个 epic 关闭时汇总 `logs/` 证据 | S1, S2, S3 |
| OKR-3 | 结果状态可区分：PRD 结果状态封闭枚举中每个状态有夹具测试的比例 | 0 | 100%，每种状态至少一条夹具 | 100%，且同一快照重复运行 100 次的规范化 JSON 输出（不含时间戳与绝对路径）逐字节一致 | Good + ①、②两端各有一条集成测试读取同一夹具 | 单元测试 + 确定性重复测试，每次 CI | S1, S2, S3 |

## Invariants

- **INV-1 — 查询只读:** `local-kb` 查询入口 shall 不写入目标游戏项目的任何文件。
- **INV-2 — 精确版本:** IF 请求的 `id@version` 在所选快照中未登记，THEN `local-kb open` shall 返回 `id_missing` 或 `version_missing` 并附已查范围，不返回近似版本。
- **INV-4 — 结果确定:** `local-kb` shall 对相同快照与相同输入返回相同候选及相同顺序，并在结果中回显所用快照 ID。
- **INV-10 — 离线可用:** `local-kb` shall 只用本机快照与固定归档完成查询与重开。
- **INV-11 — 出处固定:** 每个条目 shall 携带来源仓库或数据集、固定修订与许可/署名信息。
- **INV-17 — 模式隔离:** IF 模式不符、回执或摘要不可信、评测包混入 A2Z 整源、派生数据或污染关联，或隔离不可证，THEN 读取器 shall 停止相应读取或评测，禁止换包或回退通用目录。
- **INV-19 — 建议与决定:** 查询、评测与推导入口 shall 只返回参考及依据，不自动采纳、发布、改稿、指定主项或签认。
- **INV-20 — 独立运行:** 已分发内容的读取、启动与固定重开 shall 独立于 `logs/`、评测集及开发缓存。

## Requirements

- **E09-REQ-01 — 定义拆分:** WHEN 同一容器内存在不同触发或拒绝条件，分层视图 shall 按行为证据区分独立定义和实例。
- **E09-REQ-02 — 范围覆盖:** WHEN 局部作用域与全局默认值重叠，范围读取器 shall 保留明确选择的依据。
- **E09-REQ-03 — 失效关系:** IF 目标定义或证据版本不匹配，THEN 核验器 shall 拒绝引用。
- **E09-REQ-04 (OKR-1) — 复审范围:** WHEN 复核 v2.2 物料，复审台账 shall 保留 424 个原键的核对结论，逐模式核直接证据、有效继承和去重并集。
- **E09-REQ-05 — 作品消歧:** WHEN 仅给出作品名，查询入口 shall 把作品反查与机制命中分开。
- **E09-REQ-06 — 局部证据:** WHEN 相邻两行有相同对象和明确承接，行为读取器 shall 关联可追溯的动作、频率与效果。
- **E09-REQ-07 — 终止关联:** IF 换主语、否定、例外、空行或范围改变，THEN 读取器 shall 停止跨行合并。
- **E09-REQ-08 (OKR-1) — 区分反例:** IF 定义缺少可选反例，THEN 反例查询 shall 返回未知。
- **E09-REQ-09 — 可信根:** WHEN 请求固定版本与模式，分发校验器 shall 按可信清单逐层核验回执、包和读取器。
- **E09-REQ-10 — 拒绝替换:** IF 错模式、重封包或反例绑定失效，THEN 校验器 shall 拒绝该输入。
- **E09-REQ-11 (OKR-3) — 交付证据:** WHEN 独立验包，复验记录 shall 区分版本、模式及快照。

## Story Coverage Matrix

| Story | Slice | Requirements Covered | Binding Invariants | OKRs Moved |
|---|---|---|---|---|
| **S1** | 分层、作用域与出处反查 | E09-REQ-01, E09-REQ-02, E09-REQ-03, E09-REQ-04 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1, OKR-3 |
| **S2** | 区分作品名、行为证据与反例 | E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1, OKR-3 |
| **S3** | 离线重开双模式固定包 | E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1, OKR-3 |
| **S4** | 按固定原件构建 OGM 关系 | E09-REQ-01, E09-REQ-03, E09-REQ-09 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S5** | 从许可正文提取组合规则 | E09-REQ-01, E09-REQ-02, E09-REQ-03, E09-REQ-08 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S6** | 接入双模式查询和反例回归 | E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S7** | 上下文补查、短语与排序 | E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S8** | 归属、强度与构造对照 | E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S9** | 自然原文检索、消歧与独立对照 | E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S10** | 图谱约束、事件语义与独立检验 | E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S11** | 文档结构、局部语义与本地向量对照 | E09-REQ-05, E09-REQ-06, E09-REQ-07, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S12** | 中文定义和同语种复测 | E09-REQ-01, E09-REQ-03, E09-REQ-08, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S13** | 混合召回与本机重排四组对照 | E09-REQ-01, E09-REQ-03, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S14** | 语义首位保护、双路名额与独立检验 | E09-REQ-01, E09-REQ-03, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S15** | 玩法句和局部证据检索验证 | E09-REQ-01, E09-REQ-03, E09-REQ-06, E09-REQ-07, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S16** | 按需分句、限池重排及独立盲测 | E09-REQ-01, E09-REQ-03, E09-REQ-06, E09-REQ-07, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S17** | 困难反例、候选池外分析和整稿真实入口验证 | E09-REQ-01, E09-REQ-03, E09-REQ-06, E09-REQ-07, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S18** | 章节分配、整稿证据保留和候选池对照 | E09-REQ-01, E09-REQ-03, E09-REQ-06, E09-REQ-07, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S19** | 原稿分块、独立依据汇总和歧义候选核对 | E09-REQ-01, E09-REQ-03, E09-REQ-06, E09-REQ-07, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |
| **S20** | 逐块语义、独立审计与证据拓扑可行性 | E09-REQ-01, E09-REQ-03, E09-REQ-06, E09-REQ-07, E09-REQ-09, E09-REQ-10, E09-REQ-11 | INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20 | OKR-1、OKR-3 |

## Done when

- 分层、作用域与出处反查。反查定义、实例和原文位置，原键可找回。断链、重复键与旧版本替代均不可通过。
- 区分作品名、行为证据与反例。显式查作品保留来源，标题不证明规则等价。不以另一对象的周期补足持续效果。
- 离线重开双模式固定包。两个模式使用各自摘要，删除运行日志不影响分发读取。不静默改选其他版本、模式或通用目录。
- 对照 OKR-1、OKR-3 保留上述回归条件和消费者边界。入口、输入版本、实测与待验分列，不以通过数量替代失败分支。

## Boundaries

- Non-goal: 目录内六个样例独立保留。反例以外的七类统一字段暂缓，不按条数评价设计。
- Touch point: S1 复用 8.2 的固定输入。详见下方依赖说明。
- Touch point: S2 复用 1 的固定输入。详见下方依赖说明。
- Touch point: S3 复用 2 的固定输入。详见下方依赖说明。

## References

- parent — _bmad-output/initiative-local-04/initiative-local-04.md, Capabilities
- prd — _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md, Epic map
- upstream — local-04-knowledge-prd-v0.2.md §2.1、2.2、6、8.1
- architecture — _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
- decision — docs/adr/ADR-0040-capability-views.md
- decision — docs/adr/ADR-0041-granularity-and-scope.md
- decision — docs/adr/ADR-0042-material-review.md
- decision — docs/adr/ADR-0043-query-evidence.md
- decision — docs/adr/ADR-0044-bounded-evidence.md
- decision — docs/adr/ADR-0045-definition-contrast.md

## Notes

- Decision: 2026-12-27 由 v0.2 及已授权的增量对账补入。先核隔离来源再分层，行为证据依赖层级身份，封包复核绑定反例版本。既有实测保留原时间与口径，新票不追记为历史实施。
- Decision: 2026-12-27 单列 20 份独立包的实开及同快照不同读取器。

- Decision: 2026-12-28 按用户确认的三批次延续 CAP-16 原有要求。S4 逐项恢复关系，S5 从许可资料提取，S6 验证原文与反例。保留原票及旧回执，不作生产切换。

- Decision: 2026-12-28 新增 9.7，承接实测的碎片上下文损失。既有 E09 与 ADR-0043 至 0045 已覆盖语义边界。未改 9.1–9.6 的口径与状态。

- Decision: 2026-12-29 追加 9.8，承接正式默认 v2.9 的九稿复验。保留原有定义、权限和消费契约。构造对照只解释差别，不提高来源分。

- Decision: 2026-12-29 以 v2.10 为只读基线，9.9 连续处理候选、消歧与留出评测。沿用 CAP-16 与既有契约，无需改动 9.1–9.8、公开接口和上游伴随文档。

- Decision: 2026-12-29 新增 9.10，根据 v2.11 复核结果补齐图谱约束下的通用事件检索、分项指标与新留出。保留 9.9 与上游口径。

- Decision: 2026-12-29 新增 9.11，承接 9.10 的通用结构与局部语义检索，独立评估本机向量辅助，不改产品契约或历史票。

- Decision: 2026-12-29 新增 9.12，承接用户确定的 515 条中文定义与同语种复测。沿用 CAP-16、原模式、检索算法及发行约定。此前 11 票与旧版快照不变。

- Decision: 2026-12-29 新增 9.13，在 9.12 已固定目录上对照双语召回与重排开销。沿用 CAP-16 与现有验包边界，只增维护端实验，不改生产契约。

- Decision: 2026-12-29 新增 9.14，承接同语种原稿盲测发现的首位与候选损失。沿用 9.13 的固定包与检索范围，不改变既有工单、公开入口或发布。

- Decision: 2026-12-29 新增 9.15，依照用户同意的三批继续检验同语种原稿，沿用 CAP-16、AD-7 与 ADR-0040、0043、0044、0045，不重开已构建票，不改变分发约定。

- Decision: 2026-12-29 新增 9.16，承接 9.15 的推理开销与前十损失，在同一目录验证按需分句和限池重排。范围沿用 CAP-16 与既有接口。

- Decision: 2026-12-29 新增 9.17，延续 9.16 评测，分开核查困难负控、候选截断与整稿证据。复用 E14 和 E15 的真实路径及隔离约束，不改变默认或发布。

- Decision: 2026-12-30 新增 9.18，按相同预算比较 9.17 的整稿证据保留与通道名额。复用既有目录和离线入口，不改生产默认。

- Decision: 2026-12-30 新增 9.19，按用户同意的三个增量检验结构选段、独立证据和歧义重排。沿用 9.18 原稿和既有可信包。只新增维护实验，不改变既有故事、生产默认与发布。

- Decision: 2026-12-30 新增 9.20，按用户确认，以 9.18 为基线验证 newrouge 第三章 3A 的逐块语义与独立核对、任务外追溯、本地生成式模型。沿用 CAP-16 与跨票隔离约束，不改变既有工单、发布和运行契约。

- Decision: 2026-12-30 9.20 收尾沿用原范围，按用户要求只恢复三轮 GPT-6.2 Sol High 原始答复，分列本地历史实验与固定候选回放。禁止运行本地模型。复验跨链弱证据与跨轮回执替换，不调整历史票或生产入口。
