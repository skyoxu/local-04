# 1.6.3 整稿检索的控制与结果证据

[版本清单](evidence/manifest.json) · [十条证据规则](evidence/rules.json) · [ADR-0065](../../docs/adr/ADR-0065-mechanic-evidence.md) · [逐稿对照](../../assessments/mechanic-coverage/evidence.md) · [上一版](scope.md)

本地候选命令使用 Python 3.11+ 标准库，在仓库根目录运行。输入是至多 2,000,000 字节的 UTF-8 文本或 Markdown，允许 BOM。跨仓只读入口仍是 `local-kb`。运行时不需网络、原稿评测集或日志文件。

```powershell
$reader = 'kb/tool/mechanic_evidence.py'
$gdd = 'kb/mechanics/examples/late-controls.md'
python -B $reader review $gdd
python -B $reader review $gdd --expand
python -B $reader infer $gdd
python -B $reader --edition 1.6.2 infer $gdd
python -B $reader list
python -B $reader check kb/mechanics/examples/platform-owner.json
```

`review` 默认使用规则视图。加 `--expand` 使用展开视图，与 `infer` 一致。`open` 读取返回结果中的固定引用。新入口默认使用 1.6.3，此前版本直接交由对应的旧入口执行。

## 复核顺序

1. 检查 [1.6.2 范围判断](scope.md) 中的 `document.scope`、`gaps` 和 `retrieval.questions`。当前网络或设备缺口保留，离线片段只支持候选复核。不得把 partial 当作可绑定的组合。H1 仍允许零引用，H2 继续关闭。
2. 查 `document.precision.supported`，根据机制名到 `document.roles.matches` 查看动作方、动作对象、控制或结果和原文位置。偏移量按去掉 BOM 后的原文字符计数，从 0 起算，保留 CRLF。证据区间右端不含。匹配到一条关系仍须经过模式、变体、排名等限制。
3. 查 `document.precision.rejected` 中的原因和原始词项。对于仅靠局次和敌人、配乐播放、位面隐喻、连击时机等线索生成的错误候选，移除对应引用并复算建议。按仍有效的主项与关联项重建固定引用。保留有独立支持的指南，例如“局次、对手”不足以认定回合战斗，附近的招式描述仍可支持格斗指南，可从 `document.precision.guide_support` 复核该证据。挂机标签有自动战斗证据且没有产出依据时，仍可作为类型线索，不能单凭它推导周期产出。已存在硬缺口而未进入精排的稿件可能没有 precision 段。
4. 查 `document.weighting` 中的初次调分与 `document.precision.retained` 中的复核分数。具体控制链在明细行被降权且没有未决约束时，允许恢复其证据原分。可选内容不享受此优先级。排序结果读取 `loops`，最终固定引用读取 `references` 和 `guide_refs`。过程记录和初始信号仅用于解释。
5. 如变体冲突导致候选暂缓，检查 `document.withheld` 和 `resolve_constraints`。精排后只要缺乏其他合格主项，即使没有变体冲突也保持未决状态，禁止组合和生命周期操作。

## 新增关系与边界

| 原文依据 | 关系 | 主机制 |
|---|---|---|
| 画出封闭区域并占领地盘，或画线连接端点 | draw_enclosure、connected_stroke | draw_path |
| 驾驶飞船或车辆并控制方向、速度或停靠，或同时具备操作者、载具、直接操控和驾驶视角 | ship_handling、direct_flight | vehicle |
| 角色自行移动和战斗，排除明确的手动走位和协助战斗 | automatic_actor | auto |
| 实体按饥饿、疲劳等状态寻找资源 | seek_need | autonomy |
| 按键攻击触发连招 | attack_chain | melee |
| 战斗按速度或先攻排序 | initiative_order | turn_combat |
| 同色阻挡和合并、消除的棋子规则 | piece_constraint | constraints |
| 播种、生长到可收获 | crop_cycle | production |

每条关系有四个不同位置的证据槽，近邻词项的距离由规则分别限定。代码、非玩法段、否定语境和不同模式继续沿用原有过滤。文档可能把操作和结果分散在非相邻段落，或只说明题材。此时仍可能漏检。新稿表现和未定项见[评测](../../assessments/mechanic-coverage/evidence.md)，引用前需要设计者确认。
