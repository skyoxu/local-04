---
title: 'Portable CLI contract fixture for Local 01 and Local 02'
type: feature
ticket: 3
created: '2026-12-12'
status: built
baseline_revision: 'd50434e73c1f646f8e61e7fcee534dbb67e7d242'
route: oneshot
route_source: pinned
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
followup_review_recommended: false
context:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - _bmad-output/initiative-local-04/tickets/epic-catalog-core-readonly-query/tickets/story-local-01-and-local-02-verify-the-contract-against-one-shared.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E01-REQ-14, E01-REQ-19, E01-REQ-21, E01-REQ-22, E01-REQ-28, INV-4, INV-16, OKR-1, OKR-3

**Problem:** Consumers cannot verify all ten catalog outcomes with identical portable inputs, expected bytes and exit codes.

**Approach:** Preserve existing snapshots and activate the projected fixture. Supply checked-in cases with portable instructions and literal expected UTF-8 outputs. Test both CLI entry points including Chinese, invalid JSON and snapshot errors, corrupt catalog and external log cases. Check the game directory and repeatability without changing production data.

</intent-contract>

## Implementation Notes

The pinned oneshot route suits a single fixture and its acceptance checks on the established ADR-0033 and ADR-0034 interfaces.

Preserved the legacy snapshot and activated a projected snapshot in the fixture only. Added cases.json with instructions, literal expected files and a table-driven test using the existing CLI helpers.

## Plan Change Log

## Review Triage Log

### 2026-12-12 — Review pass
- verdicts: 3 findings — high 0, medium 2, low 1, false 0, maybe-false 0
- findings:
  - `[medium]` `[patch]` Missing schema folder in distribution instructions. The request parser needs kb/contracts. Added it and replayed both commands from an isolated copy.
  - `[medium]` `[patch]` In-process calls missed stdout and process boundaries. Switched all 100 fixed-snapshot replays to the subprocess CLI helper.
  - `[low]` `[patch]` Pointer corruption did not exercise the catalog parser. The temporary tree now contains a valid pointer and malformed catalog.json.

## Verification

- python -m unittest discover -s kb/tool/tests -t kb/tool
- python -m unittest scripts.ci.tests.test_local_kb_suite scripts.ci.tests.test_knowledge_template_leakage
- python kb/tool/local_kb_admin.py validate
- python kb/tool/local_kb_admin.py stats

## Auto Run Result

Status: built

- Shared fixture for Local 01 and Local 02 with 18 inputs covering all ten outcomes, including Chinese input, external logging and pinned reopens.
- Files changed
  - kb/fixtures/contract-l01/cases.json contains replay instructions, command inputs and expected exit codes.
  - kb/fixtures/contract-l01/expected/*.json contains 18 UTF-8 stdout samples.
  - kb/fixtures/contract-l01/snapshots/current.json and index.json select kbs-b40e640e8fa784fd while preserving kbs-6eec9bff22674670.
  - kb/fixtures/contract-l01/snapshots/kbs-b40e640e8fa784fd/catalog.json exposes provenance and license data.
  - kb/tool/tests/test_shared_contract.py checks schema, coverage, deterministic stdout, exit codes and Windows wrapper parity.
  - This plan records the build and review.
- Quick review patched 0 high, 2 medium and 1 low. None deferred or rejected. Follow-up review recommended: false. All three corrections were verified directly.
- Verification passed after patches. All 58 KB tests and both CI checks passed. The validator and statistics reported ok. A separate temporary bundle replayed the hit case with both entries. Evidence in logs/kb/story-1.3/.
- The coordinating E01 hard checks passed before review fixes. See logs/ci/2026-12-12/local-hard-checks-70674d41c9c84cb9a8950f3e465dbe87/summary.json.
- Residual integration risk remains with sibling-specific invocation and adoption, which belong to the consumer repositories.
