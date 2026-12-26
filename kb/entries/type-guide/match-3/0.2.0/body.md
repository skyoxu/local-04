# 三消 · Match 3

交换相邻元素形成消除组合。连锁落定后按目标计分。无匹配的交换回滚且不扣步。

**适用边界**　一般格子占用不含连锁消除。

### Core decision

只接受合法交换。项目决定相邻方式。

### State transition

同批消除去重。项目决定连线门槛。

### Boundary and recovery

下落补齐后继续判定。项目决定无解洗牌规则。

本仓设计建议，供候选对照。类型映射参照 [Steamworks 标签表](https://partner.steamgames.com/doc/store/tags?l=schinese)，具体玩法与数值由项目核实。
