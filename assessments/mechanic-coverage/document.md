# 整稿检索 1.5.0 的评测与复验

[使用说明](../../kb/mechanics/document.md) · [ADR-0059](../../docs/adr/ADR-0059-mechanic-document.md) · [评测程序](document_replay.py) · [固定版本](document-reader.json) · [新来源清单](document-sources.json)

**建议保留人工选择。** 在 12 个新项目中，主机制前三由 7 份升到 8 份，首位由 5 份降到 4 份。类型指南前三仍为 9 份，首位仍为 7 份。主机制和指南同时进入各自前三的有 7 份，原先为 6 份。新版本更容易找到散落在正文里的操作，也会高估次要玩法。样本很小，无法据此认定新项目首选更准。

## 口径与同稿比较

每格为前三命中数 / 有标签数，括号内为首位。允许同维度多个可接受目标，任一命中即计一份。1.4.1 使用旧版 review --expand。1.5.0 的规则列对应 review，展开列对应 infer 或 review --expand。最后一列按同一正文逐份比较两版展开结果。表中各集不可相加。GDI 两行使用同一批输入和不同标签范围，GLB 开头和全文对应同一组任务。自编稿有两份无主项的控制例。各历史组的标签限制见[旧版对照](hybrid.md)与[留出说明](review.md)。

| 输入与总数 | 指标 | 1.4.1 展开 | 1.5.0 规则 | 1.5.0 展开 | 新旧展开前三变化 |
|---|---|---:|---:|---:|---|
| 新来源整稿 12 | 主机制 | 7/12（5/12） | 8/12（4/12） | 8/12（4/12） | 新增 3，丢失 2 |
| 新来源整稿 12 | 指南 | 9/12（7/12） | 9/12（7/12） | 9/12（7/12） | 无变化 |
| 已揭晓七稿 7 | 主机制 | 0/6（0/6） | 6/6（6/6） | 6/6（6/6） | 新增 6，丢失 0 |
| 已揭晓七稿 7 | 指南 | 5/6（4/6） | 5/6（4/6） | 5/6（4/6） | 无变化 |
| A2Z 100 | 主机制 | 100/100（100/100） | 100/100（100/100） | 100/100（100/100） | 无变化 |
| A2Z 100 | 指南 | 100/100（98/100） | 100/100（98/100） | 100/100（98/100） | 无变化 |
| GLB 全文 51 | 主机制 | 21/37（15/37） | 25/37（18/37） | 25/37（17/37） | 新增 4，丢失 0 |
| GLB 全文 51 | 指南 | 28/41（21/41） | 28/41（21/41） | 29/41（21/41） | 新增 1，丢失 0 |
| GLB 开头 51 | 主机制 | 20/37（16/37） | 20/37（17/37） | 20/37（17/37） | 无变化 |
| GLB 开头 51 | 指南 | 31/41（21/41） | 28/41（20/41） | 31/41（21/41） | 无变化 |
| GLB 单项 21 | 主机制 | 5/9（3/9） | 5/9（5/9） | 6/9（5/9） | 新增 1，丢失 0 |
| GLB 单项 21 | 指南 | 7/8（4/8） | 7/8（4/8） | 7/8（4/8） | 无变化 |
| GDI 152 | 主机制 | 14/40（12/40） | 14/40（12/40） | 16/40（14/40） | 新增 2，丢失 0 |
| GDI 152 | 指南 | 70/141（49/141） | 36/141（28/141） | 70/141（49/141） | 无变化 |
| GDI 有据子集 152 | 主机制 | 13/19（11/19） | 13/19（11/19） | 14/19（12/19） | 新增 1，丢失 0 |
| GDI 有据子集 152 | 指南 | 52/79（36/79） | 35/79（27/79） | 52/79（36/79） | 无变化 |
| OGM 223 | 主机制 | 19/37（18/37） | 19/37（19/37） | 20/37（20/37） | 新增 1，丢失 0 |
| OGM 223 | 指南 | 61/219（55/219） | 56/219（53/219） | 62/219（56/219） | 新增 1，丢失 0 |
| 自编短稿 16 | 主机制 | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） | 无变化 |
| 自编短稿 16 | 指南 | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） | 无变化 |

