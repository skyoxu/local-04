# Local 04 与消费端的固定来源

2026-12-27。Local 04 在 `89fd2c35` 复验了两端默认读取入口。下表分开列出沿用的早期证据与本轮实测。固定来源和当前开发仓分开放置。日志仅作审计，不提供运行时数据。

| 使用方与入口 | 读取位置 | 证据范围 |
|---|---|---|
| Local 01 的视觉 v1 | 独立检出下的 `kb` 及配套程序，由 **仓根** 设置 `LOCAL01_KB_ROOT` | 沿用早期视觉 v1 复验。`背包满` 命中 `visual.inventory_full@0.1.0`，固定重开成功，无关词零命中。开发仓被拒，返回 `reader_corrupt` |
| Local 02 的 M00 | 固定检出或其独立只读导出，另传工程配套 v1 或 v2 | 两语言和两版配套都能读取。未核准的开发仓检出与导出均拒绝 |
| Local 01 的事后能力检索与 Local 02 的 M01 | [正式包](../../kb/releases/README.md)下的 `v2.6/author` 和 `gdd-v1/author`，按实际任务选包 | 两端核对同一能力快照。①机制组经 HTTP 和 CLI 对照。②已保存合成样稿的两个分组分别查三种视图，六次均为预期零命中，GDD“背包”查询返回多项候选 |

## 消费端版本和正式包身份

