# Local 04 v2.2 增量交接

本轮完成 CAP-6 / E03 的资料复审和双向关联，交付两份完整离线视图。沿用 [v2.0 三批记录](../HANDOFF.md)和 [v2.1 粒度及范围比较](../v21/README.md)。八类模板字段继续暂缓。候选不自动发布、签认或写入项目。H1 允许零引用。

来源为 Local 01 本机 main@27d5dc5b9f4198507487aa736f205285df5ce31b 的 `execution-plans/2026-12-19-local04-capability-integration-v2.md` §3.6、§5.3、§6–7，SHA-256 为 `91a3cdb26cb978ab59be794f79d9b54bd8b2bb9da25c92295e583e4d90826658`。基线 Local 04 `4814c1597cad1b7ba092fb10cce3c36638058ea4`。用 `git log -1 --format=%H -- kb/capabilities/v22/receipts.json` 定位本次提交。见 [ADR-0042](../../../docs/adr/ADR-0042-material-review.md)。

## 给 Local 01

根目录 `kb/releases/v2.2/`。每个模式提供 `bundle.zip` 和 `receipt.json`，信任锚是仓内 [receipts.json](receipts.json)。目录版本 2026.12.3。先核对完整 ZIP 摘要，再分别解压到空目录。进程只挂载目标包，不要将整个交付目录或审计材料提供给模型。禁止跨模式回退。旧快照必须配套旧读取器。缓存至少按模式、过滤摘要、快照、请求配置和原句分开。

| 模式 | 快照 | ZIP SHA-256 |
|---|---|---|
| author | kbc-13ba94a7ffdcd4ee67157265 | b2af4cc4c8f93522160ffac8cc2b1431295ae0d8aa77e3fbdc85cfdd3bf1e52f |
| evaluation | kbc-3d96ebd0894484f3d4a25fe4 | 94dc439102902d3a9980b418359f0ee7d2317afd943ab8703316968aff3b5ece |

模式目录的 `smoke.request.json` 是 UTF-8 无 BOM 输入。以下在对应的解压目录运行。输出应为退出码 0、status=batch，items 按序等于同目录外层 `smoke.expected.json`。最后一项故意非法，应仅该项返回 invalid_request。正常请求在 [request.v2.schema.json](../request.v2.schema.json) 范围内，结果沿用 [result.v2.schema.json](../result.v2.schema.json)。错快照返回 snapshot_missing，过滤不符返回 isolation_failed，均不得继续评分。

```powershell
python -I -B reader22.py --mode evaluation --view-sha256 c50d7d1db0c32ca5b4810fd2c69e83982b554ddbab52e5a2cf3940210dd0b0a5
python -I -B reader22.py --mode author --view-sha256 84662bef638051d07add98a4e8d6b20ae00ddc90f81284c0cad0a18ef275caca
```

用独立进程将 JSON 字节送到标准输入并关闭输入流。隔离模式最小联调示例如下。预期两条出边指向 save.mark 和 save.restore，反查含相同出发点。按 total 翻页，单页最多 512。全包最大反查 811，offset=512 可取第二页。实例只消费当前快照自己的 supports，禁止沿 uses_definition 再补一次。

```json
{
  "schema":"local-capability.request.v2",
  "mode":"evaluation",
  "snapshot_id":"kbc-3d96ebd0894484f3d4a25fe4",
  "filter_sha256":"18b50135c53f24fc7a6229247e6c595d782838a9222ff04fe28dca37a1efce0e",
  "items":[
    {"id":"f","command":"relations","kind":"supports","direction":"out","ref":"definition.g:mid-level-checkpoint@0.1.0"},
    {"id":"r","command":"relations","kind":"supports","direction":"in","ref":"save.mark@0.1.0","limit":512}
  ]
}
```

## 复审与差异

从旧创作快照 kbc-dd83cc6af42017962e3613a5 直接取 material，按原键升序逐键加 LF。指纹 `5fd10f097d2910fd6f3c26029d04e4e0f60d3dd20139a9669e6e1fe3316c40cb`。无缺项、重复、替代。原有 47 项判定保留。下表是每一原键的主决定，同一原键有多目标时按新增、参与合并、关联顺序归类。

