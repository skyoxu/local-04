# v2.3 机制检索和作品反查

## Local 01 接入约定

延续 local-capability v2 的 query、open、relations、固定版本及错误状态，目录版本 2026.12.4。只使用独立新包，入口为 reader23.py，嵌入时为 reader23.ScopedReader(view, root)。不要套用 v2.2 的 CandidateIndex、替换 nodes 或按旧匹配词预选，会漏掉行为改述。直接调用新读取器的 run，内部完成候选索引、消歧、排序、截断。启动器校验包及视图摘要后再导入。跨模式、版本、配置、原文禁止共用缓存。

- 正文按原格式 query，默认 L2。作品名不能提供机制证据。混合查询可写 `《Slay the Spire》 Deck building`，也可使用 `Slay the Spire: Deck building`。有具体机制证据才按作品消歧。
- 主动反查使用 L2 查询 `work:Slay the Spire` 或 `作品：Slay the Spire`，完整匹配作品名或 slug。返回作品内的图谱记录，作为出处索引，不能计为机制命中。只看 provenance 和作品记录时仍可用 material 级资料查询，按版本用 open 回查。
- 明确查词使用 `mechanism:Run` 或 `机制：跑动`。普通正文中多义词证据不足时可返回 zero_hit。C 沿用同语，D 允许跨语。原有整句已审核比较保留，自然语言改述只作候选。
- matches 中保留 matched、comparison 与 node.provenance，在 comparison 内增加 basis、signals、work 等依据字段，用于区分作品、名称、别名、能力和上下文。不可使用作品查询或相关候选自动签认。固定 v2.2 的查词、预选、入口与快照继续用于历史回读。按原稿重新跑 C/D 和分段对照时分别冻结候选，避免先按旧规则截断。

## 本轮范围和固定包

依据 Local 01 本地提交 `893b9712f446b3c5e33cdccd56baff83e308cede` 的 `docs/workflows/kb-cd22-results.md`，文档 SHA-256 为 `22eaadb8e3c7661a6a2029aacdea39e5df37d69a99b15aadde4ea1ee22bf0aa2`。该报告的 219/870 首位由游戏名触发、163/870 仅有游戏名命中均属旧版观测值。本次只读报告，不读取原稿、冻结首答、分组输出或评分库来编词。未改 Local 01、服务或旧包。未使用付费模型。

基于 Local 04 `ec686c7403eb9af5fe0b9885bba7f76d190a6ab1`，[ADR-0043](../../../docs/adr/ADR-0043-query-evidence.md) 记录设计。运行 `git log -1 --format=%H -- kb/capabilities/v23/receipts.json` 定位本次提交。交付根为 `kb/releases/v2.3/`。两种模式各有 bundle.zip 和 receipt.json。维护端复建时另生成 smoke.request.json、smoke.expected.json 和 verified.json。可信启动器从仓内 [receipts.json](receipts.json) 读取固定回执，先验 ZIP、代码白名单、过滤摘要和视图，禁止从包内自取信任锚。

| 子目录 | 快照 ID | ZIP SHA-256 |
|---|---|---|
| author | kbc-1daa99deb56e182cec1e3c45 | d4625bdf8ef2e67029d3e9a6e1f017e8b2abe7306f9a26e14c12a45449fe0601 |
| evaluation | kbc-ef8bd01cf0245413b36b17ce | 9937884c7e05c0eacf0fd9b07e4a842609e2b4383f2a89f5d5e18bf612899f95 |

