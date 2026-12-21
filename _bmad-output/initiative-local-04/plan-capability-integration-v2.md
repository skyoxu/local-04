---
title: Local 04 能力目录、机制关系及跨语言隔离检索
type: feature
ticket: ''
created: '2026-12-19'
status: built
baseline_revision: '2842fbe3e68c4b9a0b6a8692237472a28c737c16'
route: full
route_source: pinned
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
followup_review_recommended: true
context: ['../local01/execution-plans/2026-12-19-local04-capability-integration-v2.md', AGENTS.md, docs/adr/ADR-0039-local-gdd-isolated-views.md, kb/gdd/README.md]
warnings: [multiple-goals, oversized]
deferred: []
---

<intent-contract>

## Intent

需求来自 Local 01 main@4398179733fa5730d9ba0dbfb31c6a4e69c157ed 的 execution-plans/2026-12-19-local04-capability-integration-v2.md（SHA-256 a6accb91c016cf79b5bd10c0be9e21fffcd6a33884f86e95504cdc1faa4bf598）。旧库只有六条能力，缺少图内关系与跨语检索。按 P0-A/B/C 和 P1，从同一锁定资料派生三个可复现的版本化只读交付。

## Boundaries & Constraints

只改 Local 04。保留原许可、历史包与快照、H1 零引用、H2 装配和候选发布门槛。八类模板字段暂缓。禁止从评分侧补入规则、跨隔离回退、代签、上游代码执行与自动写稿。

## I/O & Edge-Case Matrix

| ID | 场景 | 输入 | 结果 | 异常 |
|---|---|---|---|---|
| T01 | 重开 | 固定 ID 和版本 | 原内容 | 重号或断链拒绝 |
| T03 | 互指 | 杀戮尖塔 | 双向有限去重 | 不判软锁 |
| T04 | 歧义 | 同名或原创 | 多项或未知 | 不强配 |
| T05 | 背包满 | 拒收、销毁或未说明 | 按行为区分 | 去向未知 |
| T08 | 整源排除 | 原稿及混合派生 | 不可见 | 过滤摘要错拒绝整批 |
| T09 | 批量 | 并列截一、零命中、坏项 | 保序独立可重试 | 版本错不回退 |

</intent-contract>

## Code Map

- kb/gdd/projection.py 的 project 在派生前过滤，frozen/lock.json 固定五源与分组。build_views.py 和 collect_sources.py 保留 v1 边界。
- kb/tool/local_kb/kinds/capability.py 复用候选结构。kb/gdd/read_view.py 只处理旧契约。
- artifacts/kb/gdd-v1/verified 为本地已验原件。评分包另存。

## Tasks & Acceptance

**Execution:**
- [x] docs/adr/ADR-0040-capability-views.md 与本仓 PRD、架构、增量 SPEC 同步范围。
- [x] kb/capabilities/ 构建、读取、样例数据与回执，先交付跨源最小链路。
- [x] kb/capabilities/ 扩展全量来源对照表、机制图与版本差异。
- [x] kb/capabilities/ 补齐五源分层、隔离与 C/D 配置。
- [x] kb/tool/tests/test_capability_v2.py 覆盖矩阵及新旧兼容。
- [x] kb/capabilities/README.md 列出三批证据和 Local 01 消费待验项。

**Acceptance Criteria:**
- T01 当新增入库时，按版本清单校验，保留旧六项。
- T02 当清点定义时，248 和 223 项各有决定与定位。
- T03 当展开图谱时，分质量复核 9969 引用和 8095 依赖。
- T04 当用中英文查询时，手牌管理定位同一候选并另报覆盖。
- T05 当只声明容量时，保留去向未知。
- T06 当切换层级时，保持范围与出处。
- T07 当读取 72 道题面时，验证炮塔、帧与组合反例。
- T08 当隔离 100 稿时，重开和反查同样不可见。
- T09 当批量读取时，正确项等同单查。
- T10 当消费端拒绝资料时，由 Local 01 验证继续原设计。

## Implementation Notes

沿用旧来源冻结记录，新增独立只读目录。首批样例可单独解压，第二批清点定义和有向图，第三批用同一输入派生创作与隔离库。更改只涉及本仓。维护端校验过滤策略、六包回执和版本摘要，评分方沿用原评分包。完整复验过程中定位到同名 smoke 模块导入歧义，测试已使用绝对包名并重跑全套。

## Plan Change Log

## Review Triage Log

