# 机制与组合对照 · 4.0.0

[命令与接入限制](README.md) · [前版对照](guide-expansion.md)。全部为候选建议。下表由固定的机制引用和章节关联整理，检索以清单内记录为准。

## 16 套组合

宿主统一调度阶段。必选项按依赖顺序列出，可选项可省略。排斥关系仅适用于本例。

| 引用及主题 | 必选项 | 可选项 | 适用条件 | 排斥项及原因 |
|---|---|---|---|---|
| `arena_run@0.1.0` 俯视弹道生存局 | 随机关卡与局内构筑、俯视实时移动与避障、弹体飞行与碰撞 | 角色属性与成长 | 节点选择后进入俯视战场，清场后才返回选路 | 远程射击与换弹。同一发弹不能同时交给射线和弹体判定 |
| `card_run@0.1.0` 选路卡牌战斗 | 随机关卡与局内构筑、卡牌战斗 | 角色属性与成长 | 按节点装载卡牌遭遇，清场后回到路线 | 回合战斗与先后手。战斗回合只由卡牌流程推进 |
| `court_match@0.1.0` 球场分节赛 | 比赛阶段与判分、球体运动与传接 | 任务目标与条件推进 | 裁判独占计分与比赛钟，球体只报告接触 | 竞赛排名与超车。淘汰计分不采用赛道排序 |
| `crate_rooms@0.1.0` 推箱解谜室 | 推箱与目标占格、任务目标与条件推进 | 分支选择与条件解锁 | 人箱移动和撤销共享唯一历史，判胜由目标格决定 | 消除与连锁。固定箱位不允许下落重填 |
| `draft_auto@0.1.0` 部署自走棋 | 自动战斗与目标选择、网格放置与资源占用 | 市场交易与价格 | 备战时编辑阵容，锁定后按稳定顺序自动结算 | 单位选择与实时指令。锁阵后不接受即时改令 |
| `duel@0.1.0` 近战连段对决 | 实时近战与受击、攻击连段与取消 | 角色属性与成长 | 近战扣体力并结算命中，连段只检查只读余量及取消窗口 | 远程射击与换弹。同一出招不再按射线结算 |
| `empire@0.1.0` 领地科技发展 | 格子探索、科技研究与解锁 | 任务目标与条件推进 | 探索只提供区域证据，研究独占科技进度 | 单位选择与实时指令。该地图只接受离散回合指令 |
| `gem_route@0.1.0` 关卡三消 | 消除与连锁、任务目标与条件推进 | 分支选择与条件解锁 | 整次消除稳定后才判定目标 | 推箱与目标占格。同一盘面不可混用推箱占格规则 |
| `merchant@0.1.0` 经营与科技 | 市场交易与价格、科技研究与解锁 | 任务目标与条件推进 | 先完成市场对账，再进入研究面板 | 周期产出与升级。该商店不按周期凭空增加余额 |
| `siege@0.1.0` 波次塔防与升级 | 波次寻路与塔防、科技研究与解锁 | 任务目标与条件推进 | 塔位和费用由防守循环拥有，波间才开放研究 | 网格放置与资源占用。同一塔位不可两次占格或扣费 |
| `stealth_route@0.1.0` 潜行任务 | 感知潜行与追逐、任务目标与条件推进 | 分支选择与条件解锁 | 追踪和躲藏共用一套移动权，目标另行检查 | 俯视实时移动与避障。同角色移动轴不得被二次消费 |
| `story_party@0.1.0` 小队剧情战斗 | 回合战斗与先后手、任务目标与条件推进 | 角色属性与成长 | 行动队列清空后才允许结算任务 | 单位选择与实时指令。战斗期间拒绝实时换令 |
| `street_race@0.1.0` 街道超车赛 | 车辆操控与动力、竞赛排名与超车 | 角色属性与成长 | 车辆只负责运动，过门由宿主采样，排名独立 | 赛道驾驶与计圈。同车不得重复积分或响应油门 |
| `supply_chain@0.1.0` 工厂配送 | 生产链与供需物流、日程与生产任务 | 市场交易与价格 | 到货入库后按生产日历派工 | 周期产出与升级。工单完成前禁止同批被动结算 |
| `time_trial@0.1.0` 赛道计时挑战 | 赛道驾驶与计圈、竞赛排名与超车 | 任务目标与条件推进 | 仅完整通过有序检查点的圈可入榜 | 车辆操控与动力。计圈骨架已拥有车辆运动与制动 |
| `workshop@0.1.0` 工坊日程与交易 | 日程与生产任务、市场交易与价格 | 科技研究与解锁 | 按工位推进任务，产物经独立收货单入市 | 周期产出与升级。相同工位不可按独立周期重复产出 |

