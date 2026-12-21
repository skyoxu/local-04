# v2.4 同一对象的证据与弱相关参考

上游为 Local 01 本地 7ae168e6bcacb5fc6769b6eefbdd761cb3815a7b 的 `docs/workflows/kb-cd23-results.md`，SHA-256 为 `c4bc553be9233c38cddbd8941e25360ee46221e5ed9f37af0ca9fd50f55a9abd`。基线 Local 04 `721d97518198b2c71c9714b50f6b23ea027e6c9f`。[ADR-0044](../../../docs/adr/ADR-0044-bounded-evidence.md) 记录边界。864 个旧命中未保留，原因需逐项判定。这里不按候选总量设目标。

## 验收口径

[controls.psv](controls.psv) 固定场景、目标、预期依据、查询原句四列。转义换行为真实换行。目标为 OGM 短名、g: 开头的 GDI 名或 map. 开头的实例名。! 表示前十不得含指定 ID，允许其他合理结果。减号要求无候选。正例分开检查指定 ID 首位和前十，另查证据强度，joined 要求确有相邻行证据。作品反查单列。固定对照、历史回归、后写保留题分开计分，不以此估计真实稿准确率。

## Local 01 接入约定

v2.4 沿用 v2 报文和 v2.3 的 basis 值。新入口 reader24.py，需更新启动器固定包校验和模块白名单，新增 evidence.py。原文按真实顺序用 LF 保留行界，跨出处、组、表头、非相邻原文之间必须分段或留空行。行号相对于当前请求，从 1 开始。comparison.strength 标识 strong、reference、work 或 reviewed，reference 只能展示。任何候选都不得自动签认或阻塞编辑。
## 交付与接入

规则和固定回执提交为 `b36a496210824c2b2c271593f9426042f1c152a6`，固定对照提交为 `40b187b3bb4d42c43c0a45c791e7307cdfaefa46`。文档与评分脚本提交由 `git log -1 --format=%H -- kb/capabilities/v24/acceptance.json` 定位。完整包位于 `kb/releases/v2.4`。可信锚为仓库 [receipts.json](receipts.json)，不能从待检查的 ZIP 自取信任锚。

| 子目录 | 快照 | bundle.zip SHA-256 |
|---|---|---|
| author | kbc-eb8c9f67e6b38d7bff0c635c | 024893e8b8a853caee210d0af785258917d91f3877ce418af9ca1fad7a7baf80 |
| evaluation | kbc-5a10fe4affff94804ac8305a | 519eded7d858defef31884ad7ffe50e91ccb58444721fbe9c93ec7b133897cd3 |

**Local 01 需要更新以下接入点。**

1. 工作台仍只接入 author。按现有 workbench/kb_capabilities.py 的常量，将 PACK 指向 `kb/releases/v2.4/author/`，VERSION 改为 `2026.12.5`，SNAPSHOT 取上表。RECEIPT 是 author/receipt.json 文件摘要 `c9c58087b851944df7adf691908565d8cca0839d6a54664844d75b21eed8cb36`。隔离测试的 evaluation/receipt.json 摘要为 `a60192eea17fbb7600f224638762aca3828d55155520a7c85fc645b8f94ca630`。两者不得交换或回退。
2. 独立进程需校验并解出 reader.py、senses.py、ranking.py、evidence.py、reader24.py、view.json。ENTRY 改为 reader24.py，嵌入导入 `reader24.ScopedReader(view, root)`，调用实例的 run(payload)。open 还需对应 objects，范围比较独立使用 scopes.py。旧的 v2.3 进程、包和缓存只用于历史对照。按工作台原有摘要、封闭目录和子进程限制执行，不要把审核或对照文件提供给查询进程。
3. 现有 _project 只留下 basis 和 relation 等字段。请额外传递 comparison.strength、candidate_only、lines、signals、reason，缺失的可选字段保持未知。basis 沿用原枚举。新增语义证据记为 behavior 或 context。strong 表示检索依据较明确，可能仅是准确查词。reference 是局部参考。work 只作作品反查。reviewed 限于原有已审比较。任何结果都不能作为自动修订或预审阻塞条件，弱相关不作等价判断。独立作用范围判断仍需核对证据。展示来源用 node.provenance 和固定 ref，关系只用已有显式边。
4. 只允许同一对象、同一范围的真实相邻行用单个 LF 分隔。段首标题与正文、轮转后不相邻引文、不同角色或场景用空行或独立查询。保留请求行号到原文行号的映射，包含空行。未建立映射时逐行查询。不要把排序后相邻的片段当作原文相邻。可分别冻结原分段和保留真实行界的结果。跨段合并仍按同一候选预算，单独记录强证据、可展开参考及被挤出的候选。

