# 八维机制候选包 4.0.0

[整稿推导入口 1.6.3](evidence.md)、[1.6.2](scope.md)、[1.6.1](roles.md) 与 [1.6.0、1.5.3](chains.md) 复用本包及历次扩充后的 77 套机制、46 份指南和 13 个变体。下列统计只针对原包。

[44 份指南、39 套骨架、16 套组合](depth.md) · [清单](v4/manifest.json) · [八维结构](../contracts/local-kb-mechanic-profile.v4.schema.json) · [ADR-0052](../../docs/adr/ADR-0052-mechanics-depth.md)

默认 4.0.0，共 39 套骨架和 6 个轻预设。使用 Python 3.11+ 从 Local 04 仓根执行。依赖 v3 及其下列固定材料。通用只读导出不包含独立候选工具。主目录指针不变，全部机制仅供对照，H2 关闭。

```powershell
python -B kb/tool/mechanic_candidates.py verify
python -B kb/tool/mechanic_candidates.py guide sports@0.1.0
python -B kb/tool/mechanic_candidates.py open skeleton.ball@0.4.0
python -B kb/tool/mechanic_candidates.py filter --response rigid --effect multi_target
python -B kb/tool/mechanic_candidates.py trace skeleton.projectile@0.4.0
python -B kb/tool/mechanic_candidates.py combinations --member skeleton.projectile@0.4.0
python -B kb/tool/mechanic_candidates.py compose arena_run@0.1.0
python -B kb/tool/mechanic_candidates.py compose arena_run@0.1.0 --without skeleton.growth@0.3.0
```

先用 `guide` 查看关联条件，按需要组合 `filter` 条件，使用 `open` 读取参数和缺口。`trace` 查相邻关系，`combinations` 列出示例，`compose` 读取一份固定方案。只允许通过 `--without` 移除可选成员。移除后不保留悬空接线。

例如俯视弹道生存局按选路、战场、奖励切换阶段。战场内移动和发射分别使用移动轴与瞄准开火，宿主提供发射点。命中仅报告接触，宿主核实击败和奖励去重后再发放成长点。不可让同一发再经射线结算。导出的 `routes` 以接收成员为键，`guard` 是待核实的宿主条件。阶段切换与条件都需要项目代码实现。

| 维度 | 可叠加的查询参数 | 示例值 |
|---|---|---|
| 空间 | `--coordinates`、`--regions` | local_to_world、layered、connected |
| 时间 | `--timer`、`--scale` | duration、cooldown、scaled |
| 输入 | `--gesture` | sequence、chord、hold、buffered |
| 运动 | `--response` | rigid、vehicle、bounce、knockback、projectile |
| 镜头 | `--effect` | dynamic_zoom、multi_target、target_lock、shake |
| 集成 | `--serialize` | science、position |
| 循环 | `--subcycle`、`--interrupt` | encounter、chain、rollback |
| 资源 | `--stack`、`--exclusive` | capped、account |

## 历史版 3.0.0

指定版本读取 [v3 清单](v3/manifest.json)。[44 份指南、27 套骨架与检索对照表](guide-expansion.md) 收录全部 100 条指南到骨架的对应关系，使用前先看具体条件和限制。[ADR-0051](../../docs/adr/ADR-0051-guide-expansion.md) 规定版本和校验方式。所有项保持候选，H2 关闭。

在仓库根目录用 Python 3.11+ 运行。通用只读副本可查 44 份指南，完整的机制工具还依赖历史 v2 包及其快照、[当前固定快照](../snapshots/kbs-b380cd49fe1cb66f/catalog.json)、契约和 [v2.6 创作版](../releases/v2.6/author/receipt.json)。不可拿隔离评测包代替。

