# 1.6.3 控制证据检索与跨来源对照

[用法](../../kb/mechanics/evidence.md) · [七阶段复核](../../_bmad-output/initiative-local-04/mechanics-evidence.md) · [回放程序](evidence_replay.py) · [上一轮](scope.md)

**结论**　上轮 9 份可判定漏检中恢复 8 份，八份都排第一。新来源自然组和分层组的主机制前三命中均持平，指定机制首位下降一份。保留本地候选，尚无依据认定陌生项目检索精度普遍提高。

## 对照方法

- 同一份原稿、预标与目录，比较 1.6.2 展开视图与 1.6.3 规则和展开视图。首位指第一条落在该稿可接受集合内，前三指返回列表中至少一条落在集合内。按机制和指南分别计算，空标签不进对应分母。这是按稿统计的命中率。预标未穷举所有可用组件，不能据此推算每条候选的查准率。
- 固定上轮 36 份作为已知回归。历史回放使用 17 组口径，含 20 份负例。不同来源、重叠子集和同稿不同视图均不相加。额外 24 个控制项全部符合预期。另行重放从短稿、适配、组合、跨来源到 1.6.2 的 25 份结果，逐字节一致。
- 两批新增来源合计 36 个项目、36 个所有者、36 个不同正文摘要，均固定原文修订、MIT 许可与内容摘要。核对既往 127 份外部样本和语料归档，分层组再排除本次自然组。代码未输入来源名、项目名或标签。分层组按机制选材，天然带有主题提示。
- 两组均在模型开发预标和原文证据行封存后首次预测。程序生成者也参与预标，没有独立人工金标，不能据此签署正式验收。首次冻结后修复了变体约束下的引用残留、大小写与偏移不一致、两处历史回退及独立审核所发现的控制与回放边界问题。未按两批新稿调参或换样。三次同稿复测和首次盲测的完整结果除程序摘要外一致。

## 上轮漏检与未定项

上轮自然组主机制前三从 15/22 升至 21/22，首位从 11/22 升至 17/22。分层组按任一主项计，前三从 10/12 升至 12/12，首位从 8/12 升至 10/12。上轮两个未定项保持原标签。dr-pTECH 已排除把位面误作载具的推导，仍缺足以识别主操作的局部证据。

