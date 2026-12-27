# 1.5.2 技术语境识别与整稿盲测

[使用说明](../../kb/mechanics/context.md) · [ADR-0061](../../docs/adr/ADR-0061-mechanic-context.md) · [同稿回放](context_replay.py) · [检索与评分锁](context-reader.json) · [固定来源](context-sources.json) · [1.5.1 基线](precision.md)

**1.5.1 在 GLB 丢失的五份主机制命中均已恢复。** 全文主机制前三从 22/37 回到 25/37，单项从 4/9 回到 6/9。原技术字段反例未再触发回合战斗。新来源 12 稿中，两版的主机制前三均命中 7 份，类型指南均命中 9 份。技术语境有针对性地补回了已有损失，尚未观察到普通整稿的额外收益。

## 五份损失逐稿核对

从 1.5.0 对照到 1.5.1 的逐稿记录筛出由命中变为未中的主机制，按正文摘要对齐本次回放。下表列出展开视图完整主候选顺序。五份均恢复了 1.5.0 主候选列表，原有首位命中保留。

| GLB 任务 | 输入 | 1.5.0 | 1.5.1 | 1.5.2 | 本次依据 |
|---|---|---|---|---|---|
| combo_crew_slots | 全文 | orders | 空 | orders | 同一表格行说明每名船员的现有指令 |
| combo_jump_reach_graph | 全文 | platform_jump | 空 | platform_jump | 跳跃命令只在落地条件成立时响应 |
| repo_damage_control | 全文 | vehicle、orders | vehicle | vehicle、orders | 船员指令的分派对象可核对，保留驾驶在前 |
| atom_dodge_hold | 单项 | ball、aim_evade | ball | ball、aim_evade | 前摇期间瞄准闪避者，三组行为证据均来自正文 |
| atom_plan_orchestrator | 单项 | survival_cycle | 空 | survival_cycle | 采食命令与饥饿归零的效果在同一行 |

- 全文主机制首位由 15/37 回到 17/37，单项由 4/9 回到 5/9。船员调度稿保留原有 `memory-game`，按既有映射补充 `rts` 和 `strategy`，指南前三从 28/41 回到 29/41。该稿的指南顺序与 1.5.0 有别，目标 `strategy` 位于第三。
- 旧版所有主机制、指南列表均为新版同一输入的前缀。仅上述五份的展开主候选发生变化。三份从缺少主候选转为等待复核，仅移除了 `unresolved_loop`。联机、设备和其他硬缺口均未消失。补充候选仍需确认。
- 1.5.1 的 P2 原例只有 `delay_rounds` 和路径 `docs/SKILL_DATA_MODEL.md`。原例及放在长稿末尾的同例在规则和展开视图都未返回主机制或指南。两份已知回归中，qiao-ai-game1 的 `tactics` 仍在第二，scrap-breaker 的 `logistics` 仍在第一。
- 20 个既有负例的三列结果均没有主机制或指南。A2Z 的首位主机制、拓扑和八维完整各为 100/100。辅助目标 50/50，其中 39 个直接列入，5 个待确认控制权，6 个待确认阶段。24 项兼容性探针符合预期。另核对 23 条策略对应的 34 个版本组合，全部要求宿主确认，H2 关闭。

## 同稿分组对比

先列前三命中，括号内为首位。总数包含没有该维度标签的输入，命中分母只含有预标目标的输入。多个可接受目标中任一项命中即计入。七稿中两个维度各有一份无标签。GDI 子集复用原输入，GLB 全文与开头也有重叠，不汇总为整体准确率。前三得失按同一正文逐一核对。