```powershell
python -B kb/tool/local_kb.py query --kind type-guide --filter "steam_genre=角色扮演" --limit 50
python -B kb/tool/mechanic_candidates.py verify --package-version 3.0.0
python -B kb/tool/mechanic_candidates.py guide first-person-shooter@0.2.0 --package-version 3.0.0
python -B kb/tool/mechanic_candidates.py filter --perspective first_person --resolution raycast --package-version 3.0.0
python -B kb/tool/mechanic_candidates.py open skeleton.ranged@0.3.0 --package-version 3.0.0
python -B kb/tool/mechanic_candidates.py trace gear.reload@0.1.0 --package-version 3.0.0
python -B kb/tool/mechanic_candidates.py trace recipe.timer_score_display@0.1.0 --package-version 3.0.0
```

- `guide` 显示章节与条件。原件直接依据见历史版说明。新增关联采用编辑复核的规则作为锚点，条件不成立时不能采用。
- `filter` 多条件同时满足才命中。新增 `--perspective`、`--scheduler`、`--context`、`--resolution`、`--projection`、`--save-scope`。具体值见 [v3 契约](../contracts/local-kb-mechanic-profile.v3.schema.json)。
- `open` 显示八维参数、宿主要求、依赖与冲突。新增预设只覆盖其所属骨架的单个参数，包括战术缩放、厂区网格尺寸与射击固定频率。参数需由目标工程验证。
- `trace` 仅查固定引用相邻的双向关系。例如从射击骨架追到换弹能力，再查换弹的支持样例。显示、反馈、配方都不能决定命中或伤害。没有接线示例会返回空列表。
- 下文保留 2.0.0 口径。旧包仅按明确版本重开，不会自动回退。

## 历史版 2.0.0

本目录供设计与工程人员在 Local 04 仓内离线对照。使用 [ADR-0049](../../docs/adr/ADR-0049-mechanic-revision.md) 的独立版本规则。正式查询、发布决定和 Local 02 的 H2 选型均未变动。表中参数由本仓拟定，尚未在目标游戏中验证。新骨架没有获得工程采用资格。

## 版本选择

显式指定版本读取 [2.0.0 清单](v2/manifest.json)，SHA-256 为 `f2675bc1cc146ae4739f0cc19c8d8ac120b021de9f3c725368b5856ea86ba92a`。新版九个骨架使用 0.2.0，原有两套骨架、三个预设和指南保留 0.1.0。新包中的原始五项以 [profiles.json](v2/profiles.json) 补充参数，九个修订条目由 details.profile 提供参数。未发布的草案不可作为 H2 选择。

[旧版 1.0.0](v1/manifest.json) 仅供历史重开。其正文未区分拒绝与成功，重开和复位也有歧义。复现时显式指定版本，禁止自动降级。

## 查询

在 Local 04 仓根使用 Python 3.11+，仅依赖标准库。将仓库复制到其他位置时保留工具、契约、候选包及对应版本的知识库。只含 M00 只读导出的目录不能运行本工具。

```powershell
python -B kb/tool/mechanic_candidates.py verify --package-version 2.0.0
python -B kb/tool/mechanic_candidates.py list --package-version 2.0.0
python -B kb/tool/mechanic_candidates.py open skeleton.third_person@0.1.0 --package-version 1.0.0
python -B kb/tool/mechanic_candidates.py guide rpg@0.1.0 --package-version 2.0.0
python -B kb/tool/mechanic_candidates.py open skeleton.third_person@0.2.0 --package-version 2.0.0
python -B kb/tool/mechanic_candidates.py open preset.card_focus@0.1.0 --package-version 2.0.0
python -B kb/tool/mechanic_candidates.py filter --dimension 2D --topology continuous --clock realtime --package-version 2.0.0
python -B kb/tool/mechanic_candidates.py filter --dimension 3D --clock turn --package-version 2.0.0
```

