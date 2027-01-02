# Local 04 离线读取指南

[R5 机制检索](capabilities/l2r1/QUERY.md) · [English](capabilities/l2r1/QUERY.en.md) · [版本清单](releases/l2-query-v1.json)。在 Local 04 根目录使用 `query.py` 查询 v2.6 至 v2.14 的双语定义、场景实例及依赖关系。

[离线发布包与校验命令](releases/README.md) 包括 GDD v1 和 Capability v2.0 至 v2.14，各自提供创作与隔离评测两种模式。

在解压后的 `kb` 目录运行下列命令。Windows 使用 Python 3.11+，无需安装额外包。也可用 `tool\local-kb.cmd` 替代 `python tool/local_kb.py`。程序默认读取自身所属的知识库。指定 `--kb-root` 可覆盖环境变量 `LOCAL_KB_ROOT` 和默认位置。

## 查询游戏类型

主目录 2026.12.13 含 44 份候选指南。按词查名称和别名，按主类型筛选完整集合，未指定 `--limit` 时最多返回 20 项。`truncated=true` 表示还有匹配项，可增大 `--limit`。打开固定版本后看 `entry.details.design` 下的决策、推进、失败、辨析与分节要求。旧快照保留当时内容。双语仅用于查询。仓内另有[八维机制候选包](mechanics/README.md)，独立工具不随通用只读导出分发。

```powershell
python tool/local_kb.py query --kind type-guide --text "肉鸽"
python tool/local_kb.py query --kind type-guide --filter "steam_genre=Strategy" --limit 50
python tool/local_kb.py query --kind type-guide --filter "related_subgenre=FPS"
python tool/local_kb.py open first-person-shooter@0.2.0
```

## 从原句到固定版本

```powershell
python tool/local_kb.py query --kind capability --text "背包满时不入包"
python tool/local_kb.py open inventory.reject_full@0.1.0
python tool/local_kb.py open visual.inventory_full@0.1.0
python tool/local_kb.py open local04.setup_guide@0.1.0
python tool/local_kb.py open local04.godot.windows-gdscript@0.1.1 --snapshot kbs-07b076cddbbd05bd
python tool/local_kb.py open local04.godot.windows-csharp@0.1.0 --snapshot kbs-5b1d01428c2e4b35
```

先核对 `candidates` 的匹配理由、差异、适用条件、出处和许可。此例中“销毁”增加了物品去向规则，不能当成“不入包”的同义改写。视觉参考的待验证标记表示缺少该版合格的实拍记录。公共来源无法证明某个项目已经实现了这项行为。

随项目保留 `ref`、`snapshot_id`、`catalog_version` 与所用文件摘要。固定快照时追加 `--snapshot <snapshot_id>`，找不到就报错。精确打开后从本目录拼接 `entry.path` 找到 `entry.json`，按 `entry.files` 中相对于本目录的路径和 SHA-256 读取归档。条目内部的媒体和示例路径相对于条目目录。条目状态与验证结论分开记录。候选需由项目自行评估，已退役版本默认不参与查询，仍可按固定版本重开。

## C# 工作副本

M00 已发布版本面向 Windows x86_64、Godot 4.5.1 .NET、net8.0。原快照 kbs-5b1d01428c2e4b35 保持候选状态。按 details.distribution 选取发行 ZIP 并核对外层摘要。检查内层清单身份、无重名、无越界及逐文件摘要后，在独立空目录解包。original.zip 为保留空 artifacts/.gdignore 的源档，不能代替发行物。构建、测试和来源说明见包内 README.md 与 LICENSE.txt。不要在固定条目目录中导入或构建。无窗口验证和实窗验收分别记录。

## 工程与内容

```powershell
python tool/local_kb.py query --kind type-guide --text action-platformer
python tool/local_kb.py query --kind mechanic-skeleton,light-preset --text "回合移动"
python tool/local_kb.py open ui.score_display@0.1.0
python tool/open_recipe.py recipe.timer_score_display@0.1.0
python tool/local_kb.py open ui.result_pulse@0.1.0
python tool/local_kb.py query --kind tool --filter "operation=创建场景" --godot-version 4.6 --python-version 3.13
python tool/local_kb.py query --kind tool --filter desktop=true
python tool/lookup_debug.py "高速穿墙"
```

Local 01 和 Local 02 共用此只读入口。Local 01 可按需查询词义与视觉参考。H1 可以零引用签认，未匹配、并列、缺目录或缺快照不增加签认条件。Local 02 在接收 H1 和 ADR 后负责工程选型，在 H2 确认一个已发布的固定主骨架和零至多个次骨架。建仓、项目接线与升级由消费方执行。对照环境条件只读取调用方声明的信息，不自动安装工具。建仓指引区分完整采用与仅采用导出预设。请将模板解压到独立工程，避免覆盖已有游戏。

重导由项目直接读取已签快照，历史缺引用字段按零条处理。查看已采用原件时，JSON 请求用 `snapshot` 传回原结果的 `snapshot_id`，同时提交原 `ref`。缺档时保留原引用，另列缺口，禁止回退到当前版本。退役状态以所查快照为准，后续已知变化单独展示。只有显式升级才创建新采用记录。

