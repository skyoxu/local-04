# Local 04 分层能力目录 V2

[R5 正式查询接口](l2r1/QUERY.md) · [English](l2r1/QUERY.en.md) · [版本与模式绑定](../releases/l2-query-v1.json)。中英文检索可分别从定义和实例正文找到同一机制，并按需核对关联。

[L1、L2 与 L3 双语修订 R5](l2r1/README.md)覆盖 v2.6 至 v2.14 的创作和隔离数据，提供独立定义、实例查询及旧引用迁移。原固定版本入口继续保留。

> 本地候选联调见 [v2.5 定义对照](v25/README.md)和 [v2.6 可选反例及四包示例](v26/README.md)。旧版固定检索基线见 [v2.4 交接](v24/README.md)。[v2.3 作品消歧](v23/README.md)、[v2.2 资料复审](v22/README.md)与下文保留为历史基线。

> 以下记录 v2.0 的交付。T04 与 T06 新口径、完整包与启动入口见 [v2.1 增量交接](v21/README.md)。原快照、原回执和旧版命令供历史重开。

Local 01 请先看[联调交接与验收矩阵](HANDOFF.md)。

[v2.14 中文定义与读取示例](v214/README.md)提供统一 ID 的双语条目，详见[同语种对照结果](v214/REVIEW.md)。

后续 GDD 检索评测按[同语种规程](v213/LANGUAGE.md)执行。中文稿只检索中文字段，英文稿只检索英文字段。缺少本语种条目时单独计数，禁止跨语种补位。

Local 01 首次提取并保存原稿后，按需读取一份固定视图。保留原创内容和未决问题，不能自动改稿或代签。H1 可以零引用，H2 仍由工程侧处理。[ADR-0040](../../docs/adr/ADR-0040-capability-views.md) 新增独立协议，原 [local-kb v1](../README.md)、[local-gdd v1](../gdd/README.md)、旧六项和发布规则均不变。

## 维护端复验