| 输入与总数 | 指标 | 1.5.1 展开 | 1.5.2 规则 | 1.5.2 展开 | 新旧展开前三得失 |
|---|---|---:|---:|---:|---|
| 本轮新稿 12 | 主机制 | 7/12（5/12） | 7/12（5/12） | 7/12（5/12） | 无变化 |
| 本轮新稿 12 | 指南 | 9/12（4/12） | 9/12（4/12） | 9/12（4/12） | 无变化 |
| 上轮外部稿 12 | 主机制 | 9/12（7/12） | 9/12（7/12） | 9/12（7/12） | 无变化 |
| 上轮外部稿 12 | 指南 | 12/12（8/12） | 12/12（8/12） | 12/12（8/12） | 无变化 |
| 首批十二稿 12 | 主机制 | 10/12（6/12） | 10/12（6/12） | 10/12（6/12） | 无变化 |
| 首批十二稿 12 | 指南 | 9/12（7/12） | 9/12（7/12） | 9/12（7/12） | 无变化 |
| 首批七稿 7 | 主机制 | 6/6（6/6） | 6/6（6/6） | 6/6（6/6） | 无变化 |
| 首批七稿 7 | 指南 | 5/6（4/6） | 5/6（4/6） | 5/6（4/6） | 无变化 |
| A2Z 100 | 主机制 | 100/100（100/100） | 100/100（100/100） | 100/100（100/100） | 无变化 |
| A2Z 100 | 指南 | 100/100（98/100） | 100/100（98/100） | 100/100（98/100） | 无变化 |
| GLB 全文 51 | 主机制 | 22/37（15/37） | 25/37（18/37） | 25/37（17/37） | 新增 3，丢失 0 |
| GLB 全文 51 | 指南 | 28/41（21/41） | 28/41（21/41） | 29/41（21/41） | 新增 1，丢失 0 |
| GLB 开头 51 | 主机制 | 20/37（17/37） | 20/37（17/37） | 20/37（17/37） | 无变化 |
| GLB 开头 51 | 指南 | 31/41（21/41） | 28/41（20/41） | 31/41（21/41） | 无变化 |
| GLB 单项 21 | 主机制 | 4/9（4/9） | 6/9（5/9） | 6/9（5/9） | 新增 2，丢失 0 |
| GLB 单项 21 | 指南 | 7/8（5/8） | 7/8（5/8） | 7/8（5/8） | 无变化 |
| GDI 152 | 主机制 | 16/40（14/40） | 14/40（12/40） | 16/40（14/40） | 无变化 |
| GDI 152 | 指南 | 70/141（49/141） | 36/141（28/141） | 70/141（49/141） | 无变化 |
| GDI 有据子集 152 | 主机制 | 14/19（12/19） | 13/19（11/19） | 14/19（12/19） | 无变化 |
| GDI 有据子集 152 | 指南 | 52/79（36/79） | 35/79（27/79） | 52/79（36/79） | 无变化 |
| OGM 223 | 主机制 | 20/37（20/37） | 19/37（19/37） | 20/37（20/37） | 无变化 |
| OGM 223 | 指南 | 62/219（56/219） | 56/219（53/219） | 62/219（56/219） | 无变化 |
| 自编短稿 16 | 主机制 | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） | 无变化 |
| 自编短稿 16 | 指南 | 14/14（14/14） | 14/14（14/14） | 14/14（14/14） | 无变化 |

### 展开视图的候选返回量

| 分组 | 主机制条数 1.5.1 → 1.5.2 | 指南条数 1.5.1 → 1.5.2 |
|---|---:|---:|
| 本轮新稿 | 26 → 26 | 35 → 35 |
| 上轮外部稿 | 24 → 24 | 33 → 33 |
| 首批十二稿 | 34 → 34 | 36 → 36 |
| 首批七稿 | 15 → 15 | 19 → 19 |
| A2Z | 277 → 277 | 277 → 277 |
| GLB 全文 | 107 → 110 | 135 → 137 |
| GLB 开头 | 87 → 87 | 115 → 115 |
| GLB 单项 | 25 → 27 | 39 → 39 |
| GDI | 105 → 105 | 199 → 199 |
| GDI 有据子集 | 105 → 105 | 199 → 199 |
| OGM | 91 → 91 | 145 → 145 |
| 自编短稿 | 20 → 20 | 22 → 22 |

## 独立新来源首次揭晓

固定 12 个公开项目的修订、来源文件和原件摘要。使用完整设计文档，至少 5,000 字符、六个标题，按原件摘要升序分语种取中文 4 份、英文 8 份。排除五源及先前 7 + 12 + 12 稿的项目和重复正文。抽样范围受项目公开性、许可和文档结构限制，不能推及整个游戏市场。许可列按公开仓库记录，仅用于本地研究，未发布原件。

先锁定来源、检索模块、数据投影及评分程序。查看正文后按目录预标并核验原文证据，封存标签才首次运行新稿预测。两版在隔离子进程中只接收固定投影和正文。采用同一批预标目标，揭晓后没有改动检索规则、评分或预标。**这是模型预标注的盲测，尚无独立双人复标。** 设计阶段草稿以及局部未定内容保留在样本内。

