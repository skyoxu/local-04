# 机制推导 1.3.0 复验

[使用说明](../../kb/mechanics/semantic.md) · [读取器锁](semantic-reader.json) · [基线](pairing.md) · [设计决定](../../docs/adr/ADR-0056-mechanic-semantic.md)

## 主要结果

每格为命中数与可评分数。取参考集合中的任一项即算命中。来源、任务、文本长度及标注方法不同，不求合并分数。

| 组别 | 指标 | 1.2.0 首位 | 1.3.0 首位 | 1.2.0 前三 | 1.3.0 前三 |
| --- | --- | ---: | ---: | ---: | ---: |
| A2Z 整稿 | 主循环 | 100/100 | 100/100 | 100/100 | 100/100 |
| A2Z 整稿 | 类型 | 98/100 | 98/100 | 100/100 | 100/100 |
| GDI 旧映射 | 主循环 | 4/40 | 10/40 | 6/40 | 12/40 |
| GDI 旧映射 | 类型 | 20/141 | 28/141 | 24/141 | 36/141 |
| GDI 文本有据子集 | 主循环 | 4/19 | 10/19 | 6/19 | 12/19 |
| GDI 文本有据子集 | 类型 | 18/79 | 27/79 | 22/79 | 35/79 |
| GLB 任务开头 | 主循环 | 12/37 | 16/37 | 15/37 | 20/37 |
| GLB 任务开头 | 类型 | 17/41 | 20/41 | 23/41 | 28/41 |
| GLB 完整任务 | 主循环 | 12/37 | 15/37 | 16/37 | 19/37 |
| GLB 完整任务 | 类型 | 18/41 | 21/41 | 24/41 | 27/41 |
| 自编双语短稿 | 主循环 | 2/14 | 14/14 | 2/14 | 14/14 |
| 自编双语短稿 | 类型 | 2/14 | 14/14 | 3/14 | 14/14 |

## 样本、权限与误差

**历史回归。** 原 100 份 A2Z 整稿全部进入 established 分支，已有主项的长稿沿用旧候选。故本组只说明兼容性。原拓扑与八维覆盖仍为 100/100，辅助前六 50/50，38 份直接列入、6 份控制权待确认、6 份阶段待确认。24 个兼容性探针均通过。完整回放两次输出相同。

**GDI 诊断。** 保留 [原标签映射](transfer.json) 和固定的 [Blazium Games 资料](https://github.com/blazium-games/game-design-index/tree/98b5c2d77cb94b3cec0dffb8acce934bb1530f30)（MIT）。沿用去重、冲突组排除和 152 份输入。作者已接触过该语料。新增 [逐条证据复核](gdi-review.json)，按正文摘要关联，span 为原文起止字符位置，左闭右开。复核在新版读取器冻结后、该组新版得分揭晓前完成。没有改变原标签。supported 表示正文有支撑线索，insufficient 表示所需信息不在短文中，conflict 表示明确冲突。对多标签分别判定，不把缺证计为错误标签。

- 40 份文稿共 43 条机制关联。21 条存在支撑线索，其中一条社会推理还需投票裁决，现有推理只能解释一部分。20 条缺证，2 条把实时战斗映射为回合制，摘要分别以 b52768716、eb94cd46 开头。单列的机制子集仅取 20 条有据且无已知范围缺口的关联，合并为 19 份文稿。类型子集使用相同的有据筛选。
- 旧映射下主循环无候选由 25 份降到 21 份，类型无候选由 77 份降到 63 份。首位类型退化两份，按原顺序从零编号的 117、120。前者对战回合被体育比赛挤到前面，后者收集任务让冒险排在平台动作前。两份参考仍在前三。
- 有据子集仍漏掉 8 条机制关联，包括节奏切块、渗透警戒、砍击、决策分支、战术与回合时钟、线索归因等。应分别检查动作和对象是否跨句、是否缺少同义表达，不能把标签本身塞入检索输入。

**跨来源隔离评测。** 固定 [NJU-LINK GameLogicBench 任务](https://github.com/NJU-LINK/GameLogicBench-Tasks/tree/fcc0b01fcc2fd2d95998478152222e6ab916fcdf)（任务说明采用 CC BY 4.0）。取全部 28 项组合任务与 23 项工程任务。未选原子任务。保存 [两个来源文件摘要与参考映射](design-holdout.json)。仅根据独立的 task.yaml 任务说明标注参考，未读取解法。先锁定读取器，再按说明固定标签，预测时使用 game/README.md 去掉一级标题后的正文。另测首个二级标题前的片段，两种长度使用同一批任务。无可信标签的维度留空。37 项可评分主循环，41 项可评分类型。经大小写与空白规范化后无重复，也没有与前两组原文完全相同的输入。

这是对预测程序隔离答案的留出测试。任务档案曾是知识库来源，项目层面无法保证完全未接触。任务和参考来自不同文件，但由同一开发会话映射标签，缺少外部独立双标。不能等同于独立作者新写的完整游戏 GDD。完整任务的 37 个主项中，6 个未返回候选，另外 12 个有候选但前三未匹配。完整任务计分项无退化，开头片段有一份类型首位退化（索引 1）。两种长度不重复累计。

**补充稿。** [16 篇全新中英文短稿](new-briefs.json) 在冻结后由同一会话编写，存在作者熟悉规则的偏差。每种语言 7 份正例和 1 份未定玩法稿。两版均在两个未定样本上保留未决。仅作功能验证，不计入第三方成绩。

## 本地复验

先运行 [历史回放](semantic_replay.py)，再运行 [GDI 对账](gdi_audit.py)、[GLB 留出测试](design_holdout.py) 和 [补充稿](new_briefs.py)。旧档案使用本机维护端 ZIP，原始第三方内容不随本次增量再发布。若缺少原件或摘要不符，拒绝评测。普通推导无需上述材料。输出文件须使用新路径。

```powershell
python -B assessments/mechanic-coverage/semantic_replay.py --output logs/kb/semantic/check-a2z.json
python -B assessments/mechanic-coverage/gdi_audit.py --source artifacts/kb/gdd-v1/raw/gdi.zip --output logs/kb/semantic/check-gdi.json
python -B assessments/mechanic-coverage/design_holdout.py --source artifacts/kb/gdd-v1/raw/glb.zip --gdi artifacts/kb/gdd-v1/raw/gdi.zip --output logs/kb/semantic/check-glb.json
python -B assessments/mechanic-coverage/new_briefs.py --output logs/kb/semantic/check-briefs.json
python -B -m unittest discover -s kb/tool/tests -t kb/tool -v
```

预测器在临时目录运行，只接收正文和投影。没有实施操作系统级权限隔离。各组原始输出位于本机 logs/kb/semantic，校验值如下。

| 原始输出 | SHA-256 |
| --- | --- |
| a2z.json | `9b257aad2f49846f8f5ac410a907ee92bd202f3b75b90f552152b2b51e66d912` |
| gdi.json | `bcd34d3e1be3285325cbb7dc711ba4921b1b21092969f9307f1559814810eadc` |
| design.json | `f84ab12a41ec9a589a3b3cb32d24c11471a1a1c04b324f6238abf6fdf6534eba` |
| new.json | `b809ac351265b26d39e9787f6c2a19d90cd34cf069aa5f54c50affba3d5f4138` |
