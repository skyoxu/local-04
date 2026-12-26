# 地下城探索 · Dungeon Crawler

权衡深入下一层还是带资源撤退。找到出口并携带战利品离开。补给耗尽时进入撤离压力。

**适用边界**　固定地图也可探索地下城。

### Core decision

先验证入口通向出口。项目决定房间连接。

### State transition

探索消耗补给。项目决定每步代价。

### Boundary and recovery

撤离后转移战利品。项目决定保留范围。

本仓设计建议，供候选对照。类型映射参照 [Steamworks 标签表](https://partner.steamgames.com/doc/store/tags?l=schinese)，具体玩法与数值由项目核实。
