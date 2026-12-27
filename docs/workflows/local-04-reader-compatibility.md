# Local 04 与消费端的固定来源

2026-12-27。以下为本次本机只读联调的适用范围。旧接口不改变当前开发仓的发布状态。固定来源和当前工作区分开放置。不得以日志目录提供运行时数据。

| 使用方与入口 | 读取位置 | 本次实测 |
|---|---|---|
| Local 01 的视觉 v1 | 独立检出下的 `kb` 及配套程序，由 **仓根** 设置 `LOCAL01_KB_ROOT` | `背包满` 命中 `visual.inventory_full@0.1.0`，固定重开成功，无关词零命中。开发仓被拒，返回 `reader_corrupt` |
| Local 02 的 M00 | 独立检出的仓根，加当前仓下单独的 v2 配套目录 | 两种语言均能用 `local02 template` 查询。传当前开发仓返回 `publisher_checkout_required` |
| Local 01 的事后能力检索与 Local 02 的 M01 | [正式包](../../kb/releases/README.md)下的 `v2.6/author` 和 `gdd-v1/author`，按实际任务选包 | ①“背包满时拒收物品”返回 3 条。②核准能力快照 `kbc-365d668d7e98551589fe43b8`，GDD“背包”多项候选且未采纳 |

## 消费端版本和正式包身份

① 首轮依据 `26da677`。2026-12-27 18:16 本机记录 `1c5fc67264e3e77d80993d47e03118e1b71804d8`，复跑当前仓与固定仓的视觉查询、固定仓联合查询和消费端反例，四组输出逐字节一致。此次复跑只覆盖这些调用，H1 和业务签认沿用原证据。② 的本机 HEAD 无法解析，以下按文件 SHA-256 识别本轮实际读取器。

| ② 文件 | SHA-256 |
|---|---|
| `local02/kb.py` | `ecdd88e5f46811d5873c6a77e36f221d89b8d1ca7848043f9e47fa1aeabf72b1` |
| `local02/blueprint.py` | `d18e9ff60115dc55ed5b18dc3a277f5226161218766092426d655c4d18d4b7d4` |
| `local02/m01/terms.py` | `be9aad9eec8871f0c56d905622b3543e9fca32b1c16708ae06da698aa0680bfa` |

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

在用于①的单独终端按需设置 `$env:LOCAL01_KB_ROOT = 'C:\kaifa\local04-compat'`。该设置仅适用于上述版本的适配器，不替换正式能力包的可信回执。使用结束后关闭终端。旧快照为 `kbs-07b076cddbbd05bd`。① 的 17 文件闭包摘要为 `ba8e4c5b80b9d2bcd5b4b5b533b262d9bbec4fdc9618d5bdc41fb9ca179f3a17`，本次开发仓为 `56bbbc7fbd16a5e91993f8d2c309c5cba18078153ec37a144be80a606022c585`。该拒绝表示读取程序与固定清单不一致。

在②仓根使用 [M00 双语言步骤](local-02-m00.md)。应在没有 `LOCAL_KB_ROOT` 覆写的进程内运行。该变量与①的变量不同。② 现有读取器对子进程使用工作目录，实测指定已批准的固定检出，同时只给测试进程设置 `LOCAL_KB_ROOT` 指向 `kb/fixtures/contract-l01`，GDScript 与 C# 均返回 `snapshot_missing`。取消覆盖后两种语言均能查询。未发现本例返回错误数据。后续由②显式传入核准的 `--kb-root`，并复验环境变量污染反例。

对照 §2.2 的行为引文时，同时传递行号、原文和范围。同段相邻的证据才能组合。两端按引文分组时都会把第 1、3 行之间的空行压成一个换行符。用下面的三行最小输入可重现。原稿检索为零，分组后命中 `definition.o:damage_over_time@0.1.0`。两端均保留了行号，可用来判定并拆开不连续或跨范围的引文。

```text
Toxin damages the guard.

This effect repeats every 250 ms.
```

复验① `workbench/kb_group.py::chunks` 与② `local02/m01/terms.py::segments`。空行分隔时不应产生持续伤害候选，确实相邻时仍须保留正例。该分支尚未作业务签认。检索结果不改变原稿、采纳记录、H1 或项目状态。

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