| 项目与版本 | 许可标识 | 预标主机制 | 1.5.1 → 1.5.2 | 1.5.2 主机制，按顺序 | 预标类型 | 1.5.2 类型，按顺序 |
|---|---|---|---|---|---|---|
| [AliGCoder/PropHuntRPG](https://github.com/AliGCoder/PropHuntRPG/blob/0548fa6c03f6071751e77b9128c48d2d443e7515/docs/GAME_DESIGN.md) | MIT | `disguise` | 首位 → 首位 | `disguise`、`market` | `stealth`、`party-game` | `rpg`、`stealth`、`simulation` |
| [BaseOrange/KNOCKNIGHT](https://github.com/BaseOrange/KNOCKNIGHT/blob/15e066d2e6c50322b81c4bef6c6da10d2b3ae841/docs/GDD.md) | MIT | `deduction`、`branch_choice` | 未中 → 未中 | `run_build`、`recall`、`waves` | `strategy` | `horror`、`roguelike`、`idle-incremental` |
| [chka-eri/breaking-the-chain](https://github.com/chka-eri/breaking-the-chain/blob/75afdf1c6928e426f18e460b57c642669a5c76c6/GAME-DESIGN-DOCUMENT.md) | MIT | `branch_choice`、`timing` | 首位 → 首位 | `branch_choice` | `adventure` | `adventure`、`experimental`、`party-game` |
| [CliveSchotter/little-keep](https://github.com/CliveSchotter/little-keep/blob/d2df6eaa00c68f294bad51d5e4e0cd704b3427a6/GAME_DESIGN.md) | MIT | `grid_explore`、`grid_place` | 未中 → 未中 | `waves`、`beat_window` | `base-building`、`adventure` | `party-game`、`strategy`、`adventure` |
| [CNSleepybear/Soul-Sanctuary-Depth-Fishing](https://github.com/CNSleepybear/Soul-Sanctuary-Depth-Fishing/blob/b6653939f51b46bf24dfe561eeafe8b0601e8659/docs/GDD.md) | MIT | `timing` | 未中 → 未中 | `beat_window` | `simulation` | `simulation`、`rpg`、`rhythm` |
| [ideer0126/MIXXTOPIA](https://github.com/ideer0126/MIXXTOPIA/blob/e606fe0c75d6bc42bfb1590f239928841835e1eb/docs/GAME_DESIGN.md) | MIT | `constraints`、`push` | 前三 → 前三 | `branch_choice`、`constraints`、`melee` | `puzzle`、`adventure` | `rhythm`、`puzzle`、`skill-arcade` |
| [Issac0205/wobang-son-academician](https://github.com/Issac0205/wobang-son-academician/blob/3632a3c6b87627ef1df2baed80b6e9c9f8f6237e/docs/GDD.md) | MIT | `allocation` | 未中 → 未中 | `beat_window` | `management`、`simulation` | `rhythm`、`card-game` |
| [OliverVea/Olve.SlimeRepublics](https://github.com/OliverVea/Olve.SlimeRepublics/blob/3a2ed9d5740d106b8c140460746925f66ea244f9/docs/game-design-document.md) | MIT | `orders`、`zoning` | 首位 → 首位 | `orders`、`topdown_move`、`logistics` | `rts`、`grand-strategy` | `strategy`、`fighting`、`grand-strategy` |
| [RandomNameORG/meowmine](https://github.com/RandomNameORG/meowmine/blob/df3d74101cf78d9396d8cbd18e133d9d1401fe69/docs/GAME_DESIGN.md) | MIT | `production`、`market` | 未中 → 未中 | `constraints` | `idle-incremental`、`management` | `strategy`、`puzzle`、`skill-arcade` |
| [SidesQuest/polysnaps](https://github.com/SidesQuest/polysnaps/blob/54f0fe5b25eb5ac05667e37210ad61d679859a15/GAME_DESIGN.md) | MIT | `production` | 前三 → 前三 | `geometry`、`constraints`、`production` | `idle-incremental` | `idle-incremental`、`puzzle`、`rts` |
| [svidal-nlive/GeoGala-Vector-Offensive](https://github.com/svidal-nlive/GeoGala-Vector-Offensive/blob/34f5088af19590e998892cd96b419a606497e8ba/docs/01-Game-Design-Document.md) | MIT | `ranged`、`aim_evade` | 首位 → 首位 | `ranged`、`projectile`、`run_build` | `shooter` | `rhythm`、`shooter`、`adventure` |
| [Tanner-Scadden/munch-manor](https://github.com/Tanner-Scadden/munch-manor/blob/9977ca2e531218bae90526bef4072f86bf72e96e/docs/GAME_DESIGN.md) | MIT | `ranged`、`topdown_move` | 首位 → 首位 | `ranged`、`card_battle`、`market` | `shooter` | `shooter`、`adventure`、`puzzle` |

- 12 稿中，主机制首位 5、前三 7，指南首位 4、前三 9。两项同时进入前三的有 7 份。12 份结果均为待复核。两版在这些稿件上的主机制和指南顺序均相同，新规则没有在这批稿件上追加候选。
- 五份主机制漏检全部保留。KNOCKNIGHT 的规则鉴别和选择被局内构筑等候选占位。little-keep 的格子探索和基地放置未入选。wobang-son-academician 的按月精力分配、Soul Sanctuary 的钓鱼反应窗口均返回了节奏判定。meowmine 的周期产出与市场交易只返回了约束求解。
- 若继续提高一般整稿精度，建议先核对节奏与非音乐时机、月度分配与生产经营的区分依据。已揭晓稿只能用于后续回归，另取新来源验证泛化效果。

## 在本机复验

十个既有程序 replay、adapt、pairing_replay、transfer、semantic_replay、gdi_audit、design_holdout、new_briefs、hybrid_replay 和 review_replay 的输出与上轮逐字节一致。1.5.0 与 1.5.1 的历史、各自十二稿均从封存材料复跑并匹配原摘要。下面的命令从仓库根运行，需要本机的授权输入与已封存的 1.5.1 输出。再次复跑时请使用未占用的输出路径。

```powershell
$runner = 'assessments/mechanic-coverage/context_replay.py'
$seven = 'artifacts/kb/independent-gdd/run01'
$twelve = 'artifacts/kb/document15/eligible01'
$latest = 'artifacts/kb/precision151/pilot01'
$new = 'artifacts/kb/context152/pilot01'
$dir = 'logs/kb/context152'
$seal = '32328075a4f65ff1dcb9ee2cc3d9a0244d5b53b4419d3fe1c7351f227f3005b4'
python -B $runner history --seven $seven --twelve $twelve --latest $latest --archives artifacts/kb/gdd-v1/raw --baseline "$dir/history151.json" --previous "$dir/twelve151.json" --output "$dir/recheck-history.json"
python -B $runner fresh --seven $seven --twelve $twelve --latest $latest --batch $new --seal $seal --output "$dir/recheck-fresh.json"
python -B -m unittest discover -s kb/tool/tests -t kb/tool -v
python -B assessments/mechanic-coverage/test_blind_gdd.py -v
```

本轮空白人工包在 `artifacts/kb/context152/human01`。三批十二稿人工包正文均已与各自预标包核对。人工复标只使用对应目录下的 packet 和 blind-annotation.md，避免接触本表、预标答案或预测输出。按[标注说明](blind-annotation.md)形成两份独立且达成一致的人工表单，再使用 [blind_gdd.py](blind_gdd.py) 的 seal 命令，用人工批次、摘要和新路径运行 fresh。原有预标保留。本次未对外发送材料。

| 证据 | 文件 | SHA-256 |
|---|---|---|
| 来源清单 | context-sources.json | `da2b8e250f57e73f2c29216d592eefad350b0b155bf8beb555b3289c3ad86921` |
| 标注批次 | manifest.json | `d4d9012ba2b7c98fa3f5e100372303623dfee90140f41ce3a32df441fd710ce5` |
| 模型预标注 | sealed.json | `32328075a4f65ff1dcb9ee2cc3d9a0244d5b53b4419d3fe1c7351f227f3005b4` |
| 检索与评分锁 | context-reader.json | `99fb9f9d153115d48e1986a747d52044656fc4f1a7106901a5451e62d5b2c3da` |
| 1.5.1 历史复跑 | history151.json | `e2d3df56191e749d0bf946d6656328a6a828e269ee95dc6b10c509b53b0a9e33` |
| 1.5.1 十二稿复跑 | twelve151.json | `44e31dd890c3af6a982f69ef515a48f42d902e17c4a9036253f08a9fb421e10b` |
| 1.5.2 历史复跑 | history.json | `9f630ddc90b10d8b1c7399c46411a1f9a8c0090b2fed9899c1575223f8419831` |
| 新来源首次揭晓 | fresh.json | `8c002c2d4575171be6fb04a1d3825b6efacdaaf8126abeecd9f94f65c86a8542` |
