---
id: 2
type: story
title: "Host control"
parent: epic-module-integration
covers: [E11-REQ-05, E11-REQ-06, E11-REQ-07]
okrs: [OKR-1, OKR-4]
invariants: [INV-1, INV-2, INV-7, INV-12, INV-15, INV-18]
context: [docs/adr/ADR-0050-module-contract.md, kb/contracts/local-kb-module-contract.v1.schema.json]
after: [1, '4.2', '4.3']
refined: true
hitl: false
risk: high
---

# Host control

## Description

由宿主放置、挂载、连接、传时和释放，调用方按方法和字段判断是否适用。

## Requirements

- **E11-REQ-05 — 驱动筛选:** WHEN 筛选外部绝对时间或 score_changed 信号，复验者 shall 核实绝对采样匹配反馈，信号匹配计分，检索与重开一致。
- **E11-REQ-06 — 越权:** IF 模块接管全局输入、游戏循环或宿主分数，THEN 复验者 shall 核实含写 host.score 的检索结果为空，重复写与错误信号签名被拒绝。
- **E11-REQ-07 (OKR-4) — 接线与时间:** WHEN 在两个独立宿主复用模块，复验者 shall 核实计时与领取单次更新，重复显示不改分，暂停倒退同刻同姿态，静音不结算。

## Invariants & Boundaries

- Binding invariants: INV-1 — 查询只读、INV-2 — 精确版本、INV-7 — 发布权、INV-12 — 验证分记、INV-15 — 宿主边界、INV-18 — 宿主与状态。
- Must not change: 沿用两份候选与既有配方。项目 H4、批次与实际接收由 Local 02 负责。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E11-REQ-05 | 筛选外部绝对时间或 score_changed 信号 | 查询器按同键任选和跨键相交返回模块契约 | 绝对采样匹配反馈，信号匹配计分，检索与重开一致 |
| E11-REQ-06 | 模块接管全局输入、游戏循环或宿主分数 | 模块检查拒绝越权行为 | 含写 host.score 的检索结果为空，重复写与错误信号签名被拒绝 |
| E11-REQ-07 | 在两个独立宿主复用模块 | 宿主验证记录保留接线与复位结果 | 计时与领取单次更新，重复显示不改分，暂停倒退同刻同姿态，静音不结算 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_module_contract.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_recipe.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_feedback.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_score.py`。

按 UAC-01 UAC-06 UAC-08 UAC-09 UAC-10 UAC-11 UAC-12 UAC-16 UAC-17 R02-01 R02-04 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-module-integration/epic-module-integration.md
- architecture — docs/adr/ADR-0050-module-contract.md
- architecture — kb/contracts/local-kb-module-contract.v1.schema.json

## Notes

- Risk: 分别执行 `python -B kb/tool/local_kb_admin.py verify-module <固定引用> --godot-bin <引擎>`、verify-recipe、verify-feedback。核两个模块的独立与模板宿主、自己的信号从 7 到 9、释放后无回调、重放静音。同键任选、跨键交集。对 ui.score_display@0.1.0 定版 open，kbs-f328bb9082a962b0 无新投影，kbs-37d24b2a17e12684 原件一致且查询和打开一致。 UAC-07 只作跨入口回归旁证，正式归属遵循 PRD。
