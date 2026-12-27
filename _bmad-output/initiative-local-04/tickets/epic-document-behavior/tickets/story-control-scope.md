---
id: 3
type: story
title: "Control scope"
parent: epic-document-behavior
covers: [E14-REQ-08, E14-REQ-09, E14-REQ-10, E14-REQ-11]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-13, INV-19, INV-20]
context: [docs/adr/ADR-0063-mechanic-roles.md, docs/adr/ADR-0064-mechanic-scope.md, docs/adr/ADR-0065-mechanic-evidence.md]
after: [2]
refined: true
hitl: false
risk: high
---

# Control scope

## Description

按段落辨别玩家与系统的动作，撤销弱命中时同步复核受影响的引用。

## Requirements

- **E14-REQ-08 — 控制权:** WHEN 玩家手动移动且系统只辅助攻击，复验者 shall 核实自动攻击不独占主项，驾驶需要驾驶对象和操作，背景音乐不等于节拍输入。
- **E14-REQ-09 — 生效范围:** WHEN 同稿含未来联机及当前允许的单机路径，复验者 shall 核实规划、预留和可选不冒充当前要求。Paper Star 属当前双模式，在下一条另验。
- **E14-REQ-10 — 设备限制:** IF 存在现行联机或设备硬缺口，THEN 复验者 shall 核实Paper Star 保留projectile 首位、offline、partial 与 network_authority。缺口优先，不生成配对或生命周期计划。
- **E14-REQ-11 (OKR-3) — 撤销证据:** WHEN 原主项因证据不足被移除，复验者 shall 核实主次引用、指南、组合与生命周期无悬空项，旧版回放独立。

## Invariants & Boundaries

- Binding invariants: INV-1 — 查询只读、INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-13 — 无模型决定、INV-19 — 建议与决定、INV-20 — 独立运行。
- Must not change: 实测改进与产品约束分别呈现。暂缓 Embedding，禁止从评测答案反推候选。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E14-REQ-08 | 玩家手动移动且系统只辅助攻击 | 复核器把手动操控保留为独立证据 | 自动攻击不独占主项，驾驶需要驾驶对象和操作，背景音乐不等于节拍输入 |
| E14-REQ-09 | 同稿含未来联机及当前允许的单机路径 | 模式读取器单列现行约束 | 规划、预留和可选不冒充当前要求。Paper Star 属当前双模式，在下一条另验 |
| E14-REQ-10 | 存在现行联机或设备硬缺口 | 候选检查阻止待决组合的执行步骤 | Paper Star 保留projectile 首位、offline、partial 与 network_authority。缺口优先，不生成配对或生命周期计划 |
| E14-REQ-11 | 原主项因证据不足被移除 | 结果生成器重新核定所有派生引用 | 主次引用、指南、组合与生命周期无悬空项，旧版回放独立 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_action_relations.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_control_roles.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_role_boundaries.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_mode_scope.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_reactivated_scope.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_scope_evidence.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_mechanic_evidence.py`。

按 UAC-05 UAC-18 R02-03 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-document-behavior/epic-document-behavior.md
- architecture — docs/adr/ADR-0063-mechanic-roles.md
- architecture — docs/adr/ADR-0064-mechanic-scope.md
- architecture — docs/adr/ADR-0065-mechanic-evidence.md

## Notes

- Risk: 分别核未来联机与 Paper Star 当前单机、当前联机共存两种输入。后者双视图 projectile 首位，offline 和 partial，保留 network_authority，无配对和生命周期步骤。以 scope_replay.py 核对历史 1.6.2，以 evidence_replay.py 单验 1.6.3 的撤销后引用清理、保留独立指南与无合格主项时停配对。在无日志、评测集和缓存的独立副本重开固定 1.6.3 及指定旧版。
