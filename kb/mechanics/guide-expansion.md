# 类型指南与机制对照

用 [查询命令](README.md) 查看每条关联的具体限制。表内的主类型采用 [Steamworks 主类型表](https://partner.steamgames.com/doc/store/tags?l=schinese)，映射和建议由本仓编写。多标签会重复计入主类型，相关类型和子类型只是检索示例。

## 设计指南

原 24 份沿用 0.1.0 来源，补充编辑说明。新增 20 份使用 0.2.0。本表只列有依据的可对照项，不要求同时采用。

| 固定引用 | 指南 | 主类型 | 玩家决定 | 关联骨架 |
|---|---|---|---|---|
| `action-platformer@0.1.0` | 动作平台 / Action Platformer | 动作 | 观察落点再起跳 | 侧视平台跳跃、第三人称三维探索、实时近战与受击 |
| `adventure@0.1.0` | 冒险 / Adventure | 冒险 | 调查场景并选择交谈对象 | 俯视实时移动与避障、分支选择与条件解锁、谜题状态与约束判定、背包与装备槽 |
| `card-game@0.1.0` | 卡牌游戏 / Card Game | 桌上游戏、策略 | 在手牌和费用约束下选择牌序 | 卡牌战斗、牌库构筑与效果队列 |
| `fighting@0.1.0` | 格斗 / Fighting | 动作 | 根据距离选择出招或防御 | 连续空间瞄准与闪避、实时近战与受击 |
| `horror@0.1.0` | 恐怖 / Horror | 冒险 | 根据威胁信号判断躲藏或冒险 | 第三人称三维探索、俯视实时移动与避障、感知潜行与追逐 |
| `idle-incremental@0.1.0` | 放置增量 / Idle/Incremental | 休闲、模拟 | 比较等待收益和当前升级成本 | 周期产出与升级、角色属性与成长 |
| `metroidvania@0.1.0` | 银河恶魔城 / Metroidvania | 动作、冒险 | 用新能力重访旧岔路 | 侧视平台跳跃、格子探索、实时近战与受击 |
| `moba@0.1.0` | 多人在线战术竞技 / MOBA | 策略、动作 | 在分路推进和争夺目标间轮转 | 俯视实时移动与避障、连续空间瞄准与闪避、背包与装备槽 |
| `party-game@0.1.0` | 派对游戏 / Party Game | 休闲 | 轮换短局挑战争取积分 | 节拍窗口判定、赛道驾驶与计圈、回合战斗与先后手 |
| `puzzle@0.1.0` | 解谜 / Puzzle | 解谜 | 在有限状态中选择合法操作 | 网格放置与资源占用、格子探索、谜题状态与约束判定 |
| `racing@0.1.0` | 竞速 / Racing | 竞速 | 权衡路线制动与超车时机 | 赛道驾驶与计圈 |
| `rhythm@0.1.0` | 节奏游戏 / Rhythm | 动作、休闲 | 按音轨游标把握输入时间 | 节拍窗口判定 |
| `roguelike@0.1.0` | 类 Rogue / Roguelike | 动作、角色扮演 | 每局在随机奖励与路线间构筑 | 格子探索、卡牌战斗、随机关卡与局内构筑、背包与装备槽 |
| `rpg@0.1.0` | 角色扮演 / RPG | 角色扮演 | 通过成长与任务选择塑造角色 | 第三人称三维探索、分支选择与条件解锁、卡牌战斗、角色属性与成长、背包与装备槽、任务目标与条件推进、回合战斗与先后手 |
| `sandbox@0.1.0` | 沙盒 / Sandbox | 模拟 | 自由组合工具与构件 | 网格放置与资源占用、第三人称三维探索、采集与制作 |
| `shooter@0.1.0` | 射击 / Shooter | 动作 | 选择射击时机与目标 | 连续空间瞄准与闪避、第三人称三维探索、远程射击与换弹、感知潜行与追逐 |
| `simulation@0.1.0` | 模拟 / Simulation | 模拟 | 调配资源观察系统反馈 | 周期产出与升级、网格放置与资源占用、生产链与供需物流、单位选择与实时指令 |
| `sports@0.1.0` | 体育 / Sports | 体育 | 在规则约束下争夺得分机会 | 俯视实时移动与避障、回合战斗与先后手 |
| `strategy@0.1.0` | 策略 / Strategy | 策略 | 权衡经济扩张与单位调度 | 周期产出与升级、格子探索、单位选择与实时指令、网格战术与行动点 |
| `survival@0.1.0` | 生存 / Survival | 冒险、模拟 | 在搜集与维持需求间取舍 | 网格放置与资源占用、第三人称三维探索、采集与制作、生存需求与环境损耗 |
| `text-based@0.1.0` | 文字游戏 / Text-Based | 冒险 | 输入指令或选项改变叙事状态 | 分支选择与条件解锁、任务目标与条件推进 |
| `tower-defense@0.1.0` | 塔防 / Tower Defense | 策略 | 配置防御点对付敌方波次 | 网格放置与资源占用、周期产出与升级、波次寻路与塔防 |
| `turn-based-tactics@0.1.0` | 回合制战术 / Turn-Based Tactics | 策略 | 在行动点内权衡移动与攻击 | 格子探索、网格战术与行动点 |
| `visual-novel@0.1.0` | 视觉小说 / Visual Novel | 冒险 | 选择对白改变路线条件 | 分支选择与条件解锁、任务目标与条件推进 |
| `action-rpg@0.2.0` | 动作角色扮演 / Action RPG | 动作、角色扮演 | 选择出招时机与成长路线 | 实时近战与受击、角色属性与成长 |
| `auto-battler@0.2.0` | 自走棋 / Auto Battler | 策略、桌上游戏 | 用有限金币招募并调整站位 | 网格放置与资源占用 |
| `base-building@0.2.0` | 基地建设 / Base Building | 模拟、策略 | 权衡防御布局与生产空间 | 网格放置与资源占用 |
| `board-game@0.2.0` | 桌游 / Board Game | 桌上游戏、策略 | 按回合选合法落点或移动棋子 | 网格战术与行动点 |
| `bullet-hell@0.2.0` | 弹幕射击 / Bullet Hell | 动作 | 读弹幕空隙并调整站位 | 连续空间瞄准与闪避 |
| `city-builder@0.2.0` | 城市建造 / City Builder | 模拟、策略 | 平衡分区、道路和公共服务 | 网格放置与资源占用、生产链与供需物流 |
| `dungeon-crawler@0.2.0` | 地下城探索 / Dungeon Crawler | 角色扮演、冒险 | 权衡深入下一层还是带资源撤退 | 格子探索、生存需求与环境损耗 |
| `experimental@0.2.0` | 试验性玩法 / Experimental | 试验性 | 尝试改变规则并观察系统响应 | 谜题状态与约束判定 |
| `factory@0.2.0` | 工厂自动化 / Factory Automation | 模拟、策略 | 分配运力并定位生产瓶颈 | 生产链与供需物流、采集与制作 |
| `farming@0.2.0` | 农场模拟 / Farming Sim | 模拟、休闲 | 按季节安排播种浇水与收获 | 周期产出与升级、采集与制作 |
| `first-person-shooter@0.2.0` | 第一人称射击 / First-Person Shooter | 动作 | 在瞄准、掩体和换弹间取舍 | 远程射击与换弹 |
| `grand-strategy@0.2.0` | 大策略与4X / 4X Strategy | 策略 | 在探索扩张开发与冲突之间分配预算 | 格子探索、周期产出与升级 |
| `life-sim@0.2.0` | 生活模拟 / Life Sim | 模拟、休闲 | 在有限时间安排工作休息社交 | 生存需求与环境损耗、分支选择与条件解锁 |
| `management@0.2.0` | 经营管理 / Management | 模拟、策略 | 权衡定价扩张和现金储备 | 周期产出与升级 |
| `match-3@0.2.0` | 三消 / Match 3 | 解谜、休闲 | 交换相邻元素形成消除组合 | 谜题状态与约束判定 |
| `party-rpg@0.2.0` | 团队角色扮演 / Party-Based RPG | 角色扮演、策略 | 配置队伍并按职责选择行动 | 回合战斗与先后手、角色属性与成长 |
| `rts@0.2.0` | 即时战略 / Real-Time Strategy | 策略 | 并行分配资源与单位指令 | 单位选择与实时指令 |
| `soulslike@0.2.0` | 类魂 / Souls-like | 动作、角色扮演 | 分配耐力用于进攻或回避 | 实时近战与受击 |
| `stealth@0.2.0` | 潜行 / Stealth | 动作、冒险 | 绕过视野或诱导守卫离开 | 感知潜行与追逐 |
| `survivor-arena@0.2.0` | 幸存者割草 / Survivor Arena | 动作、休闲 | 边移动边选择升级组合 | 随机关卡与局内构筑、俯视实时移动与避障 |

## 机制骨架

辅助项依附宿主。循环项也不具备 H2 资格。能力列是检索线索，不能当做依赖清单。

| 固定引用 | 骨架 | 角色 | 时间调度 | 相关能力 |
|---|---|---|---|---|
| `skeleton.aim_evade@0.2.0` | 连续空间瞄准与闪避 | 循环 | fixed | Independent aiming、Evasive movement |
| `skeleton.beat_window@0.2.0` | 节拍窗口判定 | 循环 | audio | Beat matching、Note lane |
| `skeleton.branch_choice@0.2.0` | 分支选择与条件解锁 | 循环 | event | Dialogue selection、Narrative branching |
| `skeleton.card_battle@0.1.0` | 卡牌战斗 | 循环 | round | 打出卡牌推进战斗、Hand management |
| `skeleton.circuit_drive@0.2.0` | 赛道驾驶与计圈 | 循环 | fixed | Vehicle braking、Vehicle acceleration |
| `skeleton.constraints@0.3.0` | 谜题状态与约束判定 | 循环 | event | Pattern arrangement |
| `skeleton.craft@0.3.0` | 采集与制作 | 辅助 | queue | Resource gathering、Recipe crafting |
| `skeleton.deck_cycle@0.3.0` | 牌库构筑与效果队列 | 辅助 | queue | Hand management、Action scheduling |
| `skeleton.equipment@0.3.0` | 背包与装备槽 | 辅助 | event | Inventory limit、Equipment modifiers |
| `skeleton.grid_explore@0.1.0` | 格子探索 | 循环 | round | Grid movement、进入新格后揭示地图 |
| `skeleton.grid_place@0.2.0` | 网格放置与资源占用 | 循环 | event | Structure placement、Scarce resource allocation |
| `skeleton.growth@0.3.0` | 角色属性与成长 | 辅助 | event | Level up、Persistent upgrade |
| `skeleton.logistics@0.3.0` | 生产链与供需物流 | 循环 | periodic | Supply logistics |
| `skeleton.melee@0.3.0` | 实时近战与受击 | 循环 | fixed | Melee attack、Hit registration |
| `skeleton.needs@0.3.0` | 生存需求与环境损耗 | 辅助 | periodic | Needs simulation、Thermal exposure |
| `skeleton.orders@0.3.0` | 单位选择与实时指令 | 循环 | fixed | Group command |
| `skeleton.platform_jump@0.2.0` | 侧视平台跳跃 | 循环 | fixed | Jump landing、Gravity |
| `skeleton.production@0.2.0` | 周期产出与升级 | 循环 | periodic | Recurring income、Persistent upgrade |
| `skeleton.pursuit@0.3.0` | 感知潜行与追逐 | 循环 | fixed | Detectability、Target pursuit、Last known position search |
| `skeleton.quest@0.3.0` | 任务目标与条件推进 | 辅助 | event | Quest tracking、Conditional unlock |
| `skeleton.ranged@0.3.0` | 远程射击与换弹 | 循环 | fixed | Ranged attack、Reload |
| `skeleton.run_build@0.3.0` | 随机关卡与局内构筑 | 循环 | round | Seeded generation、Upgrade choice、Map routing |
| `skeleton.tactics@0.3.0` | 网格战术与行动点 | 循环 | initiative | Grid movement、Tactics turn |
| `skeleton.third_person@0.2.0` | 第三人称三维探索 | 循环 | fixed | Jump landing、Gravity |
| `skeleton.topdown_move@0.2.0` | 俯视实时移动与避障 | 循环 | fixed | Character movement |
| `skeleton.turn_combat@0.3.0` | 回合战斗与先后手 | 循环 | initiative | Action scheduling、Target selection |
| `skeleton.waves@0.3.0` | 波次寻路与塔防 | 循环 | fixed | Wave generation、Structure placement |
