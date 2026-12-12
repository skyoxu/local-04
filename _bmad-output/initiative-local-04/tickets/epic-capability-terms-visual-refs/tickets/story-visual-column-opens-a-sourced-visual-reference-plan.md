---
title: '从背包拒收词条打开固定版本视觉参考'
type: feature
ticket: 2
created: '2026-12-12'
status: built
baseline_revision: '05aa3cfd7fffe226d04607357922173bf43348b0'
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

**Traces:** E03-REQ-07, E03-REQ-08, E03-REQ-09, E03-REQ-10, E03-REQ-11, E03-REQ-12, INV-11, INV-12, INV-14, OKR-1, OKR-2

**Problem:** 背包拒收词条的可选视觉引用尚无可打开的版本。使用者需要知道画面出处、资源替换限制及是否经过本版实拍。

**Approach:** 以本仓原创参考图登记候选，校验归档 PNG、感知线索、资源槽和反馈字段。按 ADR-0033 只将合格实拍记录计入视觉验证，查询和重开都保留待验证标记。重开返回条目相对媒体路径、出处与结构化细节。

</intent-contract>

## Implementation Notes

指定 oneshot，沿用已有插件、校验、只读入口与快照机制。

kb/entries/visual-ref/ 归档原创图文。kb/tool/local_kb/kinds/visual-ref.py 校验媒体尺寸、摘要、反馈及资源槽，admin_records.py 拦截缺失实拍证据的声明。reopen.py 与 kb/contracts/local-kb-result.v1.schema.json 支持非空 details。现有契约夹具的空 details 在响应中保持省略。正反例位于 kb/tool/tests/test_visual_ref.py。

## Plan Change Log

## Review Triage Log

## Verification

- python -m unittest discover -s kb/tool/tests -t kb/tool -p test_visual_ref.py
- python kb/tool/local_kb_admin.py validate
- python kb/tool/local_kb_admin.py stats
- python kb/tool/local_kb.py open visual.inventory_full@0.1.0

## Auto Run Result

Status: built

- 固定视觉引用 visual.inventory_full@0.1.0 以候选身份进入快照 kbs-73277a6803c3a715。图文、校验、读取、契约与测试文件见实施记录。kb/snapshots/ 新增目录并更新索引和指针。
- Review: none, no lenses launched
- 视觉专项 3 项、维护校验及快照 21 项、重开与结果契约 9 项通过。validate 通过，stats 计入一条视觉参考。重复生成快照一致，open 返回出处、媒体和待验证标记。证据见 logs/kb/story-3.2/。
- 本版只登记 PNG 设计参考。独立附件通过验证的正例仅在临时测试根中运行，正式条目仍待本版实拍验证。
