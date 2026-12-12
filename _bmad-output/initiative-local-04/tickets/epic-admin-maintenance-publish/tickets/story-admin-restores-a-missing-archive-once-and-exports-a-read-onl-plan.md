---
title: 'Restore one archive and ship only runtime data'
type: feature
ticket: '2'
created: '2026-12-12'
status: built
baseline_revision: 'bff2743d92fb26782a945b7383a4d739a76986f1'
route: oneshot
route_source: pinned
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
followup_review_recommended: false
context:
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - docs/adr/ADR-0036-local-kb-source-archives.md
  - docs/adr/ADR-0037-local-kb-consumer-baseline.md
  - docs/adr/ADR-0038-local-kb-archive-recovery.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E07-REQ-10, E07-REQ-11, E07-REQ-12, E07-REQ-13, E07-REQ-17, INV-3, INV-7, OKR-1, OKR-3.

**Problem:** Missing originals are frozen and cannot yet be recovered. A consumer needs only the reader and its dependencies.

**Approach:** Add restore-archive and export-readonly. Lock and record a single restoration, keep old pins unavailable, surface unverified originals, retry after digest or pointer failures, and preserve lifecycle. Verify template 0.1.0 in a private catalog before recording the official original without publishing. Export only the reader and declared catalog inputs to a new folder. Replay the shared contract and UAC-19 history byte for byte.

</intent-contract>

## Implementation Notes

Pinned oneshot. The existing maintenance lock, history replay and immutable reader bound this extension to two administrative operations.

Added admin_archive, admin_readonly and a separate restore record schema. Reuse record_locked and activation rollback. Project restoration provenance into details. Verified 35 maintenance tests after a real private restoration. No changes to the real archive until review passes.

## Plan Change Log

## Review Triage Log

### 2026-12-12 — Review pass
- verdicts: 6 findings — high 2, medium 3, low 1, false 0, maybe-false 0
- findings:
  - [medium] [patch] A fixed original.zip excluded valid guides and module trees. Handle raw guide or visual media, plus checked ZIP members and a pinned entry digest.
  - [high] [patch] A publish preceding a restoration could see the final present state. Reject that sequence during replay.
  - [high] [patch] Entry rollback could encounter another lock after losing the decision. Retain the decision and a recoverable complete source on that double lock.
  - [medium] [patch] Unregistered drafts and new evidence could ship. Read only the union of registered snapshots.
  - [medium] [patch] Shared attachments collided on exclusive writes. Select each declared file once.
  - [low] [patch] Absolute output path leaked. Return the snapshot ID only.

### 2026-12-12 — Review pass (follow-up)
- verdicts: 3 findings — high 0, medium 3, low 0, false 0, maybe-false 0
- findings:
  - [medium] [patch] Nested names could pass internal ZIP checks but exceed the catalog path budget. Check the full path before any write and remove owned directories on rollback.
  - [medium] [patch] A second lock on the original or decision could leave inconsistent recoverable local state. Keep the complete record and source together for snapshot retry and simulate both failure orders.
  - [medium] [patch] The original checks used a static retired case and a separate missing pin. Added query/open replay comparing both sides of one retirement across the exported copy.

## Verification

- python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_admin*.py
- python -B kb/tool/local_kb_admin.py validate
- python -B kb/tool/local_kb.py open local04.godot.windows-gdscript@0.1.0
- python -B kb/tool/local_kb.py open local04.godot.windows-gdscript@0.1.0 --snapshot kbs-beb6720e79f76439

## Auto Run Result

Status: built

- admin_archive.py, admin_decide.py and local_kb_admin.py implement one-time recovery under the writer lock. admin_records.py, admin_snapshot.py, admin_sources.py and reopen.py bind the restore record to the exact entry, archive and history.
- admin_readonly.py exports only the reader and the union of registered data to a new directory. ADR-0038, its index entry and local-kb-restore.v1.schema.json document the maintenance record and export behavior.
- test_admin_archive.py exercises UAC-19, two-state retirements, failed activation, locked rollback, digest mismatch, repeats, guides, bundles, portable aliases and all 18 contract cases.
- Quick patched two high, three medium and one low finding. A fresh follow-up patched three medium findings. No rejected or deferred items. Follow-up review recommendation is false after the second pass.
- 43 maintenance tests passed in both isolated and real catalogs. The official original.zip matches the pre-registered digest. DR-0001 and the new snapshot kbs-07b076cddbbd05bd activate an unchanged candidate. All 52 versions validated. The previous snapshot kbs-beb6720e79f76439 still returns the identical unavailable response. Logs are in logs/kb/story-7.2/.
- File locks are simulated. Forced shutdown and power loss remain untested. No publication, retirement or remote push was performed.