- 新包顶层为 reader23.py、reader.py、ranking.py、senses.py、scopes.py、view.json、许可及 objects。隔离侧禁止加载 author、旧历史缓存、审计对照、评分端或其他来源的模块。每份进程只装一套代码，先封闭目录再导入，按文档复用同一实例，不能先把 reader22 或旧 reader 模块导入同一解释器。scopes.py 保持原样。
- 两个包都从同模式 v2.2 的原件、节点、显式关系、决策、过滤配置逐一校验派生。未改候选、别名、翻译、图谱、模板字段或原件。创作 L1/L2/L3 为 244/10618/141，隔离为 241/10514/16。源修订和许可见回执。GDI 地图和机制、OGM 定义、GLB 题面、genres 元数据及链接沿用原界限。A2Z 及其派生仅在创作侧。过滤失败或快照不符均停止，不能回退。
- 评测 filter_sha256 为 `18b50135c53f24fc7a6229247e6c595d782838a9222ff04fe28dca37a1efce0e`。按模式独立解压，用标准输入送入同模式 smoke.request.json 的 UTF-8 字节后关闭输入流。按下列命令二选一。退出码应为 0，status 应为 batch，items 按序等于 smoke.expected.json。故意非法的末项只影响该项。与 v2.2 同一组 14 个探针，含 gravity 的无关短语预期改为零命中。

```powershell
python -I -B reader23.py --mode evaluation --view-sha256 d87688c3d16fa2072888b339bff6b06f0582c9da4f560e9c338553a071506be2
python -I -B reader23.py --mode author --view-sha256 e2b34d396645953781a7bfea48f206827723b9c0c461197671a9da0bb454b1dd
```

示例请求依次应返回零命中、作品的 3 条图谱记录、对应作品内的剧情选择机制首位、持续伤害定义。机制候选不等于行为签认。原件按 node.ref 发 open，反查按 relations 从已生效的 supports 获取。

```json
{
  "schema":"local-capability.request.v2",
  "mode":"evaluation",
  "snapshot_id":"kbc-ef8bd01cf0245413b36b17ce",
  "filter_sha256":"18b50135c53f24fc7a6229247e6c595d782838a9222ff04fe28dca37a1efce0e",
  "items":[
    {"command":"query","id":"ambiguous","text":"The selected cell is inside the board."},
    {"command":"query","id":"work","text":"work:Inside"},
    {"command":"query","id":"mixed","text":"《Inside》 剧情分支","profile":"D","limit":1},
    {"command":"query","id":"effect","text":"A venomous bite drains health once a turn.","profile":"D"}
  ]
}
```

## 判定依据

1. 先按来源转换器的字段角色拆出地图标识和图名，作品索引只收 game。完整作品名反查返回 comparison.basis=work、relation=insufficient。原始节点为了固定引用仍保留历史 aliases，不可将它们全部重新建成机制词。作品名不负责机制召回。显式书名号或作品前缀可消歧，正文中的多词大写名称只作辅助。剧情选择不会由 Inside 这个词单独推出。
2. 机制标题、别名、翻译、已审关联能力、稳定 ID 和完整原句分别标明 title、alias、translation、capability、identifier 和 statement。任意摘要子串没有独立准入资格。非完整短英文词在正文中还需公共定义的上下文支持。多义词另按动作、对象、状态变化及否定范围核对。信息不足保留 zero_hit。主动查词可用机制前缀。
3. behavior 的 signals 为同一分句内实际命中的语义线索，matched 可为规范名称，未必是原句子串。context 是词及独立上下文，term 是显式概念，reviewed 和 scope 沿用旧版已审比较。来源及证据范围用 node.provenance、pointer 和关系边核实。普通候选最多 related，不能由命中或重叠推断等价。分组长段仍应由 Local 01 分段。
4. 过滤、消歧、按引用去重后再排序和截断。请求上限、错误码和 [请求](../request.v2.schema.json)、[结果](../result.v2.schema.json) 外层契约不变。source 只约束可见候选，跨语扩展由 D 启用。未授权的外部词典、隐藏题料、测试句、预期标签不进入包。

## 对照结果

同一隔离来源、L2、D、上限 10，按两版独立原生 CLI 回放。对照文件与 ZIP 分开。负例要求零候选，有任意候选计误配。正例要求指定机制 ID 在前 10，否则计漏召。命中其他相关候选不算该 ID 命中，正例中的额外候选未逐项判正误。混合查询另看首位，作品反查不入机制统计。

