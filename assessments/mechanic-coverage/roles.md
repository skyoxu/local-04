# 1.6.1 动作对象与控制权检索评测

[使用方法](../../kb/mechanics/roles.md) · [ADR-0063](../../docs/adr/ADR-0063-mechanic-roles.md) · [检索与评分锁](roles-reader.json) · [回放程序](roles_replay.py) · [24 份原稿来源](roles-sources.json) · [1.6.0 基线](chains.md)

**上轮可标的 21 稿中，主机制前三从 10 份增至 19 份。本轮新稿的 23 份可标输入中，两版均为 9 份。** 已知缺口修订有效，尚无陌生项目整体收益证据。原有预标、全部未命中和未定项均保留，未用恢复率替代泛化表现。

## 上轮 24 稿的固定回放

主机制首位从 7/21 到 16/21，前三从 10/21 到 19/21。指南首位 12/24、前三 20/24 均保持。此前 11 份漏检中，8 份首位命中、1 份进入第三位、2 份仍未命中。另有 1 份已命中的 imperivm 从第二位升至首位。下表列出全部原漏检和未定稿。命中按原稿摘要逐条配对。

| 固定版本原稿 | 1.6.0 主项 | 1.6.1 主项 | 变化 | 证据或限制 |
|---|---|---|---|---|
| [JupiterTheWarlock/GGJ2026ByIO](https://github.com/JupiterTheWarlock/GGJ2026ByIO/blob/56b34927ff1b49935fa933f002087ea2f5e30244/GAME_DESIGN.md) | match | auto | 未中 → 首位 | auto |
| [pgsweet/Code-And-Cauldron](https://github.com/pgsweet/Code-And-Cauldron/blob/ab6de2510bc62db95c2585be79ff993a64e93c1d/docs/egdd.md) | production | production | 未定 | program_recipe |
| [1ceshadow/Joker-Card](https://github.com/1ceshadow/Joker-Card/blob/35d1dfa5490fca38b528bd2039da75ab0e773a48/%E6%96%87%E6%A1%A3/GDD.md) | run_build、grid_explore、platform_jump | card_battle | 未中 → 首位 | card_battle |
| [Synapse75/shadows-of-the-andes](https://github.com/Synapse75/shadows-of-the-andes/blob/e79e817a76cbcd94aefc77b8e9d0163853738f92/GDD.md) | production、tactics、logistics | turn_combat、production、tactics | 未中 → 首位 | turn_combat |
| [vincenzo-afk/MOMS-AT-TEMPLE](https://github.com/vincenzo-afk/MOMS-AT-TEMPLE/blob/a70c086f38739f2e731947fd1dcb53a578476455/GAME_DESIGN.md) | grid_place、constraints、branch_choice | topdown_move、constraints、branch_choice | 未中 → 首位 | topdown_move |
| [Boulea7/laser-party-xr](https://github.com/Boulea7/laser-party-xr/blob/2e73e50346ea31e04ad9928c4e684dda0b6c2de8/docs/GDD.md) | match | 空 | 未中 | vr、unresolved_loop |
| [ercasta/blink-idle-rpg](https://github.com/ercasta/blink-idle-rpg/blob/2ec158436c207e873fd62844e00ba195949bb7e7/doc/game-design.md) | orders、production、ranged | auto、production、ranged | 未中 → 首位 | auto |
| [olliezdai13/dubbltake](https://github.com/olliezdai13/dubbltake/blob/55730e37e7ce9c07bd718777b65423f5f3c07135/docs/GAME_DESIGN.md) | constraints、match、grid_explore | constraints、match、grid_explore | 未定 | dub_vote |
| [rafalciecwierz/ashen-contracts](https://github.com/rafalciecwierz/ashen-contracts/blob/33c49b41a24463586b0051b2fb66926cdfd78bf0/docs/GAME_DESIGN.md) | branch_choice、card_battle、production | branch_choice、card_battle、production | 未定 | instant_exploration |
| [Kaedeeeeeeeeee/sendai_glab](https://github.com/Kaedeeeeeeeeee/sendai_glab/blob/6f6358b8c3c972572912a032568dcbe15751ec1b/GDD.md) | 空 | excavation | 未中 → 首位 | excavation |
| [psyinf/seeker](https://github.com/psyinf/seeker/blob/9c3109a668685e16091db3cc7ac973841c5ceb7d/docs/game-design.md) | orders、vehicle、topdown_move | route、topdown_move、vehicle | 未中 → 首位 | route |
| [pzy2000/LoveEmulator](https://github.com/pzy2000/LoveEmulator/blob/1bdfa058ffe23d2728116ce9ba8e0e8d8b44f60d/design.md) | branch_choice、response、schedule | allocation、branch_choice、response | 未中 → 首位 | allocation |
| [AgentLNT/Project-Hero](https://github.com/AgentLNT/Project-Hero/blob/4d4539a575d4b12ffe3ee6baf9a1264e3984fa12/%E8%AE%BE%E8%AE%A1%E6%96%87%E6%A1%A3/%E6%B8%B8%E6%88%8F%E8%AE%BE%E8%AE%A1%E6%96%87%E6%A1%A3.md) | branch_choice、melee、allocation | branch_choice、melee、turn_combat | 未中 → 前三 | turn_combat、continuous_timeline |
| [Sam-Rowe/GorillasBrowserClone](https://github.com/Sam-Rowe/GorillasBrowserClone/blob/33431a554f3be785d463d41dda1500768f0fa6d5/docs/game-design.md) | 空 | 空 | 未中 | unresolved_loop、network_authority |

- 先攻顺序支持 Project-Hero 的 turn_combat 候选，窗口重叠、动作延续和预约仍需确认。Laser Party XR 的场外比分不再推导比赛，VR 缺口保留。GorillasBrowserClone 继续受联机缺口限制。两份都按未中计算。
- 上一批的编程配方、配音投票、即时探索均返回了具体问题。与已有规则独立产生的生产、比赛或分支候选要分开看。little-keep 仍有建设选址问题。固定建筑按钮无法独立证明网格选址。五类边界的复核结论见[使用说明](../../kb/mechanics/roles.md)。
- 1.5.2 首次漏检的五份原稿中，四份主机制继续位于首位。保留未中的 little-keep 和当时的原标签。A2Z 中 Ashen Citadel 的首项仍为单位指挥，随后的候选包含自动战斗，物流退出前三，需按原文核对自动编队和自动攻击的作用域。

## 本轮中英文新来源

从固定修订的公开项目筛选设计原稿，排除既有项目、模板、单项功能说明、转载集合及许可不明材料。按下载摘要排序，每个所有者至多一份，各语言取 12 份。项目根目录均有 MIT 许可。检查此前五源及历次独立 67 稿与当前批次的正文重叠。输入均超过 5,000 字符，至少六个标题。保留原有章节、表格、技术说明与远期规划，未剪成标准化摘要。样本包含系统设计和工程说明占比较高的原稿，不能外推 Steam 的市场分布。

先锁定检索和评分，再按正文及目录预标，封存后才预测。仅传入正文和目录投影，评分与检索进程分离。预标由开发会话完成，尚无独立双人人工签认。以下表格为修复后同稿对照，命中数与首次揭晓相同。

| 输入 | 版本 | 主机制首位 | 主机制前三 | 指南首位 | 指南前三 |
|---|---|---:|---:|---:|---:|
| 中文 12 | 1.6.0 | 2/11 | 3/11 | 8/12 | 8/12 |
| 中文 12 | 1.6.1 | 2/11 | 3/11 | 8/12 | 8/12 |
| 英文 12 | 1.6.0 | 6/12 | 6/12 | 7/12 | 9/12 |
| 英文 12 | 1.6.1 | 6/12 | 6/12 | 7/12 | 9/12 |
| 合计 24 | 1.6.0 | 8/23 | 9/23 | 15/24 | 17/24 |
| 合计 24 | 1.6.1 | 8/23 | 9/23 | 15/24 | 17/24 |

夜市合成原稿采用两件同阶物品合并、完成订单并升级摊位的玩法。现有消除连锁、网格占用均不足以确定主项，预标时即未指定主机制。保留它的实际候选和指南得分。其余 23 份按至少一个可接受目标命中计分，其中 8 份的主机制和指南同时进入前三。德州扑克以卡牌对战、SNAUT 以三维探索作为近似目标，具体玩法适配需独立复核。

### 首次结果与约束复测

1. 首次 1.6.0 与 1.6.1 展开的两组候选列表逐稿相同。两版均有 21 份待复核和 3 份部分支持。评测发现中文在线校园稿明确包含多人在线活动、服务端及客户端同步。两版均未报告联机缺口，3 份方案各有初始化建议，实际未执行，H2 关闭。
2. 保留首次输出后，仅在 1.6.1 增补现有联机缺口的中文表达及其否定、暂缓判断。未修改候选权重、行为关系、预标、样本或评分。修复后该稿为部分支持，仅保留局部三维探索提示，初始化、销毁、结算和组合均为空。Sidewinder 的远期多人表述多出遮蔽记录，早期技术文段中的联机同步仍使该稿保留硬缺口。其余 22 份记录未变。
3. 最终 20 份待复核，4 份部分支持。完整稿依然保守处理旧版支持的英文多人和 VR 要求。Sidewinder 正文将多人列为远期，Wavelength Gems 把 VR 列在创新机会中。两个提示需要人工核实范围。本次未为提高命中而忽略约束。已揭晓材料只作回归，不计为第二轮盲测。

### 逐稿记录

表内均为 1.6.1 复测展开顺序。预标多个目标时接受任意一个。首位也计入前三，表中将第二、三位单列为“前三”。点击项目名可回查固定修订。

| 语言 | 项目与固定原稿 | 主机制预标 | 实际主机制 | 结果 | 指南预标 | 实际指南 | 结果 |
|---|---|---|---|---|---|---|---|
| 中 | [HitokageCMD/cube_update](https://github.com/HitokageCMD/cube_update/blob/d80415239c75af08c130a8653f3ede101e66c8cb/docs/GAME_DESIGN.md) | risk_bank | branch_choice、run_build、circuit_drive | 未中 | roguelike、survival | roguelike、rhythm、rpg | 首位 |
| 中 | [absolve/Project-Sidewinder](https://github.com/absolve/Project-Sidewinder/blob/40067c8b70dac2863ef21b5371a916868b707b29/doc/GAME_DESIGN.md) | vehicle | waves | 未中 | shooter、action-rpg | survival、survivor-arena、tower-defense | 未中 |
| 中 | [coftens/ccitonline](https://github.com/coftens/ccitonline/blob/fabc2b2c29855285d05f91a270996258b9715f16/docs/%E7%AD%96%E5%88%92%E6%A1%88.md) | topdown_move | third_person | 未中 | sandbox、simulation | sports、adventure、puzzle | 未中 |
| 中 | [YiChangChen/merge-night-market](https://github.com/YiChangChen/merge-night-market/blob/34705a0cb6f41b5b45a625fcce3df5bea995398b/_bmad-output/planning-artifacts/gdds/gdd-merge-night-market-2026-11-08/gdd.md) | 未定 | constraints | 未定 | puzzle、simulation、management | puzzle、simulation、survival | 首位 |
| 中 | [felix-lius/Link-Devour](https://github.com/felix-lius/Link-Devour/blob/c6b3e164d9b87d8b57b21a94c091ca8c21b969c7/design/gdd/link-merge-gdd.md) | constraints、route | route、response | 首位 | puzzle | puzzle、strategy、rhythm | 首位 |
| 中 | [yusheng9511/texas_holdem](https://github.com/yusheng9511/texas_holdem/blob/980608e4c6d1352eddda175e50a5918b011ca634/docs/texas-holdem-webgame-design.md) | card_battle | recall、beat_window | 未中 | card-game | strategy、rhythm、memory-game | 未中 |
| 中 | [busyguy-miskin/tanko](https://github.com/busyguy-miskin/tanko/blob/ae7b6d75f0aa608a47619b6c6ce77273e42f7e9e/docs/game-design.md) | waves | melee、projectile、ranged | 未中 | tower-defense、strategy | strategy、tower-defense、memory-game | 首位 |
| 中 | [EVEngine/rpg-classic](https://github.com/EVEngine/rpg-classic/blob/a97440438ac1df56d748e0f79513d87f56bf7248/docs/06-game-design.md) | turn_combat | turn_combat | 首位 | rpg | rpg、skill-arcade、party-rpg | 首位 |
| 中 | [zerob13/baby-type-game](https://github.com/zerob13/baby-type-game/blob/17400e450c62db3772135220ee2e83db64c49d3a/docs/game-design.md) | typing | response、recall、beat_window | 未中 | adventure | adventure、rhythm、simulation | 首位 |
| 中 | [green-heart-group/dark-forest-game](https://github.com/green-heart-group/dark-forest-game/blob/be8d840b58399ff9c1df21e4a3d8dece2ca4497a/docs/design/game-design.md) | tactics、deduction | vehicle、tactics | 前三 | grand-strategy、strategy、turn-based-tactics | strategy、turn-based-tactics、racing | 首位 |
| 中 | [bscbai/token-wars](https://github.com/bscbai/token-wars/blob/1a0058594802cc8e840cefa9d29ff90848f45b67/token-wars/docs/game-design.md) | production | market、melee、ranged | 未中 | idle-incremental | strategy、management、fighting | 未中 |
| 中 | [znlgis/mathmindforge](https://github.com/znlgis/mathmindforge/blob/7a1187f1c877856ab4912871651ae50be4364259/docs/01-%E4%BA%A7%E5%93%81%E4%B8%8E%E7%8E%A9%E6%B3%95%E8%AE%BE%E8%AE%A1.md) | constraints | circuit_drive、recall、grid_place | 未中 | puzzle | puzzle、memory-game、adventure | 首位 |
| 英 | [TomWoodling/atrogame_copilot](https://github.com/TomWoodling/atrogame_copilot/blob/bda0b55ba2ad0a3141a85a20563bff628641e5bf/game-design-document.md) | third_person | branch_choice | 未中 | adventure | adventure、management、visual-novel | 首位 |
| 英 | [geofast-games/geofast-landing-page](https://github.com/geofast-games/geofast-landing-page/blob/41b0c2bf6dc6b7e88ed640b390dd180dadaa4083/game-design-document.md) | turn_combat | branch_choice、timing、market | 未中 | strategy、turn-based-tactics | management、first-person-shooter、shooter | 未中 |
| 英 | [Gourav-Shetty/aetherfall](https://github.com/Gourav-Shetty/aetherfall/blob/bd7d18580f1195d9b08bacd727eb60bd8d6f35a6/docs/GAMEPLAY.md) | melee | melee | 首位 | action-rpg、rpg | rpg、adventure、fighting | 首位 |
| 英 | [kolodkin/heroes-of-talisman](https://github.com/kolodkin/heroes-of-talisman/blob/24f347b05f6dac32d6411bcfa5e198ef5a0359a6/docs/gameplay.md) | turn_combat | turn_combat、card_battle | 首位 | board-game | party-rpg、card-game | 未中 |
| 英 | [Abdulmalek-Agents/lumen-isles](https://github.com/Abdulmalek-Agents/lumen-isles/blob/47ce9bc5db97cffac3d6cd06f004d32922831a2d/docs/02_GAME_DESIGN_DOCUMENT.md) | photography | photography | 首位 | adventure | rpg、adventure | 前三 |
| 英 | [Arpit-Mahala1/CARDHAVEN](https://github.com/Arpit-Mahala1/CARDHAVEN/blob/c13fdffce8290cb1abadc6629ae766c44aeafc9b/GAME_DESIGN_DOCUMENT.md) | card_battle、run_build | run_build、card_battle、turn_combat | 首位 | card-game、roguelike | roguelike、strategy、card-game | 首位 |
| 英 | [nwesterhausen/elementalist](https://github.com/nwesterhausen/elementalist/blob/2162c73596b6aeaa10607d50b2daaf24518403cf/design_notes/game_design_document.md) | run_build | topdown_move、recall、projectile | 未中 | roguelike、action-rpg、bullet-hell | roguelike、rpg、action-rpg | 首位 |
| 英 | [mimelator/wavelength-lore-prototype](https://github.com/mimelator/wavelength-lore-prototype/blob/99967ce6e9832c77c4f133c0fcfe382215ffbb0e/docs/WAVELENGTH_GEMS_GAME_DESIGN_DOCUMENT.md) | cascade | cascade、constraints | 首位 | match-3、puzzle | puzzle、match-3 | 首位 |
| 英 | [rodneygauna/astro-moments](https://github.com/rodneygauna/astro-moments/blob/f7f9d3cfaba3b17b37d9b7a1ead5706e3780b797/docs/ASTRO_MOMENTS_GAME_DESIGN_DOCUMENT.md) | vehicle | market、platform_jump、risk_bank | 未中 | skill-arcade | management、action-platformer、board-game | 未中 |
| 英 | [Josephblt/patch-notes](https://github.com/Josephblt/patch-notes/blob/47c4385640fa6c9b3648c2f4abf521c71db9c62c/GAME_DESIGN_DOCUMENT.md) | branch_choice | card_battle、disguise、timing | 未中 | card-game、text-based | puzzle、stealth、card-game | 前三 |
| 英 | [mattmaniak/tales_of_soplicowo](https://github.com/mattmaniak/tales_of_soplicowo/blob/5d694d3cfcad7aa7003a3dbb219016de515f4a1d/docs/game/game_design_document.md) | branch_choice | branch_choice、melee | 首位 | adventure、rpg | adventure、rpg、fighting | 首位 |
| 英 | [Vintersong/love2d-RGB](https://github.com/Vintersong/love2d-RGB/blob/087d0624a44f1658b07e08eee8a2460f12873cae/DESIGN_DOC.md) | run_build、aim_evade | ranged、projectile、branch_choice | 未中 | bullet-hell、roguelike | roguelike、shooter、bullet-hell | 首位 |

### 为什么新稿没有增长

新增关系在本轮 24 稿中没有形成可用于主项排序的完整证据。1.6.1 的九次主命中都来自已有能力。以下按硬缺口优先、再检查目标是否在 14 条可参与排序的新关系中、最后检查证据的顺序，对 14 份未中稿互斥归组。分组用于解释，不能证明移除某一限制就能恢复命中。

| 未中稿数 | 归组 | 核查结果 |
|---:|---|---|
| 3 | 硬缺口 | 校园多人、载具战斗及国家回合战斗均报告联机需求。另有一份 VR 缺口的三消稿已命中 |
| 9 | 目标不在新增关系中 | 三维探索、局内构筑、载具采集、分支结果、答题塔防、字符输入、挂机产出、约束解谜、风险撤离各一份。既有主项存在，当前证据未排入前三 |
| 2 | 目标相关，未形成完整关系 | RGB 有自动射击与冲刺，但缺少本版直接识别的闪避动作。德州扑克的发牌、下注和比牌分散，既有出牌结算规则不适合直接套用 |

下一步建议先区分当前必需、远期预留和否定范围，并将“缺口识别正确性”与“主项召回”单独打分。再针对反复出现的局内构筑、驾驶与采集、资源产出等补充正反样本。对合成、扑克和编程配方先审核标签与八维适用性。建议新一轮同时保留自然抽样和按机制分层的未见样本，分别报告结果。

## 全量配对评测

单元格为前三命中（首位命中）。末列按相同正文比较两版展开结果。规则和展开都含动作关系。前者不开启混合检索。输入数包含未标项，得分分母只取该维度有标签的稿件。GLB 开头与全文、GDI 和其有据子集存在复用，不将分组合并为全局准确率。

| 输入与总数 | 指标 | 1.6.0 展开 | 1.6.1 规则 | 1.6.1 展开 | 展开前三得失 |
|---|---|---:|---:|---:|---|
| 新来源 24 | 主机制 | 9/23（8/23） | 8/23（7/23） | 9/23（8/23） | 无变化 |
| 新来源 24 | 指南 | 17/24（15/24） | 17/24（15/24） | 17/24（15/24） | 无变化 |
| 1.6.0 外部稿 24 | 主机制 | 10/21（7/21） | 19/21（14/21） | 19/21（16/21） | 增 9，失 0 |
| 1.6.0 外部稿 24 | 指南 | 20/24（12/24） | 19/24（12/24） | 20/24（12/24） | 无变化 |
| 1.5.2 外部稿 12 | 主机制 | 11/12（9/12） | 11/12（9/12） | 11/12（9/12） | 无变化 |
| 1.5.2 外部稿 12 | 指南 | 11/12（4/12） | 11/12（4/12） | 11/12（4/12） | 无变化 |
| 1.5.1 外部稿 12 | 主机制 | 10/12（8/12） | 10/12（8/12） | 10/12（8/12） | 无变化 |
| 1.5.1 外部稿 12 | 指南 | 12/12（8/12） | 12/12（8/12） | 12/12（8/12） | 无变化 |
| 1.5.0 外部稿 12 | 主机制 | 10/12（6/12） | 10/12（6/12） | 10/12（6/12） | 无变化 |
| 1.5.0 外部稿 12 | 指南 | 9/12（7/12） | 9/12（7/12） | 9/12（7/12） | 无变化 |
| 首批七稿 7 | 主机制 | 6/6（6/6） | 5/6（5/6） | 5/6（5/6） | 增 0，失 1 |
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

- 首批七稿有 6 份主机制标签。[Paper Star 第 53、68、92、105 行](https://github.com/PaperStar/GDD/blob/7269501b81a4db9496bc23308e2285a0599b3cef/README.md#L53) 同时包含联机合作、乱斗和单机自由模式。新增中文联机约束触发后，全文按部分支持处理，两种视图只保留局部几何提示，主机制从 6/6 降到 5/6。此项确实损失一次召回，仍计在分母内。后续应分模式检索并保留联机约束。其他历史稿没有原首位或前三命中丢失。
- A2Z 的首位主机制、可用性、拓扑、八维完整各 100/100，辅助项 50/50。GLB 的五份历史修复全部保留，全文主机制前三 25/37，单项 6/9。GLB 全文的规则视图首位比展开多一份，指南前三少一份。20 个负例在两种视图均未召回主机制或指南。
- 1.5.1 技术字段最小反例及其长稿末尾版本均无误召回，qiao-ai-game1 与 scrap-breaker 保留战棋和物流。24 个兼容性探针通过，23 条策略对应的 34 个组合均要求宿主确认，H2 关闭。

## 复现和材料边界

根目录下使用 Python 3.12.10。需具备[上一版](chains.md)的原始归档和批次、上次锁定的两份结果与本轮输入。旧版 20 份成绩本次均重跑并逐字节对齐。下列命令向新文件输出，不覆盖已有证据。原稿及人工复标包仅存本机。公开来源表保留许可、固定路径和下载摘要。ccitonline 与 Link-Devour 的原始字节经 UTF-8 与 LF 规范化后对应评测正文，其余 22 份与下载字节一致。

```powershell
$run = 'assessments/mechanic-coverage/roles_replay.py'
$dir = 'logs/kb/roles161'
$common = @('--seven','artifacts/kb/independent-gdd/run01','--twelve','artifacts/kb/document15/eligible01','--latest','artifacts/kb/precision151/pilot01','--context','artifacts/kb/context152/pilot01','--chains','artifacts/kb/chains160/pilot01')
$seal = '37454cd425fc66c784d4cfd3051ab3c85799aa557be1a9860fff3461499b79c9'
python -B $run history @common --archives artifacts/kb/gdd-v1/raw --baseline logs/kb/chains160/history160-final.json --previous logs/kb/chains160/fresh160-final.json --output "$dir/check-history.json"
python -B $run fresh @common --batch artifacts/kb/roles161/pilot01 --seal $seal --output "$dir/check-fresh.json"
python -B -m unittest discover -s kb/tool/tests -t kb/tool -v
python -B assessments/mechanic-coverage/test_blind_gdd.py -v
```

人工复标使用 `artifacts/kb/roles161/human01` 中的空白 packet 与标注说明。该包与预标包的正文已逐份核对。复标人不应接触本报告、预标答案和预测。正式签认需要按[独立标注协议](blind-annotation.md)另行完成。

| 文件 | SHA-256 |
|---|---|
| 首次揭晓的 blind-first/roles-reader.json | `e3a98fe8870f492d760a098cd6dbf62d570578f37745275d00a2b34490d2e019` |
| roles-sources.json | `c63980c4a7c8427933681df847e4438a0bf37cf0c7e95ab1a2dc9f1e64e1fe75` |
| manifest.json | `590ac70ec5c71fbf1442041c47d7d609d6f028ca3c8db1438679e21aa4a16d07` |
| roles-reader.json | `06152e94393e1ba30881ff5b8d493c2269fff8d679cc00883266f3c59d6064ad` |
| sealed.json | `37454cd425fc66c784d4cfd3051ab3c85799aa557be1a9860fff3461499b79c9` |
| history-release.json | `06231b1eb96ebab0376ade0e7d11f7cdfea35ffa3d4662726ebe03d261c4355a` |
| fresh.json | `2dc8c145b327a02fe4984bed3d4549e3b6f065a9535be6cb1d7161ef0cfa5098` |
| fresh-release.json | `f0b965532c6c37d5ffc0bae616de6ffcca33d4d36de3a37bb98bbaaeaacb0f87` |