| 上轮固定原文 | 旧候选 | 新候选 | 主机制结果 | 新证据或排除原因 |
|---|---|---|---|---|
| [ArkansasIo/Universecivilization-1.5.2](https://github.com/ArkansasIo/Universecivilization-1.5.2/blob/8dbb6e488a97abd6362872af75424314d4d998fe/GDD.md) | risk_bank | risk_bank | 未定 | 缺少匹配的动作关系 |
| [karmuno/dots](https://github.com/karmuno/dots/blob/0a7eb6386863e5fdab18118c23040abbcada1d10/DOTS_GDD.md) | allocation | autonomy、allocation | 未中 → 首位 | seek_need |
| [juan-medina/chromonia](https://github.com/juan-medina/chromonia/blob/c0a07b91e4b9105666e06df7cb106ebddd00c0a1/Docs/GDD.md) | turn_combat、beat_window | draw_path | 未中 → 首位 | draw_enclosure、playback_only、round_without_turn |
| [Mr-Kumar-Abhishek/shambala](https://github.com/Mr-Kumar-Abhishek/shambala/blob/c397993da7ff5299f1191a6b07156d2e7d523964/docs/GDD.md) | branch_choice、beat_window、deduction | melee、branch_choice、deduction | 未中 → 首位 | attack_chain、attack_timing |
| [msu-denver/rokos-tasks](https://github.com/msu-denver/rokos-tasks/blob/0530abfc5aad68fb0d883079840c032cd41e0f92/docs/game-design.md) | ball、platform_jump、grid_place | ball、platform_jump、grid_place | 未定 | 缺少匹配的动作关系 |
| [dript7026-create/dr-pTECH](https://github.com/dript7026-create/dr-pTECH/blob/2782021c07d283f77c333310f89238db34038a9d/xenobloods/XENOBLOODS_GDD.md) | vehicle、market、risk_bank | market、risk_bank | 未中 | non_vehicle_plane |
| [BlackBearCC/vitric](https://github.com/BlackBearCC/vitric/blob/0bc50601c354f73b74e548ddec39bdf9ca79bc24/games/frontier/GDD.md) | topdown_move | production、topdown_move | 未中 → 首位 | crop_cycle |
| [cyber-tao/casktown](https://github.com/cyber-tao/casktown/blob/50a0200fc7b42f091ce41daf7b35198d1bd30217/doc/CaskTown_Web_JRPG_GDD_v2.md) | melee、branch_choice | turn_combat、melee、branch_choice | 未中 → 首位 | initiative_order |
| [Phyll1s0/annihilation](https://github.com/Phyll1s0/annihilation/blob/9ec01fc843ed569d4350076b563f389db5094cb9/docs/design.md) | grid_explore、recall | constraints、grid_explore、recall | 未中 → 首位 | piece_constraint |
| [axxessdenied/SolProject](https://github.com/axxessdenied/SolProject/blob/808e51b4e3028b0bade8041edc0326b03d58afa5/docs/gdd.md) | market、logistics、ranged | vehicle、market、logistics | 未中 → 首位 | ship_handling |
| [BaoLam-hue/idle-god-finger](https://github.com/BaoLam-hue/idle-god-finger/blob/1b7202f04312bd22b54b766220792d1469554634/idle_god_finger_GDD.md) | run_build、production、topdown_move | auto、run_build | 未中 → 首位 | automatic_actor、idle_genre_only |

## 全套回放

单元格为前三命中数和有效分母，括号内为首位。增失只比较两个版本的展开视图，按逐份命中变化计算。20 份负例在两种视图均无机制和指南，另列于此。A2Z 的完整八维、可用性与拓扑均为 100/100，次机制 50/50。GLB 五项修复、固定五稿和 Paper Star、Wavelength Gems 均通过复核。

| 组与稿数 | 指标 | 1.6.2 展开 | 1.6.3 规则 | 1.6.3 展开 | 前三变化 |
|---|---|---|---|---|---|
| 自然组 24 | 主机制 | 11/20（9/20） | 11/20（8/20） | 11/20（9/20） | 无变化 |
| 自然组 24 | 指南 | 16/24（10/24） | 15/24（9/24） | 16/24（11/24） | 无变化 |
| 机制分层组 12 | 主机制 | 9/12（7/12） | 10/12（8/12） | 9/12（7/12） | 无变化 |
| 机制分层组 12 | 指南 | 9/12（7/12） | 9/12（7/12） | 9/12（7/12） | 无变化 |
| 1.6.2 自然组 24 | 主机制 | 15/22（11/22） | 21/22（18/22） | 21/22（17/22） | 增 6，失 0 |
| 1.6.2 自然组 24 | 指南 | 18/24（13/24） | 21/24（14/24） | 20/24（14/24） | 增 2，失 0 |
| 1.6.2 分层组 12 | 主机制 | 10/12（8/12） | 12/12（10/12） | 12/12（10/12） | 增 2，失 0 |
| 1.6.2 分层组 12 | 指南 | 11/12（6/12） | 11/12（6/12） | 11/12（6/12） | 无变化 |
| 1.6.1 外部稿 24 | 主机制 | 18/23（13/23） | 17/23（13/23） | 18/23（13/23） | 无变化 |
| 1.6.1 外部稿 24 | 指南 | 17/24（15/24） | 17/24（15/24） | 17/24（15/24） | 无变化 |
| 1.6.0 外部稿 24 | 主机制 | 19/21（16/21） | 19/21（14/21） | 19/21（16/21） | 无变化 |
| 1.6.0 外部稿 24 | 指南 | 20/24（12/24） | 19/24（12/24） | 20/24（12/24） | 无变化 |
| 1.5.2 外部稿 12 | 主机制 | 11/12（9/12） | 11/12（9/12） | 11/12（9/12） | 无变化 |
| 1.5.2 外部稿 12 | 指南 | 11/12（4/12） | 11/12（4/12） | 11/12（4/12） | 无变化 |
| 1.5.1 外部稿 12 | 主机制 | 10/12（8/12） | 10/12（8/12） | 10/12（8/12） | 无变化 |
| 1.5.1 外部稿 12 | 指南 | 12/12（8/12） | 12/12（8/12） | 12/12（8/12） | 无变化 |
| 1.5.0 外部稿 12 | 主机制 | 10/12（6/12） | 10/12（6/12） | 10/12（6/12） | 无变化 |
| 1.5.0 外部稿 12 | 指南 | 9/12（7/12） | 9/12（7/12） | 9/12（7/12） | 无变化 |
| 首批七稿 7 | 主机制 | 6/6（6/6） | 6/6（6/6） | 6/6（6/6） | 无变化 |
| 首批七稿 7 | 指南 | 5/6（4/6） | 5/6（4/6） | 5/6（4/6） | 无变化 |
| A2Z 100 | 主机制 | 100/100（100/100） | 100/100（100/100） | 100/100（100/100） | 无变化 |
| A2Z 100 | 指南 | 100/100（98/100） | 100/100（98/100） | 100/100（98/100） | 无变化 |
| GLB 全文 51 | 主机制 | 25/37（17/37） | 25/37（18/37） | 25/37（17/37） | 无变化 |
| GLB 全文 51 | 指南 | 29/41（21/41） | 28/41（21/41） | 29/41（21/41） | 无变化 |
| GLB 开头 51 | 主机制 | 20/37（17/37） | 20/37（17/37） | 20/37（17/37） | 无变化 |
| GLB 开头 51 | 指南 | 31/41（21/41） | 28/41（20/41） | 31/41（21/41） | 无变化 |
| GLB 单项 21 | 主机制 | 6/9（5/9） | 6/9（5/9） | 6/9（5/9） | 无变化 |
| GLB 单项 21 | 指南 | 7/8（5/8） | 7/8（5/8） | 7/8（5/8） | 无变化 |
| GDI 152 | 主机制 | 16/40（14/40） | 14/40（12/40） | 16/40（14/40） | 无变化 |
| GDI 152 | 指南 | 70/141（49/141） | 36/141（28/141） | 70/141（49/141） | 无变化 |
| GDI 有据子集 152 | 主机制 | 14/19（12/19） | 13/19（11/19） | 14/19（12/19） | 无变化 |
| GDI 有据子集 152 | 指南 | 52/79（36/79） | 35/79（27/79） | 52/79（36/79） | 无变化 |
| OGM 223 | 主机制 | 20/37（20/37） | 19/37（19/37） | 20/37（20/37） | 无变化 |
| OGM 223 | 指南 | 62/219（56/219） | 56/219（53/219） | 62/219（56/219） | 无变化 |
| 自编短稿 16 | 主机制 | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） | 无变化 |
| 自编短稿 16 | 指南 | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） | 无变化 |

## 24 份未见项目

12 份中文、12 份英文，按主要正文语言划分，包含双语内容、规则稿、设计总纲及产品需求稿。来自公开仓库，先按许可、路径、篇幅、正文语言与设计内容筛选，再排除同源、模板和重复。样本构成有项目托管和开源许可偏差。不能据此推断 Steam 市场覆盖率。

| 分组与稿数 | 版本 | 机制首位 | 机制前三 | 指南首位 | 指南前三 |
|---|---|---|---|---|---|
| 中文 12 | 1.6.2 | 5/10 | 7/10 | 3/12 | 5/12 |
| 中文 12 | 1.6.3 | 5/10 | 7/10 | 3/12 | 5/12 |
| 英文 12 | 1.6.2 | 4/10 | 4/10 | 7/12 | 11/12 |
| 英文 12 | 1.6.3 | 4/10 | 4/10 | 8/12 | 11/12 |
| 合计 24 | 1.6.2 | 9/20 | 11/20 | 10/24 | 16/24 |
| 合计 24 | 1.6.3 | 9/20 | 11/20 | 11/24 | 16/24 |

- 20 份有主机制预标，中文 7/10，英文 4/10。24 份均有指南标签，8 份同时命中指南和机制。四份未定主机制对应日常知识竞答、口头讨论卡、以对话触发特定行为的解谜和汉字手写评分。两版都对这四份返回了候选。保留未定，不能用没有明确主项的预标给这些返回值判对错。
- 新增十条关系在本组没有完整匹配。唯一发生主项变化的稿件是 Pawned。1.6.3 移除了仅有局次和敌人依据的回合战斗，依然没有命中棋盘战术。其指南首位改善。没有把次要特征提升记作主机制命中。
- 九份可判定漏检分为三类。工厂产能分配、五子棋、武将规则均带网络缺口，只有武将规则确实声明了当前同步需求。网格收集、豚鼠跳跃、蚁群模拟和贪吃蛇的动作、主体、结果分散。另有倒计时协作与棋局战术，现有检索还无法把它们的描述连成主项。保留原稿计入分母。

| 语言 | 固定原文 | 预标机制 | 新候选 | 机制结果 | 预标指南 | 新指南 | 指南结果 |
|---|---|---|---|---|---|---|---|
| 中 | [MengLeiFudge/MLJ_DSPmods](https://github.com/MengLeiFudge/MLJ_DSPmods/blob/9165407daab82be560bd0556179f949219d3a6ff/FractionateEverything/GAME_DESIGN.md) | logistics、production | production、response、branch_choice | 首位 | factory | strategy、skill-arcade、puzzle | 未中 |
| 中 | [fish2lab/clawd-game](https://github.com/fish2lab/clawd-game/blob/3974cff341b05e5d1ae851128f2b912bb26fd13e/docs/DESIGN.md) | constraints、push | constraints、response、beat_window | 首位 | puzzle | horror、puzzle、skill-arcade | 前三 |
| 中 | [WorkInTheDark/WorkInTheDark.github.io](https://github.com/WorkInTheDark/WorkInTheDark.github.io/blob/ef8217039862b92df73cc225d275486c740c75e9/docs/guard-the-secret/design.md) | 未定 | deduction | 未定 | text-based、puzzle | rpg、simulation、strategy | 未中 |
| 中 | [m-rui001/darkest-hour](https://github.com/m-rui001/darkest-hour/blob/bc2ffa79b13e2fe993fa6bd16356f7cf580d6698/docs/01_%E6%B8%B8%E6%88%8F%E8%AE%BE%E8%AE%A1%E6%80%BB%E7%BA%B2.md) | branch_choice、schedule | branch_choice | 首位 | visual-novel、strategy | survival、simulation、life-sim | 未中 |
| 中 | [gungwang/home-game](https://github.com/gungwang/home-game/blob/d7498a6e4bbf9db286d5500dd9f212460278b117/docs/superpowers/specs/2026-03-27-dragon-game-design.md) | projectile | projectile、timing、grid_place | 首位 | shooter | shooter、skill-arcade、bullet-hell | 首位 |
| 中 | [KevenGe/Snake-Game](https://github.com/KevenGe/Snake-Game/blob/1f79080b3c63741b7ec9bfa413870ef667efe773/docs/superpowers/specs/2026-04-12-snake-game-cyberpunk-design.md) | topdown_move | geometry | 未中 | skill-arcade | puzzle | 未中 |
| 中 | [2778277877778/gal](https://github.com/2778277877778/gal/blob/5ade0615a470932d68da38d5fd96bb110000b858/%E9%AB%98%E4%B8%AD%E6%A0%A1%E5%9B%AD%E7%89%A9%E8%AF%AD/%E6%B8%B8%E6%88%8F%E8%AE%BE%E5%AE%9A%E6%80%BB%E8%A1%A8_v2.md) | schedule、allocation | branch_choice、beat_window、schedule | 前三 | life-sim、visual-novel | simulation、sports、life-sim | 前三 |
| 中 | [XXiaer/darkwell-dungeon](https://github.com/XXiaer/darkwell-dungeon/blob/3d9ec0aeda342ec42e7d54b6a7e550031f0613cf/docs/01-design.md) | melee | melee、beat_window、aim_evade | 首位 | dungeon-crawler、action-rpg | rhythm、survivor-arena、fighting | 未中 |
| 中 | [aozainkmc/aozaink-sigillum](https://github.com/aozainkmc/aozaink-sigillum/blob/34ebc3e75d55a482b4fc8e7888b2babddd6cd6b6/DESIGN.md) | 未定 | melee、projectile、ranged | 未定 | experimental | rhythm、party-rpg、rpg | 未中 |
| 中 | [zsutxz/AICodingWithBMad](https://github.com/zsutxz/AICodingWithBMad/blob/e4754abee82cfc973155d903e4a4613bbc7127ac/docs/prd_zh.md) | grid_place、constraints | 空 | 未中 | board-game | board-game、first-person-shooter、idle-incremental | 首位 |
| 中 | [crazywoola/fork-or-profit](https://github.com/crazywoola/fork-or-profit/blob/47312e168f8bce88721455ed5b61a3c6c473dcd8/design/overview.md) | card_battle | run_build、card_battle、branch_choice | 前三 | card-game、strategy | strategy、survival、card-game | 首位 |
| 中 | [jiz148/wujiang_game](https://github.com/jiz148/wujiang_game/blob/7ad8672ae2f69a2dac76a220c2062c0f83e4d35a/docs/%E6%AD%A6%E5%B0%86%E6%B8%B8%E6%88%8F%E8%A7%84%E5%88%99.md) | tactics、turn_combat | grid_explore | 未中 | turn-based-tactics、board-game | adventure | 未中 |
| 英 | [mirandaurban/Videojuego](https://github.com/mirandaurban/Videojuego/blob/6e1d183b662b2174b9815d0f161c8468d6b7c680/GDD.md) | tactics | ranged、grid_place | 未中 | board-game、roguelike | roguelike、first-person-shooter | 前三 → 首位 |
| 英 | [jaovito/manilha-maldita](https://github.com/jaovito/manilha-maldita/blob/1962ff1cd420297b9c2fd7a0e9ec20e5ca26f70b/GDD.md) | card_battle | card_battle、branch_choice | 首位 | card-game | card-game、experimental、racing | 首位 |
| 英 | [Vetsou/lost-in-space](https://github.com/Vetsou/lost-in-space/blob/5dc98664d879907aadb5d14058f996dc35a52c7a/docs/GDD.md) | grid_explore、constraints | topdown_move | 未中 | puzzle | adventure、puzzle、rpg | 前三 |
| 英 | [TheFern2/AntSimulacrum2](https://github.com/TheFern2/AntSimulacrum2/blob/8c4da81154644aae02306c13f667a7f747ee8e70/docs/gdd.md) | autonomy | 空 | 未中 | simulation、sandbox | simulation、sandbox、survival | 首位 |
| 英 | [gustavoamigo/wheek](https://github.com/gustavoamigo/wheek/blob/197ab22d95673348424fb826b80fbafa09faa587/docs/game-design.md) | third_person、platform_jump | 空 | 未中 | adventure、action-platformer | adventure | 首位 |
| 英 | [jpconstantineau/HerbieGo](https://github.com/jpconstantineau/HerbieGo/blob/5d67f8a0ab0839e84da16018c9ab00ce5a4f39f7/docs/mvp-game-design.md) | allocation、logistics | timing、market | 未中 | factory、management | management、simulation、skill-arcade | 首位 |
| 英 | [shifty81/sdltoast](https://github.com/shifty81/sdltoast/blob/d11ce9ca0504116773a83b9718635923767d1ad2/GAME_DESIGN.md) | production、melee | melee、survival_cycle、platform_jump | 首位 | farming、action-rpg | rpg、farming、survival | 前三 |
| 英 | [blakefren/jbot](https://github.com/blakefren/jbot/blob/663a7b402243dc086ee98373e460ccf794a25f82/docs/game_design.md) | 未定 | geometry、ranged、deduction | 未定 | party-game | party-game、adventure、puzzle | 首位 |
| 英 | [jkalend/jev-realms](https://github.com/jkalend/jev-realms/blob/cbd1c596bcd90a246d35814716c4a0adc92c5536/docs/GAME_DESIGN.md) | grid_explore、topdown_move | topdown_move、turn_combat、constraints | 首位 | rpg、adventure | puzzle、adventure、rpg | 前三 |
| 英 | [rihaans/Meltdown](https://github.com/rihaans/Meltdown/blob/f683559f6f40297785a6ab2321f0aa2d535822c3/docs/GAME_DESIGN.md) | response | 空 | 未中 | party-game、skill-arcade | skill-arcade | 首位 |
| 英 | [RAMRePro/GameNongkrong](https://github.com/RAMRePro/GameNongkrong/blob/c55f07e5892fa395b17ee01528a844b516f9c26b/docs/01_GAME_DESIGN.md) | 未定 | beat_window、response、branch_choice | 未定 | party-game、card-game | board-game、experimental、dungeon-crawler | 未中 |
| 英 | [Wenjix/Mr-Jacobs-Office](https://github.com/Wenjix/Mr-Jacobs-Office/blob/b9d4a0da2169a760c053ad6028dba4fa30152c8b/docs/game-design-document.md) | deduction、topdown_move | deduction、branch_choice、topdown_move | 首位 | party-game、simulation | simulation、adventure、puzzle | 首位 |

## 12 份机制分层材料

另选 12 个英文项目，每层两份，根据玩法事先分组。包含 5 份设计稿和 7 份介绍操作的 README。每份均有指定机制和独立记录的可接受主项。以识别具体机制为目的，样本量小，不并入 24 稿。

| 指定机制 | 1.6.2 前三 | 1.6.3 前三 | 新版任一主项前三 | 新版动作关系直接匹配指定机制 |
|---|---|---|---|---|
| auto | 2/2 | 2/2 | 2/2 | 0/2 |
| constraints | 2/2 | 2/2 | 2/2 | 0/2 |
| draw_path | 0/2 | 0/2 | 1/2 | 0/2 |
| melee | 1/2 | 1/2 | 1/2 | 0/2 |
| turn_combat | 1/2 | 1/2 | 1/2 | 0/2 |
| vehicle | 2/2 | 2/2 | 2/2 | 0/2 |

指定机制前三均为 **8/12**，任一预标主项前三均为 **9/12**。Zip 以约束解谜命中，但未检出画线。两份画线、一个近战、一个回合战斗仍未命中指定项。指定机制首位由 5/12 降为 4/12。自动战斗项目明确同时使用速度排序的回合战斗，后者有完整的行动顺序证据，排序从第二升至第一。自动战斗退居第二。两个候选均符合预标，按任一主项统计的首位仍为 7/12。

| 指定机制 | 固定原文 | 预标机制 | 新候选 | 机制结果 | 指南结果 | 指定项有动作关系 |
|---|---|---|---|---|---|---|
| auto | [sxfoster/auto-battler](https://github.com/sxfoster/auto-battler/blob/bdfe0352a805c2daf62f2a6455e82a2e79ee6728/docs/gdd.md) | auto、turn_combat | turn_combat、auto、card_battle | 首位 | 前三 | 无 |
| auto | [hannnnnnnny/ti-idle-arpg](https://github.com/hannnnnnnny/ti-idle-arpg/blob/f67084e6ca1879f1011e2c9d11e5450de4c7dcf1/README.md) | auto | auto、production、grid_place | 首位 | 首位 | 无 |
| constraints | [YI-TING-EE13/Pushbox-Pygame](https://github.com/YI-TING-EE13/Pushbox-Pygame/blob/94f89d8e5a10617cc419c1ed8616ab34218e6985/README.md) | constraints、push | push、constraints | 首位 | 首位 | 无 |
| constraints | [FishRaposo/double-shift](https://github.com/FishRaposo/double-shift/blob/022476d4a04178c2dcce937036222374c0bbc151/docs/GDD.md) | constraints、platform_jump | platform_jump、constraints、survival_cycle | 首位 | 首位 | 无 |
| draw_path | [ItsYasser/zip-puzzle-game](https://github.com/ItsYasser/zip-puzzle-game/blob/b0d87610454856a6ccc4a90d416cd43facd6dc9b/README.md) | draw_path、constraints | route、constraints、geometry | 前三 | 首位 | 无 |
| draw_path | [TeacherEvan/ShapeKeeper](https://github.com/TeacherEvan/ShapeKeeper/blob/f0fe5fd5a247200a3d1ed1a6da3a97e9bb227ca7/README.md) | draw_path | grid_explore | 未中 | 未中 | 无 |
| melee | [Mandalorian007/hearth-wild](https://github.com/Mandalorian007/hearth-wild/blob/a6582a7bdbc03ea5a66f2c7f1c83446382470fa9/docs/design/game-design.md) | melee | platform_jump、tame、timing | 未中 | 未中 | 无 |
| melee | [fatbald-Games/2d-soulslike](https://github.com/fatbald-Games/2d-soulslike/blob/117de8009df0386a2d5e8e42d8b49aaed15a90d8/README.md) | melee | platform_jump、melee、beat_window | 前三 | 未中 | 无 |
| turn_combat | [shimakaze09/TacticsRPG](https://github.com/shimakaze09/TacticsRPG/blob/8bf4bb3bca7f91457801a080df44eb45d8937df4/Docs/GDD.md) | turn_combat、tactics | turn_combat、ranged、market | 首位 | 首位 | 无 |
| turn_combat | [nihilistau/the-masters-shadow](https://github.com/nihilistau/the-masters-shadow/blob/ea23bc2fb9e6989da9645464fd0a80189c2d2cf1/docs/GAME_DESIGN.md) | turn_combat | allocation、run_build、tactics | 未中 | 首位 | 无 |
| vehicle | [zhameersheraz/Noctis-GP](https://github.com/zhameersheraz/Noctis-GP/blob/b665f134b3d01d27d70ab7d44202718d30f3e302/README.md) | vehicle、circuit_drive | vehicle、circuit_drive、photography | 首位 | 首位 | 无 |
| vehicle | [virgilvox/pedal-drive](https://github.com/virgilvox/pedal-drive/blob/447e00222eb5704ee1edea842c85d3dba46ea365/game/README.md) | vehicle、circuit_drive | vehicle、photography | 首位 | 前三 | 无 |

## 下一步判断

1. 优先修订范围判断。HerbieGo 在原文第 20 行及 446–448 行排除现版本联网，五子棋第 7–8 行仅为未来联网预留基础。两份均误报现行网络要求。武将规则第 134–135 行明示现行在线对战和同步，必须保留限制。倒计时协作设计第 19–29、40–43 行有服务端指令和房主迁移，但本轮只给出主项未定。应作为反方向用例复核，不能统一取消网络缺口。
2. 继续保留候选身份。下批先按“完全没有候选、已有候选但排序靠后、只命中相邻机制、没有适用主项”区分原因，分别统计强制回答和保留未定。
3. 重点检验同一操作在相邻控制表、规则和结果段中的指代。画线连接、武器挥击和阶段决斗是明确的压力用例。跨段必须有相同主体或可验证的对象，代码和互斥模式仍为边界。
4. 把自动战斗的控制者与行动时序分开标记，并将指定项首位纳入门槛。已看到的 36 份只能作回归，新的泛化判断需另外采样并独立人工复标。

## 复现与审计

命令均从本地仓库根目录执行。需要已下载的原稿、封存标签、历次回放结果和 [1.6.3 程序锁](evidence-reader.json)。[自然组](evidence-sources.json)及[分层组](evidence-strata-sources.json)只保存来源信息，正文、许可与完整标注保留在本机。评测器在输出目录内通过硬链接发布完整文件。请使用支持硬链接的目录。评测器拒绝覆盖同名输出，重复运行请使用新的输出名。

```powershell
$run = 'assessments/mechanic-coverage/evidence_replay.py'
$dir = 'logs/kb/precision163'
$common = @('--seven','artifacts/kb/independent-gdd/run01','--twelve','artifacts/kb/document15/eligible01','--latest','artifacts/kb/precision151/pilot01','--context','artifacts/kb/context152/pilot01','--chains','artifacts/kb/chains160/pilot01','--roles','artifacts/kb/roles161/pilot01','--scope','artifacts/kb/scope162/pilot01','--layer','artifacts/kb/scope162/strata01')
$natural = 'artifacts/kb/precision163/pilot01'
$strata = 'artifacts/kb/precision163/strata01'
python -B $run history @common --archives artifacts/kb/gdd-v1/raw --baseline logs/kb/scope162/history162-release.json --previous logs/kb/scope162/fresh162-release.json --stratified logs/kb/scope162/strata162-release.json --output "$dir/check-history.json"
python -B $run fresh @common --batch $natural --seal 498afb23811a08013f317f6bd3343227b16c3726b89ccfcfd28cb883b970ea77 --output "$dir/check-natural.json"
python -B $run fresh @common --strata --natural $natural --batch $strata --seal d2f062e1cc8213967a76cc08dcf17b49d3b559b93b77a71dc666e19eeddc83c7 --output "$dir/check-strata.json"
python -B -m unittest discover -s kb/tool/tests -t kb/tool -v
python -B assessments/mechanic-coverage/test_blind_gdd.py -v
```

人工复标按照[独立标注协议](blind-annotation.md)，使用本机 `artifacts/kb/precision163/human01/packet` 和 `artifacts/kb/precision163/human-strata01/packet`。需使用未读过本报告及预标的复核人。复查数据位于 `logs/kb/precision163`。首次历史回放因旧摘要将原词 Idle 转为小写而未通过原文校验，失败记录在 `blind-first/history163.txt`，没有生成可用的首次历史 JSON。下表列修复后的历史结果和两批首次盲测及复测摘要。

| 文件 | SHA-256 |
|---|---|
| 首次 evidence-reader.json | `8d5fc6ce6024c1f370cf52f1be908f351398a3f70e32bce13576041980cbe47f` |
| 首次 fresh163.json | `61dcaab5dc4947da1d9c0b154f941fec92164e3f07bc5df4ef19622e7789376a` |
| 首次 strata163.json | `ca29898764dedc25827e5f5e1d785279a1c373dcc9cab27a2e71033e3c6fa4b2` |
| 中间复核 evidence-reader.json | `e31e298ad22fea082d9e99cac6cc3cab9f11aa3a8099627656f4ae9261fe8eb9` |
| 独立代码审查版 | `5fe7aadd3928d22564dc19a60b7613a75eb08bc182fadc8c388e0386426cd072` |
| 整改版 evidence-reader.json | `d5c6829c09075ba357e457a20e0d7290c2f288eff56870d94f3785629970c365` |
| evidence-sources.json | `38927508559c9c87f081945876877b7e2774caf7877fef01e3c53fbe63d13873` |
| 自然组 manifest.json | `85f914cb036bada00a75b41395755dbda472183258d0def855bf59f834cd17a3` |
| 自然组 sealed.json | `498afb23811a08013f317f6bd3343227b16c3726b89ccfcfd28cb883b970ea77` |
| evidence-strata-sources.json | `d33320ae2cfdb68af7b7d171a03fc3e7f1d8ff25dbe9d8c77d78b4ad30165b93` |
| 分层组 manifest.json | `d056301c243cfaf8d17b65866c09d388ed9eba57b820cf91399a740b750e10db` |
| 分层组 sealed.json | `d2f062e1cc8213967a76cc08dcf17b49d3b559b93b77a71dc666e19eeddc83c7` |
| history163-reviewed.json | `c3bf585ffa6b7fd208da7e33277b7928b87dbdc28bfb55ca4791cef431762158` |
| fresh163-reviewed.json | `c12f4f680527004d9c49ae560cdc97cc99fb9175897dcac5008f2fd3fd13433f` |
| strata163-reviewed.json | `4b8726787c3e00b50c900c4605486dec563bfd256914283a45524bf00a68b129` |
