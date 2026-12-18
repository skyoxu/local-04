---
title: "Local 04 上游承重细节（PRD 未显式写出部分）"
backlink: _bmad-output/initiative-local-04/initiative-local-04.md
source: local-04-knowledge-prd-v0.1.md
---

# Local 04 上游承重细节

本文件是 [initiative-local-04.md](initiative-local-04.md) 的 spec 自写伴随文件，只收录上游 [local-04-knowledge-prd-v0.1.md](../../local-04-knowledge-prd-v0.1.md) 中会影响下游决定、而 [prd-local-04.md](prd-local-04/prd-local-04.md) 未逐字写出的细节。按承接 epic 分组；“源”指上游章节。PRD 已写出的内容不在此重复。

## 全局

| 细节 | 源 | 承接 |
| --- | --- | --- |
| 一个代码实物可被多个预设或配方引用；条目间引用是多对多 | §2 末段 | E01 条目模型 |
| 一个游戏里的角色名、奖励规则和素材保持其项目来源；模板只收录抽出的通用行为及最小示例 | §2 末段 | E03、E04 入库规则 |
| 公共目录的新版只由项目显式选择采用；④不自动升级任何已采用引用 | §3 第 3 步 | E01（`open` 不回退近似版本，INV-2） |
| 离线时按本机已取得的目录状态标注退役；只剩退役提示或指向新版时报告原版本内容缺失 | §3 第 2 步 | E01（INV-3、INV-9） |
| 结构、行为、视觉与 Windows 导出分别记录验证环境 | §5 首段 | 全部可执行条目（INV-12） |
| 本次参照的固定修订：newrouge `47c8e1f0`（复用判断、建仓指引）、newrouge `1b9c7382`（K1-K5 提取基线）、ji-mu-yun `4cabe160` | §1.1、§6、§8.1 | E01、E02、E05、E07 |

## E01 目录内核与只读查询

| 细节 | 源 |
| --- | --- |
| 内核复用验收三例：精确查 `action-platformer` 命中、查不存在的字符串返回空、可见集合为空时不泄出候选；以 24 条真实类型 CSV 记录为受控输入 | §8.1 末段 |
| 结果视图由宿主确定性渲染；“真正零命中”与“快照不可用”在结果中可区分 | §7.1 A4 |
| `open` 命中返回原文、来源、媒体与已知退役标记 | §7.2 B2 |
| `local02-kb-adapter` 的一致性要求：相同输入直调 CLI 与经薄壳所得业务结果一致；缺版本、空命中与不可读目录可区分。④提供可供此测试读取的夹具 | §8.2 表第 1 行 |

## E02 通用 GDScript 工程模板与建仓指引

| 细节 | 源 |
| --- | --- |
| 模板 ZIP 内含“Godot 资源标识”（`.uid` 等）与逐文件 SHA-256 清单 | §1.3 首段 |
| 交付档位映射：未指定时 `playable-ea`，已有显式选择则沿用；`playable-ea`、`fast-ship` 对应 `host-safe`，`standard` 对应 `strict`；`playable-ea` 在相应节点比对受管内容，哈希变化时再判断 Git 差异是否改变含义。④只说明档位，宿主执行 | §1.1 表 §1.2 行 |
| 指引列出的待检查项：清理名称与路径残留（`README.md`、`AGENTS.md`、`docs/`、`.github/`、实际 `project.godot` 中的旧仓名、技术栈、工作流与发布名称、需求标识、失效路径） | §1.1 表 §2.1 行 |
| 指引列出的入口索引检查文件：`README.md`、`AGENTS.md`、`docs/PROJECT_DOCUMENTATION_INDEX.md`、`docs/agents/00-index.md`；②按目标仓实际路径重建 | §1.1 表 §2.2 行 |
| 指引中的仓库级硬检查在清理名称、路径与入口之后运行；旧章节任务文件与回执不再是检查条件 | §1.1 表 §2.3 行 |
| 可选项目健康页由②按目标仓已有入口启动；未启用时仍可通过文档索引继续 | §1.1 表 §2.4 行 |
| 模板 README 写清 Godot 版本、Windows Desktop x86_64 预设、命令与文件摘要；目标机安装匹配引擎导出模板后导出，在 Windows 启动 EXE 并复核同一交互 | §1.3 实物表末行 |
| 导出命令使用原生 `--export-pack` 与 `--export-release`；参照 newrouge `scripts/ci/export_windows.ps1`（去掉 .NET 步骤）与 `smoke_exe.ps1`（适配项目日志） | §7.3 C6 |
| 部分采用（仅合导出预设）不引入示例节点、计数器或输入动作；声明版本与实测环境分别给出 | §7.3 C1、C5 |
| 更改复制出的工程名与内容只影响该项目 | §1.3 实物表第 1 行 |
| GameASG-Bench 的表达方法：合法初态、玩家动作、稳定状态、拒绝结果与不变量，转写为 Godot 输入与观察约定（模板冒烟写法参考） | §1.3 候选来源表 |