| 来源 | 原键 | 新增依据 | 参与合并 | 补关联 | 保留资料 | 待确认 | 全源关联前 → 后 | 全源未关联前 → 后 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GDI | 228 | 75 | 22 | 107 | 17 | 7 | 15 → 219 | 233 → 29 |
| OGM | 196 | 89 | 23 | 56 | 25 | 3 | 21 → 189 | 202 → 34 |

新增 187 个稳定 ID，全为 0.1.0 候选。164 条独立依据拆出 165 项，另 45 条合并为 22 项。原候选与摘要全部保留，创作 57 → 244，隔离 54 → 241。发布、退役、旧 ID 替换均为零。原 11 条待确认加本轮 10 条合计 21 条。本轮 42 条保留资料包括视角、提示、缺少行为规则的玩法说明。布娃娃谜题不能证明切换到关节仿真，配料等级未指定唯一效果，均待确认。能力覆盖只到 behavior 指定的部分，不承诺整套机制等价。

| 同口径指标 | v2.1 显式 | v2.2 实例直接 | 有效继承 | 新并集 | 分母 |
|---|---:|---:|---:|---:|---:|
| 被图使用且有关联的定义 | 14 | — | — | 156 | 168 |
| 全部机制引用 | 564 | 4223 | 3831 | 8054 | 9969 |
| curated | 128 | 588 | 139 | 727 | 1516 |
| template | 436 | 3635 | 3692 | 7327 | 8453 |
| 至少有一项的图 | 538 | 1099 | 289 | 1388 | 1401 |

历史 564 条按已存实例边计，另行继承为零。新版按引用去重，按图汇总时直接和继承可能重叠。创作 supports 保留 635、新增 9554、移除 76，合计 10189。隔离保留 631，增删相同，合计 10185。原 80 个实例目标集改变，其中 76 个撤销旧边。依据不足的旧边撤销不等于已经证明相反行为。仍未覆盖的 1915 条包括 1869 条缺乏局部依据和 46 条对应未关联定义。精准跳跃并不保证无加速，死亡过快不能证明生命值耗减，瞬杀扣命也不能推断扣血。两份包的图谱指标一致。模板占比较高，不能从中推算准确率。

### 核对路径

- [material.keys](material.keys) 固定旧键集。[review.psv](review.psv) 按整理图、游戏图和总引用数降序，再按键升序。三列依次为原键、目标列表、理由。`*` 标明主依据，`+` 为合并依据，无前缀为复用，`-` 保留，`?` 待确认。[terms.psv](terms.psv) 给出双语名和行为边界。
- 每模式 ledger.json 含 424 项原文、定位、来源修订、原件摘要、许可、决定、理由、版本与引用次数。decisions.json 为 471 条全表，terms.json 为新增候选，edges.json 按有向端点给出增删，delta.json 为同口径汇总和未决清单。回执 evidence 固定这些文件的 SHA-256。
- [expressions.psv](expressions.psv) 有 435 个按定义键和完整原句审过的局部绑定。同一句可在不同图复用。instances.jsonl 每行一条引用，含图、原句、来源、原目标、现目标和例外。新边带 from、to、key、pointer、scope、revision、definition、reason 与 basis。definition 为定义，direct 为局部，inherited 仅在定义原句复用或固定游戏名前缀时成立。未绑定的改写保留待核。旧节点本体、正文、别名和版本不变，别名只用于召回。反查原件用 open 配合 key 和 pointer。旧 depends_on 8095 条及 uses_definition 9969 条逐条不变。
- 五源修订、许可和对象摘要见固定回执与完整视图。GDI 机制与地图、OGM 定义沿用固定公开修订，GLB 只收允许的题面，genres 仅元数据和链接，A2Z 原稿及派生仅保留在创作侧。评分方另取[评分回执](../../gdd/frozen/scoring.receipt.json)。隔离包仅以已过滤 v2.1 隔离视图为父本，新增依据只来自 GDI、OGM，旧 A2Z 混合项不恢复。

