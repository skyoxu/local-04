# 整稿检索 1.5.1 的精度复验

[使用说明](../../kb/mechanics/precision.md) · [ADR-0060](../../docs/adr/ADR-0060-mechanic-precision.md) · [回放程序](precision_replay.py) · [读取器与评分锁](precision-reader.json) · [来源与原件摘要](precision-sources.json) · [上轮对照](document.md)

**上轮误判已修复。新来源的命中率与 1.5.0 持平。** 上轮 12 份中，主机制前三由 8 份升至 10 份，首位由 4 份升至 6 份。本轮 12 份新来源中，两版的主机制前三均为 9 份，首位均为 7 份。技术任务的正文中若用代码名称表达规则，过滤后会丢失部分有效信号。建议自然语言 GDD 使用新版进行人工复核，技术任务保留旧版对照。

## P2 复验与排序

- 两行最小反例中只有标题、行内字段 `delay_rounds` 和路径 `docs/SKILL_DATA_MODEL.md`。1.5.0 将字段、路径中的两个片段拼成回合战斗证据。1.5.1 在开头检索前和整稿扫描前使用等长屏蔽文本。原例和放在万字尾部的同例，规则和展开视图均无误召回。另有 Markdown 链接、中文字段和文件路径、中英真实操作、否定与硬约束对照。
- qiao-ai-game1 在两种视图中都从 `topdown_move / turn_combat / melee` 恢复为 `topdown_move / tactics / melee`。战棋来自移动、回合、格子共现。技能明细中的局部动作不再挤掉已获正文支持的主项。
- scrap-breaker 的 `logistics` 从前三之外回到首位。装卸、对象与去向或结算共同支撑物流，驾驶按键的重复不能单独取得同等权重。两份稿在开发时均已知，计入回归。
- 20 个既有负例的三种视图均未返回主机制或指南。A2Z 首位主机制、主机制和拓扑共同命中、八维结构完整各 100/100。辅助 50/50，其中直接列入 39、控制权待确认 5、阶段待确认 6。24 项冲突和兼容探针均符合预期。结构、候选命中及角色校验均不能代替实际接线签认。

## 同稿逐组比较

单元格先列前三，括号内列首位。分母只含该维度有预标目标的输入。同维度有多个可接受目标时任一命中即可。最后一列按相同正文摘要逐项比较展开视图。GDI 两种标签共享输入，GLB 开头与全文来自同组任务，七稿的两个维度各有一份无标签。各组不得合并计算总命中率。

| 输入与总数 | 指标 | 1.5.0 展开 | 1.5.1 规则 | 1.5.1 展开 | 新旧展开前三变化 |
|---|---|---:|---:|---:|---|
| 新来源整稿 12 | 主机制 | 9/12（7/12） | 9/12（7/12） | 9/12（7/12） | 无变化 |
| 新来源整稿 12 | 指南 | 12/12（8/12） | 12/12（8/12） | 12/12（8/12） | 无变化 |
| 已揭晓十二稿 12 | 主机制 | 8/12（4/12） | 10/12（6/12） | 10/12（6/12） | 新增 2，丢失 0 |
| 已揭晓十二稿 12 | 指南 | 9/12（7/12） | 9/12（7/12） | 9/12（7/12） | 无变化 |
| 已揭晓七稿 7 | 主机制 | 6/6（6/6） | 6/6（6/6） | 6/6（6/6） | 无变化 |
| 已揭晓七稿 7 | 指南 | 5/6（4/6） | 5/6（4/6） | 5/6（4/6） | 无变化 |
| A2Z 100 | 主机制 | 100/100（100/100） | 100/100（100/100） | 100/100（100/100） | 无变化 |
| A2Z 100 | 指南 | 100/100（98/100） | 100/100（98/100） | 100/100（98/100） | 无变化 |
| GLB 全文 51 | 主机制 | 25/37（17/37） | 22/37（16/37） | 22/37（15/37） | 新增 0，丢失 3 |
| GLB 全文 51 | 指南 | 29/41（21/41） | 27/41（21/41） | 28/41（21/41） | 新增 0，丢失 1 |
| GLB 开头 51 | 主机制 | 20/37（17/37） | 20/37（17/37） | 20/37（17/37） | 无变化 |
| GLB 开头 51 | 指南 | 31/41（21/41） | 28/41（20/41） | 31/41（21/41） | 无变化 |
| GLB 单项 21 | 主机制 | 6/9（5/9） | 4/9（4/9） | 4/9（4/9） | 新增 0，丢失 2 |
| GLB 单项 21 | 指南 | 7/8（4/8） | 7/8（5/8） | 7/8（5/8） | 无变化 |
| GDI 152 | 主机制 | 16/40（14/40） | 14/40（12/40） | 16/40（14/40） | 无变化 |
| GDI 152 | 指南 | 70/141（49/141） | 36/141（28/141） | 70/141（49/141） | 无变化 |
| GDI 有据子集 152 | 主机制 | 14/19（12/19） | 13/19（11/19） | 14/19（12/19） | 无变化 |
| GDI 有据子集 152 | 指南 | 52/79（36/79） | 35/79（27/79） | 52/79（36/79） | 无变化 |
| OGM 223 | 主机制 | 20/37（20/37） | 19/37（19/37） | 20/37（20/37） | 无变化 |
| OGM 223 | 指南 | 62/219（56/219） | 56/219（53/219） | 62/219（56/219） | 无变化 |
| 自编短稿 16 | 主机制 | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） | 无变化 |
| 自编短稿 16 | 指南 | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） | 无变化 |

