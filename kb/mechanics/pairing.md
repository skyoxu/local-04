# 整稿推导 1.2.0

[规则清单](pairing/manifest.json) · [机制与变体](adaptation.md) · [设计决定](../../docs/adr/ADR-0055-mechanic-pairing.md) · [复验结果](../../assessments/mechanic-coverage/pairing.md)

当前默认 [1.3.0](semantic.md)。复验 1.2.0 时从仓库根目录执行，使用 Python 3.11+。沿用 77 套机制、46 份指南与 13 份变体。仅修改独立候选推导，普通目录与 H2 状态不变。

```powershell
python -B kb/tool/mechanic_infer.py --edition 1.2.0 list
python -B kb/tool/mechanic_infer.py --edition 1.2.0 infer C:\design\draft.md
python -B kb/tool/mechanic_infer.py --edition 1.2.0 check kb/mechanics/examples/platform-owner.json
python -B kb/tool/mechanic_infer.py --edition 1.2.0 check kb/mechanics/examples/survival-owner.json
python -B kb/tool/mechanic_infer.py --edition 1.2.0 check kb/mechanics/examples/disguise-dialogue.json
python -B kb/tool/mechanic_infer.py --edition 1.1.0 list
```

## 按证据复核

1. 查看 `evidence`、`priority_evidence` 和 `references`。排序只在已有的前三项内调整，优先使用正文前 1,600 字符中规范化后的前 1,100 字符内的明确行为或类型短语。候选顺序不构成签认。
2. 在 `suggestions` 查看原始建议与 `skipped`。有缺口或变体歧义时先澄清，不能从辅助建议绕过。
3. 查看独立的 `pairings`。每项是两个指定成员与必要提供方的候选。把其中一项的 `request` 原样交给同版本 `check` 复核。删除 policy 即按普通组合校验，可以重现 `original_conflicts`。同一请求不能追加自定义端口或阶段。多个候选分别通过不能推断它们合并后仍通过。
4. `direct` 表示本次没有检测到阻断，宿主仍要实现事件转换。`owner` 声明唯一控制方及 `handoff` 所列停用项。宿主须在更新前确认 `host_before_step`，否则阻止运行。`stage` 表示必须隔离输入和时钟，退出当前阶段前释放控制权。宿主不支持这些条件时，保留原阻断。所有 review 结果均不自动接线或签认。

## 上轮三处冲突

| 可复验请求 | 原冲突 | 调用方要做的事 |
| --- | --- | --- |
| [平台与近身攻击](examples/platform-owner.json) | move_x | 平台控制器负责移动和垂直运动，攻击端关闭两轴移动，只读取宿主位置并控制姿态 |
| [生存与制作](examples/survival-owner.json) | gather | 生存循环负责采集，将已提交库存传给制作检查，每笔采集和消耗只结算一次 |
| [伪装与对话](examples/disguise-dialogue.json) | choose | 进入对话先锁定身份并切换输入上下文，退出对话再交回选择权 |

## 规则表

每条规则列明控制方或独立阶段。具体转交和约束见 [pairs.json](pairing/pairs.json) 的 route、guard 字段。

| 主项与关联项 | 方式 | 控制方或阶段 |
| --- | --- | --- |
| `aim_evade+equipment` | direct | — |
| `aim_evade+projectile` | owner | aim_evade |
| `ball+schedule` | direct | — |
| `beat_window+recall` | direct | — |
| `beat_window+route` | direct | — |
| `branch_choice+schedule` | stage | planning |
| `chain_blast+grid_place` | stage | placement |
| `deduction+constraints` | direct | — |
| `disguise+branch_choice` | stage | dialogue |
| `geometry+craft` | direct | — |
| `logistics+production` | direct | — |
| `logistics+route` | stage | planning |
| `match+schedule` | direct | — |
| `orders+grid_place` | stage | construction |
| `photography+topdown_move` | direct | — |
| `platform_jump+combo` | owner | platform_jump |
| `platform_jump+run_build` | stage | intermission |
| `production+grid_place` | direct | — |
| `proximity_attack+platform_jump` | owner | platform_jump |
| `pursuit+topdown_move` | owner | topdown_move |
| `slide+pursuit` | owner | slide |
| `survival_cycle+craft` | owner | survival_cycle |
| `tactics+run_build` | direct | — |