## 39 套机制骨架

| 固定引用 | 名称 | 角色 | 决策 | 相关能力 |
|---|---|---|---|---|
| `skeleton.aim_evade@0.2.0` | 连续空间瞄准与闪避 | 循环 | 在瞄准攻击和躲开威胁之间选择 | Independent aiming、Evasive movement |
| `skeleton.auto@0.4.0` | 自动战斗与目标选择 | 循环 | 确定站位与目标偏好后锁定阵容 | Utility scoring、Target selection |
| `skeleton.ball@0.4.0` | 球体运动与传接 | 循环 | 选择传球方向、力度和接球点 | Ball motion、External force |
| `skeleton.beat_window@0.2.0` | 节拍窗口判定 | 循环 | 判断何时按下对应轨道按键 | Beat matching、Note lane |
| `skeleton.branch_choice@0.2.0` | 分支选择与条件解锁 | 循环 | 从满足条件的选项中作出选择 | Dialogue selection、Narrative branching |
| `skeleton.card_battle@0.1.0` | 卡牌战斗 | 循环 | 选牌并确认目标 | 打出卡牌推进战斗、Hand management |
| `skeleton.cascade@0.4.0` | 消除与连锁 | 循环 | 交换相邻格以触发消除 | Match three swap、Score multiplier chain |
| `skeleton.circuit_drive@0.2.0` | 赛道驾驶与计圈 | 循环 | 选择入弯路线和制动点 | Vehicle braking、Vehicle acceleration |
| `skeleton.combo@0.4.0` | 攻击连段与取消 | 辅助 | 在命中确认窗口接续招式或取消 | Combo chaining |
| `skeleton.constraints@0.3.0` | 谜题状态与约束判定 | 循环 | 选择合法变换或撤销一步 | Pattern arrangement |
| `skeleton.craft@0.3.0` | 采集与制作 | 辅助 | 选材料与配方并确认批量 | Resource gathering、Recipe crafting |
| `skeleton.deck_cycle@0.3.0` | 牌库构筑与效果队列 | 辅助 | 挑选出牌顺序并控制抽弃循环 | Hand management、Action scheduling |
| `skeleton.equipment@0.3.0` | 背包与装备槽 | 辅助 | 选择穿戴、替换或使用物品 | Inventory limit、Equipment modifiers |
| `skeleton.grid_explore@0.1.0` | 格子探索 | 循环 | 选择一个相邻格 | Grid movement、进入新格后揭示地图 |
| `skeleton.grid_place@0.2.0` | 网格放置与资源占用 | 循环 | 决定建造的格子和时机 | Structure placement、Scarce resource allocation |
| `skeleton.growth@0.3.0` | 角色属性与成长 | 辅助 | 选择本级的属性投入 | Level up、Persistent upgrade |
| `skeleton.logistics@0.3.0` | 生产链与供需物流 | 循环 | 分配原料与运力满足下游订单 | Supply logistics |
| `skeleton.market@0.4.0` | 市场交易与价格 | 循环 | 比较报价与库存后买卖 | Dynamic pricing、Trading |
| `skeleton.match@0.4.0` | 比赛阶段与判分 | 循环 | 按赛制选择开球、复核或恢复 | Team objective |
| `skeleton.melee@0.3.0` | 实时近战与受击 | 循环 | 权衡近身攻击与闪避 | Melee attack、Hit registration |
| `skeleton.needs@0.3.0` | 生存需求与环境损耗 | 辅助 | 选择补给或暂避恶劣环境 | Needs simulation、Thermal exposure |
| `skeleton.orders@0.3.0` | 单位选择与实时指令 | 循环 | 框选可控编队并指定目标格 | Group command |
| `skeleton.platform_jump@0.2.0` | 侧视平台跳跃 | 循环 | 选择起跳时机和空中横移 | Jump landing、Gravity |
| `skeleton.production@0.2.0` | 周期产出与升级 | 循环 | 比较保留余额与购买升级 | Recurring income、Persistent upgrade |
| `skeleton.projectile@0.4.0` | 弹体飞行与碰撞 | 循环 | 预判移动路径选择发射点和方向 | Projectile motion、Ranged attack |
| `skeleton.pursuit@0.3.0` | 感知潜行与追逐 | 循环 | 在视线遮挡和发声诱导之间取舍 | Detectability、Target pursuit、Last known position search |
| `skeleton.push@0.4.0` | 推箱与目标占格 | 循环 | 在走位、推箱与撤销间选择 | Pattern arrangement、Pressure plate |
| `skeleton.quest@0.3.0` | 任务目标与条件推进 | 辅助 | 选择已解锁的目标并提交完成证据 | Quest tracking、Conditional unlock |
| `skeleton.ranged@0.3.0` | 远程射击与换弹 | 循环 | 选择开火或利用掩体换弹 | Ranged attack、Reload |
| `skeleton.ranking@0.4.0` | 竞赛排名与超车 | 辅助 | 查看有效差距并选择超车时机 | Personal best |
| `skeleton.research@0.4.0` | 科技研究与解锁 | 辅助 | 选择前置已满足且负担得起的科技 | Conditional unlock、Persistent upgrade |
| `skeleton.run_build@0.3.0` | 随机关卡与局内构筑 | 循环 | 从当前可达节点挑选风险和奖励 | Seeded generation、Upgrade choice、Map routing |
| `skeleton.schedule@0.4.0` | 日程与生产任务 | 循环 | 选择工位、顺序与开工时间 | Day night schedule、Production queue |
| `skeleton.tactics@0.3.0` | 网格战术与行动点 | 循环 | 比较掩体移动与射程攻击 | Grid movement、Tactics turn |
| `skeleton.third_person@0.2.0` | 第三人称三维探索 | 循环 | 转动视角并决定前进与跳跃方向 | Jump landing、Gravity |
| `skeleton.topdown_move@0.2.0` | 俯视实时移动与避障 | 循环 | 选择绕行方向和交互位置 | Character movement |
| `skeleton.turn_combat@0.3.0` | 回合战斗与先后手 | 循环 | 按行动顺序选择技能与目标 | Action scheduling、Target selection |
| `skeleton.vehicle@0.4.0` | 车辆操控与动力 | 循环 | 权衡入弯制动与出弯加速 | Vehicle braking、Vehicle acceleration、Drifting |
| `skeleton.waves@0.3.0` | 波次寻路与塔防 | 循环 | 安排塔位和索敌优先级 | Wave generation、Structure placement |