- `guide` 给出固定版本指南的关联章节、适用条件和限制。`open` 提供八维参数和冲突，从骨架可反查所有关联的指南。轻预设通过 dependencies 指向所属骨架。
- `filter` 只查骨架，支持 dimension、topology、perspective、clock、backend 和 camera，多个条件须同时满足。上面两条筛选分别得到四项和零项。零项不回退，结果顺序不代表选型优先级。
- 未知版本、清单摘要不匹配、源档缺失或关联断裂时停止并返回非零退出码。按 [清单](v2/manifest.json) 恢复同版后重试。记录结果时保留 manifest_sha256、snapshot_id、ref 与 version，不能只保留条目名称。
- `local_kb_admin.py validate` 发现候选目录时一并核验，但 entries 数仍表示原目录项数。单独运行 verify 检查候选包是否存在和完整。复验测试用 `python -B -m unittest discover -s kb/tool/tests -p "test_mechanic*.py" -v`。

## 八维字段

[结构契约](../contracts/local-kb-mechanic-profile.v2.schema.json)约束字段与取值，[语义校验](../tool/local_kb/mechanic_profile.py)核对跨字段关系。每个 profile 给出一组候选默认值。字串 `unknown` 表示此值有意义但尚未测定，`not_applicable` 表示该方案不用此量。数值 0 表示确定为零，例如俯视物理角色的重力。不得用空字符串、空对象、null 或推测值补缺。

| 维度 | 读取与使用 |
|---|---|
| space | dimension 区分 2D 与 3D。perspective 表示侧视、俯视、牌桌、界面或第三人称。topology 区分网格、连续空间和槽位。origin 记录坐标含义。2D 用 px，3D 用 m，cell_size 为单格边长。 |
| time | mode 为 turn、realtime 或 event。fixed_hz 为每秒仿真次数，步长为其倒数秒。pause 表示暂停影响，presentation 指明表现与仿真或音频的关系。 |
| input | owner 和 enabled_when 规定消费方与生效期。bindings 逐项列出动作 ID、轴或指针或按钮等类型，轴注明方向。离散四向与连续轴分开。 |
| motion_physics | backend 区分手动与 Godot 2D/3D，body 给出建议节点。gravity 为向下加速度大小，acceleration 为移动加速度，单位为世界单位每平方秒。max_speed 用世界单位每秒，grid_step 用格。另列地面判定、碰撞方式、层位与掩码。 |
| camera | mode 为固定、跟随或特写，bounds 指明限制来源，orientation 指明固定、面向、速度或环绕策略。zoom 为相对倍率，transition 记录换区行为。实际边界尺寸由场景提供。 |
| integration | owner 持有逻辑状态。actions 与输入一一对应，state 为具名类型，events 逐个给出参数签名，slots 标出资源类型及是否必需。按 order 接入，最后启用输入。observable 是对照结果。 |
| loop | entry、stages、decision、advance、reject、complete、restart 分开描述入口、阶段、反复决策、进度、拒绝、完成和重开。 |
| resources_rules | resource 引用 state 中的字段，另外记录记账时机、拒绝时的保持条件、复位和限制。 |

## 读取恢复和接入条件

- `loop.restart` 从关卡或场次的初始状态开始。`loop.respawn` 仅在失败后的重生点恢复人物或车辆。`resources_rules.reset` 是局部操作，例如落地刷新跳跃次数。三者的 effect 说明触发与结果，restore 列出需恢复或重算的字段，preserve 列出保持的字段。每项都覆盖全部状态且互斥。没有重生时 effect 为 not_applicable，restore 为空。
- 重生时平台保留 checkpoint，三维探索保留 checkpoints，竞速保留 laps 和 next_gate。重开时不保留这些进度。
- open 返回 scope、defaults、dependencies、host_dependencies、conflicts、coexistence、design_boundary 和 integration_order。dependencies 指其他固定条目。host_dependencies 指宿主应具备的条件。profile.integration.order 另给出含绑定事件在内的实际接入顺序。本批预设只覆盖镜头。
- 要核查原文，可在 guide 的结果中按 section 定位，按 anchor 查找原文。basis 表示关联依据的强弱，不能将候选参数当作原文结论。

## 骨架索引