- [上轮七份整稿](blind.md)已揭晓，开发过程中使用过。主机制和类型各有一份缺乏对应标签，分母均为 6。主机制从 0 到 6 只能说明回归改善。七稿与本轮 12 份分别计分。
- A2Z 主机制与空间拓扑同时命中 100/100，八维结构完整 100/100，重点辅助命中 50/50。分类由直接列入 38、控制权待确认 6、阶段待确认 6 变为 39、5、6。分类看所有候选根的可用方案，不代表签认。24 个冲突与兼容对照均符合期望。八维未逐稿逐字段独立标注。
- GLB 全文主机制首位新增 5 份、丢失 3 份，前三新增 4 份且无丢失。20 个负例在三种视图均无主机制或指南返回。负例没有覆盖全部技术标识符。
- 新稿主机制建议总条数由 27 升至 33，指南均为 36。A2Z 主机制由 227 升至 279，指南由 257 升至 276。候选增多本身会提高命中机会，尚未测量人工复核时间。新稿两种视图的命中数相同，不能据此证明展开层有额外收益。

## 新来源初次揭晓

仅在本机读取公开设计文档。初筛采用不同仓库、中英文、至少 5,000 字符和 6 个标题。对初选 12 份逐仓复核时，2 份的文字或设计文档另有权利保留，3 份的授权范围不足以覆盖设计文本。首次预测前排除这 5 份并补入 5 份，未对排除稿评分。替换仅改变评测脚本的清单与批次摘要、对应清单和锁。核验检索代码、投影、评分逻辑未变。更新前后历史逐行结果一致。

最终 12 个仓库各 1 份，英文 8 份、中文 4 份，去 BOM 并统一换行后长 5,283 到 60,717 字符。链接指向所读修订，许可标识按该修订及其说明记录。部分是开发中草案，Vampire-Hunter-Roguelite 为项目归档设计稿。仅衡量该版文本，不代表当前游戏实现。只记录来源、摘要和本地判断，Git 中不收录这些原文。

取样避开历史五源和上轮七稿的项目。比对正文摘要、规范化全文、包含关系和长文本的 48 字符片段重合度。未检查所有翻译、改写或共同作者。输入进程只取得候选投影和正文，不传文件名、来源表或答案。隔离用于减少标签泄漏，不提供系统级沙箱。

**盲测范围。** 在预测前锁定检索器，由开发会话阅读正文、选取标签、记录依据并封存，之后一次揭晓新旧结果。标注者已知候选字典和实现。此次为模型预标注，未收到两人独立人工标注。下表已含答案，不能交给待复标人员。后续若据此改动算法，本组只可用作回归。