① 默认机制组入口首次修复版本为 [e953038](https://github.com/skyoxu/local-01/commit/e953038188f973a5df77c9c8959a5533f5ad0671)。`runtime/kb.local.json` 指向 `../local04`。在新进程中对照 `/api/kb/review` 的 `action=group` 与 `kb-review --action group`，未重启既有工作台。初查的 `26da677` 和复跑的 `1c5fc67` 仅支持各自的历史结论。此次未重验视觉 v1 和 H1 业务签认。

② 按实际导入的文件摘要确认版本。06t 接入了 06s 的分段和模板修复，并补充 F7 摘录否定保护。06t 的四文件清单摘要为 `efffa9c84b86f13acc5c02852d834687b2066e2f0da04fb41cda34884cc7cfcc`。表中保留该轮生产模块摘要。后续中文提示复验使用① `9bad818`、② `06h` / 07i，见[专项结果](#中文提示专项)。

| ② 文件 | 06t 复验时的 SHA-256 |
|---|---|
| `local02/kb.py` | `6552016f163c0edc22910496997f8bef2796aa70e7060a50a4d8bf1b2dd27927` |
| `local02/blueprint.py` | `d18e9ff60115dc55ed5b18dc3a277f5226161218766092426d655c4d18d4b7d4` |
| `local02/m01/terms.py` | `b3422bce8c73bb86d7f8559b21b0c5bfc1b63310aa37f20f5072d6a2a054a057` |

初查时②无可解析的 HEAD。对照修复前的反例时，`local02/kb.py` 的 SHA-256 为 `ecdd88e5f46811d5873c6a77e36f221d89b8d1ca7848043f9e47fa1aeabf72b1`，`local02/m01/terms.py` 为 `be9aad9eec8871f0c56d905622b3543e9fca32b1c16708ae06da698aa0680bfa`。这两项仅用于辨认旧版。

② 经 `local02.m01.terms.verified` 核准以下 author 包。表中每个摘要均和对应的 `receipt.json` 文件一致。v2.5 与 v2.6 的 author 能力快照相同，消费端仍须分别核准协议、用途、模式及可信回执。

| 仓内目录 | 协议与用途 | 快照 | 回执 SHA-256 |
|---|---|---|---|
| `kb/releases/v2.6/author` | `v2.6` / `capability` | `kbc-365d668d7e98551589fe43b8` | `57199c9b2551bef1c091c0757c4ed7611e9ab1c3f6720882e2021f5becbc12a4` |
| `kb/releases/gdd-v1/author` | `gdd-v1` / `gdd` | `kbs-07b076cddbbd05bd` | `f001d22503e9fc3a52e97d7958732bcc1121b80fa5f3dc8a14333798bed15a00` |

## 准备固定仓根

以下示例仅在首次准备时运行。目标路径必须尚未创建，并与当前开发仓分离。复用已有目录前核对其实际 HEAD 和干净状态。② 校验真实独立检出，禁止以软链接、改写 HEAD、修改摘要或关闭检查绕过。若目录已存在且状态不合，改用新的空目录，不覆盖本地文件。

```powershell
$publisher = 'C:\kaifa\local04'
$compat = 'C:\kaifa\local04-compat'
$pin = '3e97c760bf0bc4ac0dd83dab9832cdc8bc13046f'
if (Test-Path -LiteralPath $compat) { throw 'Choose an unused checkout directory.' }
git clone --no-hardlinks --no-checkout $publisher $compat
if ($LASTEXITCODE -ne 0) { throw 'Cannot clone Local 04.' }
git -C $compat checkout --detach $pin
if ($LASTEXITCODE -ne 0 -or (git -C $compat rev-parse HEAD) -ne $pin) { throw 'Wrong source revision.' }
git -C $compat status --short
```

## 分别运行

在用于①的单独终端按需设置 `$env:LOCAL01_KB_ROOT = 'C:\kaifa\local04-compat'`。该设置限于视觉 v1 固定来源复现，默认机制组复验应在没有该覆盖的新进程运行，不替换正式能力包的可信回执。使用结束后关闭终端。旧快照为 `kbs-07b076cddbbd05bd`。① 的 17 文件闭包摘要为 `ba8e4c5b80b9d2bcd5b4b5b533b262d9bbec4fdc9618d5bdc41fb9ca179f3a17`，本次开发仓为 `56bbbc7fbd16a5e91993f8d2c309c5cba18078153ec37a144be80a606022c585`。该拒绝表示读取程序与固定清单不一致。

② 见 [M00 双语言步骤](local-02-m00.md)。正常运行无需设置 `LOCAL_KB_ROOT`。旧读取器继承错误目录时会把有效模板误判为缺档。06t 的 `KB.open` 将已核准目录显式传给 `--kb-root`，并清除子进程中的该变量。仅在对照进程把它指向 `kb/fixtures/contract-l01`，固定检出和独立导出各测 GDScript、C# 与配套 v1、v2。8 组的退出码、标准输出和错误输出均与同一来源的清洁对照一致。另从测试副本移除所需快照，外部完整目录无法补缺。GDScript 返回 `snapshot_missing`，C# 返回 `csharp_template_pending` 并保留缺档明细。

## 默认入口技术复验

按 §2.2 对照行号、原文和范围。下例应保留第 2 行空行，两端均不应返回 `definition.o:damage_over_time@0.1.0`。删去空行，保留同段相邻关系时，两端均应返回该候选。旧读取器曾在合并第 1、3 行时丢失空行，现已在上述版本复验通过。

```text
Toxin damages the guard.

This effect repeats every 250 ms.
```

| 入口 | 实测结果 |
|---|---|
| ①机制组、② M01 分组 | 各 12 项。相邻正例保留，空行、跳正文、跨小节或不同段落未合成持续伤害。另核同段、未核实引文和 1,024/1,025 字符的同一事实。33 条短引文合成 1 段，96、97 条长引文分别拆为 32、33 段。97 条时①仅验证分段，未验全页检索，②分组按上限返回 `group_limit` |
| ② M00 | 16 项来源与路径对照，含 4 项未核准来源拒绝。另核两种语言缺档，均未借用外部目录 |
| ② F7 | 10 项中英文对照。只摘肯定片段、遗漏同句否定时，分组和能力图均显示 `omitted_negation`，扫描为零。混合出处另验 4 组，均只保留有效肯定出处 |

核心 42 项由两端各 12 项、模板 16 项和缺档 2 项组成。HTTP 与 CLI、v3 样稿、F7 和配对复验单列。06t 暴露的整段归因与图内断行两项限制在后续版本单列复验。所有复验都不自动采纳、写回原稿或签认项目。

## 中文提示专项

“玩家抽一张牌。”后接“天空下雨。”时，提示应仅引用抽牌所在行和对应事实。单条摘录中的“玩家抽”和“一张牌”若被两个 `U+2028` 隔开，不应拼成抽牌提示。保留独立完整句的提示。上述两例在② 06t 均已复现，均未产生正式机制命中。另在① `e953038` 独立核对能力图，HTTP 与 CLI 均把断开的短语标为 `localized`、`candidate_only=true`。两端使用各自的提示处理逻辑，以下按版本分别核对。

| 默认入口 | 本轮独立复验 |
|---|---|
| ① [9bad818](https://github.com/skyoxu/local-01/commit/9bad8188c999ef9d8b22d0805acf4695d9574929) | 同一份已保存的受控样稿，HTTP 与 CLI 均只移除第 28 行断行误提示。第 27 行完整句保留原事实与候选标记，第 29 行无提示。12 项机制组回归通过 |
| ② 06h | 45 组固定输入由 06t 的 30 组符合预期增至 45 组。分组只引用实际参与的行与事实，图和原文均不跨行界拼出提示。完整句、行内空格与强调、独立正例均保留。正式候选、比较、分页和采纳状态与旧版对照一致 |

② 实载 `local02/m01/terms.py` 为 `804cb490cb44827af9fbd047e805e018230f6d1cbf397e1ea1f5e99828e73a56`，`local02/m01/_reader.py` 为 `1116c7d036c9d53876f85b27dea2d338a068f55d2f0106a4ca36372eccc3be15`，均按文件 SHA-256 识别。`reader.zip`、`local02/kb.py` 及④正式供数包未改变。②另验分组 12 项、F7 语境 10 项、v3 合成样稿 6 次查询。M00 沿用同一模块与输入的上轮证据。

45 组按输入和视图计数，含 33 组行与分页对照、12 组行内多事实与原文对照。原脚本对重复提示的行号与事实做了交叉组合，初判 44/45。改为逐项配对 `lines` 与 `by_line` 后，`repeat-group` 只有第 1 行对应 f1、第 3 行对应 f3，独立重放一致。按相同原始期望值复核为 45/45。

`segment_index` 是当前页原始 `segments` 的零基下标，受阻段仍占位。分组与能力图对照中，首段遗漏否定，第二段的有效提示指向下标 1。应先定位再过滤展示。

另对照 7 组边界，首轮 5 组符合预期。其余 2 组经 M01-AC04a、AC17 核实后补验。按组查原文时只引天气句不会得到抽牌提示，按行查可提示但不挂事实。同一行的不同摘录保留各自地址，完全重复的地址只计一次。严格解析提示字段的调用方需识别新增的 `by_line` 和 `segment_index`，提示仍然仅作线索。

中间版 reader-hints/06f 仍会把“失去护盾”或“减少费用”列作相邻生命动作的依据。修订版对此两例分别查原文、分组和能力图，6 组都只指向生命动作对应的第二条事实，其他返回字段保持一致。另测同一行的护盾、扣除生命和第三个动作。末句为“恢复生命”时提示只归第二条事实，末句为“消耗生命”时另列第三条事实。两种输入各查三个视图，均未挂上护盾事实。没有重新评定 T08、T09 或真实项目接收。

迁移时由消费端分别批准新读取器闭包和发布来源，再复跑固定样例、缺档及退役重开、两种语言及错误来源用例。回退时恢复原来已批准的仓根及发布包。保留旧签认件。H2 继续关闭。

## 独立导出与恢复

两种输入都使用各自版本的 `python -B kb/tool/local_kb_admin.py export-readonly --output <新目录>/kb`。读取时只保留导出的 kb 及单独给出的配套目录。接收方在执行读取器前核对自己的可信摘要。

| 条件 | ④ 自带程序 | ② GDScript 和 C# |
|---|---|---|
| 当前导出 `kbs-b380cd49fe1cb66f` | 两语言 `open` 成功，均为 published，含原件与发行件 | 读取器摘要未列入信任表，v1 和 v2 组合均为 `delivery_digest` |
| 固定提交导出 `kbs-f328bb9082a962b0` | 同上，计入发行件分别为 10 和 15 个文件 | 两语言分别以 v1 和 v2 配套执行 `template`，四种组合均通过 |

② 的 `template` 响应保留历史来源，GDScript 对应 `kbs-07b076cddbbd05bd`，C# 对应 `kbs-5b1d01428c2e4b35`。两者的 `origin.lifecycle` 均为 `candidate`。另以 `origin.publication_evidence` 核实 `kbs-f328bb9082a962b0` 的发布决定，保留旧快照的原始状态。

② 当前只读工具树的批准摘要为 `42702ca7e66a79c08d1cdb2c1d3a91aa071d4242d0a05fa1b84356b2ef7ea667`。应由已批准的固定检出生成独立只读包，导出目标必须为新的空路径。直接将新开发版放入旧消费端会触发以上拒绝。不要修改消费端摘要来绕过验证。

在 Local 02 仓根运行以下命令。示例将配套与导出包分开，不把开发日志列为依赖。

```powershell
if ($env:LOCAL_KB_ROOT) { throw 'Use a fresh process without LOCAL_KB_ROOT.' }
$compat = (Resolve-Path ../local04-compat).Path
$reader = Join-Path (Split-Path $compat -Parent) 'local04-reader-3e97c760/kb'
if (Test-Path -LiteralPath $reader) { throw 'Use an unused export location.' }
python -B "$compat/kb/tool/local_kb_admin.py" export-readonly --kb-root "$compat/kb" --output $reader
if ($LASTEXITCODE -ne 0) { throw 'Read-only export failed.' }
foreach ($version in 1,2) {
    $extras = (Resolve-Path "../local04/docs/templates/m00/engineering-extensions-$version").Path
    foreach ($language in 'GDScript','C#') {
        python -B -m local02 template $reader --language $language --extensions $extras
        if ($LASTEXITCODE -ne 0) { throw "Template check failed for $language." }
    }
}
```

按 `recovery.required` 仅恢复所选语言。v1 含 3 份，v2 含 5 份，另加对应清单。四组均实测缺件、错误摘要、恢复三种状态，依次返回 `extension_missing`、`extension_digest`、成功。只读核验不触发 prepare、apply 或签认。真实导出、打包与启动历史见 [M00 原交付记录](local-02-m00.md#原交付复验范围)。