| 候选骨架 | 版本 | 玩家反复决策 | 推进条件 |
|---|---|---|---|
| [卡牌战斗](../entries/mechanic-skeleton/skeleton.card_battle/0.1.0/body.md) | `skeleton.card_battle@0.1.0` | 选牌并确认目标 | 扣费一次并结算有效牌 |
| [格子探索](../entries/mechanic-skeleton/skeleton.grid_explore/0.1.0/body.md) | `skeleton.grid_explore@0.1.0` | 选择一个相邻格 | 合法移动推进一回合并揭示区域 |
| [连续空间瞄准与闪避](v2/entries/mechanic-skeleton/skeleton.aim_evade/0.2.0/body.md) | `skeleton.aim_evade@0.2.0` | 在瞄准攻击和躲开威胁之间选择 | 避开危险区后取得下一次攻击窗口 |
| [节拍窗口判定](v2/entries/mechanic-skeleton/skeleton.beat_window/0.2.0/body.md) | `skeleton.beat_window@0.2.0` | 判断何时按下对应轨道按键 | 按音频游标判定并推进下一音符 |
| [分支选择与条件解锁](v2/entries/mechanic-skeleton/skeleton.branch_choice/0.2.0/body.md) | `skeleton.branch_choice@0.2.0` | 从满足条件的选项中作出选择 | 写入选择标记并进入目标节点 |
| [赛道驾驶与计圈](v2/entries/mechanic-skeleton/skeleton.circuit_drive/0.2.0/body.md) | `skeleton.circuit_drive@0.2.0` | 选择入弯路线和制动点 | 按序通过全部检查门后过线计圈 |
| [网格放置与资源占用](v2/entries/mechanic-skeleton/skeleton.grid_place/0.2.0/body.md) | `skeleton.grid_place@0.2.0` | 决定建造的格子和时机 | 合法放置时同步扣费并登记占用 |
| [侧视平台跳跃](v2/entries/mechanic-skeleton/skeleton.platform_jump/0.2.0/body.md) | `skeleton.platform_jump@0.2.0` | 选择起跳时机和空中横移 | 跨越间隙并落到下一平台 |
| [周期产出与升级](v2/entries/mechanic-skeleton/skeleton.production/0.2.0/body.md) | `skeleton.production@0.2.0` | 比较保留余额与购买升级 | 每个新周期按已生效速率结算一次 |
| [第三人称三维探索](v2/entries/mechanic-skeleton/skeleton.third_person/0.2.0/body.md) | `skeleton.third_person@0.2.0` | 转动视角并决定前进与跳跃方向 | 穿越高度差并按顺序触发路标 |
| [俯视实时移动与避障](v2/entries/mechanic-skeleton/skeleton.topdown_move/0.2.0/body.md) | `skeleton.topdown_move@0.2.0` | 选择绕行方向和交互位置 | 穿过可行区域并触及目标点 |

## 指南与候选的对应关系

[40 条关联](v2/links.json)保留条件与限制。[核对依据](../contracts/mechanic-guide-basis.v2.json)固定每条对应的章节和原文片段。direct 表示原文直接提到该机制，conditional 表示只有项目满足条件才适用，inferred 表示设计推导，须有额外项目依据。原文直接支持不代表具体数值已经核验。

