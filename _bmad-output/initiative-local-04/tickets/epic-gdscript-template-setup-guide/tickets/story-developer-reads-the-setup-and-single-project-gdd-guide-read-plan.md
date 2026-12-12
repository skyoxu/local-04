---
title: 'Read-only setup guide and independent GDD handoff'
type: feature
ticket: '4'
created: '2026-12-12'
status: built
baseline_revision: 'bb8d37db55fabde6a5a22c0dff1a12932e4374d4'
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
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - local-04-knowledge-prd-v0.1.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E02-REQ-24 guide order, E02-REQ-25 read-only reopening, E02-REQ-26 single-game index, E02-REQ-27 acceptance evidence, INV-1 zero writes, INV-11 fixed provenance, OKR-1 acceptance coverage.

**Problem:** The main catalog lacks an exact, independently readable setup guide for developers adopting an accepted design revision.

**Approach:** Register local04.setup_guide@0.1.0 with a pinned source and body digest per ADR-0035, then snapshot the catalog. Verify the playable-ea default, ordered checks, deferred metadata, zero changes on reopen and offline access to one accepted GDD with its project, revision and existing H1 reference using two temporary projects. Consumers retain ownership of all setup and acceptance decisions.

</intent-contract>

## Implementation Notes

Pinned oneshot because the existing engineering guidance kind and exact-open contract already support this document.

Added the two files at kb/entries/engineering-template/local04.setup_guide/0.1.0/ after confirming the upstream order and fixed revision. Generated kb/snapshots/kbs-accc010b52066605 and updated current and index. Added kb/tool/tests/test_setup_guide.py for UAC-02 and UAC-03 with a temporary consumer of the documented table. No runtime changes.

## Plan Change Log

## Review Triage Log

## Verification

- python -B kb/tool/local_kb_admin.py validate
- python -B kb/tool/local_kb_admin.py snapshot --catalog-version 2026.12.0
- python -B kb/tool/local_kb.py open local04.setup_guide@0.1.0
- python -B -m unittest discover -s kb/tool/tests -p test_setup_guide.py -v

## Auto Run Result

Status: built

Registered the read-only single-project setup guide as a candidate.

- kb/entries/engineering-template/local04.setup_guide/0.1.0/entry.json records fixed provenance and index fields. Its body.md documents ordered checks and independent GDD copies.
- kb/snapshots/current.json, index.json and kbs-accc010b52066605/catalog.json retain the existing runtime versions and add the guide.
- kb/tool/tests/test_setup_guide.py exercises repeated CLI opens and a temporary two-project handoff.
- This plan records the intent, decisions and evidence.

Review: none, no lenses launched.

Validation accepted three entries. Snapshot generation repeated with the same ID. Exact open returned ok with body.md. Both UAC-02 and UAC-03 tests passed. Stats returned one runtime and one guide. Evidence under logs/kb/story-2.4/.

Residual risk is limited to consumer integration. The temporary handoff tests the documented convention without running Local 01 or Local 02.