## 44 份指南与 114 条关联

| 固定引用 | 名称 | 对照项 |
|---|---|---|
| `action-platformer@0.1.0` | 动作平台 | 侧视平台跳跃、第三人称三维探索、实时近战与受击 |
| `action-rpg@0.2.0` | 动作角色扮演 | 实时近战与受击、角色属性与成长 |
| `adventure@0.1.0` | 冒险 | 俯视实时移动与避障、分支选择与条件解锁、谜题状态与约束判定、背包与装备槽 |
| `auto-battler@0.2.0` | 自走棋 | 网格放置与资源占用、自动战斗与目标选择 |
| `base-building@0.2.0` | 基地建设 | 网格放置与资源占用 |
| `board-game@0.2.0` | 桌游 | 网格战术与行动点 |
| `bullet-hell@0.2.0` | 弹幕射击 | 连续空间瞄准与闪避、弹体飞行与碰撞 |
| `card-game@0.1.0` | 卡牌游戏 | 卡牌战斗、牌库构筑与效果队列 |
| `city-builder@0.2.0` | 城市建造 | 网格放置与资源占用、生产链与供需物流 |
| `dungeon-crawler@0.2.0` | 地下城探索 | 格子探索、生存需求与环境损耗 |
| `experimental@0.2.0` | 试验性玩法 | 谜题状态与约束判定 |
| `factory@0.2.0` | 工厂自动化 | 生产链与供需物流、采集与制作、日程与生产任务 |
| `farming@0.2.0` | 农场模拟 | 周期产出与升级、采集与制作、日程与生产任务 |
| `fighting@0.1.0` | 格斗 | 连续空间瞄准与闪避、实时近战与受击、攻击连段与取消 |
| `first-person-shooter@0.2.0` | 第一人称射击 | 远程射击与换弹 |
| `grand-strategy@0.2.0` | 大策略与4X | 格子探索、周期产出与升级 |
| `horror@0.1.0` | 恐怖 | 第三人称三维探索、俯视实时移动与避障、感知潜行与追逐 |
| `idle-incremental@0.1.0` | 放置增量 | 周期产出与升级、角色属性与成长 |
| `life-sim@0.2.0` | 生活模拟 | 生存需求与环境损耗、分支选择与条件解锁 |
| `management@0.2.0` | 经营管理 | 周期产出与升级、市场交易与价格 |
| `match-3@0.2.0` | 三消 | 谜题状态与约束判定、消除与连锁 |
| `metroidvania@0.1.0` | 银河恶魔城 | 侧视平台跳跃、格子探索、实时近战与受击 |
| `moba@0.1.0` | 多人在线战术竞技 | 俯视实时移动与避障、连续空间瞄准与闪避、背包与装备槽 |
| `party-game@0.1.0` | 派对游戏 | 节拍窗口判定、赛道驾驶与计圈、回合战斗与先后手 |
| `party-rpg@0.2.0` | 团队角色扮演 | 回合战斗与先后手、角色属性与成长 |
| `puzzle@0.1.0` | 解谜 | 网格放置与资源占用、格子探索、谜题状态与约束判定、推箱与目标占格 |
| `racing@0.1.0` | 竞速 | 赛道驾驶与计圈、车辆操控与动力、竞赛排名与超车 |
| `rhythm@0.1.0` | 节奏游戏 | 节拍窗口判定 |
| `roguelike@0.1.0` | 类 Rogue | 格子探索、卡牌战斗、随机关卡与局内构筑、背包与装备槽 |
| `rpg@0.1.0` | 角色扮演 | 第三人称三维探索、分支选择与条件解锁、卡牌战斗、角色属性与成长、背包与装备槽、任务目标与条件推进、回合战斗与先后手 |
| `rts@0.2.0` | 即时战略 | 单位选择与实时指令 |
| `sandbox@0.1.0` | 沙盒 | 网格放置与资源占用、第三人称三维探索、采集与制作 |
| `shooter@0.1.0` | 射击 | 连续空间瞄准与闪避、第三人称三维探索、远程射击与换弹、感知潜行与追逐、弹体飞行与碰撞 |
| `simulation@0.1.0` | 模拟 | 周期产出与升级、网格放置与资源占用、生产链与供需物流、单位选择与实时指令 |
| `soulslike@0.2.0` | 类魂 | 实时近战与受击 |
| `sports@0.1.0` | 体育 | 俯视实时移动与避障、回合战斗与先后手、球体运动与传接、比赛阶段与判分 |
| `stealth@0.2.0` | 潜行 | 感知潜行与追逐 |
| `strategy@0.1.0` | 策略 | 周期产出与升级、格子探索、单位选择与实时指令、网格战术与行动点、科技研究与解锁 |
| `survival@0.1.0` | 生存 | 网格放置与资源占用、第三人称三维探索、采集与制作、生存需求与环境损耗 |
| `survivor-arena@0.2.0` | 幸存者割草 | 随机关卡与局内构筑、俯视实时移动与避障 |
| `text-based@0.1.0` | 文字游戏 | 分支选择与条件解锁、任务目标与条件推进 |
| `tower-defense@0.1.0` | 塔防 | 网格放置与资源占用、周期产出与升级、波次寻路与塔防 |
| `turn-based-tactics@0.1.0` | 回合制战术 | 格子探索、网格战术与行动点 |
| `visual-novel@0.1.0` | 视觉小说 | 分支选择与条件解锁、任务目标与条件推进 |
