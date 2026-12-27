---
title: "Resource closure"
ticket: 1
status: built
interactive: false
review: "high"
baseline_revision: "f7630cfa61b3010165958524ba728d70fadfc966"
---

## Verification & AC Proof

2026-12-27 · Windows · Python 3.12.10 · Godot 4.5.1.stable.mono.official.f62fdbde1。文件定位以 `kb/tool/local_kb/` 为根，测试在 `kb/tool/tests/`。原始回执存于维护机 `logs/kb/reconcile73/`。执行命令和范围另见[交付对账](../../../reconciliation-73.md)。

| ID | Implementation (file:line) | Executed Test / Command | Observed Result |
|---|---|---|---|
| E11-REQ-01 | module_contract.py:75 | test_resource_cycle_and_shared_font、test_cycle_keeps_active_snapshot_unchanged | 脚本自引、回指根场景、非根环与续行均被拒。索引、指针和原快照字节未变。 |
| E11-REQ-02 | module_contract.py:102 | test_resource_cycle_and_shared_font | 合法场景与脚本两处共享字体，只复制一次。注释不建边。 |
| E11-REQ-03 | module_contract.py:17、57、199、211 | test_indirect_file_and_parent_collision、test_missing_indirect_module_is_not_substituted、test_new_version_omitting_known_license_does_not_activate | 拒绝缺间接固定版本、传递文件与父目录冲突。缺字体或 Demo 任一已知许可都阻断激活。 |
| E11-REQ-04 | module_contract.py:168 | test_pinned_projection 和两次 verify-module | 两份既有模块可独立导入并接入模板，未改原件、历史投影或登记证据。 |
| INV-1 | reader.py:29、reopen.py:85 | test_independent_reader、test_game_tree_readonly | 从独立目录查询与打开。目标项目无改写。 |
| INV-2 | reopen.py:49、admin_sources.py:134 | test_new_version_requires_own_contract、test_missing_indirect_module_is_not_substituted | 新版本不得借旧契约或改取同名异版。 |
| INV-7 | admin_snapshot.py:81、admin_decide.py:9 | test_uac_19_invalid_transition_or_record_leaves_no_change、test_pinned_projection | 核验未提升候选生命周期，发布决定保持原值。 |
| INV-12 | admin_modules.py:18、admin_score.py:80 | verify-module、verify-score、verify-feedback | Windows / Godot 4.5.1 mono。无头、模板宿主及截图分记。 |
| INV-15 | admin_boundary.py:61、104、110、184、admin_template.py:31 | test_host_boundary.py | 目录与模板打包均检查裸 .gd。合法混合后缀场景通过。相对资源加载被拒。 |
| INV-18 | module_contract.py:29、127 | test_signal_and_method、test_resource_literals_and_host_comments、test_visual_state_is_checked_against_script | 注释掉的接线不能通过。全局回调和未声明写入拒绝。 |
| OKR-1 | module_contract.py:75 | test_module_contract.py、test_host_boundary.py | 19 项与 7 项通过。只计本票范围，不作为历史分档获批。 |
| UAC-06 | admin_modules.py:18 | verify-module ui.score_display@0.1.0、verify-score | 独立与模板宿主通过。计分 7→9，重复连接仍 1 次，释放成功。 |
| UAC-10 | module_contract.py:211 | test_recipe.py、verify-recipe | 配方固定引用可用，缺精确依赖报具体版本。外部任务采用由②另验。 |
| R02-04 | module_contract.py:75、127 | test_search_and_open、test_terms_and_facets、verify-module ui.result_pulse@0.1.0 | 检索与打开契约一致。重复、倒退、暂停、静音、隔离、输入、释放通过。 |

### 复现与修复

- `red11` 中三种环均未报错。改用有向图环检测，保留共享资源和按确定顺序生成的复制清单。
- `red11b` 暴露大小写与注释误判。首次复验的 Windows 临时文件名只差大小写，改成不同文件名后通过，未放宽生产路径校验。
- `red11d` 两个复制顺序均放过文件与目录占位冲突。现按大小写折叠检查每个目的文件及其父目录，覆盖 A→B→C。
- `red11e` 六个分支暴露续行、空路径、带单引号的路径、裸脚本及注释接线。用真实引擎证明续行会拼为资源路径。共用维护端注释规则和字符串解析。
- `red11f`、`lastred-module_contract` 和 `binary-guard` 覆盖清点后改写。按解析的同一份字节复核摘要，失败时不更新快照。二进制字体已加入固定回归。
- `red11g` 与 `sweep-red` 分别复现新版同时漏文件和声明。按既有两个模块的两份脚本、两份场景、Xolonium 原件的实际 SHA-256 核对随附许可。无名称推断，不要求新字体沿用旧许可。
- `lastred-host_boundary` 捕获混合后缀场景误判与隐藏脚本检查不一致。扫描、打包和模块投影统一识别。