按模式在空目录解压，核对包与代码摘要。选对应命令，将同模式 smoke.request.json 的 UTF-8 无 BOM 字节送到标准输入并关闭输入流。退出码 0，status=batch，items 对应 smoke.expected.json，最后一项故意非法。

```powershell
python -I -B reader24.py --mode author --view-sha256 12ea495c8c44a3953050700d7e7e7a0c2d7f610a6003e07fd388f859738c20cc
python -I -B reader24.py --mode evaluation --view-sha256 d10be5965788fbc46a10cf065a4c79c2459019a1258de854bab33741bcac109a
```

隔离侧最小对照。第一项应命中持续伤害且 lines=[1,2]，第二项不能以换主语后的频率推出持续伤害，第三项仅参考生命值变化，第四项为作品反查。

```json
{
  "schema":"local-capability.request.v2",
  "mode":"evaluation",
  "snapshot_id":"kbc-5a10fe4affff94804ac8305a",
  "filter_sha256":"18b50135c53f24fc7a6229247e6c595d782838a9222ff04fe28dca37a1efce0e",
  "items":[
    {"id":"link","command":"query","text":"Burning deals 3 damage to the target.\nThis effect ticks every 500 ms until extinguished."},
    {"id":"split","command":"query","text":"The poisoned enemy loses 4 HP.\nThe player gains one coin every second."},
    {"id":"ref","command":"query","text":"On collision the player loses 4 HP once."},
    {"id":"work","command":"query","text":"work:Inside"}
  ]
}
```

## 机制边界与审查范围

- 先判断同一分句内的角色、动作、效果、数值单位、频率和生命周期。接触扣血本身只提示生命值变化，不能把接触重置、界面刷新或另一对象的频率归给掉血。方向提示缺少受力对象和实际运动时不推出重力。磁力单独提示磁场，新规则对朝中心吸引只给局部参考，旧规则仍可能给较强提示，见下文保留题 9。保护减伤与敌方攻击不推出友军伤害，局次与角色跑动分开。
- 最多向后看一行。要求首行单一可识别目标，次行明确承接同一效果、同类目标的回指或相同编号。仅支持周期损失、同源再次使用的时限、同一角色体力支出与恢复。首行上限 220 字符，次行 180 字符。空行、标题、否定、例外、范围切换、不同主语、多个目标或不明确回指均不应借证。相邻证据只用于候选，未向知识库写入任何项目断言。单独成立的正向明细在上一行有无关否定时仍可命中。
- [v2.3](../v23/README.md) 的 query/open/relations、显式反查、C/D、32 项批量和 1024 字符上限保持不变。只有 L2 引入新的中英文事件依据，D 支持中文，C 保持英文匹配。新旧视图逐一对比 nodes、edges、decisions、documents、sources、changes、filter_sha256、stage。创作 244 项 L1、10618 项 L2、141 项 L3，隔离 241、10514、16。未新增能力或修改模板字段。每个模式只读自己的历史原件与许可。GDI、OGM、GLB 题面、genres 元数据及创作侧 A2Z 的具体修订和内容边界见固定回执与上版手册。评测包不含 A2Z、混合派生、对照题、历史回执或评分材料。

## 两版对照结果

在同机离线用两版 evaluation ZIP，各自解出固定入口，L2、D、limit=10。每批最多 32 条。各计 231 条，按输入顺序每八条抽一条，共 29 条与真实 CLI 核对，逐项一致。正例按指定 ID 判定，包含弱相关，不能把召回等同于规则判断正确。下表箭头左为 v2.3，右为 v2.4。找回和损失按同一题前十有无目标计算。反例按预先指定的禁入目标或空结果检查，不对所有额外候选作精确率估计。

| 样本 | 正例 | 首位 | 前十 | 找回（强＋参考） | 损失 | 误配／负例 | 作品反查符合预期 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 固定 67 | 30 | 10→30 | 10→30 | 15＋5 | 0 | 1→0 / 35 | 2→2 / 2 |
| 保留 54 | 28 | 8→25 | 8→25 | 13＋4 | 0 | 0→1 / 24 | 2→2 / 2 |
| 历史 110 | 43 | 38→39 | 42→43 | 1＋0 | 0 | 0→0 / 60 | 7→7 / 7 |

固定题消除了敌方子弹伤害队友被判作友军伤害的误配。历史题找回 1 个中文跑动目标。新增 12 条相邻行正例均命中，其中 11 条给出两行依据。23 条跨行边界负例没有产生任何双行依据，仍有 1 条因单行参考触发禁入目标。保留题由同一实施方在读取器和 ZIP 冻结后另写，未据此改规则，不构成外部盲测。

