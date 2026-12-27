# 1.6.1 整稿检索中的动作、对象与控制方

[清单](roles/manifest.json) · [规则](roles/rules.json) · [联机表述](roles/network.json) · [ADR-0063](../../docs/adr/ADR-0063-mechanic-roles.md) · [评测与逐稿记录](../../assessments/mechanic-coverage/roles.md) · [1.6.0 说明](chains.md)

## 使用

从仓库根目录运行。Python 3.11+，使用标准库。输入为最多 2,000,000 字节的 UTF-8 文本或 Markdown，允许 BOM。原文证据偏移为去除 BOM 后从 0 开始的字符位置，保留原始换行，右边界不含。

```powershell
$reader = 'kb/tool/mechanic_actions.py'
$gdd = 'kb/mechanics/examples/late-controls.md'
python -B $reader review $gdd
python -B $reader review $gdd --expand
python -B $reader infer $gdd
python -B $reader --edition 1.6.0 infer $gdd
python -B $reader check kb/mechanics/examples/platform-owner.json
python -B $reader list
```

新命令默认 1.6.1。原命令 mechanic_retrieve.py 仍默认 1.6.0，其文件是上一版评测锁的一部分。新命令接受旧命令的全部十个固定版本。review 是规则视图，review --expand 和 infer 为混合视图。两者均检查动作关系。跨仓调用仍使用 local-kb。

## 先看谁在执行，再看检索依据

| 场景 | 需要同时核对的事实 |
|---|---|
| 卡牌 | 玩家操作手牌，触发牌效或按牌型结算 |
| 自动战斗 | 玩家选阵容或策略，系统自动执行战斗，或玩家观察结果再调配 |
| 单位指挥 | 单位被选中并接受移动、攻击等命令。按回合调度并结算战斗另行识别 |
| 资源分配 | 周期内选行动和扣费，或核心选择、资源变化与后续事件相连 |
| 路线 | 勘测或规划后，前往下一个目标或航点 |
| 分层采样 | 钻探、深度或地层、样品形成一组证据 |
| 空间操作 | 区分俯视角色行走、主动放置、连续空间闪避及场外计分 |

检查 `gaps`、`ambiguous`、`document.withheld` 与 `retrieval.questions`。存在硬缺口时先处理限制。即使检索仍有局部提示，也不可据此接线。然后核对 `loops`、`guides`、引用、建议和组合。

- `document.roles.matches` 记录通过动作对象检查的候选及控制方。player 表示玩家，system 表示系统，shared 表示玩家与系统分段执行。每组含链名、原文区间和各项证据。局部命中未必排入前三，最终顺序看 loops。
- `document.roles.masked` 记录被过滤的记分、地点或称号。原版技术语境等遮蔽记录仍在 presentation.masked。若目录指南已经说明了该项，covered_guides 可说明为何保留其他类型提示。
- `document.roles.review_only` 是待确认事实。compared_to 仅为对照对象。需结合已有的 `document.chains.review_only` 查看建设选址问题。未命中、存在提示或返回候选均不能直接更改项目状态。

明确要求多人在线、在线多人或多人联机时，检查 network_authority。新增表述会排除同一句中明确否定或暂缓的用法。既有“联机同步”和 Virtual Reality 等硬要求仍可能因远期设计或技术预留而触发，需回原稿确认当前范围。不要直接取消缺口或接入返回的局部候选。

## 五类边界的处理

| 待确认项 | 可以复用的部分 | 需要核实的差异 |
|---|---|---|
| confirm_fixed_site | 周期产出、采集与制作 | 只能在既定槽位升级，还是可自行选址并占用地块。仅有入库与升级时沿用 confirm_site_choice |
| confirm_concurrent_clock | 回合先攻和行动顺序 | 窗口是否重叠，动作是否跨窗口继续，谁维护连续时间与预约 |
| confirm_program_recipe | 约束求解、采集与制作 | 输入的是可执行程序还是直接选择配方，如何判断执行正确性 |
| confirm_dub_vote | 轮次及计分 | 谁分配角色、录制、播放和投票，是否需要同步与仲裁 |
| confirm_instant_exploration | 条件触发和事件结果 | 能量随时间恢复后，消耗与随机事件是否即时完成，是否存在可重复生产 |

这些问题只做澄清，不生成新骨架或变体。当前 H1 零引用合法，H2 保持关闭。
