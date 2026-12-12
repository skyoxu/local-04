---
title: 'Deterministic offline query and catalog counts'
type: feature
ticket: 2
created: '2026-12-12'
status: built
baseline_revision: '28014a6db54c0e9d37e5b0b55a1cee44e889c1ce'
route: oneshot
route_source: pinned
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
followup_review_recommended: false
context:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - scripts/python/_knowledge_locator_core.py
  - docs/game-type-guides/game-types.csv
  - _bmad-output/initiative-local-04/tickets/epic-catalog-core-readonly-query/tickets/story-query-returns-deterministic-explainable-read-only-candidates.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E01-REQ-08, E01-REQ-10, E01-REQ-11, E01-REQ-12, E01-REQ-13, E01-REQ-14, E01-REQ-15, E01-REQ-16, E01-REQ-17, E01-REQ-26, INV-1, INV-4, INV-5, INV-8, INV-10, INV-13, OKR-2, OKR-3

**Problem:** The reader only opens pinned references. Consumers need comparable, explained offline candidates and counts that exclude fixtures, missing archives and retired versions.

**Approach:** Extend ADR-0033 request normalization and result validation. Read the selected snapshot only. Filter visibility, kinds, lifecycle and facets first, rank exact IDs, aliases and tokens with deterministic integer scores, then annotate environment compatibility. Include scope for zero hits without leaking hidden counts. Report pre-limit status. Freeze candidate evidence in new snapshots while accepting existing v1 catalogs. Add distinct-ID counts to the separate maintenance command under ADR-0034.

</intent-contract>

## Implementation Notes

The orchestrator selected oneshot because this operation uses the existing snapshot and result pipeline. Leave the full ten-status delivery bundle to story 1.3.

- Extended request and result contracts, snapshot projections and the query dispatcher. Existing snapshots can still be opened and queried. Old rows lacking source projections yield null provenance and license in candidates until a new snapshot is selected. New snapshots freeze those fields and details alongside the original entry digest.
- Exact IDs score +1000 and aliases +300 over integer token coverage (minimum 50%). Hard facets precede relevance. Compatibility is soft and per operation. Unknown inputs are diagnosed separately from known unmet requirements. Stats stays in the admin CLI.

## Plan Change Log

## Review Triage Log

### 2026-12-12 — Review pass
- verdicts: 6 findings — high 0, medium 5, low 1, false 0, maybe-false 0
- findings:
  - `[medium]` `[patch]` Omitted language and OS bypassed known constraints. Pass them to the existing missing-condition check. The platform regression reports both missing fields.
  - `[medium]` `[patch]` Two operations that both require a desktop were summarized from common conditions alone. Select the best supported alternative under OR semantics and keep individual diagnoses. Tested two blocked operations with and without an available third option.
  - `[medium]` `[patch]` An installed tool list was compared as a single string. Match members individually and case-insensitively. The regression supplies two tools and recognizes Editor.
  - `[medium]` `[patch]` A host flag before query caused a missing-kind error to identify open. Preserve the parsed command before normalization. The regression also uses a root named open.
  - `[medium]` `[patch]` Absolute paths in projected details escaped the existing file checks. Apply the path boundary to nested details at source and catalog validation. Tested drive, POSIX, UNC, traversal and valid relative paths.
  - `[low]` `[patch]` Running test_query.py directly exited without tests. Added the unittest main entry point and ran all 15 cases directly.

## Verification

- python -m unittest discover -s kb/tool/tests -t kb/tool
- python -m unittest scripts.ci.tests.test_local_kb_suite scripts.ci.tests.test_knowledge_template_leakage
- python kb/tool/local_kb_admin.py stats
- Verify repeatability over 100 runs, a read-only game directory, both CLI and stdin, and real type guide and tool inputs in an isolated root.

## Auto Run Result

Status: built

The offline reader now returns ranked, explained candidates from the selected catalog. Administrators can measure distinct active identifiers. No new production entries or machine-specific locations were added.

### Files changed

- This plan records the scope, review and verification.
- `kb/contracts/local-kb-catalog.v1.schema.json` permits the optional frozen evidence projection.
- `kb/contracts/local-kb-request.v1.schema.json` specifies supported environment inputs.
- `kb/contracts/local-kb-result.v1.schema.json` describes candidates and scope counts.
- `kb/tool/local_kb/admin_sources.py` projects evidence into new snapshots.
- `kb/tool/local_kb/admin_stats.py` counts distinct IDs, separating runtime templates and guidance.
- `kb/tool/local_kb/catalog.py` verifies paths in projected details.
- `kb/tool/local_kb/compatibility.py` assesses requirements per operation.
- `kb/tool/local_kb/matching.py` scores tokens, applies facets and orders results.
- `kb/tool/local_kb/paths.py` checks nested paths.
- `kb/tool/local_kb/query.py` selects and explains candidates.
- `kb/tool/local_kb/reader.py` dispatches queries and preserves command identity.
- `kb/tool/local_kb/request.py` parses and normalizes CLI and stdin.
- `kb/tool/local_kb/result.py` echoes effective search scope.
- `kb/tool/local_kb_admin.py` exposes stats.
- `kb/tool/tests/test_query.py` exercises query and count behavior.

### Review and verification

- Quick review patched 0 high, 5 medium and 1 low entry. No deferrals or rejections.
- Follow-up review recommended: false. All six fixes have direct regression coverage or independent invocation checks. No specific unverified patch risk remains.
- Verification commands passed. Ran 55 tool tests including 100 byte-identical repetitions, 2 CI tests, and all 15 query tests standalone. The production stats command returned zero entries across all kinds.
- A temporary copy of 48 isolated sample records produced 47 distinct active IDs including 24 guides. Checked exact hits, two tied pairs, a miss, 4.5 versus 4.6 with Python 3.13 and GDScript, five tools via stdin, and ten isolated failed environment conditions. Evidence is local under `logs/kb/story-1.2/`.
- Residual limitation: pre-projection snapshots remain readable but cannot supply absent evidence. Consumer integration and the ten-status delivery bundle are outside this story.