| 场景 | 固定前十／正例 | 保留前十／正例 | 固定误配／负例 | 保留误配／负例 |
|---|---:|---:|---:|---:|
| 周期伤害 | 4→5 / 5 | 2→2 / 4 | — | — |
| 单次接触 | 0→2 / 2 | 0→2 / 2 | 0→0 / 4 | 0→0 / 2 |
| 友军与保护 | 0→3 / 3 | 1→2 / 3 | 1→0 / 3 | 0→0 / 2 |
| 引力与方向 | 1→5 / 5 | 2→4 / 4 | 0→0 / 3 | 0→0 / 2 |
| 跑动与局次 | 3→3 / 3 | 2→2 / 2 | 0→0 / 3 | 0→0 / 2 |
| 资源与动作 | 0→4 / 4 | 0→6 / 6 | 0→0 / 2 | 0→0 / 2 |
| 相邻明细 | 0→6 / 6 | 0→6 / 6 | — | — |
| 跨行边界 | — | — | 0→0 / 13 | 0→1 / 10 |
| 作品与机制 | 2→2 / 2 | 1→1 / 1 | — | — |
| 普通词 | — | — | 0→0 / 7 | 0→0 / 4 |

### 保留题未决项

详细原句见 [holdout.psv](holdout.psv) 对应行。命中强度和两行出处单独核对，不更改目标命中统计。

| 行 | 现象 | 限制 |
|---|---|---|
| 1、2 | 英文间隔失血、中文诅咒掉血均未命中 | 周期和损失措辞的覆盖仍有限 |
| 9 | 引力目标排首位，但预期弱参考，实际 strong | 旧行为提示优先，不能据此确认重力 |
| 16 | 同伴在爆炸范围内可能受伤，未命中友伤 | 可能性与伤害来源仍须人工判读 |
| 37 | 同一编号炮塔的冷却排首位，只有第 2 行 | 单行证据优先，未按预期给出两行依据 |
| 47 | 换角色后仍返回了体力，按原标准记新增误配 | 仅第 1 行的 reference，没有借用第 2 行恢复 |

### 时延和复验

首次记录见 evaluation/timing.json，SHA-256 为 `7a13af33f82db7ce8e57c956306597a15cac439a56140deb527804820e86d75c`。读视图、校验、初始化和首查合计 1.715→1.770 秒。复用实例回放 231 条，三轮中位数 88.34→124.27 毫秒，约 0.38→0.54 毫秒／条。独立进程启动到三轮回放及读回响应合计 2.284→2.459 秒。第二次复验热查询为 87.37→120.90 毫秒。新增证据检查增加了耗时。两次运行环境有后台负载差异，未计前端、模型和整稿耗时。

从 Local 04 根目录运行以下命令。依赖本地固定的 v2.3 同模式 ZIP 与回执、原冻结清单和隔离策略。生成器遇到已有文件时核对内容，不能覆盖不同版本。已发布归档见 [发布目录](../../releases/v2.4/)，仓库内的 [acceptance.json](acceptance.json) 固定题集、逐项投影、比较报告和双方 verified.json 的摘要。验证器对固定结果漂移报错，保留的六项偏差仍计入报告。耗时只保留初测文件，复验另输出当次计时。

新检出可直接执行 `python -B kb/capabilities/rebuild.py --through v2.4`，按顺序复建至本版。以下分步命令需要前一版的维护输出，当前结果写入 `artifacts/kb/capability-v2.4/`。

```powershell
python -B -X utf8 kb/capabilities/v24/release24.py
python -B -X utf8 kb/capabilities/v24/verify24.py
python -B -X utf8 -m unittest discover -s kb/tool/tests -v
```

两包分别验证 14 项混合操作，逐一反查 1,373 个作品及 9,817 条映射，另查裸作品名不召回。隔离侧复验 16 条双语请求、20 条能力请求、作用范围和拒绝回退，四个 A2Z 别名探针均为零。完整测试 224 项通过。包根目录的 release24.log、verify24.log、tests.log 记录构建、复验与测试。分模式查看 verified.json 和 smoke 文件，隔离侧另有 frozen.json、comparison.json 与 timing.json。这些材料均在 ZIP 外。

### 交给 Local 01 的同稿回放

沿用 kb-cd23-results.md 的同批固定原稿、原提取结果、组标识及预算，先保持原分段比较两版，再单列保留真实相邻行的增量。保留旧快照和回执，按版本、模式、快照和过滤摘要隔离缓存。只向检索进程提供 evaluation 和当前查询，评分和原始回执放在进程外。强依据、参考、反查、零命中分别记账。抽查找回、损失、跨行误连和强度过高的实例，核对原文行号和来源，不凭候选组数判断收益。无需重跑模型。整稿回放、工作台验证和业务验收由 Local 01 完成。
