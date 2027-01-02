# Local 04 L1、L2 与 L3 双语修订 R5

**面向工作台的正式查询入口**见 [R5 中英文检索](QUERY.md) 和 [English](QUERY.en.md)。使用 `query.py` 批量核对定义、实例正文与单跳关系。`catalog.py` 保留名称查阅、迁移和历史引用功能。

创作查询建议使用 v2.14 的 author 修订。需要和 Local 01 默认基线对照时，选择 v2.10 的 author 修订。两者都保留 A2Z。evaluation 仅用于重开隔离范围，不承担本次创作查询。

## 基线与修订

| 基线 | 数据选择 | 本次处理 |
|---|---|---|
| v2.6、v2.7 | classic | 核验原图为同模式 v2.8 的子集，补齐创作库 11 条定义、31 条 L3 或隔离库 1 条定义、3 条 L3，再迁移 |
| v2.8 至 v2.13 | classic | 每个基线单独校验来源、节点和边，共用相同修订图 |
| v2.14 | bilingual | 保留该版定义版本与中文目录对应关系，单独建图 |
| v2.0 至 v2.5 | 历史包 | 保留复建路径 |
| v2.15 至 v2.25 | 实验目录 | 沿用历史输入和结果，没有在这些版本名下另发数据包 |

以上九个基线各有 author、evaluation 两个独立绑定。各模式读取自己的原始材料。两套图都可用中文或英文查同一个 ID。具体基线摘要及修订身份见[创作清单](../../releases/l2-r5/author/revision.json)、[隔离清单](../../releases/l2-r5/evaluation/revision.json)。旧版读取器继续开原包，Local 01 和 Local 02 的默认版本没有切换。该修订不改动原始 GDD、知识库源文件或历史签认。

## R5 双语正文

双语字段的读取约定见 [ADR-0069](../../../docs/adr/ADR-0069-bilingual-node-text.md)。

| 节点 | 创作库已有双语 | 创作库 R5 | 隔离库已有双语 | 隔离库 R5 |
|---|---:|---:|---:|---:|
| L1 | 20 | 246 / 246 | 7 | 242 / 242 |
| L3 | 0 | 172 / 172 | 0 | 19 / 19 |

创作库 220 条 L1 沿用已有中文名称并补译中文说明，另 6 条中文原文补译英文名称与说明。172 条 L3 补齐中文标题和规则说明。双语正文指节点标题与说明。证据引文、原始 GDD、Material、GDI 实例的原始文本均按原件保留。R4 的节点、边、引用、场景适用范围和迁移记录保持不变。

通过 `--open` 按完整引用读取 L1 或 L3。R5 返回的 `title` 和 `summary` 是英文，`zh` 中是中文。底层图保留原节点，中文原件对应的英文译文另存于 `en`。普通 `--query` 沿用 R4 的 L2 检索方式，不从 L3 反查或推断 H1 签认。

```powershell
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.14 --mode author --open timer.once@0.1.0
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.10 --mode author --open claim.bin_bit.display@0.2.0
```

[共享 L1](l1-shared-r5.psv)、[创作专属 L1](l1-author-r5.psv)、[共享 L3](l3-shared-r5.psv)和[创作专属 L3](l3-author-r5.psv)分别记录完整引用、原文标题和说明的联合摘要、译文语言、译名、译文。隔离库不加载创作专属表。它还复用 R4 已翻译的 12 条共享 L1，不引入仅在创作库成立的关联。

## R4 最小 L1 补充

R4 保留 R3 的所有原节点、原边、L2 翻译和迁移记录。创作库补入两条候选 L1，攻击距离判定（Attack range check）只检查目标是否在攻击范围内，自动攻击（Automatic attack）只表示满足条件后自动发起攻击。前者不能直接证明命中，后者不推断自动选目标。

| 创作库指标 | R3 | R4 |
|---|---:|---:|
| L1 数量 | 244 | 246 |
| 116 条新增 Definition 中有直接 L1 | 54 | 62 |
| 402 条本地 Map 中可直接或经定义到达 L1 | 316 | 345 |
| 有双语标题和说明的 L1 | 0 | 20 |

6 条定义复用已有 L1，另 2 条定义指向新 L1。15 条仅在特定场景成立的规则直接挂到 Map，保留关联依据的中英文说明和原件行号。两种路径合计新增 29 条可达实例。R2 的 78 条未关联实例以 348 条为分母，R3 和 R4 的 86 条、57 条以 402 条为分母。定义和实例的缺口存在交集，不相加。

