# v2.10 检索偏差修订与规则对照

本地候选，供显式离线评测。Local 01 正式图谱默认仍为 [v2.9 创作包](../../releases/v2.9/author/)。保持 v2 请求、reader25.py、目录版本 2026.12.7 和原有五个读取文件。新快照、回执和包摘要见[固定锚](receipts.json)，与[清单](../../releases/manifest.json)交叉校验。旧快照必须用原模式原包重开。

## 使用范围

- [创作](../../releases/v2.10/author/)保留原许可原件、节点、定义版本与边。查询只给候选。D 档 L2 对完整行为判断主体、重复频率、受影响对象和再次执行的动作。仅凭向心吸力保留弱参考。执行同一请求时禁止跨包拼接。
- [评测](../../releases/v2.10/evaluation/)沿用四源过滤。对照表只进创作包，不将九稿、评分、题号、验收脚本或答案放进包。
- 切回 v2.9 应同时切换可信锚与同模式包，保留历史引用。Local 01 查询旧行为可显式传 `--catalog v2.7 --no-source-lines`。无自动降级或改稿。

## 两种构造对照

[对照表](author.psv)在现有 `local-counterexamples.v1` 中追加四条 `origin=constructed` 示例。通过 v2.6 的 [Examples.lookup](../v26/contrast.py) 传入精确版本引用读取。摘要相符只证明绑定，设计仍须由作者判断。无反例返回 unknown，引用不在视图时返回 ref_missing。

| 引用 | 可追溯范围 | 仅用于比较的构造条件 |
|---|---|---|
| `definition.c:history@0.1.0` | Harukaze 第 869 行和 Acting Human Again 第 317–321 行支持已读与本轮进度分层 | 09B 从存留选择重新求可达许可，撤销失去全部支撑的后继，保留已读、无关路径和另有支撑的许可。自依赖不能凭空恢复许可。 |
| `definition.c:merge@0.1.0` | Anomaly Factory 第 357–359 行采用双输入轮换。单队列先入先出不证明跨入口先到 | 10B 限无环网络，先处理下游，出口有空位时按等待点到达时刻、来源行、列升序决定。同一拍每件至多前进一格。落选者保留时间，环路明确拒绝。 |

[小规模演算](models210.py)用于对照这些不同策略。既有定义仍标为部分证据。演算不提供运行时玩法模块，未启用 H2。

## 复验

在仓库根目录使用 Python 3.12。构建输出到按输入摘要命名的本地 artifacts 目录，不覆盖已发布内容。复验按模式从同版本父包重建，并读取独立可信锚。每个模式的历史查询、组合和短语分别统计。详见[验收记录](REVIEW.md)。

```powershell
python -B -X utf8 kb/capabilities/v210/build210.py
python -B -X utf8 kb/capabilities/v210/check210.py kb/releases/v2.10
python -B -X utf8 kb/releases/verify.py all both
python -B -X utf8 -m unittest discover -s kb/tool/tests -t kb/tool -v
```