### 2026-12-19 — Review pass
- verdicts: 10 findings — high 2, medium 8, low 0, false 0, maybe-false 0
- findings:
  - [high] [patch] T01 原构建可用原版本覆盖内容。冻结 L1 摘要和六包回执，暂存后切换，拒绝改文并归档旧包。
  - [high] [patch] T02/T08 限时挑战继承特定原稿译名。单源定义去除任务专用别名，清单改为逐目标记录依据，复验隔离和来源筛选。
  - [medium] [patch] T03 支持关系最多 366 条，旧上限 50。关系单页上限 512，按 offset 续读，实测最大节点 625 条。
  - [medium] [patch] T04 英文问号导致失配。统一标点边界并加入完整问句对照。
  - [medium] [patch] T05 销毁和拒收理由与当前判断冲突。按当前语句及目标变体分别解释，保留旧条目原文。
  - [medium] [patch] T06 同值覆盖误判差异。规范化比较同范围的标题和建议值，新增同值用例。
  - [medium] [patch] T07 炮塔边误指介绍。先定位规则段再关联，三例逐条核对边的原段。
  - [medium] [patch] T08 原稿 three_switches 未分组。补入流程和开关段落，逐稿验证 contains 关系覆盖全部 100 份。
  - [medium] [patch] T09 畸形引用和选项误报缺档。先校验版本语法、方向和关系类型，补单项反例。
  - [medium] [patch] 零命中没有来源和上限。请求条件回显纳入单项、批量和响应模式。

## Design Notes

只读兄弟仓，不推送。完整上游验收条款纳入本计划。使用本地 artifacts/kb/gdd-v1/verified/inventory.json 和 objects/<sha256>，从 kb/gdd/frozen/exclude-bin-bit.json 派生整源策略，清空 tasks 后 sources 仅 a2z。发布与旧 6 条校验不动。三批复建产物放在 artifacts/kb/capability-v2/ 下。正式包与回执已按[离线发布约定](../../kb/releases/README.md)纳入 kb/releases/v2.0/。保留复建脚本和审计清单，原始库与评分资料仅限维护端。

独立 v2 清单与离线协议。先过滤原件，再从可见父项生成节点和有向边。固定摘要、模式和查询上限。将结构验证与人工判等分开。

## Verification

- python -B kb/capabilities/build.py 生成三批双视图和摘要。
- python -B -m unittest discover -s kb/tool/tests 验证矩阵与兼容。

## Auto Run Result

Status: built

- 三批六包已交付本机。旧目录与两个旧协议继续独立使用。全量创作 57 项候选，隔离 54 项，发布与退役均为零。
- 本仓 PRD、BMAD PRD、架构、initiative、旧记录与 capability-v2.md 同步范围。ADR-0040 和索引登记协议。kb/capabilities 的 build、derive、layers、reader、smoke 分别负责冻结、归并、分层、查询和回放。配套数据表、版本账本、样例、模式、回执、README 与 HANDOFF 固定交接。kb/tool/tests/test_capability_v2.py 增补矩阵。
- 快速审查修复 high 2、medium 8，无延期或驳回。建议由 Local 01 复审实际进程隔离与历史缓存边界，当前工作区只能核对提供方。
- 验证命令全部成功。190 项测试通过，六包重建 SHA-256 一致，逐包独立进程回放通过。附加维护端核验在 logs/kb/capability-v2/independent-check.json，六包均无禁止原件摘要交集。
- 11 项保留待判。数据分组和别名源自编辑及规则整理，机制正确性与同稿收益待验证。T10 留给 Local 01。

## CAP-6 专项增量 v2.2

上游本地 main@27d5dc5b9f4198507487aa736f205285df5ce31b，文件 SHA-256 为 91a3cdb26cb978ab59be794f79d9b54bd8b2bb9da25c92295e583e4d90826658。只承接 §3.6、§5.3、§6–7。前序三批不重建。

1. T02a–b 已核对 228 条 GDI 和 196 条 OGM。复查时将条件解锁等共享能力的描述与首领击败等具体谓词分离。
2. T03a–b 已核对 9969 个引用、8095 条依赖，撤销 76 条依据不足的旧边。
3. 固定两份新完整视图与回执，提供旧版回读、隔离与双语回归。Local 01 负责 T10、历史缓存、应用边界与同稿实测。

见 [v2.2 复审、回执与联调矩阵](../../kb/capabilities/v22/README.md)和 [ADR-0042](../../docs/adr/ADR-0042-material-review.md)。