- [场景题](scenarios.psv) 71 条。39 条反例误配从 28 降到 0，27 条正例漏召从 17 降到 0。另 5 条显式作品反查符合预期，其中一条为不存在的作品。
- [独立保留题](holdout.psv) 39 条。先冻结行为规则与初包，再另写全新问法。修复历史 ID 与已审比较排序兼容后重新核对，110 条查询的候选投影均未变化。21 条负例误配从 10 降到 0，16 条正例漏召从 13 降到 1。另 2 条作品反查符合预期。保留题未用于编词，仍为同一实施方设计，不能视作外部盲标。
- 6 个混合查询的目标首位从 4 增至 6。4 条剧情分支正例的指定 OGM 目标在前 10，GDI 对话后果定义排在它之前。两份包各穷检 1373 个作品 slug、9817 个图谱引用。裸 slug 不触发机制，显式作品反查都包含对应记录。旧版没有专用反查意图，不把旧版一般匹配当作反查成绩。
- 以下按场景合计。单元格为 v2.2 → v2.3 错误数 / 该场景分母。两类显式前缀是新增能力，查词和反查区别于一般自然语言表现。

| 场景 | 反例误配 | 正例漏召 |
|---|---:|---:|
| 作品名与普通用法 | 14 → 0 / 14 | — |
| 作品和机制同句 | — | 0 → 0 / 6 |
| 跑动与局次 | 3 → 0 / 6 | 4 → 1 / 4 |
| 持续伤害与圆点 | 3 → 0 / 4 | 4 → 0 / 5 |
| 躲藏与界面隐藏 | 3 → 0 / 5 | 4 → 0 / 4 |
| 附身与控球 | 3 → 0 / 4 | 4 → 0 / 4 |
| 剧情分支 | 0 → 0 / 4 | 4 → 0 / 4 |
| 友军伤害与减伤 | 2 → 0 / 3 | 3 → 0 / 3 |
| 追击与曲名 | 2 → 0 / 2 | 3 → 0 / 3 |
| 重力、震屏、冷却和原创 | 2 → 0 / 4 | 2 → 0 / 5 |
| 否定 | 3 → 0 / 10 | — |
| 证据不足 | 3 → 0 / 4 | — |
| 显式查词 | — | 2 → 0 / 5 |

## 证据、限制与复验

- [acceptance.json](acceptance.json) 固定题目、双版投影和结果摘要。evaluation/frozen.json 保留每条请求、候选 ID、匹配词、类型及父来源，evaluation/comparison.json 按场景记录误配、漏召和开放项。控制题不得用于同稿评测查询上下文。
- 开放项 holdout10 的中文改述“推着摇杆不放，人物一路朝前跑去。”未返回预期跑动机制。保留原题和失败结果，不据此补词。动作词形、句法范围、多种意图共句、跨句指代和嵌套否定仍可能误读。单词有意保守，裸 Run、dot 和 possession 可返回零命中。主动检索请使用明确的机制前缀。控制样例无法给出真实稿的准确率、误杀率或耗时。
- 两个 verified.json 核对来源、原件、别名隔离、错误摘要、历史快照、反查、T06a。evaluation 下还有 T04a/b/c 共 16 条及 20 条 L1 查询、T06b/c 范围比较，均通过。冒烟覆盖批量与逐条一致、T05、截断及非法项。原有关系与任务证据沿用 [v2.2 矩阵](../v22/README.md)。维护端共 212 项单测通过，两份包重建一致。证据见 tests.log、release23.log、verify23.log。
- Local 01 继续按同稿、同分组、同分段和候选上限分别对照新旧版本。按来源、basis 分开记录，比较首位、旧误配去向、被挤出的有效候选、误杀和额外耗时。保留 100 稿中超限、不可解析和可处理分母。入口集成、缓存隔离、T10 和业务收益仍待消费侧验收。不得扩大自动写稿、归并或拦截权限。

在 Local 04 根目录运行，依赖固定 v2.2 原包、过滤策略和历史验收素材。

新检出可直接执行 `python -B kb/capabilities/rebuild.py --through v2.3`，按顺序复建至本版。以下分步命令需要前一版的维护输出，当前结果写入 `artifacts/kb/capability-v2.3/`。

```powershell
python -B -X utf8 kb/capabilities/v23/release23.py
python -B -X utf8 kb/capabilities/v23/verify23.py
python -B -X utf8 -m unittest discover -s kb/tool/tests -v
```
