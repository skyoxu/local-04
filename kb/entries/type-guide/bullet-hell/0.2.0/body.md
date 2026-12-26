# 弹幕射击 · Bullet Hell

读弹幕空隙并调整站位。躲过攻击段后获得输出窗口。核心碰撞区接触弹体时损失生命。

**适用边界**　射击频率高不代表密集弹幕规避。

### Core decision

轨迹先预警再进入判定。项目决定图案周期。

### State transition

视觉轮廓和有效碰撞区分离。项目决定判定半径。

### Boundary and recovery

复活清理危险区。项目决定保护时长。

本仓设计建议，供候选对照。类型映射参照 [Steamworks 标签表](https://partner.steamgames.com/doc/store/tags?l=schinese)，具体玩法与数值由项目核实。