### 技术任务的召回损失

GLB 全文的主机制前三少 3 份，指南少 1 份。GLB 单项的主机制前三少 2 份。用旧版读取器只替换输入中的技术片段再运行，这 5 份的主机制列表均与 1.5.1 一致。下表按任务名列出实测差异。既有语料与许可见 [GLB 全文](semantic.md)和[单项任务](review.md)。

| 任务 | 丢失候选 | 原命中的关键证据 |
|---|---|---|
| combo_crew_slots | orders | 指令表字段与单位标识 |
| combo_jump_reach_graph | platform_jump | 行内跳跃输入与地面判定条件 |
| repo_damage_control | orders | 工位指令表中的单位标识 |
| atom_dodge_hold | aim_evade | 正文瞄准描述搭配行内闪避输入 |
| atom_plan_orchestrator | survival_cycle | 采集动作标识搭配饥饿状态 |

当前规则能去除误匹配，也会忽略上表中用代码清楚表达的操作。下一次修订可优先验证有自然语言动作和结果共同佐证的片段。单独出现的字段名、目录名和文件名仍应排除。

## 全新来源盲测

新稿来自 GitHub 的 12 个独立仓库，各 1 份，英文 8 份、中文 4 份。全文按 UTF-8 解码、去 BOM、统一换行，长度 5,795 至 46,847 字符。保留标题、技术说明、表格和草案内容。下表链接固定到所读提交。许可按该修订中的仓库文件与说明记录。仅保存来源、摘要和判断到 Git，原文和预标依据留在维护机。

通过公开元数据、许可和格式预筛，排除旧五源与前两轮项目，检查规范化相等、包含关系、长文本片段重叠及批内重复。不能排除所有近义改写或间接借鉴。读取器和评分逻辑先冻结，再由开发会话按整稿预标并封存标签，最后用隔离进程同时对照新旧版本。读取器只接收投影和正文。未按命中率移除样本。此次属于模型预标注，尚无独立人工双人复标。样本量小，类型分布也不代表 Steam 整体。

