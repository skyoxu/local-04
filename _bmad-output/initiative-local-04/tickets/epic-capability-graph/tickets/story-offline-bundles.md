---
id: 3
type: story
title: "Offline bundles"
parent: epic-capability-graph
covers: [E09-REQ-09, E09-REQ-10, E09-REQ-11]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0045-definition-contrast.md]
after: [2]
refined: true
hitl: false
risk: high
---

# Offline bundles

## Description

按版本与模式选择可信回执，重开 v2.5 和 v2.6 的固定资料。

## Requirements

- **E09-REQ-09 — 可信根:** WHEN 请求固定版本与模式，复验者 shall 核实两个模式使用各自摘要，删除运行日志不影响分发读取。
- **E09-REQ-10 — 拒绝替换:** IF 错模式、重封包或反例绑定失效，THEN 复验者 shall 核实不静默改选其他版本、模式或通用目录。
- **E09-REQ-11 (OKR-3) — 交付证据:** WHEN 独立验包，复验者 shall 核实验证 gdd-v1、v2.0 三种规模到 v2.6 的双视图。

## Invariants & Boundaries

- Binding invariants: INV-1 — 查询只读、INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-11 — 出处固定、INV-17 — 模式隔离、INV-19 — 建议与决定、INV-20 — 独立运行。
- Must not change: 目录内六个样例独立保留。反例以外的七类统一字段暂缓，不按条数评价设计。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E09-REQ-09 | 请求固定版本与模式 | 分发校验器按可信清单逐层核验回执、包和读取器 | 两个模式使用各自摘要，删除运行日志不影响分发读取 |
| E09-REQ-10 | 错模式、重封包或反例绑定失效 | 校验器拒绝该输入 | 不静默改选其他版本、模式或通用目录 |
| E09-REQ-11 | 独立验包 | 复验记录区分版本、模式及快照 | 验证 gdd-v1、v2.0 三种规模到 v2.6 的双视图 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_offline_releases.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_mechanism_quality.py`。

按 UAC-19 R02-02 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-capability-graph/epic-capability-graph.md
- architecture — docs/adr/ADR-0045-definition-contrast.md

## Notes

- Risk: 在空白目录按 kb/releases/README.md 只复制自带文件，运行 `python -B kb/releases/verify.py all both`，逐项核 20 包。v2.5 与 v2.6 即使快照相同也分别校验收据、读取器和缓存键。混用版本或删掉证明时须停读。 UAC-01 仅作旁证，正式归属见 PRD。
