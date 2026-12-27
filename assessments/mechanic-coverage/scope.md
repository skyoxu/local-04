# 1.6.2 模式边界与机制证据评测

[使用方式](../../kb/mechanics/scope.md) · [ADR-0064](../../docs/adr/ADR-0064-mechanic-scope.md) · [程序锁](scope-reader.json) · [回放程序](scope_replay.py) · [自然组来源](scope-sources.json) · [分层组来源](strata-sources.json) · [1.6.1 基线](roles.md)

**Paper Star 恢复了射击首位。上一轮 23 份可标原稿的主机制前三从 9 份增至 18 份。自然组为 15/22，机制分层组为 10/12，两组均与上版持平。** 已知案例上的修复还没有带来可观察的未见稿整体增益。

## 模式与固定回归

| 项目 | 1.6.1 | 1.6.2 复核 |
|---|---|---|
| Paper Star | 只返回 geometry | 两种视图均恢复 projectile、vehicle、geometry。依据第 95、105 行的独自探索和单机自由模式，结合共用操作。联机段不参与局部推导，整稿仍有 network_authority，状态 partial，无配对、初始化、结算或销毁 |
| Geofast | 联机要求阻断回合玩法推导 | 有独立离线练习，turn_combat 恢复首位，网络约束仍在 |
| Project Sidewinder | 远期功能、待办和同步预留触发联机缺口 | 按原文作用范围排除，驾驶采集进入前三 |
| ccitonline | 多人在线，真实网络约束 | 开发里程碑中的单机版不构成可游玩的单机分支，依然 partial，保留网络缺口 |
| Wavelength Gems | VR 规划触发限制，原主项为 cascade | 释放远期限制，并保留三消首位 |

首次冻结版揭晓后，历史逐稿比对发现两处回退。A2Z 的排除项列表跨多个逗号时误加联机限制，虽然已有候选仍命中。Wavelength Gems 的三消在去除 VR 规划后从首位降到第三位。修订后分别补上枚举边界和明确核心三消标题的保护。下文为修订版结果。未根据新稿更换样本、标签或改动评分。两组新稿复测与首次揭晓的逐稿结果一致。

### 上一轮漏检及未定稿

按[原标签](roles.md)对照。14 份漏检中 5 份恢复首位、4 份进入前三，5 份仍未命中。另 1 份未定稿继续保留。指定的联机和设备限制与文本命中分别判断。主项和指南同时命中的稿件从 8 份增至 13 份。