## 复验矩阵

以下结果均为 Local 04 提供侧。路径相对于交付根或模式目录。

| 项目 | 结果与证据 |
|---|---|
| T01 | continuity.json 旧版 CLI 重开创作 6 项、隔离 5 项，原件和节点摘要不变。重复 ID、重复边和断链负例见 tests.log |
| T02 / T02a–b | ledger.json、decisions.json、terms.json 和 delta.json 通过。检查点拆分，GDI 与 OGM 节拍共用责任，死亡恢复与队友救援分开。未以频次作准入条件 |
| T03 / T03a–b | verified.json 的 pages 和 counterexamples 通过，逐边正反查和原件指针一致。build.log 重建逐字节相同，拒绝重复边。地图中的扣命、恢复、保存按表达分开 |
| T04a | evaluation/verified.json 的 pairs 中 6 个能力问题、capability_pairs 20 次查询通过。手牌管理与构筑分开 |
| T04b | 4 个机制问题通过。独立炮塔冷却可核对题面。仅命中通用冷却不等于确认独立性 |
| T04c | 6 个规则问题通过，区分独立、共享、范围未知。paired.request.json 和 paired.expected.json 可复验 |
| T05 | smoke.expected.json 的 5–7 分别识别拒收、销毁和信息不足 |
| T06a | coverage.json 和 verified.json 通过。创作 A2Z 的 100 个容器、104 个机制、125 条已核规则、5599 段待整。GLB 72 个容器、72 个机制、11 条已核规则、393 段待整。仅标题误计 0。原稿定位见 author/granularity.expected.json |
| T06b | evaluation/verified.json 的 scopes.T06b 通过，事件计时与战斗推进分开，退出恢复外层 |
| T06c | scopes.T06c 通过，交集冲突留待确认，反序载入结果一致，显式覆盖仅在交集内生效 |
| T07 | continuity.json 核对共享资源与冷却、有效帧、组合首领题面及对应规则 |
| T08 | 两模式 verified.json 与 continuity.json 通过。固定重开、译名、派生能力、反查、混合来源、错摘要和错快照。独立进程无跨包缓存。消费端另验历史缓存 |
| T09 | smoke.request.json 和 smoke.expected.json 与逐项结果一致，覆盖截断、零命中、单项错误和快照错配。原创句含 gravity 时只作相关候选，删除该词为零命中 |
| T10 | Local 01 待验。缺库、无匹配、拒绝参考仍可继续，历史签认按原版本重开 |

全量节点显式 translations 非空数按 L0/L1/L2/L3 统计，创作为 0/141、238/244、673/10618、3/141，隔离为 0/138、236/241、672/10514、3/16。新增 187 项均有中英名。关联扩展的检索词未重复计入静态译名，双语语义准确率未测。

Local 01 按上游 §6 固定同一首提。A 不查库，B 使用历史明细隔离基线，C 和 D 均用新隔离快照、相同 L2 分组、原句及候选上限，C 只查同语，D 开跨语。若拆分目录和粒度贡献，补跑新包明细组。使用[原配对配置](../pairs.json)及 [v2.1 标注](../v21/cases.json)，先冻结输出再独立评分。保持 100 原稿中 14 超限、9 不可解析、77 可处理的分母。单列无标注、原创误配、错误拆分与合并、新增提示和耗时。实际同稿增益、项目覆盖选择、不改稿、不重提取及不调用模型均待 Local 01 验收。

## 维护端

在 Local 04 根目录、保有两份 v2.1 原包与固定清单的机器运行。只生成独立 v2.2 目录，已有输出不同会终止。

新检出可直接执行 `python -B kb/capabilities/rebuild.py --through v2.2`，按顺序复建至本版。以下分步命令需要前一版的维护输出，当前结果写入 `artifacts/kb/capability-v2.2/`。

```powershell
python -B -X utf8 kb/capabilities/v22/build.py
python -B -X utf8 kb/capabilities/v22/check22.py
python -B -X utf8 -m unittest discover -s kb/tool/tests -v
```