### 最终候选复验

- `python -B -m unittest discover -s kb/tool/tests -t kb/tool -v`，507 项通过。此前历史导出用例与快照锁冲突，单测通过后分开运行整轮，保留原始错误。
- `python -B assessments/mechanic-coverage/test_blind_gdd.py -v`，8 项通过。两组测试与六个输入文件的前后摘要见[回归批次与证据](../../../reconciliation-73.md#回归批次与最终候选)。本机回执为 `acceptance-full` 和 `acceptance-blind`。
- 当前票据只交付维护端资源闭包修复。①②引文分组和②读取根问题见[跨仓交接](../../../../../docs/workflows/local-04-reader-compatibility.md)，留给对应读取端核验，未修改兄弟仓。

## Review

Amelia DEBUG / BUILD，interactive=false，review=high，commit=none。控制流、跨文件及历史、验证缺口、契约与标准四个独立角色加一次新上下文遗漏复核。未配置外部审阅模型，按并发上限分批使用当前会话同级模型。已核对各视角的 Checked。独立 bmad-code-review 另见下节。

NOT VERIFIED：用户项目实际复制、消费者签认、人工听感、任意动态脚本和未登记素材的许可内容。已知摘要约束限登记材料，新增来源由维护者另审。未改变 H1、H2 和公开读取协议。

## Code Review

### 2026-12-27

**Code review complete.** 0 `decision-needed`, 0 `patch`, 0 `defer`, 2 rejected.

High · change / focused · handoff。以本地 f7630cfa 之上的未提交差异为输入。原生 stager 的 diff-in 标为 NO_VCS，在实际工作区核对原始基线和差异，未创建可提交的复核分支。独立复核只读。修复与实测归 BUILD。

独立复核覆盖控制流、文件依赖、验证缺口、意图、标准与输入一致性六个视角及一次全新遗漏复核。22 条原始意见归并为 12 组已解决问题和 2 条不成立意见。原始判定见本机 triage-final.json。
- [x] F1 跨行字面量漏检（module_contract.py:48）。Godot 4.5.1 实测展开续行，修复后 red11e 对应用例通过。
- [x] F2 注释掉的宿主脚本被当作依赖（module_contract.py:120、admin_boundary.py:110）。宿主场景与脚本同用活动源码，旧路径注释可忽略。 两个入口复用同一函数，快照用例保留旧路径注释。 宿主只核活动接线，注释连接被拒绝。 脚本扩展名与注释识别已统一。
- [x] F3 裸 .gd 与大小写混合文件可能漏检（admin_boundary.py:104、admin_template.py:31）。扫描、模板和投影共用后缀处理。目录与打包反例均由失败转通过。 目录与模板的两个分支均已复验。 共用 source_suffix 与扫描反例。
- [x] F4 清点后保存脚本导致摘要与投影不一致（module_contract.py:50、module_contract.py:81、test_module_contract.py:287）。按实际解析字节复核，受控修改时快照不变。 许可变更和二进制字体变更分别失败，旧快照未改变。 binary-guard.py 临时副本验证失败，三个快照文件未变。 已将字体原件加入清点后受控变更参数组，纳入固定测试。
- [x] F5 同一字体从新版本同时漏报许可和清单（module_contract.py:73、module_contract.py:16）。已知字体和随附许可按原件摘要绑定，red11g 拒绝激活。 临时版本 0.1.1 在只漏 Demo 声明时仍能激活。sweep-red 失败。登记两个现存模块的场景及脚本摘要后，分别遗漏 Demo 声明、字体声明都拒绝，旧版仍有效。
- [x] F6 引号与空路径误判（module_contract.py:61）。成对解析字面量，含单引号路径可重开，空路径拒绝。
- [x] F7 跨三层的文件与父目录冲突缺少判据（test_module_contract.py:250）。闭包包含中间项和末端，祖先占用触发失败。
- [x] F8 大写脚本回调未测（test_module_contract.py:225）。大写扩展名与裸脚本均报宿主所有权冲突。
- [x] F9 交付阶段对账链接未就绪（story-resource-closure.md:45）。本次创建对应文件并核查相对链接。
- [x] F10 注释末尾续行误吞下一行的回归风险（admin_boundary.py:110）。先去注释，再合并续行，已在失败快照用例加入该分支。
- [x] F11 混合大小写场景误拒父路径（admin_boundary.py:61）。a.TsCn 的 HUD/Panel 正例通过。
- [x] F12 测试文件超出 400 行（test_module_contract.py:400）。去重并复核现为 400 行。

### Rejected

- 相对路径自引可以绕过整个入口。已由 `admin_boundary.py:163–167` 拒绝，实测返回 ADR-0035 external path。
- 要求摘要检查自动鉴定任意新字体的许可内容。ADR-0050 约束随附许可和既有版本，新增来源的合法性仍需人工核准。
