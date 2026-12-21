# 交给 Local 01 的联调说明

> 本地候选联调见 [v2.5 定义对照](v25/README.md)和 [v2.6 可选反例及四包示例](v26/README.md)。旧版固定检索基线见 [v2.4 交接](v24/README.md)。[v2.3 作品消歧](v23/README.md)、[v2.2 资料复审](v22/README.md)与下文保留为历史基线。

> 以下记录 v2.0 的交付。T04 与 T06 新口径、完整包与启动入口见 [v2.1 增量交接](v21/README.md)。原快照、原回执和旧版命令供历史重开。

本次仅改 Local 04。协议 local-capability v2 与 local-gdd v1、local-kb v1 并存。旧六项仍在 kbs-07b076cddbbd05bd。新候选仅在独立目录 2026.12.1 中可用，不改变旧默认目录。参见[接口与示例](README.md)、[决策](../../docs/adr/ADR-0040-capability-views.md)和[增量规格](../../_bmad-output/initiative-local-04/capability-v2.md)。在本仓运行 `git log -1 --format=%H -- kb/capabilities/receipts.json` 定位交付提交。

## 启动顺序

1. 在可信维护端从本仓读取[六包回执](receipts.json)，按 stage 与 mode 各选唯一一行。包在仓内 `kb/releases/v2.0/<stage>/<mode>/bundle.zip`。核对对应 receipt.json、zip_sha256 与 view_sha256。sample 仅做冒烟，catalog 复核 471 项归并和图内关系，full 用于五源及回归。每批复建后可按 `artifacts/kb/capability-v2/<stage>/<mode>/` 内的 request.json 与 expected.json 逐项对照。以下测试探针和维护端目录都不进入回归环境。
2. 审核 `kb/releases/v2.0/policy.json`。整源清单字节 SHA-256 为 `61f93ed22c38c88c9a4d5550c20063db490de4523304a7fc4a5bd39af88504b0`。各批 filter_sha256 是模式、批次、清单中的 inventory_sha256 和策略对象组成的数组按键排序、紧凑 UTF-8 JSON 后计算的摘要。管理端 `python -B kb/capabilities/smoke.py` 会重算并复验。缺失或不符即停止。禁止从请求推断信任锚。
3. 一次只把通过校验的一个包解到独立只读目录。启动参数、固定模式和回执由宿主控制。仅允许当前被测单稿与本轮缓存，拒绝访问创作库、其他稿件、评分侧和历史缓存。批量每次至多 32 项，按唯一请求 ID 和位置回收。失败项单独重试。隔离失败则整批作废，任何错误都不切换目录。
4. C、D 固定 full/evaluation 的 `kbc-d4055b2e5db0e6379452b88c`。同一首提、分组、原句和顺序使用 [pairs.json](pairs.json) 的两个配置，limit 为 10。C 使用同语，D 加译名。保留原句和每个独立行为，按 linked 与 relations 重开 L1 和原段。对预先冻结的中英问题单独记录结果。词语命中仅作相关性线索，人工确认归并和差异。
5. A 保留本地核验，B 沿用 `kb/releases/gdd-v1/evaluation/bundle.zip` 及同目录 receipt.json。B 仍使用旧协议。B 到 C 同时改变目录和粒度，单独归因可加新版明细组。100 份原稿均为回归，历史未发 14、不可解析 9、可处理 77，禁止作为盲测。先冻结各组输出再交独立评分方。评分端单独沿用[评分回执](../gdd/frozen/scoring.receipt.json)与对应旧包。
6. Local 01 分开报告各组失败分母、能力与出处覆盖、正确归并、误合并、错误拆分、原创误配、有效新增提示和耗时。无独立语义标注只报告差异与复核案例。未测自动改稿收益。不得把召回候选、引文可核对或图谱结构完整当成语义准确率。

## 验收矩阵

当时的审计证据根目录为本仓 `logs/kb/capability-v2/`。tests.log 记录单测，build.log 和 smoke.log 记录重复构建和解包回放。independent-check.json 记录各包原件与禁止摘要交集均为零。每个视图目录各有变更、双语、未决和逐项清单。代码断言见[生产端测试](../tool/tests/test_capability_v2.py)和[独立回放](smoke.py)。

| 项目 | Local 04 结论 | 证据与限制 |
|---|---|---|
| T01 版本 | 通过 | changes.json、l1-ledger.json、历史六项重开、拒绝重号和断链 |
| T02 归并 | 通过 | decisions.json 逐项可回查，7 对跨源共用 ID，424 项保留资料，pending.json 有 11 项 |
| T03 关系 | 通过 | 1,401 张图、9,969 次引用和 8,095 条依赖逐一核对。仅证明结构，未判定设计正确性 |
| T04 双语 | 通过 | bilingual.json 逐条回查，创作新增 51/51，评测新增 49/49。paired-replay.json 为固定问题试跑。D 组首位 L2 相同 8/10，首位 L2 关联的 L1 有交集 10/10 |
| T05 行为 | 通过 | 拒收、销毁、只说明容量的比较分离，未声明去向保持未知 |
| T06 层级 | 通过 | 134 个类型入口，手牌实例跨层展开，相同作用域临时覆盖 |
| T07 题面 | 通过 | 72 项关联，三例定位规则原段与反例。未执行上游代码 |
| T08 隔离 | 通过 | 独立核对 100 稿分组与隔离零稿。过滤清单和摘要拒绝反例，混合来源、译名与反查检查 |
| T09 批量 | 通过 | 逐项重试、截断并列、零命中、错误快照、625 条关系分页 |
| T10 业务 | 待 Local 01 | 缺库、无匹配、拒绝参考仍能继续原设计，H1 零引用，旧签认件按原快照重导。Local 04 仅验证错误返回 |

以上为提供方验证。消费端接入、同稿收益和项目签认尚未验收。