现成的三批六包见 [v2.0 发布目录](../releases/v2.0/)。只需读取时，使用[发布校验命令](../releases/README.md)。从源复建 v2.0 才需要先完成 [GDD 维护端复建](../gdd/README.md#维护端复建)，并将核准的 verified 与 bundles 放在下述维护目录。

在 Windows 仓根使用 Python 3.11+ 标准库。构建依赖已验的 `artifacts/kb/gdd-v1/verified` 和独立评分 ZIP。保留 [五源原锁](../gdd/frozen/lock.json)、逐项映射和原件。命令不会下载原件、执行来源代码、读取评分答案或写入游戏项目。

```powershell
python -B kb/capabilities/build.py
python -B kb/capabilities/smoke.py
python -B -m unittest discover -s kb/tool/tests
```

产物在 `artifacts/kb/capability-v2/<批次>/<模式>/`。每个目录有 bundle.zip、receipt.json、request.json、expected.json、changes.json、decisions.json、pending.json、bilingual.json。维护端 [receipts.json](receipts.json) 固定六份 ZIP、视图、过滤摘要及各源修订、许可、统计。smoke.py 按该清单核验完整文件集合和原件摘要，逐包解压到新临时目录，执行独立进程并比较精确结果。预期打印六行 ok。原件和候选包保留在维护端，查询日志单独归档。构建先在临时目录完成三批六包，逐项核对[L1 版本摘要](l1-ledger.json)、原件、许可、回执和读取样例。未登记、同版本变更或与已冻结六包回执不一致时中止交付。升级目录或读取器时，须在独立暂存区重新审查候选包并同步更新回执。新版本须追加登记，保留旧摘要。全批通过后将旧包、回执和对应审计移至 `artifacts/kb/capability-v2/history/delivery-*/`，再安装新包。

| 批次 | author / evaluation 快照 | L1 数量 | 核对内容 |
|---|---|---|---|
| sample 样例 | kbc-fd3635ec7f8e555524d51f12 / kbc-5c81cbef181c87c350fd0e62 | 14 / 11 | 单张图、跨源对照与隔离 |
| catalog 目录 | kbc-aae59ba4aa91f92c5f4eb275 / kbc-a9f6fb699fa99e9326ebdb1d | 37 / 34 | 定义、图谱、状态及差异 |
| full 五源 | kbc-7a2b60bcef53696af25d244a / kbc-d4055b2e5db0e6379452b88c | 57 / 54 | 全量资料与 C/D 复验 |

创作完整包 SHA-256 为 `686052f2b2e8ccab88b77b86148c780024564f012d9cc552dfa8f19192298bc4`。隔离完整包 SHA-256 为 `6be2b1d92d42d8815bfafd3a32b78d1bf94debf1a68d0f048a68be99127294b3`。评分方单独沿用 `artifacts/kb/gdd-v1/bundles/scoring.zip` 及其[固定回执](../gdd/frozen/scoring.receipt.json)。只核对评分包字节摘要。禁止向被测方提供维护端目录、其他视图、评分包、历史缓存或网络访问。

## 只读调用

可信启动方从回执表取出单条对应记录，先校验 ZIP 摘要，再解压到隔离的只读目录。使用参数数组运行下列命令，将占位符换成对应回执中的 view_sha256。模式与摘要不能由请求方切换。标准输入和输出各一份 UTF-8 JSON。运行失败、超时或非 JSON 按 reader_error 处理。

```powershell
python -I -B reader.py --mode evaluation --view-sha256 <view_sha256>
```

[请求模式](request.v2.schema.json) · [结果模式](result.v2.schema.json) · [样例创作请求](author.request.json) · [样例隔离请求](evaluation.request.json)。两组样例前五项预期依次为 hit、hit、ok、hit、ok。首两项均为 `card.hand@0.1.0`，图内向外两条依赖各指向手牌管理、路线选择，OGM 查到 `run.relic@0.1.0`。最后一项固定打开 `input.sort_side@0.1.0`，创作返回 ok，隔离返回 id_missing。

下面是完整隔离包的单项零命中请求和结果。

```json
{"schema":"local-capability.request.v2","mode":"evaluation","snapshot_id":"kbc-d4055b2e5db0e6379452b88c","filter_sha256":"18b50135c53f24fc7a6229247e6c595d782838a9222ff04fe28dca37a1efce0e","command":"query","id":"q","text":"zxunseen477123"}
```

```json
{"schema":"local-capability.result.v2","mode":"evaluation","snapshot_id":"kbc-d4055b2e5db0e6379452b88c","filter_sha256":"18b50135c53f24fc7a6229247e6c595d782838a9222ff04fe28dca37a1efce0e","catalog_version":"2026.12.1","id":"q","status":"zero_hit","total":0,"source":"all","limit":10,"matches":[],"level":"L2","profile":"D","text":"zxunseen477123","comparison":"insufficient","unresolved":"unknown"}
```

- query 的 text 长度为 1–1024。level 默认 L2，可选 L0、L1、L3 或 material。source 限 gdi、ogm、glb、genres、a2z。按原词或别名、语境重合及图谱质量确定顺序。limit 默认 10，范围 1–50，截断前判 multiple。匹配原词见 matched。独立行为按原句拆项，不能用局部相似、译名或分数判等义。所有查询结果都保留 text、source 和 limit，含单项与批量的 zero_hit。未指定来源时结果的 source 为 all，表示当前视图内的全部可见来源，不披露排除项。
- L2 的 linked 给出可选预设、能力与原段引用。open 按 ref 精确读取 `id@主版本.次版本.修订号` 及带摘要的原件。relations 按同一 ref 展开一跳，以 direction 选 in、out 或 both，以 kind 选 depends_on、uses_definition、supports、preset、detail、contains、related、prerequisites、synergies 或 conflicts。保留正反向及质量标签，按方向、目标和类型去重。仅 relations 的 limit 可达 512，默认 10。offset 为从零起算的跳过条数，范围 0–1024。需分段时固定其他条件，按已返回条数递增 offset，读至 total。当前 supports 反查最多 366 条，所有类型合计最大 625 条。格式、方向、关系名和上限会在定位前校验。指针为原件内 JSON 路径或从 1 起算的闭区间行号，/ 表示整条原件。按节点 provenance 对照来源定位和许可。
- L0 的 basis 区分来源声明、编辑建议和只有元数据的类型入口。可分别选择不同维度。例子为 `{"command":"query","id":"p","level":"L0","text":"Turn-based combat","override":{"scope":"scene:card_battle","dimension":"time","value":"real time"}}`。只对相同对象和维度返回差异，保留未决。替换建议只影响本次显示，不能传播到其他场景或重写原件。
- 多项时保留 schema、mode、snapshot_id、filter_sha256，将 1–32 个子项放入 items。输入上限 1 MiB。外层先校验隔离与版本，按原序逐个处理。子项应使用独立 id，非法项按 id 或位置单独修正重试。批量返回成功仍须检查每项。

| 退出码 | 状态 |
|---|---|
| 0 | hit、multiple、zero_hit、ok、batch |
| 2 | invalid_request |
| 3 | no_catalog、snapshot_missing、snapshot_corrupt |
| 4 | id_missing、version_missing、unavailable |
| 6 | isolation_failed，停止整批 |
| 7 | reader_error |

缺档或损坏不得切换库。没有原件的固定读取与正常查询零命中分开报告。评测不向调用者透露排除明细。启动方须限制文件权限，摘要无法替代运行隔离。

## 覆盖与待验

- T01–T02。目录版本 2026.12.1，创作保留旧六项，新增 51 项。隔离保留五项并新增 49 项。全部为候选，发布和退役均为零，无拆分或历史退役映射。[编辑表](terms.psv) 按 ID、中文、英文、父项、行为边界和别称排列，g/o/t/a 指 GDI、OGM、GLB 和 A2Z。GDI 248 项依次为 8 新增、7 归并、228 资料、5 待确认。OGM 223 项为 14、7、196、6。七对共享同一能力 ID，不能重复计数。decisions.json 的 targets 分别列出每个目标的依据、父项和处理结果。混合来源的任务专用译名只用于原任务，普通定义不继承。[资料分组理由](materials.json) 与 pending.json 独立。其余 GDI 变量 44、技能 25、菜单 23、索引 7、词典 1 保留原用途。
- T03。1,373 张游戏图和 28 张类型图共引用 168 个不同词条。155 张 curated 有 1,516 次引用、1,618 条依赖。1,246 张 template 有 8,453 次引用、6,477 条依赖。836 张图出现依赖。smoke.py 逐条核对 9,969 次引用和 8,095 条依赖的原件指针。互指与协同没有执行顺序含义。
- T04–T05。逐个回查新增项的中英文主名，创作覆盖 51/57，评测覆盖 49/54，旧项未计入双语覆盖。相似词默认 related。只有编辑对照原句可判 equivalent 或 different_effect。旧 L1 保留历史原句对照，当前问题以 comparison 的变体判定为准。容量信息单独返回 insufficient，不能推断拒收后的去向。
- T06–T07。134 个类型入口只分发元数据和链接。七维预设按项目、场景、对象或阶段限定。按[题面关联表](tasks.txt) 覆盖 21 atom、28 combo、23 repo。用 `task.atom_attack_cooldown@0.1.0` 核对同帧扣费和独立冷却，`task.atom_active_frames@0.1.0` 核对有效帧位置，`task.combo_boss@0.1.0` 核对威胁切换、距离和恢复期。仅使用可见 README。关联为编辑判断，具体条件和结果保留在 L3，并非已验证实现。
- T08–T09。100 份原稿各有可经 contains 到达的 L2 原段分组，包含 three_switches 的 Core Flow、状态转换和开关段落。隔离视图没有原稿分组。原件只作回归，未归并的实例保留独立出处。600 份契约留在评分侧。冻结策略清空 tasks 并令 sources 仅含 a2z，先求同组、镜像、重复与派生闭包，再建立独立视图。无法保留全部父项的混合候选整体排除。原稿、旧 input.sort_side、新 input.expiry 和混合 input.timed_sort 均不能重开或反查。隔离包仍可查独立限时挑战。无共享查询缓存。[回归测试](../tool/tests/test_capability_v2.py) 覆盖错误单项重试、并列截断、固定版本与整批拒绝。
- T10 待 Local 01 在缺库、零命中和拒绝参考时验证继续设计，按原快照重导历史签认件。用[冻结 C/D 问题](pairs.json) 对同一保存结果和隔离视图按 L2、上限 10 回放。C 使用原词与同语别名，D 再纳入译名。维护端 paired-replay.json 记录 10 组中英查询的 40 次结果。D 下 8 组首位实例相同，辅助模式和冷却时间各有两种首位实例。不同语言可指向同一能力下的不同实例。尚未测量同稿净新增提示、误合并、错误拆分、原创误配、耗时收益或独立语义准确率。两端冻结输出后再由评分方复核。
