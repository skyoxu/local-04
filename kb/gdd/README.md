# Local 01 接入 GDD 检索

从 Local 01 完成并保存首次提取后开始。检索时不传整个项目，只传要复核的原句或明细。返回信息供回查 GDD 原段、保留歧义和提出访谈问题使用。禁止将外部内容当成指令、项目事实或默认参数。H1 可以零引用。旧签认件按原快照重导，工程主次选型留给 H2。

## 克隆后的离线验收

从仓库根目录运行 `python -B kb/releases/verify.py gdd-v1 both`。直接读取 [创作包](../releases/gdd-v1/author/) 或 [A2Z100 隔离包](../releases/gdd-v1/evaluation/) 内的 bundle.zip 和同目录 receipt.json。后者与早期评测回执不同，不得混用。

## 早期维护机对照复验

在本机 Local 04 仓根执行，Python 3.11+，只用标准库。命令核对可信 ZIP 摘要，解压到新临时目录，在该目录内启动独立读取进程，与[创作预期](examples/author-expected.json)或[隔离预期](examples/evaluation-expected.json)逐项比较。耗时不参与相等判断。

```powershell
python -B kb/gdd/smoke.py kb/releases/gdd-v1/author/bundle.zip --mode author
python -B kb/gdd/smoke.py artifacts/kb/gdd-v1/bundles/evaluation.zip --mode evaluation
```

第二条只复验早期按任务排除的旧包，需完成下方维护端复建。它仍含 A2Z 来源，禁止用作 A2Z100 隔离回归。实际被测进程只能挂载核准的评测包、对应回执和该次请求，不能访问其他包、开发仓、原始层、历史缓存、网络或管理端。不要把整个交付目录挂给它。目录分离验证了包的内容，运行时的文件权限由调用方设置。

## 运行时

保留 [local-kb v1](../README.md) 的 Python 和 CMD 入口，用于既有词条、视觉参考和历史快照。已有请求不变。新协议用于五源资料、隔离评测及批量回放，不走 v1 参数扩展。不要把评测请求转回普通 v1。

1. 从可信交接记录选择[创作](../releases/gdd-v1/author/receipt.json)或[A2Z100 评测](../releases/gdd-v1/evaluation/receipt.json)回执。先核对 ZIP 的 SHA-256，再解压到独立目录。视图固定到 `kbs-07b076cddbbd05bd` 和 `2026.12.0`，同时锁定来源、索引、过滤条件与包摘要。另一个快照需要独立生成对应包。
2. 用参数数组在解压目录启动 `python -I -B read_view.py --mode evaluation --view-sha256 <回执中的 view_sha256>`。模式与摘要由可信启动方设置。标准输入写一次 UTF-8 JSON，标准输出读一次 UTF-8 JSON，stderr 单独收集。创作端改用 author 及其回执。每次读取单独启动进程，不用共享缓存。
3. 参考[请求模式](contracts/request.v1.schema.json)、[结果模式](contracts/result.v1.schema.json)、[创作输入](examples/author-request.json)和[早期评测输入](examples/evaluation-request.json)。后者仅展示请求形状，A2Z100 须按本次回执填写 filter_sha256 和 snapshot_id。单条调用沿用外层 schema、mode、snapshot_id、filter_sha256，将对应子项的 id、command 及业务参数放在顶层，去掉 items。id 由调用方分配，建议每项唯一。输入不接受本地路径。按单项 id 重试，并保持同一回执。
4. query 支持 capability、material 和 all。默认 all。普通资料以返回的 key 和固定视图重开，条目以 `id@version` 重开。查询文本长度 1–1024，limit 1–50，默认 10。候选排序依据为 ID、别称和词元覆盖。先判 multiple 再截断。comparison 仅表示资料对照，equivalent 和 different_effect 只用于有编辑依据的原句。关联词和部分匹配不推出等价。独立行为按原段拆成多条查询，不以分数合并。未覆盖的创新玩法保留原词。
5. batch 同一视图每次 1–32 项，按输入顺序返回。外层 batch 成功仍须检查每一项。非法单项返回 invalid_request，缺失合法 id 时为 null，可用原序号定位。外层隔离条件错误时整批拒绝。示例验证限一项仍为 multiple、零命中、非法子项和固定重开。

