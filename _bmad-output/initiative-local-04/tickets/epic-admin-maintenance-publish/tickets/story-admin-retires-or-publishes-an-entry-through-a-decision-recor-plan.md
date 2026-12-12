---
title: 'Atomic lifecycle decisions in one catalog'
type: feature
ticket: '1'
created: '2026-12-12'
status: built
baseline_revision: '95c4fea2fac990299b4609f1ed23ce6f90be0f2e'
route: oneshot
route_source: pinned
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
followup_review_recommended: false
context:
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E07-REQ-01, E07-REQ-02, E07-REQ-03, E07-REQ-04, E07-REQ-05, E07-REQ-06, E07-REQ-07, E07-REQ-08, E07-REQ-09, E07-REQ-17, INV-7, INV-8, INV-9, INV-16, OKR-1, OKR-3.

**Problem:** The maintenance CLI can replay existing decisions but cannot record and activate one, prevent retroactive insertion, or detect a historical lifecycle with no corresponding decision.

**Approach:** Add decide under the snapshot writer guard. Derive one local transition with an explicit actor, day, pinned reference, old and new states and reason. Reject invalid or backdated changes and preserve the old pointer, index, archive bytes and decisions on activation failure. Check historical replay and numeric prefix order. Exercise UAC-19 through query and open on temporary roots, including repeated output, pinned versions and concurrent maintenance. Keep the real library entirely candidate.

</intent-contract>

## Implementation Notes

Oneshot is pinned. The decision schema, dependency scope, immutable snapshots, reader and test fixtures are already present. Extend the maintenance path only.

Added admin_decide.py and CLI options, shared the snapshot guard, replayed historical decisions and rolled back new snapshots on a blocked pointer. Added test_admin_decide.py for activation, chronology, stale state, history, concurrency and UAC-19. No live transition was requested or executed.

## Plan Change Log

## Review Triage Log

### 2026-12-12 — Review pass
- verdicts: 6 findings — high 2, medium 3, low 1, false 0, maybe-false 0
- findings:
  - [high] [patch] If both activation and rollback failed, deleting the new files invalidated the index. Keep the complete registered catalog and decision when rollback is locked. The double-lock test validates and activates it on snapshot retry.
  - [high] [patch] KeyboardInterrupt bypassed cleanup. Handle interrupted validation and index replacement, including interrupts after the filesystem operation. Both tests preserve the old pin.
  - [medium] [patch] Re-encoding the old index changed compact JSON and CRLF. Restore its exact bytes. Exercised with a compact CRLF index.
  - [medium] [patch] A replacement character in catalog_version escaped the inventory text check. Apply the same check before activation and verify rejection without a changed decision.
  - [medium] [patch] Assert hit, published, zero_hit and repeated open bytes across a transition in the UAC-19 test.
  - [low] [patch] Add a standalone unittest entry point. Running the file directly now executes all seven cases.

## Verification

- python -B -m unittest discover -s kb/tool/tests -p "test_admin*.py" -t kb/tool
- python -B kb/tool/local_kb_admin.py validate
- git diff --cached --check

## Auto Run Result

Status: built

- local_kb_admin.py exposes decide. admin_decide.py writes an exclusive, scoped decision and activates it. admin_snapshot.py adds historical replay, shared writer exclusion and rollback. admin_sources.py shares the inventory text check. test_admin_decide.py covers UAC-19 and fault paths.
- Quick reviewed six findings. Patched two high, three medium, one low. No deferred or rejected items. Follow-up review not recommended because focused fault injection and CLI replay now verify all six corrections.
- All 28 admin tests and all seven direct tests passed, validate reported 52 entries, and staged whitespace checks passed. Evidence in logs/kb/story-7.1/. Formal lifecycle remains candidate. Tests apply simulated decisions only to private fixtures.
- On simultaneous pointer and ledger rollback locks, the complete decision stays registered. After unlocking, retry snapshot with the same catalog version as reported by ActivationPending. Power loss or forced process termination is outside these exception-recovery checks.