| 项目与版本 | 许可标识 | 预标主机制 | 1.4.1 → 1.5.0 | 1.5.0 主机制，按顺序 | 预标类型 | 1.5.0 类型，按顺序 |
|---|---|---|---|---|---|---|
| [1026869549/qiao-ai-game1](https://github.com/1026869549/qiao-ai-game1/blob/092bdbbe7d027657e6280242675da14a30ab1bb7/docs/GDD.md) | MIT | `grid_explore`、`tactics` | 前三 → 未中 | `topdown_move`、`turn_combat`、`melee` | `turn-based-tactics`、`rpg` | `rpg`、`turn-based-tactics`、`roguelike` |
| [9lordisgod/guan-dan-poker](https://github.com/9lordisgod/guan-dan-poker/blob/48dff73fdcec7d90bfdb8cb410c7aa2b7f59fb79/docs/GDD.md) | MIT | `card_battle` | 前三 → 前三 | `run_build`、`card_battle`、`market` | `card-game`、`roguelike` | `roguelike`、`horror`、`strategy` |
| [AIVoidLabs/StationZero](https://github.com/AIVoidLabs/StationZero/blob/124d1a40f9970d19693c2d28369523b961688d10/docs/GDD.md) | MIT | `pursuit`、`ranged` | 未中 → 前三 | `projectile`、`ranged`、`timing` | `survival`、`dungeon-crawler` | `skill-arcade`、`dungeon-crawler`、`survival` |
| [amzer24/white-signal](https://github.com/amzer24/white-signal/blob/1251855789d8e5a091a79518f1f5ed34ea38039f/docs/GDD.md) | MIT | `platform_jump` | 首位 → 首位 | `platform_jump`、`response`、`projectile` | `action-platformer` | `action-platformer`、`management`、`skill-arcade` |
| [Ember96/Heirs-of-the-Abyss](https://github.com/Ember96/Heirs-of-the-Abyss/blob/b178051ce796c6fe363614c714e2ff3ccf1dde49/docs/01-gdd.md) | MIT | `melee` | 未中 → 未中 | `projectile`、`aim_evade`、`run_build` | `soulslike`、`roguelike` | `horror`、`roguelike`、`soulslike` |
| [engoyP/scrap-breaker](https://github.com/engoyP/scrap-breaker/blob/01b91477e522a41810bb0540795ea4705b2622cc/GDD.md) | MIT | `logistics` | 首位 → 未中 | `vehicle`、`run_build`、`beat_window` | `idle-incremental` | `roguelike`、`rhythm`、`factory` |
| [erikm6872/animal-survival-bonanza](https://github.com/erikm6872/animal-survival-bonanza/blob/410db685c733492d3e3c47a5280e5d3b0013b8dc/docs/GDD.md) | MIT | `melee` | 未中 → 前三 | `platform_jump`、`melee` | `survival` | `survival`、`adventure`、`action-rpg` |
| [esat-vdrivakos/arrows-of-olympus](https://github.com/esat-vdrivakos/arrows-of-olympus/blob/61925ecc8fa818b6b939fbc1da2c611e44b92da6/GDD.md) | APACHE-2.0 | `proximity_attack`、`aim_evade` | 未中 → 前三 | `melee`、`projectile`、`proximity_attack` | `survivor-arena`、`shooter` | `simulation`、`sports`、`fighting` |
| [GenesisX8/project_alpha](https://github.com/GenesisX8/project_alpha/blob/9fc5ea6f5cfb107a71e924b32fbb0b6bcd08cb40/docs/design/gdd.md) | MIT | `turn_combat` | 首位 → 首位 | `turn_combat`、`card_battle` | `party-rpg`、`rpg` | `rpg`、`party-rpg`、`party-game` |
| [realhappycrafter/rougelike_game](https://github.com/realhappycrafter/rougelike_game/blob/8440c2178f6311910c31ef6598d16973272e724d/GDD.md) | MIT | `proximity_attack`、`run_build` | 首位 → 首位 | `run_build`、`waves`、`topdown_move` | `survivor-arena`、`roguelike` | `roguelike`、`rhythm`、`bullet-hell` |
| [tellous/BubblePopper](https://github.com/tellous/BubblePopper/blob/9374c94f77f363fe8ac71597b17c95a6b072f13e/GDD.md) | CC0-1.0 | `response` | 未中 → 未中 | `cascade`、`match` | `skill-arcade` | `match-3`、`sports`、`puzzle` |
| [wjt0321/Vampire-Hunter-Roguelite](https://github.com/wjt0321/Vampire-Hunter-Roguelite/blob/1243f0294f541b0d0db1884273b6b04a062d0a7d/docs/GDD.md) | MIT | `run_build`、`ranged` | 首位 → 首位 | `ranged`、`run_build`、`topdown_move` | `roguelike`、`shooter`、`survivor-arena` | `roguelike`、`shooter`、`survival` |

### 从漏检回看排序

- 新增命中来自 animal-survival-bonanza、arrows-of-olympus 和 StationZero，均落在第二或第三位。两版都漏掉的两份为 Heirs-of-the-Abyss 与 BubblePopper。前者优先返回了敌方射弹与躲避，后者按配色和消除召回。其主机制预标分别侧重近战与即时反应，适合独立复标。
- qiao-ai-game1 原有 `tactics` 被 `turn_combat` 挤出。重排的证据包含行内字段 `delay_rounds` 和文档文件名里的 `SKILL`。揭晓后只在内存把这两处技术标识符等长替换为无意义字符，`tactics` 回到第三位。该反例见下方复现，未改动原件和计分。
- scrap-breaker 原首位 `logistics` 被移出前三。驾驶操作在多行反复出现，车辆升至首位，工具描述中的节奏用语也进入前三。需要区分驱动资源回收的循环与其中的操作方式。这份稿还涉及预标范围，后续应对照人工判断。
- guan-dan-poker 命中预标主机制，仍保留 `network_authority` 缺口。组合、初始化、结算和销毁均为空。命中不代表可以直接接线。

## 维护机复验

从仓库根目录执行。需要原有本机归档、两批封存材料和未占用的输出路径。正常检索不读取这些路径。十个历史程序均已重跑，分别为 replay、adapt、pairing_replay、transfer、semantic_replay、gdi_audit、design_holdout、new_briefs、hybrid_replay 和 review_replay。后两项与锁定的历史结果逐字节一致。

```powershell
$run = 'assessments/mechanic-coverage/document_replay.py'
$old = 'artifacts/kb/independent-gdd/run01'
$dir = 'logs/kb/document15'
$batch = 'artifacts/kb/document15/eligible01'
$seal = '83649b29fb27b9ed199fe2cf68d16e0842ba3f3b74abcb2bb9b95f142dc7878e'
python -B $run history --archives artifacts/kb/gdd-v1/raw --seven $old --baseline "$dir/review_replay.json" --output "$dir/check-history.json"
python -B $run fresh --batch $batch --seal $seal --seven $old --output "$dir/check-fresh.json"
```

复现技术标识符误判时，向整稿入口传入仅含下述两行的 Markdown。1.4.1 展开与 1.5.0 都会返回 `turn_combat`。1.5.0 会将字段和文件名片段列入动作证据。改为普通无关字段及文件名后，两版均无主项。

```markdown
## Core Gameplay
See `delay_rounds` and docs/SKILL_DATA_MODEL.md.
```

独立复标材料在维护机 `artifacts/kb/document15/human01`。只分发其中的 `packet` 和 `blind-annotation.md`。两位标注者须未看过本报告或其他答案。按[标注协议](blind.md)先用 blind_gdd.py seal 封存两份一致表单，再把上方 fresh 命令的批次目录、标签摘要和输出路径换成人工批次的对应值。勿覆盖首轮记录。

| 证据 | 文件 | SHA-256 |
|---|---|---|
| 来源清单 | document-sources.json | `58e9f945855d2e020873f06bc687dabeab1293e6015e95d6fcb79c5785e82431` |
| 标注批次 | manifest.json | `e8007be66b82b3b4a6b59a20a6127880dee8243188c38aef8485d74db1cdcc44` |
| 模型预标注 | sealed.json | `83649b29fb27b9ed199fe2cf68d16e0842ba3f3b74abcb2bb9b95f142dc7878e` |
| 检索与评分锁 | document-reader.json | `b604f66c13cf3141dcc274e8c9b4908d99d5ff29f9e79512f43eca2cd79a4ab3` |
| 1.4.1 基线 | review_replay.json | `1f4f76c2f98e6650093505d20d169a5d66a50af351917d832c9db00c6c0ac10b` |
| 历史复跑 | history-sealed.json | `58f860302544cf63ab1f4d7670eef71b4996ded7fd015e450a12842ecb437799` |
| 新来源首次揭晓 | fresh.json | `4319b88dba8f24b3a2b2f8b97066f8bb29b44e997afd3dbccce2fce1e75fff92` |