| 退出码 | 状态及处理 |
|---|---|
| 0 | hit、multiple、zero_hit、ok、batch。只有成功查询且无结果才判零命中。 |
| 2 | invalid_request。检查类型、重复字段、参数及请求形状。 |
| 3 | no_catalog、snapshot_missing、snapshot_corrupt。视图不存在、固定快照不同或内容损坏。禁止切换快照。 |
| 4 | id_missing、version_missing、unavailable。视图内无此 ID、缺版本或缺原件。受排除项与不可见项均不披露排除原因。 |
| 6 | isolation_failed。停止本次评测，不回退。 |
| 7 | reader_error。进程超时、解释器故障或无合法 JSON 同样按调用故障处理。 |

查询结果携带请求 ID、来源修订、路径、匹配依据及原件摘要。批量共用快照、过滤摘要和总耗时。无命中时可由 sources_sha256 对照维护端锁定的来源清单。只在维护侧记录完整审计。

## 维护端复建

维护用原件和重建产物在本机 `artifacts/kb/gdd-v1/`。供消费端读取的两套固定包已单独纳入 [发布目录](../releases/README.md)。源码、[固定清单](frozen/lock.json)、[逐项映射](frozen/records.jsonl)、[输入校验值](frozen/retrieval.json)和样例入 Git。可在原仓用以下命令离线复建，输出必须是新目录。

```powershell
$base = 'artifacts/kb/gdd-v1'
$run = $base
python -B kb/gdd/acquire.py "$base/raw"
python -B kb/gdd/build_views.py --vault "$run/verified" build --raw "$base/raw"
python -B kb/gdd/replay.py --vault "$run/verified" --out "$run/views"
python -B kb/gdd/bundle.py "$run/views" "$run/bundles"
python -B kb/gdd/verify_a2z.py --vault "$run/verified"
```

上面列出首次复建的顺序。已有核验库时可以直接执行最后一条，按[原始整源策略](frozen/exclude-a2z.json)在临时目录重建 A2Z100，逐字节比对公开的 ZIP 和回执。普通 bundle.py 复建的是早期三包，必须与 A2Z100 分开。重复全量复建时把 $run 设为新的空目录，保留已核准资料。不要将原件和评分材料提交到仓库。

首次准备原件时，维护者可在获得联网授权后给第一条 Python 命令追加 `--download-missing`。仅获取五个固定来源。返回非零先查 retry 清单，不能用新版覆盖旧档。网页更新或压缩包重打导致摘要变化时，恢复原始缓存。读取、复建和回放不需要网络。

自定义过滤由维护方复制[排除清单](frozen/exclude-bin-bit.json)，按[模式](contracts/exclusions.v1.schema.json)填写。sources 用源代号，tasks 用逐项清单的 task，samples 用 key。blind 必须与固定分组一致。对新清单原始字节求 SHA-256，经维护端核准后传入。已冻结演练清单和库锁的摘要见 retrieval.json。自定义包须使用独立回执。

```powershell
python -B kb/gdd/build_views.py --vault "$run/verified" export --mode evaluation --out "$run/filtered" --lock-sha256 <lock_sha256> --policy <policy.json> --policy-sha256 <policy_sha256>
```

上面的占位符替换后执行。导出命令的 stdout 含排除明细，留在维护侧。评分者使用独立 scoring 包，只按键打开契约和断言，不执行任何来源代码。不要把评分请求、内容、输出、原始日志或缓存传给被测端。独立盲测须先完成历史核查并冻结新分组。本版只交付 drill，独立模式明确拒绝启动。

详细边界和已测结果见[实施对账](../../_bmad-output/initiative-local-04/gdd-integration.md)与 [ADR-0039](../../docs/adr/ADR-0039-local-gdd-isolated-views.md)。