创作库和隔离库均按各自来源构建。隔离库沿用 GLB 的 7 条关联，L1 从 241 增至 242，含攻击距离判定。自动攻击的定义来自 A2Z，保留在创作库。全部新关联都是候选，不改变 H1 签认状态。

R4 为涉及的 18 条已有 L1 补中文说明，两条新 L1 也提供完整双语。其余 226 条旧 L1 在 R5 补齐。查新 L1 的中英文名称可定位对应定义，查具体场景时可用 `--open` 查看新增关联的 `support_evidence`。Map 和定义的 `capabilities` 各自只列直接关联。

## L2 数据变化（R4、R5 与 R3 相同）

下表以原 v2.14 为基线。同一模式下 classic 与 bilingual 数量一致。

| L2 | 创作原值 | 创作 R1 | 创作 R2 | 创作 R3 | 隔离原值 | 隔离 R1 | 隔离 R2 | 隔离 R3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Definition | 515 | 621 | 631 | 631 | 491 | 533 | 542 | 542 |
| Curated Map | 1,516 | 1,756 | 1,864 | 1,918 | 1,516 | 1,609 | 1,671 | 1,692 |
| Template Map | 8,453 | 8,453 | 8,453 | 8,453 | 8,453 | 8,453 | 8,453 | 8,453 |
| Play | 104 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Task | 72 | 0 | 0 | 0 | 72 | 0 | 0 | 0 |
| Variant | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| L2 合计 | 10,662 | 10,830 | 10,948 | 11,002 | 10,534 | 10,595 | 10,666 | 10,687 |

| 创作库来源 | 来源数 | R1 实例 | R2 实例 | R3 实例 |
|---|---:|---:|---:|---:|
| A2Z Play | 104 | 116 | 162 | 194 |
| GLB Task | 72 | 86 | 148 | 170 |
| A2Z 正文直接补充 | 20 | 31 | 31 | 31 |
| GLB 正文直接补充 | 3 | 7 | 7 | 7 |

## R3 场景补查

以 104 个旧 Play 和 72 个旧 Task 及已有实例的原文行段为入口，在 172 个场景中筛查机制名称，回到规则正文核实动作、触发条件与例外。创作库增加 55 条双语 Curated Map，覆盖 25 个场景，其中一条替换旧映射，净增 54 条。实际变更见 [A2Z 补充表](a2z-maps-r3.psv)和 [GLB 补充表](glb-maps-r3.psv)。原有定义、翻译、定义到 L1 的关联及 GDI 实例未改动。R2 的新旧定义配对和判定仍适用，复算入口固定读取 R2。

- Afterglow 的动能线圈 CHIP-1 解锁地面起跳，第二线圈 CHIP-2 解锁二段跳。两项分别检索。
- Slay the Robot 的拦截器通过“状态效果结算”实例描述按目标修改行动数值。“状态否决行动”保留为另一条实例。
- Chroma Bastion 的岗哨切换按原件第 244 至 247 行归为瞬移闪现。R2 的地面起跳引用仅在历史图中可打开，R3 的迁移查询返回更正后的实例。迁移记录不计入场景实例数。
- 本轮新增实例版本为 1.2.0，未变实例沿用旧引用。隔离库增补 21 条 GLB 实例。炮塔自动攻击所引用的独立定义来自 A2Z，因此该映射仅在创作库提供。
- R3 是 Local 04 的本地固定修订，Local 01 与 Local 02 的默认消费入口保持原样。

## 覆盖范围

