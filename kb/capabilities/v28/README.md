# Capability v2.8 组合检索候选

本版供 Local 01 显式选择。沿用 `local-capability.request.v2`、`reader25.py` 与 `contrast.py`。定义版本为 `2026.12.7`。不改任何消费者的默认值。保留 H1 零引用，不启用 H2。使用既有中英文数据字段，无新增数据源、模型或本地化依赖。

## 离线复验

在 Local 04 根目录使用 Python 3.12。先信任仓内版本，再按 [清单](../../releases/manifest.json) 验证回执和 ZIP。不得从待验包反取信任锚。

| 模式 | 快照 | receipt.json 的 SHA-256 | L1 / L2 / L3 |
|---|---|---|---|
| [author](../../releases/v2.8/author/) | `kbc-61ebbd970a3003a5c647c424` | `c3c50c3da83cf4660fcc93f657935389c1a6c698182a308fc7a855828d46f2ab` | 244 / 10662 / 172 |
| [evaluation](../../releases/v2.8/evaluation/) | `kbc-ca6677f11fca80ad4f8f96e7` | `c954372beedbbc2816ce77173db1eda73bff1eb018aabaecfe4d12265efb0e00` | 241 / 10534 / 19 |

```powershell
python -B kb/releases/verify.py all both
python -B kb/capabilities/v28/build28.py
python -B kb/capabilities/v28/check28.py kb/releases/v2.8
python -B -m unittest discover -s kb/tool/tests -t kb/tool -v
```

运行时只提供本次核准模式的归档和回执。切换时一起替换目录、回执、快照、定义版本与过滤摘要。按完整包身份隔离缓存。回退用 [v2.7](../v27/README.md) 原有整组标识。评测包不能回退到创作包。版本、模式、视图、反例或来源不符时停止对应读取。

构建仅从仓内固定 v2.7 同模式双包读原件，目录在 `artifacts/kb/capability-v2.8-<构建输入摘要>`。维护台账 `ledger.json` 和 `review.json` 随构建产生，均由回执绑定。旧材料审核记录仍表示原版本的结论。新证据用独立 L3 引用，未批量关闭父章节。新增定义与片段指纹固定在两份 `*-anchors.json`，更换证据需要重新独立核稿，单改发布摘要不能过关。维护台账、评测脚本、正反判据不随 ZIP 分发。

## 三批变更

1. 从 223 个 OGM 定义的 `relationships` 数组读取 534 条声明。532 条可解析边保留方向、原件、JSON 指针、类型、强度与理由。76 条 requires 只作参考，106 条软冲突按 related 查询，4 条硬冲突按 conflicts 查询。159 条内部 supports 为 synergies，避免误作 L2 对 L1 的证明。只提供一跳邻接和原边反查。节拍时钟反向的 related_mechanics 不当作 requires。对话与选项各有独立的 requires。外部成就接口及未入库的减弱动态设置只记入台账。错误目标、自环、重复边、未知类型和坏原件拒绝构建。
2. 创作包增加 11 个 L2 组合定义、31 个 L3 明细和 11 个构造反例，原 L1、原件和旧节点指纹保持不变。评测包先独立构建，仅增加来自 OGM 的 resale 及其 3 个明细、1 个反例。其余十组及其匹配规则、别名和反例均不进入四源包。指南、评分稿与补充盲测材料不作规则原件。
3. D 档 L2 的行为查询要求不重叠的动作、条件和效果信号。缺证、否定、换对象和跨请求不能补齐组合。明确同一对象的相邻续述可在一条请求中查询。输出 `related`、`candidate_only` 和信号行号。强度描述候选相关性。项目结论须另核对 `review_notes`、`detail` 和反例。

## 11 个固定检查点

标识格式为 `definition.c:<键>@0.1.0`。用 open 查看主引文和支撑原件，用 relations 获取 detail，再按 L3 引用重开。独立对照或补充线索只附在各自的 L3。反例均为人工构造，沿用 v2.6 的 `different` 或 `insufficient`，不伪作来源引文。见[创作原文表](author-facts.psv)、[共同原文表](common-facts.psv)、[固定正反例](regression.psv)。

| 检查点与键 | 主要依据和可复用结论 | 仍由项目决定或待补证 |
|---|---|---|
| 01A window | beat_bistro 114–121、162–178，先处理输入，再让未命中目标过期 | 提前扣罚与补采退款 |
| 01B refocus | beat_bistro 249–253、half_beat_bell 75、235–238，冻结及恢复隔离 | 倒数与松键的先后 |
| 04A documents | cold_case_archive 217–221，区别缺字段和冲突 | 退回、拒绝、例外裁决表 |
| 04B question | cold_case_archive 292–305，有证据门槛与按对象消耗的额度 | 门槛是否为标记矛盾、费用与时限 |
| 05 resale | shop 69–72、86、92，按基准折算和一次入账 | 比例、取整与升级计价 |
| 06 displacement | gateline_2d 127–133、557、563，区分碰撞、固定目标格和预测刷新 | 拉取距离、来源死亡和锁向范围 |
| 08 reset_scope | backwalker_camp 296–298、seamline 495–497，分开重置和长期记录 | 字段列表与成功例外 |
| 09A conditional | last_announcement 912–913、923–926，选择可见且结果受先前状态影响 | 具体顺序和许可条件 |
| 09B history | harukaze_student_council_casebook 869、u003_acting_human_again 317–321，已读与当前进度分离 | **部分**，未证明按节点撤销下游资格 |
| 10A buffer | anomaly_factory 186、293–299、313–316，先进先出及出口阻塞 | 容量、节拍、满载策略 |
| 10B merge | anomaly_factory 357–359、313–316，单步单出口，示例策略为轮流 | **部分**，未证明先到优先、行列决胜或下游先结算 |

## 消费限制

原句、提取引文和短关键词三种输入分别计分。九稿回放仍排除 07。完整目标行能找到全部 11 个相关候选，拆开的引文只能找回 06 和 09B。消费者可按同一修订、同一事实来源行额外查询原句，保留碎片查询作对照。严禁按项目整篇拼接或跨请求沿用状态。规则命中不代表自动采纳、签认或项目策略等价。

本轮未更改 Local 01 的选择逻辑。固定用例已经参与开发，不能作为新来源盲测。历史对照仍保留原来的四项漏查、一项强度偏差、一项续述漏接和一项误报。
