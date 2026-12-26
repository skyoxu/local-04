# 1.2.0 辅助组合与跨来源评测

[1.1.0 基线](adaptation.md) · [调用与复核](../../kb/mechanics/pairing.md) · [组合回放程序](pairing_replay.py) · [跨来源协议](transfer.json) · [跨来源程序](transfer.py)

## A2Z100 同稿回归

先校验 1.0.0 与 1.1.0 原有回放摘要，再以同一批原文测试 1.2.0。原有三项候选集合与辅助前六集合完全相同，仅在已有候选中按行为与类型证据调整先后。作者看过这些样本，结果仅说明同稿复现情况。

| 指标 | 1.1.0 | 1.2.0 |
| --- | ---: | ---: |
| 主项首位 | 90/100 | 100/100 |
| 类型首位 | 83/100 | 98/100 |
| 主项前三、类型前三、实选拓扑、八维结构 | 各 100/100 | 各 100/100 |
| 辅助检索前六 | 50/50 | 50/50 |
| 对应辅助已列入匹配主项草稿 | 27/50 | 38/50 |

上一版已有的 27 份组合全部保留。20 份仅关联中，11 份可直接列入，4 份依赖唯一控制方，5 份需要阶段隔离。原有 3 份输入冲突增加 2 份唯一控制方方案和 1 份阶段隔离方案。总计 12 份条件方案都可显式复核，原始请求仍被拦截。没有一项直接代表运行接线成功。24 个既有探针均符合预期。

两份类型首位未命中。neon_spray 首位为解谜，参考为动作平台。snowfall_draw 首位为射击，参考为技巧街机或解谜。两者均有交叉类型特征，保留次选。首次开发回放还发现“追求纪录”和“用光影铺路”误提权，已补操作语境和反例。最终逐稿比较没有原为真而降为假的计分项。

## GDI 跨来源短文测试

本机已有的 [Game Design Index 固定版本](https://github.com/blazium-games/game-design-index/tree/98b5c2d77cb94b3cec0dffb8acce934bb1530f30) 由 Blazium Games 按 MIT 许可发布。冻结标签映射后，仅取 game 条目的核心循环短文。排除整文重复和标签不一致组，标题、来源路径、类型与机制标签均不传给预测进程。只按预先固定的类型别名与十种 signature 映射计分，不按测试结果增加映射或调参。未分发第三方短文。

1,373 条记录中有 1,213 条重复，160 组唯一短文中排除 8 组标签矛盾文本，剩下 152 组，长度为 63 至 238 个字符。141 组能对齐类型，40 组能对齐机制，34 组两项都能对齐。5 组均无法对齐，保留预测但不计分。相同输入交给两个版本。

| 指标 | 1.1.0 | 1.2.0 | 1.2.0 无候选 | 1.2.0 有候选但前三未命中 |
| --- | ---: | ---: | ---: | ---: |
| 类型首位 / 前三 | 20 / 24，共 141 | 20 / 24，共 141 | 77 | 40 |
| 主项首位 / 前三 | 4 / 6，共 40 | 4 / 6，共 40 | 25 | 9 |

短文中最大的缺口是没有召回候选。本轮仅在前三内重排，无法补充缺失的候选。短文会省略输入、空间和主循环背景，来源 signature 也未必代表唯一主项。例如有短文明说实时战斗，来源却标为回合战斗。未据此删除难例。应优先核实外部标签、补充通用动词组合与缺证追问，再用新样本测试。GDI 已用作项目知识来源，本次在冻结后隔离预测，不具备全新、独立人工标注的整稿盲测条件。

## 复核方法

从仓根运行。第二条命令依赖维护机已固定摘要的原始 ZIP。所有输出使用新路径。运行时查询和组合不依赖日志、原始 ZIP 或评测目录。

```powershell
python -B assessments/mechanic-coverage/pairing_replay.py --output logs/kb/pairing/review-01.json
python -B assessments/mechanic-coverage/transfer.py --source artifacts/kb/gdd-v1/raw/gdi.zip --output logs/kb/pairing/transfer-review-01.json
python -B -m unittest discover -s kb/tool/tests -t kb/tool -v
```

同稿回放两次字节一致，摘要为 `a51f9994d6cc10462518eb84f7aff60cfbabc68ceed73efd43f4f377e3b9760b`。单次短文对照输出摘要为 `43ab1792cdc684433f88ca860068f0a56202e70bf9ecabb1fcd4156a40d816c7`。

## 23 份原缺口明细

| 稿件 | 主项与辅助 | 上一版 | 本轮 | 原始阻断原因 |
| --- | --- | --- | --- | --- |
| `abyssal_chain` | `chain_blast+grid_place` | 仅关联 | 阶段待确认 | input/target |
| `afterglow` | `proximity_attack+platform_jump` | 冲突 | 控制权待确认 | input/move_x |
| `afterglow_network` | `survival_cycle+craft` | 冲突 | 控制权待确认 | input/gather |
| `anomaly_factory` | `logistics+production` | 仅关联 | 列入草稿 | 无 |
| `ashen_citadel` | `orders+grid_place` | 仅关联 | 阶段待确认 | input/target |
| `backwalker_camp` | `pursuit+topdown_move` | 仅关联 | 控制权待确认 | input/move_x, input/move_y, camera/view |
| `beat_reroute` | `beat_window+route` | 仅关联 | 列入草稿 | 无 |
| `beatstorm` | `aim_evade+projectile` | 仅关联 | 控制权待确认 | input/aim |
| `borrowed_faces_2d` | `disguise+branch_choice` | 冲突 | 阶段待确认 | input/choose |
| `chameleon_slide` | `slide+pursuit` | 仅关联 | 控制权待确认 | input/move_x, input/move_y |
| `cold_case_archive` | `deduction+constraints` | 仅关联 | 列入草稿 | 无 |
| `gateline_2d` | `tactics+run_build` | 仅关联 | 列入草稿 | 无 |
| `golem_workshop` | `aim_evade+equipment` | 仅关联 | 列入草稿 | 无 |
| `grand_atelier_2d` | `geometry+craft` | 仅关联 | 列入草稿 | 无 |
| `harukaze_student_council_casebook` | `branch_choice+schedule` | 仅关联 | 阶段待确认 | input/cancel |
| `hell_casino` | `production+grid_place` | 仅关联 | 列入草稿 | 无 |
| `last_catch` | `match+schedule` | 仅关联 | 列入草稿 | 无 |
| `pixel_pennant` | `ball+schedule` | 仅关联 | 列入草稿 | 无 |
| `rhythm_of_response` | `beat_window+recall` | 仅关联 | 列入草稿 | 无 |
| `ssitgim` | `platform_jump+combo` | 仅关联 | 控制权待确认 | input/move_x, camera/view |
| `todays_best_spot` | `platform_jump+run_build` | 仅关联 | 阶段待确认 | clock/mode |
| `wham_bam_logistics` | `logistics+route` | 仅关联 | 阶段待确认 | input/target, input/connect |
| `whispers_of_the_wild` | `photography+topdown_move` | 仅关联 | 列入草稿 | 无 |
