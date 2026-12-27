---
id: 1
type: story
title: "Reopen gdd"
parent: epic-gdd-postcheck
covers: [E08-REQ-01, E08-REQ-02, E08-REQ-03, E08-REQ-04]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-2, INV-4, INV-10, INV-11, INV-17, INV-19, INV-20]
context: [docs/adr/ADR-0037-local-kb-consumer-baseline.md, docs/adr/ADR-0039-local-gdd-isolated-views.md]
after: ['1.3', '3.2']
refined: true
hitl: false
risk: high
---

# Reopen gdd

## Description

从已保存的提取原段发起核对，保留原设计和固定视觉引用。

## Requirements

- **E08-REQ-01 — 事后核词:** WHEN 提交原稿中拒收物品的句子，复验者 shall 核实核对拒收与销毁差异，不改变调用方原句。
- **E08-REQ-02 — 原版回查:** WHEN 按历史快照打开视觉引用，复验者 shall 核实重开版本与请求一致，旧快照不附新投影。
- **E08-REQ-03 — 快照隔离:** IF 指定快照缺失，THEN 复验者 shall 核实退出码 3，未使用当前快照。
- **E08-REQ-04 (OKR-3) — 结果复验:** WHEN 回放 18 个共享样例，复验者 shall 核实检查清单及重复运行结果，无自动刷新。

## Invariants & Boundaries

- Binding invariants: INV-1 — 查询只读、INV-2 — 精确版本、INV-4 — 结果确定、INV-10 — 离线可用、INV-11 — 出处固定、INV-17 — 模式隔离、INV-19 — 建议与决定、INV-20 — 独立运行。
- Must not change: 首轮提取、改稿和 H1 签认归 Local 01。T08 同稿与 T09 业务接收分开记录。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E08-REQ-01 | 提交原稿中拒收物品的句子 | GDD 读取器返回带来源的候选 | 核对拒收与销毁差异，不改变调用方原句 |
| E08-REQ-02 | 按历史快照打开视觉引用 | 只读入口按固定条目返回来源或缺件状态 | 重开版本与请求一致，旧快照不附新投影 |
| E08-REQ-03 | 指定快照缺失 | 读取器报告 snapshot_missing | 退出码 3，未使用当前快照 |
| E08-REQ-04 | 回放 18 个共享样例 | 复验程序逐例比对十类状态及退出码 | 检查清单及重复运行结果，无自动刷新 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_shared_contract.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_result_contract.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_gdd_views.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_visual_ref.py`。

按 UAC-04 UAC-05 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-gdd-postcheck/epic-gdd-postcheck.md
- architecture — docs/adr/ADR-0037-local-kb-consumer-baseline.md
- architecture — docs/adr/ADR-0039-local-gdd-isolated-views.md

## Notes

- Risk: 同一次已保存提取切换词义和视觉视图，保持原段、语言、范围和未决状态。命中退出 0，零命中仍保留原词。仅缺快照时核 snapshot_missing 和退出 3。Local 01 分别核 H1 零引用可签与设计证据不足被拦，消费方未跑项单列。 UAC-19 仅作旁证，正式归属见 PRD。 R02-01 只作跨入口回归旁证，正式归属遵循 PRD。
