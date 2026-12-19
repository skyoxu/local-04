# 能力目录 v2.1 增量交接

> 当前完整交付见 [v2.2 专项交接](../v22/README.md)。以下内容保留为历史基线。

本次依据 Local 01 `main@aad088507c4c6c09f880aacddfc3cf4a70559d76` 的 `execution-plans/2026-12-19-local04-capability-integration-v2.md`，原文件 SHA-256 为 `b73001f7927edb8c17ca78dcd3357914bbb2ed9df14f0b5ade5a943a4f675b7f`。基线为 Local 04 `73495386b762f45d239eaae00fd18ca2d48aef84`。本次提交用 `git log -1 --format=%H -- kb/capabilities/v21/receipts.json` 定位。按 [ADR-0041](../../../docs/adr/ADR-0041-granularity-and-scope.md) 仅增补 T04、T06 和关联回归。首批样例、第二批目录、旧完整包及旧签认历史保留在[原交接](../HANDOFF.md)所列位置。

## 交付与兼容

本机根路径为 `C:/kaifa/local04/logs/kb/capability-v2.1`。以下两个目录各有 bundle.zip、receipt.json、coverage.json、verified.json。来源修订、许可、模式、旧快照、ZIP 及视图和过滤摘要见[固定回执](receipts.json)。评分方继续单独使用 [v1 评分包回执](../../gdd/frozen/scoring.receipt.json)。消费端只取得当前模式的校验包。维护侧文件、原稿索引、测试问句和结果不能混入评测进程。

| 目录 | 2026.12.2 快照 | ZIP SHA-256 |
|---|---|---|
| author | `kbc-dd83cc6af42017962e3613a5` | `8fd1dc0b17be7fda67baaa2b57be4a4ed1d4811f3c8319676bf152375142d579` |
| evaluation | `kbc-c21690ea009e12787363f436` | `518c07f1f529ccc8e47cab37812681f52ebca26589727a2c551eaea972df7005` |

可信启动方用固定回执核验单包，解压到只读目录。使用参数数组传入模式和 view_sha256。保留 [v2 请求](../request.v2.schema.json)、[v2 结果](../result.v2.schema.json)、退出码及批量重试语义。新入口为 reader21.py。旧版 reader.py 是随包基础模块，不用作新入口。严禁跨快照回退。示例为完整隔离包的单项调用，标准输入为下方 UTF-8 JSON。

```powershell
python -I -B reader21.py --mode evaluation --view-sha256 db9613c5936a85dc1d81d428b2488a6e614f2a5c75c4e65605dedb4656b339e8
```

```json
{"schema":"local-capability.request.v2","mode":"evaluation","snapshot_id":"kbc-c21690ea009e12787363f436","filter_sha256":"18b50135c53f24fc7a6229247e6c595d782838a9222ff04fe28dca37a1efce0e","id":"scope","command":"query","level":"L3","profile":"D","limit":10,"text":"每座炮塔独立冷却"}
```

预期 hit，comparison 为 equivalent，匹配证据为 `claim.atom_attack_cooldown.recovery@0.2.0` 的 L26–L27。hit 表示检索到参考，比较还可能是 different_effect 或 insufficient。不得据此替项目认定事实。用 open 重开精确 ref，用 relations 读取有向边。旧来源材料、L1、GDI 图内实例和定义引用保持不变，题面行为改用 `task.<键>@0.2.0`，原稿行为用 `play.<键>@0.2.0`，独立陈述用 `claim.<键>.<标识>@0.2.0`。旧章节引用只在旧快照打开。

## 六项验收

| 项目 | Local 04 已覆盖 | 待补验或消费端待验 |
|---|---|---|
| T04a | 同一隔离快照同上限，两个手牌问题定位 card.hand@0.1.0，卡组构筑定位 card.deck@0.1.0。格挡保留两个候选，原创问题零命中 | 预期能力表中 10 对均定位到指定的稳定版本。预标注词表之外的语义准确率待补验 |
| T04b | 中英冷却问题首位分别是通用定义与炮塔实例。两边都召回两者。加入开火语境后均定位 task.atom_attack_cooldown@0.2.0，证据是单炮塔恢复，不用能量池推断 | 其他机制及自由改写的语境判断待补验 |
| T04c | 每座单独恢复有据。任一开火使全部冷却与原文作用对象不同。只说存在冷却则保留未知。题面未固定秒数，按游戏时间的 turret_cooldown 秒处理 | 当前为受限措辞的规则对照。陌生例外、具体数值或复合问题须另审，不能泛化为全库判等 |
| T06a | 原稿仅用创作包。第 1–2 行排除，第 46–57 行是限时分类机制。deadline、timeout、feedback、priority 分别定位输入时限、无输入、反馈和同次更新优先级。第 51 行 feedback 与 advance 分开，第 55–56 行优先级合并核对。隔离包查询、重开和反查均不可取回 | 逐稿清单保留未核段落。Local 01 验证切换不改稿、不重提取、不调模型 |
| T06b | 实时项目、回合制战斗与独立实时倒计时共存。退出事件保留回合制，退出战斗恢复实时。相反默认建议不能覆盖已确认值 | Local 01 提供实际确认上下文和退出路径 |
| T06c | 战斗场景和跨场景阶段仅在交集内出现冲突。两种显式选择仅影响交集，交换顺序不变。范围未知单列 | Local 01 验证未决展示、显式选择和项目持久化边界 |