| 项目 | 1.6.1 前三 | 1.6.2 前三 | 主项结果 | 新关系或现行缺口 |
|---|---|---|---|---|
| [Vintersong/love2d-RGB](https://github.com/Vintersong/love2d-RGB/blob/087d0624a44f1658b07e08eee8a2460f12873cae/DESIGN_DOC.md) | ranged、projectile、branch_choice | run_build、ranged、projectile | 未中 → 首位 | run_build |
| [Josephblt/patch-notes](https://github.com/Josephblt/patch-notes/blob/47c4385640fa6c9b3648c2f4abf521c71db9c62c/GAME_DESIGN_DOCUMENT.md) | card_battle、disguise、timing | card_battle、disguise、timing | 未中 | 未确定 |
| [TomWoodling/atrogame_copilot](https://github.com/TomWoodling/atrogame_copilot/blob/bda0b55ba2ad0a3141a85a20563bff628641e5bf/game-design-document.md) | branch_choice | branch_choice | 未中 | 未确定 |
| [rodneygauna/astro-moments](https://github.com/rodneygauna/astro-moments/blob/f7f9d3cfaba3b17b37d9b7a1ead5706e3780b797/docs/ASTRO_MOMENTS_GAME_DESIGN_DOCUMENT.md) | market、platform_jump、risk_bank | market、vehicle、platform_jump | 未中 → 前三 | vehicle |
| [nwesterhausen/elementalist](https://github.com/nwesterhausen/elementalist/blob/2162c73596b6aeaa10607d50b2daaf24518403cf/design_notes/game_design_document.md) | topdown_move、recall、projectile | topdown_move、run_build、recall | 未中 → 前三 | run_build |
| [yusheng9511/texas_holdem](https://github.com/yusheng9511/texas_holdem/blob/980608e4c6d1352eddda175e50a5918b011ca634/docs/texas-holdem-webgame-design.md) | recall、beat_window | recall、beat_window | 未中 | 未确定 |
| [geofast-games/geofast-landing-page](https://github.com/geofast-games/geofast-landing-page/blob/41b0c2bf6dc6b7e88ed640b390dd180dadaa4083/game-design-document.md) | branch_choice、timing、market | turn_combat、risk_bank、constraints | 未中 → 首位 | network_authority |
| [absolve/Project-Sidewinder](https://github.com/absolve/Project-Sidewinder/blob/40067c8b70dac2863ef21b5371a916868b707b29/doc/GAME_DESIGN.md) | waves | ranged、vehicle、waves | 未中 → 前三 | vehicle |
| [YiChangChen/merge-night-market](https://github.com/YiChangChen/merge-night-market/blob/34705a0cb6f41b5b45a625fcce3df5bea995398b/_bmad-output/planning-artifacts/gdds/gdd-merge-night-market-2026-11-08/gdd.md) | constraints | constraints | 未定 | 未确定 |
| [HitokageCMD/cube_update](https://github.com/HitokageCMD/cube_update/blob/d80415239c75af08c130a8653f3ede101e66c8cb/docs/GAME_DESIGN.md) | branch_choice、run_build、circuit_drive | risk_bank、branch_choice、run_build | 未中 → 首位 | risk_bank |
| [busyguy-miskin/tanko](https://github.com/busyguy-miskin/tanko/blob/ae7b6d75f0aa608a47619b6c6ce77273e42f7e9e/docs/game-design.md) | melee、projectile、ranged | waves、melee、projectile | 未中 → 首位 | waves |
| [znlgis/mathmindforge](https://github.com/znlgis/mathmindforge/blob/7a1187f1c877856ab4912871651ae50be4364259/docs/01-%E4%BA%A7%E5%93%81%E4%B8%8E%E7%8E%A9%E6%B3%95%E8%AE%BE%E8%AE%A1.md) | circuit_drive、recall、grid_place | circuit_drive、recall、grid_place | 未中 | 未确定 |
| [bscbai/token-wars](https://github.com/bscbai/token-wars/blob/1a0058594802cc8e840cefa9d29ff90848f45b67/token-wars/docs/game-design.md) | market、melee、ranged | market、production、melee | 未中 → 前三 | production |
| [coftens/ccitonline](https://github.com/coftens/ccitonline/blob/fabc2b2c29855285d05f91a270996258b9715f16/docs/%E7%AD%96%E5%88%92%E6%A1%88.md) | third_person | third_person | 未中 | network_authority |
| [zerob13/baby-type-game](https://github.com/zerob13/baby-type-game/blob/17400e450c62db3772135220ee2e83db64c49d3a/docs/game-design.md) | response、recall、beat_window | typing、response、recall | 未中 → 首位 | typing |

### 成绩总表

单元格为前三命中数及分母，括号内列首位。净变化逐稿计算，比较两版展开视图的前三。未标注某类目标的项目不计入该类分母。切片共享正文，不跨行求总数。

| 样本及份数 | 指标 | 1.6.1 展开 | 1.6.2 规则 | 1.6.2 展开 | 前三变化 |
|---|---|---|---|---|---|
| 自然组 24 | 主机制 | 15/22（11/22） | 15/22（12/22） | 15/22（11/22） | 无变化 |
| 自然组 24 | 指南 | 18/24（13/24） | 19/24（13/24） | 18/24（13/24） | 无变化 |
| 机制分层组 12 | 主机制 | 10/12（8/12） | 10/12（8/12） | 10/12（8/12） | 无变化 |
| 机制分层组 12 | 指南 | 11/12（6/12） | 11/12（6/12） | 11/12（6/12） | 无变化 |
| 1.6.1 外部稿 24 | 主机制 | 9/23（8/23） | 17/23（13/23） | 18/23（13/23） | 增 9，失 0 |
| 1.6.1 外部稿 24 | 指南 | 17/24（15/24） | 17/24（15/24） | 17/24（15/24） | 无变化 |
| 1.6.0 外部稿 24 | 主机制 | 19/21（16/21） | 19/21（14/21） | 19/21（16/21） | 无变化 |
| 1.6.0 外部稿 24 | 指南 | 20/24（12/24） | 19/24（12/24） | 20/24（12/24） | 无变化 |
| 1.5.2 外部稿 12 | 主机制 | 11/12（9/12） | 11/12（9/12） | 11/12（9/12） | 无变化 |
| 1.5.2 外部稿 12 | 指南 | 11/12（4/12） | 11/12（4/12） | 11/12（4/12） | 无变化 |
| 1.5.1 外部稿 12 | 主机制 | 10/12（8/12） | 10/12（8/12） | 10/12（8/12） | 无变化 |
| 1.5.1 外部稿 12 | 指南 | 12/12（8/12） | 12/12（8/12） | 12/12（8/12） | 无变化 |
| 1.5.0 外部稿 12 | 主机制 | 10/12（6/12） | 10/12（6/12） | 10/12（6/12） | 无变化 |
| 1.5.0 外部稿 12 | 指南 | 9/12（7/12） | 9/12（7/12） | 9/12（7/12） | 无变化 |
| 首批七稿 7 | 主机制 | 5/6（5/6） | 6/6（6/6） | 6/6（6/6） | 增 1，失 0 |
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

- 22 份历史程序结果重跑后与留存文件逐字节一致。1.6.2 用同一批正文、原判据和原分母逐项对照。首批七稿中 6 份有主项标注，现为 6/6 首位命中，未定稿保留。
- A2Z 的主项首位、可用性、拓扑和八维完整保持 100/100，辅助项 50/50。GLB 全文 25/37，单项 6/9，五份历史修复保留。另五份固定漏检中四份主项首位保持，一份保留固定建造选址澄清。20 个负例的两个视图均无主项或指南。
- 自然组规则视图的主项首位和指南前三均比展开视图多 1 份。上一轮固定稿的主项前三则是展开视图多 1 份。当前样本不支持默认开启更多扩展规则。

## 两组未见稿

先固定来源、程序、目标组与评分，再由同一开发会话按原稿预标，封存两套答案后运行两个版本。分组先于预测，未根据命中改换来源或增删标签。每个项目最多三个可接受主项和三份指南，任意一个进入前三或首位即计命中。两组均为单人流程的模型预标，不能替代独立双人复标。

来源均在 GitHub 固定到提交，核对根许可、文件摘要和可见使用限制。正文至少 5,000 字符和 6 个标题。与五源、以往 91 个项目及同轮已选原稿进行项目或文本重叠检查。自然组取自通用游戏设计文档检索，经语言、内容、许可和项目筛选，按正文摘要排列。包含正式 GDD、项目玩法设计和方案稿，未按六类规则命中筛选。该便利样本不能代表 Steam 或所有设计稿的分布。

### 自然组

| 样本 | 版本 | 主项首位 | 主项前三 | 指南首位 | 指南前三 |
|---|---|---|---|---|---|
| 中文 12 | 1.6.1 | 8/12 | 9/12 | 6/12 | 10/12 |
| 中文 12 | 1.6.2 | 8/12 | 9/12 | 6/12 | 10/12 |
| 英文 12 | 1.6.1 | 3/10 | 6/10 | 7/12 | 8/12 |
| 英文 12 | 1.6.2 | 3/10 | 6/10 | 7/12 | 8/12 |
| 合计 24 | 1.6.1 | 11/22 | 15/22 | 13/24 | 18/24 |
| 合计 24 | 1.6.2 | 11/22 | 15/22 | 13/24 | 18/24 |

StellarDominion 列出并行功能提案，Roko’s Tasks 的核心是写程序并验证输出。二者保留指南，主机制未定。下表为同稿展开视图，前后相同只列一次。主项列均为候选，不代表工程选型。

| 语言 | 固定来源 | 主项预标 | 1.6.2 返回 | 主项结果 | 指南预标 | 1.6.2 返回 | 指南结果 |
|---|---|---|---|---|---|---|---|
| 中 | [BlackBearCC/vitric](https://github.com/BlackBearCC/vitric/blob/0bc50601c354f73b74e548ddec39bdf9ca79bc24/games/frontier/GDD.md) | production、grid_place | topdown_move | 未中 | farming、base-building | management、farming、survival | 前三 |
| 中 | [Ivor-tan/gotdot_space_battle_ai](https://github.com/Ivor-tan/gotdot_space_battle_ai/blob/ecc883bb1361160ee809bcf1717869d9d940f46c/.tan/GDD.md) | auto、run_build | run_build、branch_choice、ranged | 首位 | roguelike、shooter | shooter、strategy、roguelike | 首位 |
| 中 | [XuYouo/pdoom](https://github.com/XuYouo/pdoom/blob/b7ac1cee4a758b3204987c38ed5332db8001f3cd/GAME_DESIGN_GDD.md) | projectile、aim_evade | aim_evade、melee、run_build | 首位 | action-platformer、bullet-hell、roguelike | roguelike、shooter、bullet-hell | 首位 |
| 中 | [windcrazy123/windcrazy123.github.io](https://github.com/windcrazy123/windcrazy123.github.io/blob/3f0144a1e9e63ab7bd70609bd9242e3f93f831c5/_posts/%E7%AD%96%E5%88%92.md) | run_build | run_build、allocation、branch_choice | 首位 | roguelike、management、dungeon-crawler | adventure、management、roguelike | 前三 |
| 中 | [AlkaidSTART/NightHouse](https://github.com/AlkaidSTART/NightHouse/blob/bc6131e767931b6f11ae3b6b0682ebc2165a3a21/docs/%E5%8D%88%E5%A4%9C%E5%88%AB%E5%A2%85_%E6%B8%B8%E6%88%8F%E8%AE%BE%E8%AE%A1%E6%96%87%E6%A1%A3_v1.0.md) | deduction、branch_choice | branch_choice、deduction、beat_window | 首位 | adventure、puzzle | horror、rhythm、idle-incremental | 未中 |
| 中 | [0999312/Project-Extraction](https://github.com/0999312/Project-Extraction/blob/56a16b0a853bacbb7d683e4d7bea3e1810d3612e/docs/GDD_Version2_ZH.md) | risk_bank、ranged | ranged、production、route | 首位 | shooter、survival | shooter、simulation、survival | 首位 |
| 中 | [emptyinkpot/Lex-Universalis](https://github.com/emptyinkpot/Lex-Universalis/blob/1741cd04b54cdf2d7ea35d9dd2a9c23ca1a0ba18/docs/game-design/planning/Lex%20Universalis%20%E9%A1%B9%E7%9B%AE%E4%BC%81%E5%88%92%E4%B9%A6%EF%BC%88Godot%EF%BC%89_v1_2026_5_3.md) | card_battle、turn_combat | card_battle、schedule、run_build | 首位 | card-game | roguelike、strategy、card-game | 前三 |
| 中 | [Phyll1s0/annihilation](https://github.com/Phyll1s0/annihilation/blob/9ec01fc843ed569d4350076b563f389db5094cb9/docs/design.md) | constraints | grid_explore、recall | 未中 | puzzle | puzzle、survival、board-game | 首位 |
| 中 | [allexx505/MG_01](https://github.com/allexx505/MG_01/blob/524d9b0a20990a29dfe3ab5441ad4f5d5a83c29c/GDD_%E5%9C%B0%E7%8B%B1%E6%B5%8E%E5%85%AC.md) | pursuit、constraints | branch_choice、platform_jump、constraints | 前三 | adventure、puzzle | adventure、puzzle、action-platformer | 首位 |
| 中 | [cyber-tao/casktown](https://github.com/cyber-tao/casktown/blob/50a0200fc7b42f091ce41daf7b35198d1bd30217/doc/CaskTown_Web_JRPG_GDD_v2.md) | turn_combat | melee、branch_choice | 未中 | party-rpg、rpg | visual-novel、fighting、adventure | 未中 |
| 中 | [ruanqizhen/coast](https://github.com/ruanqizhen/coast/blob/24ca928c6098e3cd21391030aef20e42ac977563/PRD.md) | grid_place | grid_place、branch_choice、zoning | 首位 | management、simulation | simulation、management、base-building | 首位 |
| 中 | [Cshiyuan/CatProtectPlanMingame](https://github.com/Cshiyuan/CatProtectPlanMingame/blob/48efe0813bd68b34d47cd3abadbc8a885907f043/docs/GameMechanicsDesign.md) | waves | waves、projectile、topdown_move | 首位 | tower-defense | shooter、strategy、tower-defense | 前三 |
| 英 | [msu-denver/rokos-tasks](https://github.com/msu-denver/rokos-tasks/blob/0530abfc5aad68fb0d883079840c032cd41e0f92/docs/game-design.md) | 未定 | ball、platform_jump、grid_place | 未定 | puzzle、experimental | adventure、action-platformer、sports | 未中 |
| 英 | [dark-swordsman/fpsgame](https://github.com/dark-swordsman/fpsgame/blob/597208c9636ee121314b25acac254d42c2367639/Documentation/main/Meta/2026-05-22-fps-game-design.md) | ranged | branch_choice、ranged、projectile | 前三 | first-person-shooter、survival | first-person-shooter、shooter、survival | 首位 |
| 英 | [ArkansasIo/Universecivilization-1.5.2](https://github.com/ArkansasIo/Universecivilization-1.5.2/blob/8dbb6e488a97abd6362872af75424314d4d998fe/GDD.md) | 未定 | risk_bank | 未定 | simulation、management | management、sandbox、grand-strategy | 首位 |
| 英 | [Paulaverdugo/TC2005B_Team2](https://github.com/Paulaverdugo/TC2005B_Team2/blob/29dbee366146a65a15079c5fd5081ca6db35e3f1/Videojuego/GDD.md) | pursuit、topdown_move | ranged、projectile、pursuit | 前三 | roguelike、rpg、stealth | shooter、first-person-shooter、survival | 未中 |
| 英 | [Digitalbrainstem/atlas-cortex](https://github.com/Digitalbrainstem/atlas-cortex/blob/ada08aaedb3f73b17347407a6ae7537a71e67dab/docs/nexus-academy-gdd.md) | constraints、branch_choice | constraints、market、projectile | 首位 | adventure、puzzle | adventure、management、racing | 首位 |
| 英 | [karmuno/dots](https://github.com/karmuno/dots/blob/0a7eb6386863e5fdab18118c23040abbcada1d10/DOTS_GDD.md) | autonomy | allocation | 未中 | simulation、sandbox、life-sim | management、sandbox、simulation | 前三 |
| 英 | [rfd62794/orblingConquest-master](https://github.com/rfd62794/orblingConquest-master/blob/e04a9f01c6b2000795b45c7de0c7c9ff2c4e7072/docs/design/game_design_doc.md) | turn_combat | turn_combat、branch_choice、risk_bank | 首位 | party-rpg、rpg | party-rpg、rpg、shooter | 首位 |
| 英 | [juan-medina/chromonia](https://github.com/juan-medina/chromonia/blob/c0a07b91e4b9105666e06df7cb106ebddd00c0a1/Docs/GDD.md) | draw_path、zoning | turn_combat、beat_window | 未中 | skill-arcade、puzzle | party-rpg、rpg、rhythm | 未中 |
| 英 | [Mr-Kumar-Abhishek/shambala](https://github.com/Mr-Kumar-Abhishek/shambala/blob/c397993da7ff5299f1191a6b07156d2e7d523964/docs/GDD.md) | melee | branch_choice、beat_window、deduction | 未中 | action-rpg、dungeon-crawler | action-rpg、adventure、rpg | 首位 |
| 英 | [dript7026-create/dr-pTECH](https://github.com/dript7026-create/dr-pTECH/blob/2782021c07d283f77c333310f89238db34038a9d/xenobloods/XENOBLOODS_GDD.md) | melee、third_person | vehicle、market、risk_bank | 未中 | action-rpg | survival、rpg、racing | 未中 |
| 英 | [braedonsaunders/voidstrike](https://github.com/braedonsaunders/voidstrike/blob/5baebe4099636215242a025da9097eb5e742b231/docs/design/GAME_DESIGN.md) | orders | orders、melee、risk_bank | 首位 | rts、strategy | rts、strategy、sandbox | 首位 |
| 英 | [Vileyy/snappio-game](https://github.com/Vileyy/snappio-game/blob/aa4e517b0c4b97932ddc6d5681acce452535b934/GAME_DESIGN.md) | tracking、constraints | platform_jump、beat_window、constraints | 前三 | puzzle、skill-arcade | puzzle、action-platformer、rhythm | 首位 |

7 份可标未命中的原稿逐一核对如下。

- CHROMONIA 在排除范围章节列出联机，1.6.2 正确去掉这项限制。原先空结果变为 turn_combat、beat_window。原文讲画线圈地，局次和敌人的共现不足以认定回合战斗，播放配乐也不足以认定节拍操作。这是一处新增误召回，前三得分不体现此变化。
- Dots 中的资源分配不足以解释自主实体。XenoBloods 把位面、人物控制、消费和风险等词合成了载具、交易与兑现候选。Shambala 本来召回了 melee，随后被对话、节奏和调查相关候选挤出。
- 星火的设施与产出分散在建造、采集和制作段落。木桶镇的速度排序回合战斗被武器与好感度词语压过。ANNIHILATION 的邻格移动触发格子探索，未表达合并消失和终局约束。

### 机制分层组

中文 2 份、英文 10 份。按机制定向选取 12 个其他项目，每层 2 个。包括项目设计稿、玩法规格、需求文件和记录玩法的项目说明。专题抽样不能计入自然组，也不能把两组相加作总体收益。下表的指定机制命中只看该机制本身，整稿命中则允许预标中任一主项。新增关系取证指 1.6.2 的十条新关系实际为指定机制提供证据。

| 指定机制 | 旧版指定项前三 | 新版指定项前三 | 新版整稿前三 | 新增关系取证 |
|---|---|---|---|---|
| production | 1/1 | 1/1 | 1/2 | 0/1 |
| risk_bank | 2/2 | 2/2 | 2/2 | 1/2 |
| run_build | 2/2 | 2/2 | 2/2 | 1/2 |
| typing | 2/2 | 2/2 | 2/2 | 0/2 |
| vehicle | 1/2 | 1/2 | 1/2 | 0/2 |
| waves | 2/2 | 2/2 | 2/2 | 0/2 |

| 分层 | 固定来源 | 主项预标 | 1.6.2 返回 | 主项结果 | 指南结果 | 新增关系取证 |
|---|---|---|---|---|---|---|
| production | [xiting910/FloatingKnights](https://github.com/xiting910/FloatingKnights/blob/14defd6d42301f949883726c32c872e74d0fa5b8/docs/design/FloatingKnight-%E6%A6%82%E8%A6%81%E8%AE%BE%E8%AE%A1%E8%AF%B4%E6%98%8E%E4%B9%A6-v0.3.md) | production、auto | production、branch_choice、constraints | 首位 | 前三 | 无 |
| production | [BaoLam-hue/idle-god-finger](https://github.com/BaoLam-hue/idle-god-finger/blob/1b7202f04312bd22b54b766220792d1469554634/idle_god_finger_GDD.md) | auto | run_build、production、topdown_move | 未中 | 前三 | 无 |
| risk_bank | [10kInteractive/roguelike_rpg](https://github.com/10kInteractive/roguelike_rpg/blob/3a745aeecff3263d6aaa8c4fb57f0310d983e80c/docs/game_design.md) | risk_bank、turn_combat | turn_combat、grid_place、risk_bank | 首位 | 首位 | 无 |
| risk_bank | [jpeckham/RaidLoop](https://github.com/jpeckham/RaidLoop/blob/5c2e1d6376f92e642a02ab9a7b8ce8fe6b16be9f/README.md) | risk_bank | risk_bank、market、branch_choice | 首位 | 首位 | 有 |
| run_build | [jeiel85/last-light](https://github.com/jeiel85/last-light/blob/fbf0a7637b9baad61d0d1eec2e8ff29ff438d38a/GAME_DESIGN.md) | survival_cycle、schedule、run_build | branch_choice、run_build、survival_cycle | 前三 | 首位 | 无 |
| run_build | [4oko-Tdd/solanaidle](https://github.com/4oko-Tdd/solanaidle/blob/cc3a0b5c6755e29fe7776b72cb450ef7c82825c6/docs/GAME_DESIGN.md) | run_build | run_build、logistics、pursuit | 首位 | 首位 | 有 |
| typing | [anisharma07/TypeDash](https://github.com/anisharma07/TypeDash/blob/870510b87e0a3584b8291167d9716c65314ffea1/docs/plan/02-gameplay-spec.md) | typing | typing、vehicle、recall | 首位 | 前三 | 无 |
| typing | [Laurence1997/wortklinge](https://github.com/Laurence1997/wortklinge/blob/1330e36fcce42763802da63a6a5ad45d396cd9cc/README.md) | typing、recall | melee、branch_choice、typing | 前三 | 前三 | 无 |
| vehicle | [michelbr84/DriveTheCityII](https://github.com/michelbr84/DriveTheCityII/blob/e72b4b4db0eebb4e7d6d3c1fcc984d03c3c97640/docs/product/GAME_DESIGN.md) | vehicle | vehicle、logistics、route | 首位 | 未中 | 无 |
| vehicle | [axxessdenied/SolProject](https://github.com/axxessdenied/SolProject/blob/808e51b4e3028b0bade8041edc0326b03d58afa5/docs/gdd.md) | vehicle | market、logistics、ranged | 未中 | 前三 | 无 |
| waves | [crazyman1830/study_tower_defense](https://github.com/crazyman1830/study_tower_defense/blob/bf90247884f7e1297b03e001567063e986165d99/README.md) | waves | waves、run_build | 首位 | 首位 | 无 |
| waves | [aywinu/GradeDefense](https://github.com/aywinu/GradeDefense/blob/0320b330bb8a924baac38c3b2c2822d64f1df535/.kiro/specs/deadline-defense/requirements.md) | waves | waves、typing、grid_place | 首位 | 首位 | 无 |

- 分层组 10/12 命中，8/12 首位，指南 11/12 命中。两版相同。Seeker Node 的升级选项和 RaidLoop 的撤离得失得到新关系支持，既有候选顺序保持。
- SolProject 的原文明确写出直接驾驶飞船，但交易和采集分散在其他段落，卖价、物流与枪械优先进入前三。Idle God Finger 的角色自动战斗，玩家负责拾取、装备和治疗。它是挂机主题里的边界样本，预标为 auto。两版都凭 idle 返回了 production，未命中 auto。该稿只计入整稿分母，不计入 production 正例。其余 11 份中指定机制命中 10 份。
- 后续优先检查操作主体和持续控制证据，抑制只有题材词、背景配乐或界面词支持的推断。单独测量空结果变误召回、前三内部排序以及强证据被挤出的次数。保留本轮全部未命中用于回归，另取全新稿检查收益。

## 复现与证据

从仓库根目录运行。使用本机已核对的原件、固定版结果和封存包，输出须选未存在的文件名。跨仓交付和日常运行不依赖下列路径。

```powershell
$run = 'assessments/mechanic-coverage/scope_replay.py'
$dir = 'logs/kb/scope162'
$common = @('--seven','artifacts/kb/independent-gdd/run01','--twelve','artifacts/kb/document15/eligible01','--latest','artifacts/kb/precision151/pilot01','--context','artifacts/kb/context152/pilot01','--chains','artifacts/kb/chains160/pilot01','--roles','artifacts/kb/roles161/pilot01')
$natural = 'artifacts/kb/scope162/pilot01'
$strata = 'artifacts/kb/scope162/strata01'
python -B $run history @common --archives artifacts/kb/gdd-v1/raw --baseline logs/kb/roles161/history-release.json --previous logs/kb/roles161/fresh-release.json --output "$dir/check-history.json"
python -B $run fresh @common --batch $natural --seal 680bee91954cd14032e5fb0e852b086fae299bdc3a8a965710c9dc181fd3544b --output "$dir/check-natural.json"
python -B $run fresh @common --strata --natural $natural --batch $strata --seal 870d2b0a28699a4a8386b031dd9c4b8a5f312df17e8ade2bafc9ada3bcdca548 --output "$dir/check-strata.json"
python -B -m unittest discover -s kb/tool/tests -t kb/tool -v
python -B assessments/mechanic-coverage/test_blind_gdd.py -v
```

人工复标使用 [独立标注协议](blind-annotation.md) 和本机 `artifacts/kb/scope162/human01/packet`、`artifacts/kb/scope162/human-strata01/packet`。两个包均为原文和空表，复标人不应阅读本页、预测或开发预标。公开来源仅在本机保留原件和许可。

| 文件 | SHA-256 |
|---|---|
| 首次冻结 scope-reader.json | `359f463a1489d8a832360e362b70d04da014d4c051ca848b2df19561655ff5a0` |
| 首次 history162.json | `bfc867b20c0ff86da381ecddc5264ef921826c34fd24e8de91b7df42f57905a0` |
| 首次 fresh162.json | `c1bd0ea1e8e467ddf9fd86e4462122aca0cbe041814a9acbbfba7f3ee65c3cc1` |
| 首次 strata162.json | `b271f54cf3775383fd8335df432cbed4d6c60c7ca5bbaa8e1f6bf105ff6a31ac` |
| scope-reader.json | `9c07f68b296dc2fc99f0cc22ef01f376a6351a56f6454d1992cfc8e17c21ef56` |
| scope-sources.json | `9a500c64d092756b19d467053e368f56c2ad04f04969fa1d44e0ce2d7f590667` |
| 自然组 manifest.json | `9ca096130b0d0a78ec23d4e61da65940d4828b9e1022097b5d6be33781713ad2` |
| 自然组 sealed.json | `680bee91954cd14032e5fb0e852b086fae299bdc3a8a965710c9dc181fd3544b` |
| strata-sources.json | `867ac113ee92b8ca868487e47d36b0b3a798f904cb8f6af287e6c21fb32e50c9` |
| 分层组 manifest.json | `3e17a347b4c9135d4ee5de99017cd82b09fe9aed00be2b8a0fb9eb912da7f01d` |
| 分层组 sealed.json | `870d2b0a28699a4a8386b031dd9c4b8a5f312df17e8ade2bafc9ada3bcdca548` |
| history162-release.json | `fadc4e6ac2f504890ca287f7c0268baf68e28cbe26302fbf05c71b7ce36d20bb` |
| fresh162-release.json | `3d0c778bb6f6762175ae5f33e617f1801c70b9217a9a5174c22e30809fe72f2f` |
| strata162-release.json | `2111e607cef98d26877aec30062cfd70474485bc54cb6dfffb0197e160d80c95` |
