# 整稿推导 1.1.0

[版本清单](adaptation/manifest.json) · [ADR-0054](../../docs/adr/ADR-0054-mechanic-adaptation.md) · [同稿复验](../../assessments/mechanic-coverage/adaptation.md) · [上一版规则与组合格式](inference.md)

在仓库根目录使用 Python 3.11+。[当前默认版本为 1.3.0](semantic.md)。1.1.0 叠加 7 套主循环候选、6 套辅助候选，合计 77 套机制、46 份指南。13 份变体另列。所有结果供人工核实，H2 继续关闭。主目录与 v4 查询不变。

```powershell
python -B kb/tool/mechanic_infer.py --edition 1.1.0 list
python -B kb/tool/mechanic_infer.py --edition 1.1.0 infer C:\design\draft.md
python -B kb/tool/mechanic_infer.py --edition 1.1.0 open variant.recall.grid@0.1.0
python -B kb/tool/mechanic_infer.py --edition 1.1.0 check kb/mechanics/examples/excavation.json
python -B kb/tool/mechanic_infer.py --edition 1.0.0 list
```

## 读取候选

- 先核实 `loops` 和 `related` 中的文本证据。规则在概述和核心循环中检索主项。辅助项可以由正文补充。命中关联不会强制加入组合。
- 在正文开头 4,500 个字符内规范空白、去掉星号、折叠大小写，取前 3,000 字符识别条件。`variant_evidence` 偏移量以这段文本为准。只匹配一种条件时读取 `selected_variants` 与 `conditions`，依据 `references` 复查原件与专用槽。未发现条件时保留基础候选。
- 例如“网格记忆”可返回格位复现。“按网格或自由位置复现的记忆游戏”需要人工选择。出现 `ambiguous` 时该项没有确定引用，相关草稿保留基础示例以便检查，装卸与结算顺序为空。适用条件由调用方核实，正则无法可靠区分所有场景、否定范围或多章节玩法。
- `check` 的 members 使用完整引用，phases 与 bindings 使用基础短名。同一所有者不得同时列出基础版与变体。显式引用代表调用方的选择，检查端口和已知冲突，资源内容与事件时序仍需宿主验证。输入同名时，先判断实际所有权，再由调用方决定是否分阶段或重绑。
- 区域规则与自主决策可以独用。两者并用时，`policy_route` 建议宿主在下次决策前将 `zoning_resolved.revision` 转交 `policy_revision`，拒绝过期版本，保留待适配状态。所有组合只允许人工复核，不能据此自动签认。

## 新增机制

| 固定引用 | 角色 | 机制 | 可观测结果 |
| --- | --- | --- | --- |
| `skeleton.autonomy@0.6.0` | 循环 | 自主实体需求与决策 | 未满足条件时可拒绝命令，竞争同一席位时仅一人成功 |
| `skeleton.collect@0.6.0` | 辅助 | 拾取与收集登记 | 相同对象重复触发只计一次 |
| `skeleton.companion@0.6.0` | 循环 | 伙伴指令与协作 | 两个伙伴争用一个工位时仅首个请求成功 |
| `skeleton.excavation@0.6.0` | 循环 | 分层采集与精细作业 | 过度用力会永久丢失本次作业的完整度 |
| `skeleton.gravity@0.6.0` | 辅助 | 重力积分与终端速度 | 落地后保留切向运动且不穿透支撑面 |
| `skeleton.light_shadow@0.6.0` | 辅助 | 光照投影与临时支撑 | 关闭光源时只撤销本次投影 |
| `skeleton.paint@0.6.0` | 辅助 | 涂覆与区域覆盖 | 同一片区域改色后旧色面积同步扣减 |
| `skeleton.proximity_attack@0.6.0` | 循环 | 感知范围与自动攻击 | 目标离开范围时取消前摇，返回后不会重复命中 |
| `skeleton.stunt@0.6.0` | 辅助 | 特技动作与落地评分 | 同一次落地反复通知不会重复计分 |
| `skeleton.take_away@0.6.0` | 循环 | 有限资源轮取与胜负反转 | 同一末步在末取胜与末取负配置下产生相反结果 |
| `skeleton.tame@0.6.0` | 循环 | 习性观察与驯服 | 更换目标不会继承其他个体的信任值 |
| `skeleton.triage@0.6.0` | 辅助 | 限时任务与优先调度 | 切换到新任务不能重置旧任务期限 |
| `skeleton.zoning@0.6.0` | 循环 | 区域划分与规则施加 | 重叠地块按优先级稳定解释，平级互斥规则拒绝提交 |

## 条件变体

| 固定引用 | 适用条件 | 额外必需槽 | 冲突与限制 |
| --- | --- | --- | --- |
| `variant.deduction.graph@0.1.0` | 按有向图传播观测信号，探测后缩小假设集 | `evidence_graph` | 禁止把屏幕距离当作图连通 |
| `variant.deduction.grid@0.1.0` | 按格点邻域核对证据 | `evidence_cells` | 不按节点边跳过中间格 |
| `variant.disguise.field@0.1.0` | 连续空间按视线与区域边界核验身份 | `access_zones` | 界面预览不得重复触发目击 |
| `variant.disguise.graph@0.1.0` | 按节点通行权限在区域间切换 | `district_graph` | 禁止同时按物理穿越扣除凭证 |
| `variant.equipment.tools@0.1.0` | 同一工具槽更换作业工具并复核材质 | `tool_grades` | 工具装备不结算开采损耗 |
| `variant.equipment.upgrade@0.1.0` | 固定装备位只升级等级，不交换物品实例 | `upgrade_costs` | 不可重复扣除装备和升级费用 |
| `variant.recall.field@0.1.0` | 在画布内按坐标容差复现 | `position_tolerance` | 容差判定不能叠加格位纠偏 |
| `variant.recall.grid@0.1.0` | 先显示格位，遮蔽后按行列复现 | `recall_cells` | 不接受像素近似代替格位 |
| `variant.survival_cycle.field@0.1.0` | 连续场地中按区域检测庇护 | `camp_regions` | 不能同时按节点扣除旅费 |
| `variant.survival_cycle.graph@0.1.0` | 节点图中的营地迁移按边结算 | `camp_graph` | 同一路程不能叠加逐帧扣费 |
| `variant.survival_cycle.side@0.1.0` | 横向连续地形，宿主提供昼夜安全区 | `shelter_zones` | 禁止按离散格重复结算庇护 |
| `variant.waves.field@0.1.0` | 敌人按世界坐标逼近目标，宿主提供落点与射程 | `spawn_regions` | 禁用同波离散占格扣费 |
| `variant.waves.graph@0.1.0` | 敌人沿固定节点边推进，分支由图控制 | `wave_graph` | 禁止双重寻路和重复漏怪结算 |
