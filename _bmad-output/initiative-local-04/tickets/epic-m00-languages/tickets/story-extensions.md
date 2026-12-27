---
id: 2
type: story
title: "Extensions"
parent: epic-m00-languages
covers: [E10-REQ-05, E10-REQ-06, E10-REQ-07]
okrs: [OKR-1, OKR-4]
invariants: [INV-1, INV-2, INV-7, INV-10, INV-12, INV-15, INV-20]
context: [docs/adr/ADR-0047-m00-publication-and-extensions.md, docs/templates/m00/engineering-extensions-2/manifest.json]
after: [1]
refined: true
hitl: false
risk: high
---

# Extensions

## Description

不修改模板 ZIP 即可选择所需语言的计数器和检查脚本。

## Requirements

- **E10-REQ-05 — 选用配套:** WHEN 指定一种语言，复验者 shall 核实未选语言缺件不影响本次核验，v1 可独立重开。
- **E10-REQ-06 — 缺件:** IF 所选语言的配套缺失或错误，THEN 复验者 shall 核实不借用另一语言资源，不改原件。
- **E10-REQ-07 (OKR-1) — 消费边界:** WHEN 读取可信版本，复验者 shall 核实用已登记修订核两种模板，当前副本的拒绝单列。

## Invariants & Boundaries

- Binding invariants: INV-1 — 查询只读、INV-2 — 精确版本、INV-7 — 发布权、INV-10 — 离线可用、INV-12 — 验证分记、INV-15 — 宿主边界、INV-20 — 独立运行。
- Must not change: Local 02 负责写项目和签认。固定模板和当前配套分开验证，不扩展模块语言。

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
|---|---|---|---|
| E10-REQ-05 | 指定一种语言 | 配套校验器核对所选文件与模板身份 | 未选语言缺件不影响本次核验，v1 可独立重开 |
| E10-REQ-06 | 所选语言的配套缺失或错误 | 配套校验器拒绝接收 | 不借用另一语言资源，不改原件 |
| E10-REQ-07 | 读取可信版本 | 对账记录分别标出接收方固定版本与提供方发布版本 | 用已登记修订核两种模板，当前副本的拒绝单列 |

Verify: 从仓根执行 `python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_m00_extensions.py`、`python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_m00_release.py`。

按 UAC-14a UAC-15 R02-05 核对上表，外部验收另看[跨仓核对与交付记录](../../../reconciliation-73.md)。

## References

- parent — _bmad-output/initiative-local-04/tickets/epic-m00-languages/epic-m00-languages.md
- architecture — docs/adr/ADR-0047-m00-publication-and-extensions.md
- architecture — docs/templates/m00/engineering-extensions-2/manifest.json

## Notes

- Risk: 按 docs/workflows/local-02-m00.md 分语言挂载、释放、解绑。K 键按下、保持、再按和释放应为 1、1、2、2，挂载期原计数始终为零，解绑后原计数恢复。未停旧处理器的负例必须失败。单语言缺件只阻断对应语言。
