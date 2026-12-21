# 五源 GDD 增量需求与验收记录

> 本文记录旧版事实。后续新增候选以[能力目录 V2](capability-v2.md) 为准，八类行为模板字段仍暂缓。

2026-12-19 · 依据 Local 01 `execution-plans/2026-12-19-local04-gdd-integration.md`，文件 SHA-256 为 `8a661b8dddc836ce5d18d59f80673504fa48d8576507742d0b8f695f49e5fc56`。Local 01 从交接基线 `bc698b9` 到 `0183cdc` 只增加交接文档。复核期间前移至 `a78e4be`，新增签认 ZIP 下载入口不影响本轮协议。Local 04 从 `28b85269` 开始。未修改 Local 01。

## 范围变化和交付顺序

| 项目 | 原基线 | 本轮处理 |
|---|---|---|
| P0-1 来源 | 上游 §2.1 列出四源及 A2Z，PRD CAP-6/E03 和 SPEC 原先延后批量导入。现有六条是设计示例 | 先复验六条，再独立导入五源。原始资料、派生索引和 Capability 分层。GameLogicBench 只计算一次。保留原结构与出处。 |
| P0-2 固定读取 | AD-6、AD-11 的 v1 仅处理目录条目，额外字段被拒绝 | [ADR-0039](../../docs/adr/ADR-0039-local-gdd-isolated-views.md) 另建 GDD 入口，原有两份模式、18 例、历史目录和条目不变。 |
| P0-3 隔离 | 原检索支持可见域，缺少跨记录排除、派生关系和评分隔离 | 维护端先按来源、任务、样本、同组、原件摘要及传递依赖排除，再构建创作、评测和评分目录。混合记录整体排除。 |
| P1 | 单条查词和固定重开 | 基础对照标签和同视图批量读取已交付。检索依赖标题、别称、键和摘要，不承诺全文语义理解、多行为自动拆解或跨语种等价。 |
| P2 | 无新增目标 | 不增加 Capability 或八类模板字段。先取得可复现的跨样本缺口再讨论。 |

## 清点单位与限制

机器依据为[五源锁](../../kb/gdd/frozen/lock.json)、[逐条原路径与派生关系](../../kb/gdd/frozen/records.jsonl)和[原始输入摘要](../../kb/gdd/frozen/retrieval.json)。行的 source 对应锁内固定入口、归属、许可和修订。original_sha256 指原文件，sha256 指投影后的内容。清单另含六条已存在的设计示例和四个来源上下文节点，共 3,432 行。下表不把这十行计入上游分母。