- 旧有 L1 关联的 73 个 Play 和 Task 都可以通过至少一条实例或定义路径返回候选能力。R5 仍有 54 条新增定义没有直接 L1，57 条本地实例及其定义均未挂 L1。无充分依据时允许为空。
- 立即落败与移动减速在 GLB 也有独立证据，R2 以 GLB 的蛇撞墙和炮塔减速场为定义来源。隔离模式只读取 GLB 侧数据，A2Z 场景仍仅见于创作模式。
- 旧定义和 9,969 条 GDI Map 按各自原版保留。拆分后可直接引用已有定义。炮塔任务分别指向公共能量扣减与射击冷却。有原文依据的场景可单独关联 L1，其他上下文按原段落保存。
- 新增实例都有原文行段和人工整理的具体行为，标记为本地 Curated。A2Z 用 GDD 场景，GLB 用任务场景，均可与 GDI 的游戏和类型实例区分。没有批量生成 Template。实例只作候选，不等于项目签认。
- 旧 Variant 的去向可查迁移表。背包拒收和销毁分别保留为独立规则。只有“背包已满”时不推断物品去向。
- 全部定义及新增实例都有中英文标题和说明。旧 GDI 实例可按关联定义的中英文名称查到，原有实例说明保留源文。未将中文通用定义冒充逐游戏译文。
- 创作图含 2,278 个来源节点及 5,992 个正文段落，逐段核验原文与行号。补充筛查使用名称、别名和上下文，排除禁用、尚未开放及仅作举例的命中。新增实例的行号与 261 段有交集。其余 5,731 段只表示没有与新实例直接重合，无法据此推算缺失率。本次没有逐段完成全部规则的语义标注。

## 读取与复核

在仓库根目录执行。当前命令默认选择 R5。历史图加 `--revision r1`、`--revision r2`、`--revision r3` 或 `--revision r4`。原有 ZIP 读取命令不受影响。普通查询只列定义和关联实例。精确名称优先于别名和部分匹配。指定场景时先按场景过滤，再在每条定义下优先展示 Curated，缺少时展示 Template。数量限制分别作用于定义和每个定义下的实例。按返回的 `next_offset` 设置 `--offset` 继续取定义，按单条定义的 `next_map_offset` 设置 `--map-offset` 继续取实例。保持版本、模式、场景、检索词和页长一致。返回空游标表示已到末页。实例的 `curation` 与 `candidate_only` 标明整理来源和候选身份。

```powershell
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.14 --mode author --stats
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.14 --mode author --query "地面起跳" --scope afterglow
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.14 --mode author --query "Status effect resolution" --scope repo_slayrobot_interceptor_chain
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.14 --mode author --migrate map.a2z/chroma_bastion/jump@1.1.0
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.14 --mode author --revision r2 --open map.a2z/chroma_bastion/jump@1.1.0
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.14 --mode author --query "二段跳" --scope afterglow
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.14 --mode author --query "Double Jump" --scope afterglow
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.10 --mode author --migrate task.atom_attack_cooldown@0.2.0
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.10 --mode author --open map.glb/atom_attack_cooldown/bank_debit@1.1.0
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.10 --mode author --revision r1 --stats
python -B -X utf8 kb/capabilities/l2r1/catalog.py --version v2.14 --mode author --query "Telegraphed Threat Loop" --limit 50 --map-offset 50
```

[构建器](build.py)读取原包及十三张 UTF-8 数据表。R4 的 [GLB 关联](glb-supports-r4.psv)和 [A2Z 关联](a2z-supports-r4.psv)依次为来源节点、L1、行段、核对用原文、英文依据、中文依据。新增 L1 另附英文名称、中文名称、英文说明、中文说明。[旧 L1 译文](l1-zh-r4.psv)按 ID 对应中文说明。定义表依次为 ID、来源 ID、英文名称、中文名称、英文说明、中文说明。实例表依次为来源 ID、定义 ID、英文实例、中文实例、证据行段、实例专属 L1 列表。最后一列用逗号分隔，短横线表示没有额外关联。各列以竖线分隔。可对照 [A2Z 定义](a2z-definitions.psv)、[A2Z 实例](a2z-maps.psv)、[GLB 定义](glb-definitions.psv)、[GLB 实例](glb-maps.psv)。

```powershell
python -B -X utf8 -m unittest kb.tool.tests.test_l2r1 kb.tool.tests.test_l2_revision kb.tool.tests.test_l2_supplement kb.tool.tests.test_l1_supplement kb.tool.tests.test_bilingual_levels
python -B -X utf8 kb/capabilities/l2r1/build.py
```

测试在内存中复建图，并在临时目录模拟中断。第二条命令先完成 18 个基线和模式组合的核验，再发布完整目录。已有 R5 只比对并拒绝覆盖。读取器使用 [R5 摘要](pins-r5.json)、[R4 摘要](pins-r4.json)、[R3 摘要](pins-r3.json)、[R2 摘要](pins-r2.json) 和 [R1 摘要](pins.json)。详见 [ADR-0067](../../../docs/adr/ADR-0067-l2-scoped-publication.md) 和 [ADR-0068](../../../docs/adr/ADR-0068-bilingual-l1-support.md)。
