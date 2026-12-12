---
title: 'Local 02 replays H2 skeleton inputs through the offline CLI'
type: feature
ticket: '3'
created: '2026-12-12'
status: built
baseline_revision: 'f664ef4df250afba123b3f66318b400aba5bf6a9'
route: oneshot
route_source: pinned
risk: medium
review: none
review_source: pinned
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context:
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E05-REQ-10 H2 cases, E05-REQ-11 explain ties, E05-REQ-12 no H1 gate, E05-REQ-14 UAC-05 evidence, INV-2 exact versions, INV-3 availability, INV-8 retired visibility, INV-9 pinned reopen, INV-16 isolation, OKR-1 coverage.

**Problem:** Local 02 needs reproducible inputs for H2 decisions even though production skeletons are still candidates.

**Approach:** Supply an isolated synthetic root and a manifest of consumer expectations. Replay every probe through the public executable with the fixture root. Verify statuses, lifecycle, ties, absence of fallback and rejection of fixture entries in a production tree. Leave H1 and H2 decisions to consumers.

</intent-contract>

## Implementation Notes

Pinned oneshot because the existing fixture layout, synthetic lifecycle decisions and CLI support all probes without changing production behavior.

Added kb/fixtures/h2-l02 from the six prepared synthetic skeletons, five fixture decisions and a pinned snapshot. Added no-catalog and unknown-ID probes. kb/tool/tests/test_h2.py checks consumer data, retirement, corrupted isolated copies, ties and production rejection. No changes to the active catalog or the runtime.

## Plan Change Log

## Review Triage Log

## Verification

- python -B -m unittest discover -s kb/tool/tests -p test_h2.py
- python -B kb/tool/local_kb_admin.py validate --kb-root kb/fixtures/h2-l02
- python -B kb/tool/local_kb_admin.py validate

## Auto Run Result

Status: built

- Added 15 H2 examples for Local 02 with two positive selections, historical reopen and draft outcomes.
- kb/fixtures/h2-l02/ contains six synthetic skeletons, five synthetic decisions, a pinned catalog and cases.json replay instructions.
- kb/tool/tests/test_h2.py exercises CLI results, equal scores and distinct progress, unavailable copies, retirement and fixture isolation.
- Review: none, no lenses launched.
- All four tests passed, including every probe. Validation passed on six fixture and 42 production entries. Evidence in logs/kb/story-5.3/. No production snapshot was generated.
- Local 02 integration and project sign-off remain outside this fixture. No H1 conditions or runtime decision code were added.
