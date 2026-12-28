# Capability v2.7 中文检索候选

适用 ADR-0043、ADR-0044、ADR-0045。供 Local 01 显式选择，保留 v2.6 历史路径。定义目录仍为 `2026.12.6`。本版保持定义、原件、关系、反例内容与模式隔离不变。检索代码摘要属于视图指纹，因而重新计算两种模式的快照与反例索引绑定。

## 接入

入口仍是 `reader25.py`，沿用 v2 请求及原有执行白名单。先校验受信任的 [固定摘要](receipts.json) 及 [发布清单](../../releases/manifest.json)，再校验回执、ZIP、检索代码、视图、模式、过滤摘要及快照。工作台只能使用 author。模式之间不能回退。

| 参数 | 工作台候选 |
|---|---|
| PACK | `kb/releases/v2.7/author/` |
| RECEIPT | `7b8d96dc52e7b0d1ae85a57fd2fc59aa92a2057493e2f5969f14f104aea1307e` |
| SNAPSHOT | `kbc-3e5f886f7542491738f2f3a4` |
| VERSION | `2026.12.6` |
| ENTRY | `reader25.py` |
| ZIP SHA-256 | `4e30ac2c13c62d55424c7ebf7aaae0211e13e1d1d0fc2edeb7ddb61c85a3fa87` |

按完整包身份选取版本。回退时同时恢复 v2.6 的目录、回执、快照和版本，不混用跨版缓存。固定回执中两种模式的 `retrieval` 都给出实际算法构建摘要。

## 检索边界

* 短中文译词需要句内语境，重点区分辅助功能与普通修饰、开镜瞄准与选敌、战斗状态与一般结算。移速不能单独作为持续伤害的周期证据。
* 仅在 D 档 L2 自然语句中补充行为候选。单条原文内匹配动作、对象、限定或结果，记录行号与原文信号。没有跨请求、跨行拼接。保留显式查询、作品查询、版本及来源过滤。已有同一条目的明确证据优先。
* 只给相关候选。关联项可能带有多个上层能力，不能把全部关联都算成原文已陈述的机制。归因到具体能力时仍要核对引文。缺乏同一选择的奖励性质与单选约束时，保留未知。
* 仅在 Local 04 运行检索。工作台自身的已发布回执选择、原稿状态和权限由 Local 01 验证。入口拒绝不得记成原生零命中。

## 离线复建及核验

在仓库根使用 Python 3.11 或更高版本运行。

```powershell
python -B kb/capabilities/v27/build27.py
python -B kb/capabilities/v27/check27.py
python -B kb/capabilities/v27/check27.py kb/releases/v2.7
python -B kb/releases/verify.py v2.7 both
python -B -m unittest discover -s kb/tool/tests -t kb/tool
```

构建只依赖已校验的 v2.6 发布包和仓库内维护代码。暂存目录以规则内容摘要区分。构建将新逻辑并入原白名单中的 ranking.py，拒绝与固定摘要不同的输出。维护程序不能替换已发布包。

历史配对校验复用 v2.3 至 v2.6 查询及独立反例，逐项比较两版应答，原有未通过的语义样例另列。新增 25 组正反例通过两套真实 ZIP 执行。评测题、项目引文和验收回执均不进入发布包。