隔离端 verified.json 的 pairs、capability_pairs、scopes 分列预期、命中、理由和范围证据。paired.request.json 与 paired.expected.json 为批量输入及结果 items。创作端 granularity.request.json 与 granularity.expected.json 为定位样例及省略原件正文的结果。跨语言判定只对[标注案例](cases.json)与[预期能力表](expected-l1.json)分别报告。未标注的查询、首位相同和任意能力交集均不得计入正确率。完整创作和评测目录的双语覆盖仍为 51/57、49/54，全部是候选，本次未增删或发布能力。

## 来源粒度和缺口

| 来源 | 原始资料容器 | 可检索 L2 | 已整理独立 L3 | 待整理原段 |
|---|---:|---:|---:|---:|
| GameGenres | 134 | 0 | 0 | 不适用 |
| GDI | 1,749 | 10,217 | 2 | 结构化资料未全量拆规则 |
| OGM 及原有背包对照 | 223 | 225 | 3 | 结构化资料未全量拆规则 |
| GameLogicBench | 72 | 72 | 11 | 393 |
| A2Z，仅创作 | 100 | 104 | 125 | 5,599 |

创作合计 2,278 个普通资料容器、10,618 个 L2、141 个 L3。隔离合计 2,178、10,514、16。标题误计为零。A2Z 排除 657 个纯标题区间，5,599 个留存正文段中 112 个已有局部核对，5,487 个未逐条拆分。题面 393 段中 3 段已有局部核对。留存是保守口径，包含界面、工程说明等可能没有规则的段落。未决数不能解释为遗漏规则数。覆盖统计按来源键分列于 coverage.json。原有 11 条未归并定义仍见旧 pending.json。保留 9,969 项图内表达和 8,095 条依赖，模板图不能当项目事实。独立规则附原文、原件摘要和指针，编辑判断仍需语义抽验。

## 范围对照

从 [scenarios.json](scenarios.json) 选 T06b 或 T06c 的对象作为完整输入，以 UTF-8 JSON 传给 `python -I -B scopes.py`。[输入模式](scope.request.schema.json) 固定设置与观察点。输出 local-scope.result.v1 按 points 保序，逐对象与属性列出 status、value、selected、unknown 和 differences。合法输入退出 0，非法输入退出 2。

- authority 为 preset、confirmed 或 override，依次表示建议、确认和显式生效的范围覆盖。只有宿主可标记确认或覆盖。相同权级不靠顺序或范围宽窄裁决。
- scope 是同一项目内已知维度的集合交集。空对象表示全项目，null 表示未知。作用域未限定的轴不限，观察点缺少判断所需的维度时不能假定匹配。不得根据名称猜测层级。不同项目要分开输入。
- 每个观察点独立求值。发生冲突时 status 为 conflict，value 为空。显式选择另加一条 authority 为 override 的设置，scope 限于交集。保留双方来源、差异和交集。范围不明返回 unknown，无适用值为 outside。对照不会写入项目。

## 维护端复验

从 Local 04 根目录运行以下命令。只重建两份增量视图，校验旧包、过滤策略、逐稿引用、版本、图关系和整源隔离。日志为交付目录的 build.log、test.log、verify.log。

```powershell
python -B kb/capabilities/v21/refine.py
python -B -m unittest discover -s kb/tool/tests -p "test_capability_v2*.py" -v
python -B kb/capabilities/v21/verify.py
```

T10 和 A/B/C/D 同稿复验由 Local 01 负责。C 与 D 均绑定本次隔离快照，沿用[原配对配置](../pairs.json)，单独冻结输出再评分。100 稿只作回归。尚未测量实际采纳、同稿净收益、耗时或独立语义准确率。