| 项目与版本 | 许可标识 | 预标主机制 | 1.5.0 → 1.5.1 | 1.5.1 主机制，按顺序 | 预标类型 | 1.5.1 类型，按顺序 |
|---|---|---|---|---|---|---|
| [Everett406/stock-idle-game](https://github.com/Everett406/stock-idle-game/blob/98119648cc0f6230e9349bfe96c5455b9d78f805/docs/GDD.md) | MIT | `market`、`production` | 首位 → 首位 | `market`、`geometry` | `idle-incremental`、`simulation` | `simulation`、`management`、`idle-incremental` |
| [fecolinhares/super-kart-3djs](https://github.com/fecolinhares/super-kart-3djs/blob/d94f63da26b6a01ecbfc1e301e5d754ea64649c2/docs/GDD.md) | MIT | `vehicle`、`circuit_drive` | 首位 → 首位 | `vehicle` | `racing` | `racing` |
| [Forgewalker-Studios/ProjectRecall](https://github.com/Forgewalker-Studios/ProjectRecall/blob/6570b621c601a13cf5a2f85721a093991b14961c/Docs/GDD.md) | MIT | `constraints` | 首位 → 首位 | `constraints`、`deduction`、`branch_choice` | `puzzle`、`adventure` | `puzzle`、`visual-novel` |
| [frankbaltgreen24/drive-fast](https://github.com/frankbaltgreen24/drive-fast/blob/15187d60e5f7dd0b2f9e4fa00b9033cbd30e7e17/GDD.md) | MIT | `vehicle` | 前三 → 前三 | `pursuit`、`vehicle` | `racing` | `stealth`、`first-person-shooter`、`racing` |
| [guazyk550/mycelia-game](https://github.com/guazyk550/mycelia-game/blob/9d62fc24c0fa53310929e9579afaaef4125055c7/docs/GDD.md) | MIT | `logistics`、`production` | 首位 → 首位 | `production`、`run_build`、`logistics` | `idle-incremental`、`strategy` | `roguelike`、`strategy`、`idle-incremental` |
| [hebaja/tank_it](https://github.com/hebaja/tank_it/blob/a2fe2b6276f550dc7ad6f319d7db70998f7b26a1/docs/GDD.md) | MIT | `projectile`、`aim_evade` | 首位 → 首位 | `projectile` | `shooter` | `management`、`racing`、`shooter` |
| [HoleInWater/MimicFacility](https://github.com/HoleInWater/MimicFacility/blob/7fa8af214f53461fa1579ed97852ce65e38cda9d/GDD.md) | MIT | `deduction` | 未中 → 未中 | `branch_choice` | `horror` | `horror`、`rpg`、`adventure` |
| [liuxinNumberOne/DesktopRanch](https://github.com/liuxinNumberOne/DesktopRanch/blob/1eb79329ecc225b5dfeec328e3f91b58e6c248c6/GDD.md) | MIT | `production`、`autonomy` | 未中 → 未中 | 空 | `idle-incremental`、`farming` | `rhythm`、`idle-incremental`、`adventure` |
| [louisval1/OpenTower](https://github.com/louisval1/OpenTower/blob/1af6c57848a170a75cdf335c5417c3892e32c041/design/GDD.md) | MIT | `grid_place` | 前三 → 前三 | `branch_choice`、`schedule`、`grid_place` | `management`、`simulation` | `management`、`simulation`、`city-builder` |
| [suleimansultanov/NinthTrace](https://github.com/suleimansultanov/NinthTrace/blob/82ef33963cf6aa58aa25198a46adbd70dd45a0d2/GDD.md) | MIT | `third_person`、`pursuit` | 未中 → 未中 | `platform_jump`、`survival_cycle`、`beat_window` | `survival`、`adventure` | `adventure`、`puzzle`、`stealth` |
| [xarlord/number-tap](https://github.com/xarlord/number-tap/blob/4e9d7384bfc9966b0564f9d11f828ce6b1ff8f55/docs/GDD.md) | MIT | `response` | 首位 → 首位 | `response`、`constraints`、`beat_window` | `skill-arcade`、`puzzle` | `puzzle`、`skill-arcade`、`match-3` |
| [yif387525-afk/PixelSideRL](https://github.com/yif387525-afk/PixelSideRL/blob/90c554fa0ec4861535cb17bd0006080b599c931c/Docs/GDD.md) | APACHE-2.0 | `ranged`、`run_build` | 首位 → 首位 | `run_build`、`platform_jump` | `shooter`、`roguelike` | `roguelike`、`shooter`、`action-platformer` |

- 两版在新稿上均有 9 份主机制和指南同时进前三。主机制返回条数从 25 减为 24，指南均为 33。PixelSideRL 的射击候选依赖武器数据资产名与装填字段，过滤后消失。另一预标目标 `run_build` 升至首位，所以命中指标未变。若单看命中率会漏掉这个变化。
- 三份主机制未命中均计入分母。MimicFacility 的身份验证与有限误判没有匹配推理，The Ninth Trace 的三维探索与躲避追捕未进入前三，DesktopRanch 的喂养与周期产出未获得可用主项。此处的可接受目标仍有人工复标空间。
- 新稿展开后 9 份为 review、2 份为 partial、1 份为 unresolved。两份保留联机控制权前置缺口，其中 Drive Fast 把联网写在未来计划内，现有保护仍会拦截，使用时须由宿主核对范围。命中与可直接使用应分别看待。
- 上轮与本轮两个 12 稿复标包均已核对全部正文、目录、表单及预标原文依据。人工表单仍为空。标注者只能接收相应 human01 下的 packet 和 blind-annotation.md，不应接触这份报告、来源表和预标结果。未对外发送材料。今后使用这些已揭晓样本做开发时只能报告回归成绩。

## 本机复验

十个既有程序均重跑，覆盖 replay、adapt、pairing_replay、transfer、semantic_replay、gdi_audit、design_holdout、new_briefs、hybrid_replay 与 review_replay。1.4.0、1.4.1 及 1.5.0 两组历史结果与既有摘要相符。以下从仓库根执行，需要本机已封存的输入及前次输出，选择未被占用的新输出路径。普通检索不依赖本节文件。

```powershell
$runner = 'assessments/mechanic-coverage/precision_replay.py'
$seven = 'artifacts/kb/independent-gdd/run01'
$twelve = 'artifacts/kb/document15/eligible01'
$new = 'artifacts/kb/precision151/pilot01'
$dir = 'logs/kb/precision151'
$seal = '7ed7cb15468d3949163109f3171487fdffde49ae1ffd81ec5de2a5510e81692f'
python -B $runner history --seven $seven --twelve $twelve --archives artifacts/kb/gdd-v1/raw --baseline "$dir/history150.json" --previous "$dir/twelve150.json" --output "$dir/recheck-history.json"
python -B $runner fresh --seven $seven --twelve $twelve --batch $new --seal $seal --output "$dir/recheck-fresh.json"
python -B -m unittest discover -s kb/tool/tests -t kb/tool -v
python -B assessments/mechanic-coverage/test_blind_gdd.py -v
```

人工复标使用 [blind_gdd.py](blind_gdd.py) 的 seal 命令核对两份独立且已达成一致的表单。新稿人工目录为 `artifacts/kb/precision151/human01`。将上方 fresh 命令的批次、封存摘要和输出路径换成对应值。旧 12 稿人工目录为 `artifacts/kb/document15/human01`，使用上轮的[复标流程](document.md)。现有模型预标结果不可覆盖。

| 证据 | 文件 | SHA-256 |
|---|---|---|
| 来源清单 | precision-sources.json | `b5b59df537c23530357a34ba897c56424668c0a0d057d5604c336009f01f0632` |
| 标注批次 | manifest.json | `dadd428fd585cc3a460378d094c18cf80dabdf139b550966778780f759f3656f` |
| 模型预标注 | sealed.json | `7ed7cb15468d3949163109f3171487fdffde49ae1ffd81ec5de2a5510e81692f` |
| 检索与评分锁 | precision-reader.json | `eaedc3902c840fbd3de33964b3b101d7cec3640921097496178fd1f1492b4147` |
| 1.5.0 历史复跑 | history150.json | `58f860302544cf63ab1f4d7670eef71b4996ded7fd015e450a12842ecb437799` |
| 1.5.0 十二稿复跑 | twelve150.json | `4319b88dba8f24b3a2b2f8b97066f8bb29b44e997afd3dbccce2fce1e75fff92` |
| 1.5.1 历史复跑 | history.json | `e2d3df56191e749d0bf946d6656328a6a828e269ee95dc6b10c509b53b0a9e33` |
| 新来源首次揭晓 | fresh.json | `44e31dd890c3af6a982f69ef515a48f42d902e17c4a9036253f08a9fb421e10b` |
