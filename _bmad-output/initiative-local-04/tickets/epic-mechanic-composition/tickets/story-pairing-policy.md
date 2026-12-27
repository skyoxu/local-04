---
id: 2
type: story
title: "Pairing policy"
parent: epic-mechanic-composition
covers: [E13-REQ-04, E13-REQ-05, E13-REQ-06]
okrs: [OKR-1, OKR-3]
invariants: [INV-2, INV-4, INV-10, INV-13, INV-18, INV-19]
context: [docs/adr/ADR-0053-mechanic-inference.md, docs/adr/ADR-0054-mechanic-adaptation.md, docs/adr/ADR-0055-mechanic-pairing.md]
after: [1]
refined: true
hitl: false
risk: high
---

# Pairing policy

## Description

推导时保留未知和未决条件，区分候选可见性与执行资格。

## Requirements

- **E13-REQ-04 — 行为依据:** WHEN 同一原段有多种可能的实现，复验者 shall 核实复查变体固定版本、输入、状态和资源，不以顺序选定唯一主项。
- **E13-REQ-05 — 前置阻断:** IF 拓扑不支持或存在未决硬约束，THEN 复验者 shall 核实不得给出可执行的初始化、结算或销毁顺序。
- **E13-REQ-06 (OKR-3) — 旧版可查:** WHEN 按历史版本重开同一请求，复验者 shall 核实旧版本结果不随新变体改变，未知机制不强行归类。

## Invariants & Boundaries

- Binding invariants: INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-13 — 无模型决定、INV-18 — 宿主与状态、INV-19 — 建议与决定。
- Must not change: 仅出草稿，不写项目、不改变已签体验，不解锁 H2。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E13-REQ-04 | 同一原段有多种可能的实现 | 推导器保留可追溯的主次候选和歧义 | 复查变体固定版本、输入、状态和资源，不以顺序选定唯一主项 |
| E13-REQ-05 | 拓扑不支持或存在未决硬约束 | 兼容检查阻止产生可执行装配 | 不得给出可执行的初始化、结算或销毁顺序 |
| E13-REQ-06 | 按历史版本重开同一请求 | 回放程序分版本核对候选及策略 | 旧版本结果不随新变体改变，未知机制不强行归类 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_inference.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_adaptation.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_pairing.py`。

按 UAC-05 UAC-18 R02-03 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-mechanic-composition/epic-mechanic-composition.md
- architecture — docs/adr/ADR-0053-mechanic-inference.md
- architecture — docs/adr/ADR-0054-mechanic-adaptation.md
- architecture — docs/adr/ADR-0055-mechanic-pairing.md

## Notes

- Risk: 同一机制重复选基础版和变体时拒绝重复所有者。不得串接两份控制权草稿。双成员转交或阶段隔离保留原始冲突及宿主待确认，变体歧义暂停相关装卸及结算。