| 来源及固定入口 | 总量 | 可检索 | 仅定位 | 重复映射 | 未完成 |
|---|---:|---:|---:|---:|---:|
| [Game Design Index](https://github.com/blazium-games/game-design-index/tree/98b5c2d77cb94b3cec0dffb8acce934bb1530f30) | 1749 | 1749 | 0 | 0 | 0 |
| [Open Game Mechanics Dataset](https://github.com/Thaelith/open-game-mechanics-dataset/tree/da3b1ce634613f3f5580205e9e6abdbd074d6cca) | 223 | 223 | 0 | 0 | 0 |
| [GameGenres](https://gamegenres.labtecnosocial.org/en/generos/) | 134 | 0 | 134 | 0 | 0 |
| [GameLogicBench](https://github.com/NJU-LINK/GameLogicBench-Tasks/tree/fcc0b01fcc2fd2d95998478152222e6ab916fcdf) | 616 | 502 | 112 | 2 | 0 |
| [A2Z](https://huggingface.co/datasets/KRAFTON/A2Z-GameSpec-Bench/tree/74343b5fa8522b4167a355bedbe8c004cb7450e2) | 700 | 700 | 0 | 0 | 0 |
| 共计 | 3422 | 3174 | 246 | 2 | 0 |

“可检索”包含评分者按键精确读取的材料，普通查询不返回评分内容。每行只进入一类。重复原件以内容寻址复用，保留两个来源键。零未完成仅指以下清点边界内没有未处理记录，不代表所有游戏工程文件、外部链接、语言或图片均已集成。

- GDI 按 1,401 个玩法图、四个库中的 340 条记录、7 个关联索引和 1 个词典文件清点。保留 JSON 层级、关系与原记录指针。排除程序、工具命令和模式定义。OGM 按 data 下 223 个独立定义清点。原始条目中的参数不写入项目。
- GameGenres 以 2026-12-19 英文类型目录和各页指纹冻结。只交付链接、类型与家族标识、示例游戏标识和关联页定位。核心循环细节回到原页查证，不分发页面正文、脚本或资源。
- GameLogicBench 的 21 个 atom、28 个 combo 及 23 个 repo 任务各保留题面、场景定义和主判定入口。按 [导入器](../../kb/gdd/collect_sources.py) 的文件选择规则另清点逻辑、观察、断言和解答文件。题面可查，任务 YAML 与判定代码只在评分端按键读取。涉及第三方项目的 80 份解答及 32 份辅助脚本仅留路径和摘要，逐文件许可未确认。不导出厂商游戏树、资源、第三方实现或运行这些代码。
- A2Z 按 100 份 GDD 和 600 份原始 JSON 清点，每项核对发布 manifest 的长度和摘要。契约六类文件保留术语、规则、场景观察、引用和原始切分，只给评分者。Parquet 镜像、图片和工程无关素材不重复计数。Local 01 已回放过全部 100 份，固定到 regression，train、dev、blind 均为空。未完成独立样本历史复核，independent 会拒绝启动。
- 追溯示例为 `a2z:gdds/small/bin_bit.md` 至 `input.sort_side@0.1.0`。同组包含该任务的评分文件。其他五条只沿用已有的来源级背景，不伪造上游逐条对应。局部排除涉及无细粒度出处的示例时一并扣除。分类、玩法图和机制之间存在交叉引用，本版局部排除 GDI、OGM 或 GameGenres 时保守地排除相应整源，可能降低召回。

## 回放依据

[Local 01 最短接入步骤与错误处理](../../kb/gdd/README.md)。本机 `artifacts/kb/gdd-v1/` 下 raw 是原始缓存，verified 是维护库，views 是复验目录，bundles 是三个独立的早期维护包。对接直接使用[已发布包](../../kb/releases/README.md)。固定目录 `2026.12.0`，快照 `kbs-07b076cddbbd05bd`。完整来源、过滤、索引与 ZIP 摘要见[创作回执](../../kb/gdd/frozen/author.receipt.json)、[隔离演练回执](../../kb/gdd/frozen/evaluation.receipt.json)和[评分回执](../../kb/gdd/frozen/scoring.receipt.json)。

| 编号 | 状态和可核对证据 |
|---|---|
| T01 | 通过。冻结 18 例、10 状态及固定快照回放。见 test_shared_contract.py.log 和 test_result_contract.py.log。 |
| T02 | 通过。拒绝入包和销毁为不同候选，限一项仍为 multiple。原 v1 输出见 inventory.json、open.json。 |
| T03 | 隔离演练通过。创作包 2,284 行，评测包 2,282 行。排除 bin_bit 后查询和精确打开均不返回该任务及设计示例。再查创作包可重开。评分包 1,032 行独立保存。未使用共享缓存。 |
| T04 | 合成测试通过。覆盖整源、任务、同组别名、跨源同摘要、两级与混合派生、未知父项、循环、失配策略与评分副本。无法证明隔离时拒绝。未据此宣称已识别所有潜在语义近重复。 |
| T05 | 通过。缺目录、不同快照、损坏、缺原件、真零命中分别验证。T04–05 见 test_gdd_views.py.log。 |
| T06 | 按上述范围通过。acquire.py.log 记录 842 个输入，无重试项。全量比对所有可交付原件，逐源抽取一项独立进程重开并核验。重建前后 delivery/report.json 与 replayed/report.json 字节一致。 |
| T07 | 通过。两种模式均以相同批次比较单条，涵盖非法单项和重试。smoke.log 记录新目录解包复验。 |
| T08 | 待 Local 01 接入后共同执行。复用同一份仅按 GDD 首提的结果，回查格挡、背包和原创机制。格挡清除时点只能追问，原稿写明跨回合保留时不判错。 |
| T09 | 待联合验收。以隔离项目检查网页与 CLI 一致、H1 零引用、缺必要设计证据仍拦截及历史重导。没有代签真实 H1。 |

双方做算法对照时，冻结 GDD、提取结果、模型、提示、预算与评分映射。分开报告等价一对一匹配、拆合错误、无依据新增、未决项和耗时。GameLogicBench 状态断言不混入 GDD 提取分数。尚无独立盲测结论或算法收益数据，保留现有算法。