## E03 Capability 词条与视觉参考

| 细节 | 源 |
| --- | --- |
| 建库来源固定出处：Game Design Index（blazium-games/game-design-index）、Open Game Mechanics Dataset（Thaelith/open-game-mechanics-dataset）、GameGenres（gamegenres.labtecnosocial.org）、GameLogicBench（NJU-LINK/GameLogicBench-Tasks，arXiv 2609.21562）、A2Z GameSpec-Bench（huggingface KRAFTON/A2Z-GameSpec-Bench） | §2.1 |
| 普通词条无匹配时保留原词；并列展示原词、候选用语、适用理由和出处 | §2.1 首段 |
| 典型机制修订保留四项信息（GDD 原段、④候选及理由、①采纳或舍弃部分、修改后表述）——由①保存，④词条需提供前两项 | §2.2 末段 |
| 视觉参考覆盖：字体字形覆盖与字号、正文/背景可读性、状态色与图标形状、角色与环境材质对比；适用背景、目标分辨率与引用来源 | §2.4 第 1 行 |
| 反馈动画与声音字段：触发、时长、强度、可打断时点、静音时识别方式；听觉与视觉读取同一结果 | §2.4 第 2 行 |
| 视觉实拍元数据：条目版本、场景、输入或所示状态、引擎与运行环境；核验范围限于画面对应的环境 | §2.4 末段 |
| A3 只吸收 ji-mu-yun `prototype-rpg-ui-optimizer-zh` 的玩家可见性检查问题，不调用其整套工作流 | §8.1 第 2 行 |

## E04 原子模块与组合配方

| 细节 | 源 |
| --- | --- |
| 拆分方法四步：固定示例（记录场景、脚本、节点、资源与使用条件，读实际调用方）→ 划分行为（不同对象所有则拆开；仅同生命周期必须共同工作的节点随同一模块）→ 隔离接入（最小 `.tscn`、GDScript、必要资源与传递依赖，入口、参数、资源槽交给调用者）→ 核验与标记 | §3.1 |
| 模块卡六问的最少内容（适用项目、驱动与配置、实例化/连接/释放、状态改变、依赖与素材、验证），含 `instantiate()`/`add_child()` 示例与参数名、类型、默认值、单位、范围 | §3.2 表 |
| 复制模块时连同子场景、脚本、字体、材质等传递依赖，并在独立目录检查资源能解析 | §3.2 契约段 |
| 原 HUD 参考截图为分数 8 的官方画面（`screenshots/dodge.png`，修订 `14fcc0e`），仅作源参考 | §3.2 拆分实例 |
| 仅改接线顺序也须发布新配方版本 | §3.3 表第 1 行 |
| 配方参与组件职责：Godot Timer 发时间事件，宿主持有分数，ScoreDisplay 只呈现输入值；宿主控制停表、清零与子树释放 | §3.3 表 |
| 上游样例中 `knowledge/recipes.json` 按完整配方引用定位正文、模块卡与验证入口；`python knowledge/open_recipe.py <id@version>` 为上游样例命令形状，本仓对应 `python kb/tool/open_recipe.py <id@version>`（ADR-0034 §3） | §3.3、§4 第 7 行 |
| F3 采用组合配方时计时器触发一次，宿主从 0 加到 1 | §4 第 10 行 |

## E05 机制骨架、轻预设与类型指南

| 细节 | 源 |
| --- | --- |
| 原有类型名须经发布核验才能成为可选机制骨架；24 份指南只作建库来源，正式骨架另有发布 ID | §6 K1、§8.1 第 3 行 |
| 八维度各自的字段清单（空间、时间、输入、运动与物理、镜头、集成约定、循环/阶段/转场、资源与规则边界） | §2.3 维度表 |
| 夹具需覆盖：卡牌与格子探索同分时说明双方都匹配“回合”和“移动”并展示各自支撑的进度条件 | §8.3 末段 |
| 骨架查询返回候选、默认值、冲突与查过的范围 | §7.4 D2 |
| 普通指南和模块不占主骨架名额 | §2.3 第 2 点 |

## E06 引擎工具目录与官方排错索引

