---
title: '带出处的 Capability 词条比较'
type: feature
ticket: 1
created: '2026-12-12'
status: built
baseline_revision: '8684851f55d3f9abe601fa76a5aea496c97895cb'
route: oneshot
route_source: pinned
risk: medium
review: none
review_source: pinned
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E03-REQ-01, E03-REQ-02, E03-REQ-03, E03-REQ-04, E03-REQ-05, E03-REQ-06, E03-REQ-12, INV-11, OKR-1, OKR-2

**Problem:** ①与②缺少可用于比较原句与改写的固定版本公共词条。拒绝入包不代表允许销毁。

**Approach:** 按 ADR-0033 从五个固定来源整理六条候选，校验建议用语、别称、行为、范围、差别、公共参考标记与出处。只链接并提供自写说明，保留 A2Z 任务与自拟设计问题。用 UAC-04 验证同一句话先命中等义改写，再显示销毁为新增规则，零命中保留原句与筛选。项目签认归消费方。

</intent-contract>

## Implementation Notes

指定 oneshot。沿用既有种类校验、查询打分与目录快照流程，未引入新命令或改变信封。

在 kb/entries/capability 登记六条自写说明，在 kb/tool/local_kb/kinds/capability.py 检查正式词条。沿用隔离夹具的通用信封。销毁候选的别称带动作限定，原句保留在 original_text。kb/tool/tests/test_capability.py 核对来源、顺序、筛选和反例。

## Plan Change Log

## Review Triage Log

## Verification

- `python -m unittest discover -s kb/tool/tests -t kb/tool -p test_capability.py` 核对 CLI、出处与拒绝条件。
- `python kb/tool/local_kb_admin.py validate` 与 `python kb/tool/local_kb_admin.py stats` 核对正式库及六条规模。

## Auto Run Result

Status: built

- 六条候选覆盖五个固定来源，销毁行为列为新增规则。
- kb/entries/capability/ 保存正文与来源。kb/tool/local_kb/kinds/capability.py 校验词条。kb/tool/tests/test_capability.py 覆盖 UAC-04 及非法输入。kb/snapshots/ 收录新快照、索引和指针。
- Review: none, no lenses launched
- 4 项专项测试及 validate 通过。stats 返回 6 条 capability。重复生成快照 kbs-96ea649d2d4d3970 的指针完全相同。日志见 logs/kb/story-3.1/。
- 风险与边界：GameGenres 只链接到页面，按页面摘要追溯。库存词条中的可选视觉参考在 3.2 登记。本票未做跨仓联调及发布签认。
