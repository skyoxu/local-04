# 1.5.3 文档解析与 1.6.0 行为链检索评测

[使用方法](../../kb/mechanics/chains.md) · [设计决策及 newrouge 参考](../../docs/adr/ADR-0062-mechanic-chains.md) · [固定回归](chains-regression.json) · [24 份新来源](chains-sources.json) · [回放程序](chains_replay.py) · [检索与评分锁](chains-reader.json) · [上一版报告](context.md)

**上轮漏检的五稿中，四稿的主机制回到首位。新来源上的主机制前三仍为 10/21。** 两版改动支持修正已知误召回和部分跨句检索。现有数据尚不能证明对陌生整稿有普遍提升。所有结果供人工复核，H2 保持关闭。

## 上轮五稿固定回归

五稿来自 1.5.2 首次揭晓时的完整漏检集合。保留正文摘要、当时标签、原有顺序和需排除的干扰项，未重标或从十二稿分母中删除。表内为展开视图的完整主候选顺序。

| 项目与固定原稿 | 可接受主项 | 1.5.2 | 1.5.3 | 1.6.0 | 原文证据与边界 |
|---|---|---|---|---|---|
| [Issac0205/wobang-son-academician](https://github.com/Issac0205/wobang-son-academician/blob/3632a3c6b87627ef1df2baed80b6e9c9f8f6237e/docs/GDD.md) | allocation | beat_window | 空 | allocation | 只用每月重置、行动与精力消耗支持分配。原文第 720 行。 |
| [CNSleepybear/Soul-Sanctuary-Depth-Fishing](https://github.com/CNSleepybear/Soul-Sanctuary-Depth-Fishing/blob/b6653939f51b46bf24dfe561eeafe8b0601e8659/docs/GDD.md) | timing | beat_window | timing | timing | 编号项与小数时间窗重新连通。钓鱼收线响应提示，未按音游或平台跳跃处理。 |
| [BaseOrange/KNOCKNIGHT](https://github.com/BaseOrange/KNOCKNIGHT/blob/15e066d2e6c50322b81c4bef6c6da10d2b3ae841/docs/GDD.md) | deduction、branch_choice | run_build、recall、waves | run_build | deduction、run_build | 第 158 行的对象、观察和矛盾信息支持鉴别。指南仍缺策略。 |
| [RandomNameORG/meowmine](https://github.com/RandomNameORG/meowmine/blob/df3d74101cf78d9396d8cbd18e133d9d1401fe69/docs/GAME_DESIGN.md) | production、market | constraints | 空 | market、production | 第 455 行的交易和第 304 行的产出同时提供证据。 |
| [CliveSchotter/little-keep](https://github.com/CliveSchotter/little-keep/blob/d2df6eaa00c68f294bad51d5e4e0cd704b3427a6/GAME_DESIGN.md) | grid_explore、grid_place | waves、beat_window | waves | waves | 第 36 至 38 行支持采集入库与升级。缺少自主选址或相邻格揭示的依据，保留未命中。 |

这十二稿的主机制首位从 5 份增至 6 份，再增至 9 份。前三从 7 份增至 8 份，再增至 11 份。指南前三从 9 份增至 11 份。little-keep 的建设只触发选址澄清，原标签仍计失败。KNOCKNIGHT 主机制已命中，策略指南仍未命中。解析层去掉了错误提示后，有些输入会暂时没有候选。

## 24 份新稿首次揭晓与修复后复测

每个项目来自不同仓库和所有者。按完整设计稿、固定修订、许可、语言和重复性筛选，按摘要取样。24 份均为 MIT 项目，每份超过 5,000 字符，至少 6 个 Markdown 标题。排除旧来源项目，做正文重叠检查。与此前 7 + 12 + 12 + 12 份项目另行比对。项目多来自 GitHub，不能据此估算 Steam 的类型分布或线上准确率。

首次预测前冻结检索、评分和样本，读稿后独立于预测完成模型预标并封存。预测子进程只接收投影与正文，使用临时目录和 Python 隔离选项。标签、文件名、项目清单和预期结果不传入子进程。未做操作系统级沙箱隔离。模型预标尚无独立双人签认，后续不得重复计为全新盲测。

| 阶段与视图 | 主机制首位 | 主机制前三 | 指南首位 | 指南前三 | 契约核查 |
|---|---:|---:|---:|---:|---|
| 首次 1.5.2 展开 | 7/21 | 10/21 | 11/24 | 21/24 | 1 稿失败，保留旧行为 |
| 首次 1.5.3 展开 | 7/21 | 10/21 | 12/24 | 21/24 | 同一稿失败 |
| 首次 1.6.0 展开 | 7/21 | 10/21 | 12/24 | 21/24 | 同一稿失败 |
| 修复后 1.5.3 展开 | 7/21 | 10/21 | 12/24 | 20/24 | 通过 |
| 修复后 1.6.0 展开 | 7/21 | 10/21 | 12/24 | 20/24 | 通过 |
| 其中中文 12 稿 | 4/12 | 5/12 | 6/12 | 11/12 | 10 份待复核，1 份部分支持，1 份未确定 |
| 其中英文 12 稿 | 3/9 | 5/9 | 6/12 | 9/12 | 11 份待复核，1 份未确定 |

- 首次正式校验停在旧版的 `gap bypass`。保留冻结版本和原输出，以原评分函数单列首次原始分数。三个版本在 GorillasBrowserClone 的技术章节识别到联机权威缺口时，混合检索已加入 3 个主项和 3 个指南。状态为部分支持，无组合、生命周期接线或 H2 授权。旧版参考列仍带有这项失败。
- 1.5.3 和 1.6.0 已先检查全文硬需求，再判断是否允许扩展。校验允许仅有 `unresolved_loop` 时留下类型提示，联机与设备等硬缺口仍禁止扩展。修复后仅该稿的展开候选、缺口与状态改变，主机制仍未中，移除原来碰巧命中的指南。规则视图未变。未根据揭晓结果调整关键词、权重、排序或标签。
- alongjourney 移除泛节奏干扰后，生存指南升到首位。1.6.0 在三份新稿中识别出行为链。xiuxian-pawnshop 的市场交易升到鉴别之前，两项均在可接受集合内。LoveEmulator 和 Project-Hero 已有的选择分支得到支持，仍未命中对应目标。两版在这批稿件中命中同样的 10 份主机制和 20 份指南。
- 主机制目标已确定的 21 稿中有 10 稿的两项指标同时命中前三。其余 3 稿的主项映射在揭晓前即未定，保留实际返回值并全部计入指南分母。暂不将它们当作命中或负例。

### 逐稿复测

项目名链接到对应修订的原文。候选按顺序列出。首位也计入前三，表中单独标出第二、三位的命中。预标一栏的多个目标为任选其一。

| 语言 | 项目与原文 | 主机制预标 | 1.6.0 主机制 | 结果 | 指南预标 | 1.6.0 指南 | 结果 |
|---|---|---|---|---|---|---|---|
| 中 | [Kaedeeeeeeeeee/sendai_glab](https://github.com/Kaedeeeeeeeeee/sendai_glab/blob/6f6358b8c3c972572912a032568dcbe15751ec1b/GDD.md) | excavation | 空 | 未中 | adventure、simulation | adventure | 首位 |
| 中 | [1ceshadow/Joker-Card](https://github.com/1ceshadow/Joker-Card/blob/35d1dfa5490fca38b528bd2039da75ab0e773a48/%E6%96%87%E6%A1%A3/GDD.md) | card_battle | run_build、grid_explore、platform_jump | 未中 | card-game | card-game、roguelike、text-based | 首位 |
| 中 | [Boulea7/laser-party-xr](https://github.com/Boulea7/laser-party-xr/blob/2e73e50346ea31e04ad9928c4e684dda0b6c2de8/docs/GDD.md) | aim_evade | match | 未中 | party-game、skill-arcade | simulation、party-game、sports | 前三 |
| 中 | [XXiaer/xiuxian-pawnshop](https://github.com/XXiaer/xiuxian-pawnshop/blob/977e9b3b762603568efd4476b94126e73f9de139/docs/GDD.md) | deduction、market | market、deduction、run_build | 首位 | management、simulation | adventure、management、roguelike | 前三 |
| 中 | [jsworks2k25/alongjourney](https://github.com/jsworks2k25/alongjourney/blob/08ee2caa9f07c69908cc527af341100c9a3fe5c3/docs/GDD.md) | survival_cycle、waves、route | route、waves、branch_choice | 首位 | survival、tower-defense | survival、tower-defense、strategy | 首位 |
| 中 | [Synapse75/shadows-of-the-andes](https://github.com/Synapse75/shadows-of-the-andes/blob/e79e817a76cbcd94aefc77b8e9d0163853738f92/GDD.md) | turn_combat、orders | production、tactics、logistics | 未中 | grand-strategy、strategy | simulation、strategy、idle-incremental | 前三 |
| 中 | [AnonNetizen/wasd](https://github.com/AnonNetizen/wasd/blob/9776a46e900f89edd88e25b0d95bd74d3c8cde36/docs/%E6%B8%B8%E6%88%8F%E8%AE%BE%E8%AE%A1%E6%96%87%E6%A1%A3.md) | ranged、run_build、topdown_move | run_build、aim_evade、topdown_move | 首位 | shooter、roguelike | bullet-hell、rpg、roguelike | 前三 |
| 中 | [AgentLNT/Project-Hero](https://github.com/AgentLNT/Project-Hero/blob/4d4539a575d4b12ffe3ee6baf9a1264e3984fa12/%E8%AE%BE%E8%AE%A1%E6%96%87%E6%A1%A3/%E6%B8%B8%E6%88%8F%E8%AE%BE%E8%AE%A1%E6%96%87%E6%A1%A3.md) | turn_combat | branch_choice、melee、allocation | 未中 | turn-based-tactics、party-rpg | rpg、adventure、board-game | 未中 |
| 中 | [pzy2000/LoveEmulator](https://github.com/pzy2000/LoveEmulator/blob/1bdfa058ffe23d2728116ce9ba8e0e8d8b44f60d/design.md) | allocation | branch_choice、response、schedule | 未中 | life-sim、simulation | simulation、strategy、skill-arcade | 首位 |
| 中 | [cccyyywqq/dushi-jianxiu-lu](https://github.com/cccyyywqq/dushi-jianxiu-lu/blob/2f798e7af1b0862c3348dbe6ddcdad6e7faac6ee/%E6%B8%B8%E6%88%8F%E7%AD%96%E5%88%92%E6%A1%88.md) | melee、allocation | allocation、melee、branch_choice | 首位 | rpg、action-rpg | rpg、strategy、adventure | 首位 |
| 中 | [lzitong01-wq/danzhu-game](https://github.com/lzitong01-wq/danzhu-game/blob/49feb0e7d69d0254d8091dea74c57146cc039dc4/docs/DESIGN.md) | projectile、run_build | timing、branch_choice、run_build | 前三 | roguelike、skill-arcade | roguelike、rpg、skill-arcade | 首位 |
| 中 | [JupiterTheWarlock/GGJ2026ByIO](https://github.com/JupiterTheWarlock/GGJ2026ByIO/blob/56b34927ff1b49935fa933f002087ea2f5e30244/GAME_DESIGN.md) | turn_combat、auto | match | 未中 | text-based、strategy | adventure、strategy、fighting | 前三 |
| 英 | [off-grid-ai/game-of-crowns](https://github.com/off-grid-ai/game-of-crowns/blob/6dede11b5d24a7fedfa1c690e953e2ec519b0fe6/GAME_DESIGN.md) | orders、branch_choice | branch_choice、topdown_move | 首位 | grand-strategy、strategy | adventure、fighting、grand-strategy | 前三 |
| 英 | [olliezdai13/dubbltake](https://github.com/olliezdai13/dubbltake/blob/55730e37e7ce9c07bd718777b65423f5f3c07135/docs/GAME_DESIGN.md) | 未定 | constraints、match、grid_explore | 无标 | party-game | party-game、sports | 首位 |
| 英 | [vincenzo-afk/MOMS-AT-TEMPLE](https://github.com/vincenzo-afk/MOMS-AT-TEMPLE/blob/a70c086f38739f2e731947fd1dcb53a578476455/GAME_DESIGN.md) | topdown_move | grid_place、constraints、branch_choice | 未中 | simulation | adventure、visual-novel、puzzle | 未中 |
| 英 | [rafalciecwierz/ashen-contracts](https://github.com/rafalciecwierz/ashen-contracts/blob/33c49b41a24463586b0051b2fb66926cdfd78bf0/docs/GAME_DESIGN.md) | 未定 | branch_choice、card_battle、production | 无标 | rpg、idle-incremental、text-based | rpg、adventure、idle-incremental | 首位 |
| 英 | [Rrollan/imperivm](https://github.com/Rrollan/imperivm/blob/aca6a5c6bcbc283fe4433946ac3eaeeefd0e3e6b/GAME_DESIGN.md) | card_battle | turn_combat、card_battle、risk_bank | 前三 | card-game | card-game、rpg、party-rpg | 首位 |
| 英 | [o92design/MilitaryCoordination](https://github.com/o92design/MilitaryCoordination/blob/2a6284f3c2d1d57c75f00482a777bf892133322c/docs/GAME_DESIGN.MD) | orders | orders、branch_choice、risk_bank | 首位 | strategy、simulation | simulation、strategy、management | 首位 |
| 英 | [Bogay/cube-harvest](https://github.com/Bogay/cube-harvest/blob/e4cf695124cae2fca26bd7ad0c2545d463c84e55/docs/GDD.md) | production、logistics | production、logistics、orders | 首位 | management、simulation、factory | management、factory、idle-incremental | 首位 |
| 英 | [alacrity-ai/shipwright-survivors](https://github.com/alacrity-ai/shipwright-survivors/blob/f91d3527eeb79b46c6e38f01a0f4a26e71d55c18/GDD.md) | run_build | branch_choice、run_build、ranged | 前三 | roguelike、survivor-arena | adventure、roguelike、survival | 前三 |
| 英 | [pgsweet/Code-And-Cauldron](https://github.com/pgsweet/Code-And-Cauldron/blob/ab6de2510bc62db95c2585be79ff993a64e93c1d/docs/egdd.md) | 未定 | production | 无标 | puzzle、experimental | factory、survival、idle-incremental | 未中 |
| 英 | [Sam-Rowe/GorillasBrowserClone](https://github.com/Sam-Rowe/GorillasBrowserClone/blob/33431a554f3be785d463d41dda1500768f0fa6d5/docs/game-design.md) | projectile、turn_combat | 空 | 未中 | skill-arcade、strategy | 空 | 未中 |
| 英 | [psyinf/seeker](https://github.com/psyinf/seeker/blob/9c3109a668685e16091db3cc7ac973841c5ceb7d/docs/game-design.md) | route | orders、vehicle、topdown_move | 未中 | adventure、sandbox、simulation | adventure、management、simulation | 首位 |
| 英 | [ercasta/blink-idle-rpg](https://github.com/ercasta/blink-idle-rpg/blob/2ec158436c207e873fd62844e00ba195949bb7e7/doc/game-design.md) | auto | orders、production、ranged | 未中 | auto-battler、idle-incremental、party-rpg | rpg、simulation、idle-incremental | 前三 |

## 全部评测回放

新来源列使用修复后复测。1.5.2 为固定旧版。1.6.0 的规则和展开均使用行为链，1.5.3 展开用于单独观察解析效果。单元格为前三命中（首位命中）。得失按同稿比较 1.6.0 与 1.5.2 的展开结果。输入总数含无标输入，指标分母只含有相应预标的输入。GDI 子集与 GDI、GLB 开头与全文存在重叠，各行不得累加估算整体准确率。

| 输入与总数 | 指标 | 1.5.2 展开 | 1.5.3 展开 | 1.6.0 规则 | 1.6.0 展开 | 展开前三得失 |
|---|---|---:|---:|---:|---:|---|
| 新来源复测 24 | 主机制 | 10/21（7/21） | 10/21（7/21） | 10/21（6/21） | 10/21（7/21） | 无变化 |
| 新来源复测 24 | 指南 | 21/24（11/24） | 20/24（12/24） | 19/24（12/24） | 20/24（12/24） | 增 0，失 1 |
| 1.5.2 外部稿 12 | 主机制 | 7/12（5/12） | 8/12（6/12） | 11/12（9/12） | 11/12（9/12） | 增 4，失 0 |
| 1.5.2 外部稿 12 | 指南 | 9/12（4/12） | 9/12（4/12） | 11/12（4/12） | 11/12（4/12） | 增 2，失 0 |
| 1.5.1 外部稿 12 | 主机制 | 9/12（7/12） | 9/12（7/12） | 10/12（8/12） | 10/12（8/12） | 增 1，失 0 |
| 1.5.1 外部稿 12 | 指南 | 12/12（8/12） | 12/12（8/12） | 12/12（8/12） | 12/12（8/12） | 无变化 |
| 1.5.0 外部稿 12 | 主机制 | 10/12（6/12） | 10/12（6/12） | 10/12（6/12） | 10/12（6/12） | 无变化 |
| 1.5.0 外部稿 12 | 指南 | 9/12（7/12） | 9/12（7/12） | 9/12（7/12） | 9/12（7/12） | 无变化 |
| 首批七稿 7 | 主机制 | 6/6（6/6） | 6/6（6/6） | 6/6（6/6） | 6/6（6/6） | 无变化 |
| 首批七稿 7 | 指南 | 5/6（4/6） | 5/6（4/6） | 5/6（4/6） | 5/6（4/6） | 无变化 |
| A2Z 100 | 主机制 | 100/100（100/100） | 100/100（100/100） | 100/100（100/100） | 100/100（100/100） | 无变化 |
| A2Z 100 | 指南 | 100/100（98/100） | 100/100（98/100） | 100/100（98/100） | 100/100（98/100） | 无变化 |
| GLB 全文 51 | 主机制 | 25/37（17/37） | 25/37（17/37） | 25/37（18/37） | 25/37（17/37） | 无变化 |
| GLB 全文 51 | 指南 | 29/41（21/41） | 29/41（21/41） | 28/41（21/41） | 29/41（21/41） | 无变化 |
| GLB 开头 51 | 主机制 | 20/37（17/37） | 20/37（17/37） | 20/37（17/37） | 20/37（17/37） | 无变化 |
| GLB 开头 51 | 指南 | 31/41（21/41） | 31/41（21/41） | 28/41（20/41） | 31/41（21/41） | 无变化 |
| GLB 单项 21 | 主机制 | 6/9（5/9） | 6/9（5/9） | 6/9（5/9） | 6/9（5/9） | 无变化 |
| GLB 单项 21 | 指南 | 7/8（5/8） | 7/8（5/8） | 7/8（5/8） | 7/8（5/8） | 无变化 |
| GDI 152 | 主机制 | 16/40（14/40） | 16/40（14/40） | 14/40（12/40） | 16/40（14/40） | 无变化 |
| GDI 152 | 指南 | 70/141（49/141） | 70/141（49/141） | 36/141（28/141） | 70/141（49/141） | 无变化 |
| GDI 有据子集 152 | 主机制 | 14/19（12/19） | 14/19（12/19） | 13/19（11/19） | 14/19（12/19） | 无变化 |
| GDI 有据子集 152 | 指南 | 52/79（36/79） | 52/79（36/79） | 35/79（27/79） | 52/79（36/79） | 无变化 |
| OGM 223 | 主机制 | 20/37（20/37） | 20/37（20/37） | 19/37（19/37） | 20/37（20/37） | 无变化 |
| OGM 223 | 指南 | 62/219（56/219） | 62/219（56/219） | 56/219（53/219） | 62/219（56/219） | 无变化 |
| 自编短稿 16 | 主机制 | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） | 无变化 |
| 自编短稿 16 | 指南 | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） | 无变化 |

- 对比 1.5.2，所有历史分组的首位和前三均无原命中丢失。除了上轮五稿，1.5.1 外部稿中的 DesktopRanch 增加了周期产出首位命中。它仍返回节奏候选，存在继续消歧的空间。命中稳定不代表列表完全相同。A2Z、GLB 全文、开头和单项分别有 4、5、1 和 3 份主机制或指南顺序或成员发生变化。
- A2Z 首位主机制、可用性、拓扑和八维完整各 100/100，辅助项 50/50。GLB 全文 25/37、单项 6/9，保留了 1.5.2 找回的五项。GLB 全文开启混合扩展时首位少于规则视图一份，前三持平。原有 20 份负例在两个新版本的两种视图均无主机制和指南。
- 1.5.1 的技术字段最小反例及长文末尾反例未触发回合战斗。qiao-ai-game1 仍有第二位战棋，scrap-breaker 仍首推物流。24 项兼容性探针符合预期。23 条策略对应的 34 个组合均需人工确认。

## 1.6.1 建议

1. **先处理动作和对象的关系。** 对 Joker-Card 核实出牌与牌效，对 Blink Idle RPG 和 GGJ2026ByIO 区分玩家布阵、自动战斗、裁判结算和玩家逐回合下令。对 MOMS-AT-TEMPLE 区分地面格子与玩家放置，对 Laser Party XR 区分比分与瞄准闪避。为每条新增依据配同词异义的反例，维持 VR 和联机限制。
2. **补已有主项的连续证据。** 对 LoveEmulator 关联月份、预算与扣费，比较它与可选剧情分支的主次。对 seeker 关联路线、目的地与抵达，对 sendai_glab 核实采样、深度与挖掘。先限定同一参与者、对象和章节，再考虑放宽证据距离。GorillasBrowserClone 保留硬缺口测试，独立评估离线片段，完整稿不绕过联机限制。
3. **对边界案例先复标再扩表。** Shadows of the Andes 和 Project-Hero 需要分别核实节点指挥、战术移动与连续时间队列。little-keep 优先核实固定点建设能否由现有骨架和变体表达。Code-And-Cauldron、dubbltake、ashen-contracts 分别需要确认编程配方、配音投票和即时探索的主项适用性。只有反复出现且确实缺少表达能力的玩法，才建议新增机制或变体。

以上 11 份未命中和 3 份未定应原样保留，允许另建有理由的人工复标版本。下一轮以未见项目另作盲测，分别报告可标率、首位、前三、误召回和硬缺口。已知稿的改善不折算成新来源收益。

## 复现与证据

本地在仓库根目录使用 Python 3.12.10。前置为[上一轮复现流程](context.md)所需原始归档、四批独立整稿和本轮本地包。十个旧评测与 1.5.0、1.5.1、1.5.2 各两份报告已按原参数重跑，16 份结果与上次逐字节一致。下面示例复用其中两份冻结文件并写新路径。重复运行请换输出名。

```powershell
$dir = 'logs/kb/chains160'
$run = 'assessments/mechanic-coverage/chains_replay.py'
$common = @('--seven','artifacts/kb/independent-gdd/run01','--twelve','artifacts/kb/document15/eligible01','--latest','artifacts/kb/precision151/pilot01','--context','artifacts/kb/context152/pilot01')
$seal = '9db627d856578914ceaed43703fffe11b41ae9603e88bf046f53615ecd7e94a3'
foreach ($edition in @('1.5.3','1.6.0')) {
    python -B $run --edition $edition history @common --archives artifacts/kb/gdd-v1/raw --baseline "$dir/history152.json" --previous "$dir/twelve152.json" --output "$dir/check-history-$edition.json"
    python -B $run --edition $edition fresh @common --batch artifacts/kb/chains160/pilot01 --seal $seal --output "$dir/check-fresh-$edition.json"
}
python -B -m unittest discover -s kb/tool/tests -t kb/tool -v
python -B assessments/mechanic-coverage/test_blind_gdd.py -v
```

来源清单按 UTF-8、LF 正文计算摘要。MilitaryCoordination 与 shipwright-survivors 的下载原件带 CRLF，按上述方式规范化后相符，其余 22 份原件已相符。固定修订、路径、许可和完整摘要见来源清单。原件、许可文件、表单和完整输出留在本机。人工复标仅分发 `artifacts/kb/chains160/human01/packet` 和该批次的标注说明，保留两份独立表单。未向外发送材料。

| 文件或记录 | SHA-256 |
|---|---|
| 初版检索与评分锁 preflight/chains-reader.json | `31fed2cf9f3b2a824f0bd91882c11c075c07fa4456b337ef39c5a0d092df2d00` |
| 首次原始计分 preflight/first.json | `d633e339ce1cc402759762465039fe95b2340e4e3b55b8cf68d0a5185dbf35e1` |
| 修复后检索与评分锁 chains-reader.json | `fb476056676798deeb014e1eac12ba75f0566ffdff9bbfac2e93133142d59467` |
| 批次 manifest.json | `7d391e3613d9813632dd5e8a52d615ba18e468b06925ed24e8d01d1b14aa2e12` |
| 模型预标 sealed.json | `9db627d856578914ceaed43703fffe11b41ae9603e88bf046f53615ecd7e94a3` |
| fresh153-final.json | `aa0481a15494234f32e51edbd5e9538edaf743045d7169f16b78c1b35b57f763` |
| fresh160-final.json | `4bdc8ab8fd43e8a821b0d6bf7ab4430bdb493e7297b7fe7caa0f6d278e441459` |
| history153-final.json | `8488d5ac9e34b7bdad6ea3fae4f0fa0d9bef2beece3d635f655f96064e82af17` |
| history160-final.json | `2f7983b06bdfffbe9751713f7a5076140a54a84a97d8c6c7fec0174351470385` |