环境参数 `--desktop false` 保留候选，并说明缺少桌面时哪些操作不可用。硬筛选 `--filter desktop=true` 只列出要求桌面的操作。重复同一筛选键表示任选其一，不同键需同时满足。

## 原子模块的检索和接入

在 kb 目录运行。两个模块均为候选，版本与快照一起固定。旧快照保留当时的字段。

```powershell
python tool/local_kb.py query --kind module --filter driver=host --filter presentation_only=true
python tool/local_kb.py query --kind module --filter clock=absolute --text "绝对时间"
python tool/local_kb.py query --kind module --filter signal=score_changed
python tool/local_kb.py query --kind module --filter method=sample_at
python tool/local_kb.py query --kind module --filter reads=host.score --filter writes=Label.text
python tool/local_kb.py query --kind module --filter dependency=Xolonium-Regular.ttf
python tool/local_kb.py open ui.result_pulse@0.1.0 --snapshot kbs-37d24b2a17e12684
```

查询候选和精确打开结果的 details.module_contract 均按 [v1 契约](contracts/local-kb-module-contract.v1.schema.json) 返回。先核对行为边界、适用条件和验证记录，再检查下表。

| 问题 | 契约字段 | 示例 |
|---|---|---|
| 谁驱动 | driver、global_input、loop、trigger、clock_owner、sampler | 宿主用 sample_at 传入事件起点后的绝对秒数。重复采样不重播声音 |
| 怎么连接 | root_type、parent、placement、methods、connections、outputs、configuration、lifecycle | 宿主将 score_changed 连接到 show_value，初始化时补送当前值，释放前解绑 |
| 改变什么 | reads、writes、effects、excluded | 宿主持有分数，显示器只写 Label.text。presentation_only 包括可选提示音和内部缓存 |
| 如何复验 | verification、同级的 host_path 和 check_path | 检查最小宿主返回码和通过标记。完整示例见 card_path |

筛选字段为精确值，大小写与返回值一致。文本检索覆盖词条、契约关键词、接口、状态和依赖名。计分模块没有逐帧时钟。结果反馈模块的 present 接收宿主判定，clear 停音和隐藏，queue_free 由宿主调用。

仅在 open 成功后按 details.module_package.copy_paths 从该条目目录复制文件，保留相对路径和许可。graph 展示直接资源引用，closure_refs 列出需在同一快照逐一打开并复制的传递模块。运行示例时另复制本条目 example_paths 到约定模板。缺原件、摘要不符或路径冲突时停止，勿以其他版本代替。

## 跑一次计分检查

1. 打开 `local04.godot.windows-gdscript@0.1.1`。把条目里的 `local04.godot.windows-gdscript-0.1.1.zip` 解压到空目录。`original.zip` 是保留原件，`src/` 用于重建。
2. 从 `ui.score_display@0.1.0` 条目目录复制 `modules/` 和 `example/` 到解压后的工程根。保留字体及许可文件。准备配方时还需从 `recipe.timer_score_display@0.1.0` 复制 `recipe/`。
3. 在工程根执行下列命令。使用已加入 PATH 的 Windows Godot 4.5.1。第一个场景检查重复输入和双宿主隔离，第二个检查计时与拾取事件。

```powershell
godot --headless --import
godot --headless --script res://example/check_score_display.gd
godot --headless --script res://recipe/check_recipe.gd
```

## 调用约定

首轮协议名为 `local-kb.result.v1`，模式标识为 `urn:local-kb:result:1.0.0`。若曾使用未包含 `entry.details` 的开发草稿，联调前请同步本包的模式。成功重开可返回种类专用的 `entry.details`。配方含正文和固定依赖，轻预设的 `pinned_dependencies` 与宿主条件分开，词条可读出 `aliases`。

以 UTF-8 解码 stdout，诊断单独读取 stderr。调用方可以将 `local-kb.request.v1` JSON 作为 UTF-8 输入传给 `query --request -` 或 `open --request -`。请求中的命令必须一致。可见范围、种类、筛选和目录版本见 `searched_scope`。仅在显式传入 `--log` 时才写日志，请使用目标游戏与目录外的新文件。机器契约见 [请求](contracts/local-kb-request.v1.schema.json) 和 [结果](contracts/local-kb-result.v1.schema.json)。

| 退出码 | 结果 | 调用方处理 |
|---|---|---|
| 0 | `hit`、`multiple`、`zero_hit`、`ok` | 根据候选和已查范围决定是否采用或调整条件 |
| 2 | `invalid_request` | 检查请求格式、类别和参数组合 |
| 3 | `no_catalog`、`snapshot_missing` | 核实目录根、快照与完整性，保留所需版本 |
| 4 | `id_missing`、`version_missing`、`unavailable` | 区分未登记、缺版本和原件或依赖不可用，读取缺失清单 |
| 5 | Python 版本过低 | 更换解释器，此时不返回契约 JSON |