| 指南 | 原章节 | 骨架 | 依据 | 适用条件 | 范围限制 |
|---|---|---|---|---|---|
| [action-platformer](../../docs/game-type-guides/action-platformer.md) | Movement System | 侧视平台跳跃 | 直接支持 | 平台落点和起跳时机决定推进 | 不含战斗判定 |
| [action-platformer](../../docs/game-type-guides/action-platformer.md) | Movement System | 第三人称三维探索 | 条件适配 | 三维平台使用相机相对移动 | 不含平台机关 |
| [adventure](../../docs/game-type-guides/adventure.md) | Exploration Mechanics | 俯视实时移动与避障 | 条件适配 | 自由走访地点和靠近交互目标 | 不决定谜题答案 |
| [adventure](../../docs/game-type-guides/adventure.md) | Character Interaction | 分支选择与条件解锁 | 直接支持 | 交谈改变任务路径 | 不决定角色行为 |
| [card-game](../../docs/game-type-guides/card-game.md) | Turn Structure | 卡牌战斗 | 直接支持 | 按抽牌、出牌与回合结束的顺序推进 | 费用规则需另核 Mana/Resource System，牌库由项目提供 |
| [fighting](../../docs/game-type-guides/fighting.md) | Defensive Mechanics | 连续空间瞄准与闪避 | 条件适配 | 格斗动作需要闪避和恢复窗口时参考 | 仅借用时序，不沿用俯视瞄准或连招规则 |
| [horror](../../docs/game-type-guides/horror.md) | Fear Mechanics | 第三人称三维探索 | 设计推导 | 项目另有第三人称视角且玩家要观察逃离路线时参考 | 原文只列躲避与脆弱性，未指定镜头或移动方式 |
| [horror](../../docs/game-type-guides/horror.md) | Safe Zones and Respite | 俯视实时移动与避障 | 条件适配 | 俯视探索中到达安全区 | 不规定保护规则 |
| [idle-incremental](../../docs/game-type-guides/idle-incremental.md) | Automation Systems | 周期产出与升级 | 条件适配 | 自动按周期产出与升级 | 不含离线补算 |
| [metroidvania](../../docs/game-type-guides/metroidvania.md) | Ability-Gating System | 侧视平台跳跃 | 条件适配 | 跳跃穿越已开放路线 | 不授予新能力 |
| [metroidvania](../../docs/game-type-guides/metroidvania.md) | Interconnected World Map | 格子探索 | 条件适配 | 分区地图逐格揭示 | 仅限离散探索阶段 |
| [moba](../../docs/game-type-guides/moba.md) | Lane Structure and Map | 俯视实时移动与避障 | 条件适配 | 俯视分路手动走位及绕障 | 不含网络同步 |
| [moba](../../docs/game-type-guides/moba.md) | Hero/Champion Roster | 连续空间瞄准与闪避 | 条件适配 | 英雄技能需要指向瞄准与躲避 | 不规定技能数值 |
| [party-game](../../docs/game-type-guides/party-game.md) | Minigame Variety | 节拍窗口判定 | 设计推导 | 反应类小游戏另有音轨和按键时机判分时参考 | 原文未规定音乐节拍，不负责多人输入 |
| [party-game](../../docs/game-type-guides/party-game.md) | Minigame Variety | 赛道驾驶与计圈 | 条件适配 | 竞速小游戏过门计圈 | 不汇总派对积分 |
| [puzzle](../../docs/game-type-guides/puzzle.md) | Core Puzzle Mechanics | 网格放置与资源占用 | 条件适配 | 受限摆放改变占用来解题 | 不提供解题算法 |
| [puzzle](../../docs/game-type-guides/puzzle.md) | Core Puzzle Mechanics | 格子探索 | 设计推导 | 谜题明确要求逐格寻路时对照 | 原文未限定空间结构与胜利条件 |
| [racing](../../docs/game-type-guides/racing.md) | Race Mechanics | 赛道驾驶与计圈 | 直接支持 | 按序通过检查点和终点确认圈数 | 制动和轮胎参数另定 |
| [rhythm](../../docs/game-type-guides/rhythm.md) | Timing Windows | 节拍窗口判定 | 直接支持 | 按音频游标对照音符窗口 | 不标定硬件延迟 |
| [roguelike](../../docs/game-type-guides/roguelike.md) | Procedural Generation | 格子探索 | 设计推导 | 生成的关卡另外采用逐格揭示时参考探索循环 | 章节仅讨论关卡生成，未指定网格或回合，骨架不负责生成 |
| [roguelike](../../docs/game-type-guides/roguelike.md) | Item and Upgrade System | 卡牌战斗 | 设计推导 | 构筑方式明确为手牌与费用时才参考牌战 | 章节仅讨论物品与构筑多样性，未规定卡牌和费用 |
| [rpg](../../docs/game-type-guides/rpg.md) | World and Exploration | 第三人称三维探索 | 条件适配 | 立体世界选择探索路线 | 不定义属性与经验 |
| [rpg](../../docs/game-type-guides/rpg.md) | NPC and Dialogue | 分支选择与条件解锁 | 直接支持 | 用对话树分支推进节点 | 不推定对任务或角色属性的影响 |
| [rpg](../../docs/game-type-guides/rpg.md) | Combat System | 卡牌战斗 | 设计推导 | 回合战斗另外指定手牌与费用结算时参考 | 原文未规定卡牌系统，不适用于全部 RPG |
| [sandbox](../../docs/game-type-guides/sandbox.md) | Creation Tools | 网格放置与资源占用 | 直接支持 | 按格对齐放置构件 | 占用检查由候选建议，非自由摆放 |
| [sandbox](../../docs/game-type-guides/sandbox.md) | Tools and Editing | 第三人称三维探索 | 设计推导 | 场地预览另有第三人称步行模式时参考 | 原文只列测试和预览，未规定镜头或移动，不承担建造与保存 |
| [shooter](../../docs/game-type-guides/shooter.md) | Aiming and Combat Mechanics | 连续空间瞄准与闪避 | 条件适配 | 俯视射击用指针瞄准和双轴走位 | 不提供弹道 |
| [shooter](../../docs/game-type-guides/shooter.md) | Arena and Level Design | 第三人称三维探索 | 条件适配 | 第三人称场地需要跨越高度差 | 不覆盖第一人称相机 |
| [simulation](../../docs/game-type-guides/simulation.md) | Economic and Resource Loops | 周期产出与升级 | 条件适配 | 周期结算资源并购买升级 | 不含完整市场模型 |
| [simulation](../../docs/game-type-guides/simulation.md) | Building and Construction | 网格放置与资源占用 | 直接支持 | 使用吸附网格布局建筑 | 预算由项目确定，不计算物流 |
| [sports](../../docs/game-type-guides/sports.md) | Physics and Realism | 俯视实时移动与避障 | 条件适配 | 项目为俯视并直接控制单个运动员走位时参考 | 原文未限定视角，不含球体物理或裁判 |
| [strategy](../../docs/game-type-guides/strategy.md) | Resource Systems | 周期产出与升级 | 直接支持 | 自动获得资源并投入升级 | 限独立周期结算，间隔由项目决定 |
| [strategy](../../docs/game-type-guides/strategy.md) | Map and Terrain | 格子探索 | 条件适配 | 战略地图按行动点逐格推进 | 不处理多人回合顺序 |
| [survival](../../docs/game-type-guides/survival.md) | Base Building | 网格放置与资源占用 | 条件适配 | 建造营地时统一扣费与占地 | 不设计配方 |
| [survival](../../docs/game-type-guides/survival.md) | World Structure | 第三人称三维探索 | 条件适配 | 立体环境中选择路线到达营地 | 不含饥饿与耐力衰减 |
| [text-based](../../docs/game-type-guides/text-based.md) | Input System | 分支选择与条件解锁 | 直接支持 | 以离散选项推进文本 | 不含自由文本解析 |
| [tower-defense](../../docs/game-type-guides/tower-defense.md) | Path and Placement Strategy | 网格放置与资源占用 | 直接支持 | 按网格限制选择可放置塔位 | 成本由项目提供，不含寻路与攻击 |
| [tower-defense](../../docs/game-type-guides/tower-defense.md) | Economy and Resources | 周期产出与升级 | 条件适配 | 仅在存在独立定时收入时复用 | 击杀奖励另行结算 |
| [turn-based-tactics](../../docs/game-type-guides/turn-based-tactics.md) | Grid System and Movement | 格子探索 | 条件适配 | 网格内按行动点移动占位 | 不确定攻击与先后手 |
| [visual-novel](../../docs/game-type-guides/visual-novel.md) | Choice Impact System | 分支选择与条件解锁 | 直接支持 | 选择标记切换对话节点与路径 | 不管理立绘与存档 |