| 工具（固定提交） | 版本与环境要点 | 源 |
| --- | --- | --- |
| Coding-Solo/godot-mcp `1209744f` | Godot 可执行文件 + Node.js 18+；UID 操作另有版本要求；需求快照 Star 6,536 / 核对 6,988 | §2.5 |
| hi-godot/godot-ai `24e776c3` | Godot 4.7+、uv、编辑器插件；4.5 只读接口设计；Star 3,417 / 4,020 | §2.5 |
| aigengame/godot-agent `ae208aeb` | Godot 4.6+、Python 3.13+；Windows headless 与 live；截屏/录帧需交互桌面；Star 57 / 60 | §2.5 |
| IvanMurzak/Godot-MCP `81e69594` | Godot 4.3+ .NET 编辑器、.NET SDK、项目 C# 程序集；Star 326 / 410 | §2.5 |
| haxqer/godot-skill `037c03e9` | 上游以 4.7 验证、声明兼容 4.x，4.5 需复核；Star 254 / 260 | §2.5 |

| 排错症状（godot-docs `33e08e14`，4.5 文档） | 首个检查 |
| --- | --- |
| Windows 点击系统控制台后编辑器像是冻结 | 检查控制台选择模式，按 Enter 退出（Troubleshooting） |
| GDScript 运行报错或断点停下 | Debugger 的 Errors 与 Stack Trace（Debugger panel） |
| 碰撞视觉位置对不上 | Debug 菜单开启 Visible Collision Shapes（Debug 工具） |
| 高速刚体穿过薄墙 | 相同初态与速度下核对连续碰撞检测、碰撞体厚度、物理步长（物理排错） |
| Windows 导出时没有预设或提示缺模板 | 核对 Windows Desktop 预设与导出模板，重新导出并启动产物（导出项目） |

| 细节 | 源 |
| --- | --- |
| 工具查询输入：Godot 版本、语言、Windows 环境、可用桌面、已安装工具、当前任务；输出：适合操作、前提、限制、固定来源、选择理由 | §2.5 首段 |
| 工具结果分类：适用、条件未满足、仅供参考，并列明依据；未知条件返回“待核验”及原因 | §7.7 G2、§8.3 末段 |
| 示例：“Windows、Godot 4.5、GDScript、无交互桌面、检查主场景”先给无界面检查与脚本指导，需采集窗口画面时再列有桌面要求的操作 | §2.5 末段 |
| 排错零命中显示版本与检索条目数，保留项目现象；`python knowledge/lookup_debug.py <症状>` 为上游样例命令形状，本仓对应 `python kb/tool/lookup_debug.py <症状>`（ADR-0034 §3） | §7.7 G3 |
| 结果区分仅上游声明、本机已安装、项目已验证 | §7.7 G4 |

## E07 管理员维护与发布

| 细节 | 源 |
| --- | --- |
| 可参照 ji-mu-yun `maintain-knowledge-base`（`4cabe160`）的校验命令、派生索引与 dry-run；迁移需对齐④条目与版本归档 | §8.1 管理员行 |
| 引擎专属 skill 条目逐项声明可执行操作和依赖 | §6 K4/K5 |
| 核验内容：词条核对原义和出处；可执行组件在声明环境运行最小示例，记录正例、边界或反例及限制 | §3 第 2 步 |

## OQ 处置总表

| OQ | 处置 | 去向 |
| --- | --- | --- |
| OQ-1 | 已决定（无人值守）：保留原版 0.1.1，0.1.0 先登记缺失再按 ADR-0036 补档 | initiative Notes |
| OQ-2 | 已关闭：并列顶层 `kb/`，复制 `kb/` 分发 | ADR-0034、spine AD-1/AD-2 |
| OQ-3 | 已决定（无人值守）：首轮全部 candidate，发布只由管理员决定记录 | initiative Notes |
| OQ-4 | 已关闭：新契约族 `local-kb.*.v1`，不建在 `knowledge-publish` 之上 | ADR-0033、spine AD-6 |
| OQ-5 | 已关闭：4.5.1 mono 导出模板，E02 联网安装（编排方授权） | ADR-0035 §4 |
| OQ-6 | 已关闭。H1 可零引用，唯一已发布主骨架仅约束 H2 | [Local 01 联调契约](../../docs/workflows/local-01-kb-contract.md) |
| OQ-7 | 已关闭：独立入口 `kb/tool/local_kb.py` + `local-kb.cmd`，别名同目录 | ADR-0034 §3 |
| OQ-8 | 政策已决定（无人值守）；逐源核验留在 E03、E04、E06 | initiative Notes |
| OQ-9 | 已决定（无人值守）：UAC-12 留在首轮，E04 增加最小反馈模块 | initiative Notes |
| OQ-10 | 产品解释已决定（无人值守）；快照分发与布局随 OQ-2 关闭 | initiative Notes、ADR-0034 §5 |
| OQ-11 | 已决定（无人值守）：不裁剪 | initiative Notes |
