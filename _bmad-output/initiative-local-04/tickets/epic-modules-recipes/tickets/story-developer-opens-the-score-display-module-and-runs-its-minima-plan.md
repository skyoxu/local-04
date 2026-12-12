---
title: 'Extract and verify the score display'
type: feature
ticket: '1'
created: '2026-12-12'
status: built
baseline_revision: 'cb14873988e7f1fb5a2b8c1854ccf5c45f2d4699'
route: oneshot
route_source: pinned
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
followup_review_recommended: false
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E04-REQ-01, E04-REQ-02, E04-REQ-03, E04-REQ-04, E04-REQ-05, E04-REQ-06, E04-REQ-07, E04-REQ-08, E04-REQ-09, E04-REQ-10, E04-REQ-24, E04-REQ-25, OKR-1, OKR-2, OKR-4, INV-11, INV-12, INV-14, INV-15

**Problem:** The live catalog lacks the fixed score view and independent evidence that a consumer can load it with its licensed assets.

**Approach:** Package ui.score_display@0.1.0 from the Dodge the Creeps starter with a six-question card. Run independent imports and two template GameMount hosts to prove repeated values, text isolation, idempotent wiring, HUD 7 to 9, independent configuration and cleanup. Record the headless run separately from the live SCORE  7 viewport attachment, verify the source boundary and snapshot for offline open.

</intent-contract>

## Implementation Notes

Pinned oneshot. The existing starter, template runner and catalog provide the necessary interfaces.

Package layout copies modules/ and example/ to the template root. Retain MIT and OFL-1.1 notices with Xolonium. Verified HUD source node, font and caller at the pinned upstream commit. The score view owns only text. The host owns wiring and values.

Added the module plugin, verify-score command, hidden run option, evidence checks and test_score.py. OpenGL capture from the new 800 by 450 template viewport shows SCORE  7 centered and unobstructed. Verification records VR-20261212-01 and 02 point to logs/kb/verify/local04-5605dcc27c67. Reused the existing oneshot quick rendering after a PyPI timeout.

## Plan Change Log

## Review Triage Log

### 2026-12-12 Review pass

- verdicts: 6 findings, high 0, medium 4, low 2, false 0, maybe-false 0
- findings:
  - [medium] [patch] The mounted full-screen controls swallowed a center click. Reproduced in negative-script.log. Set mouse filters to ignore and asserted counts 1, 1, 2 after mounting.
  - [medium] [patch] Repeated card code added multiple views. Reuse the named child and guard the signal. The actual card snippet ran twice with a single connection in card-script.log.
  - [low] [patch] Added renderer, parameter types, defaults and ranges to the card and recorded the capture renderer.
  - [medium] [patch] Aligned the documented minimum with the query constraint. UAC-17 now checks 4.5.0 versus 4.5.1, searched kind and snapshot.
  - [medium] [patch] Removed the fixture exception for visual records and proved missing scene metadata is rejected in synthetic catalogs.
  - [low] [patch] Removed UAC-01 and UAC-17 from the engine claim. The read-only CLI tests own these checks.

## Verification

- python -B kb/tool/local_kb_admin.py verify-score --godot-bin "$env:GODOT_BIN"
- python -B kb/tool/local_kb_admin.py validate
- python -B kb/tool/local_kb_admin.py snapshot --catalog-version 2026.12.0
- python -B kb/tool/local_kb.py open ui.score_display@0.1.0
- python -B -m unittest discover -s kb/tool/tests -p test_score.py

## Auto Run Result

Status: built

- Packaged the score module, host and card under kb/entries/module. Added verify-score in the admin CLI, admin_score.py, hidden execution in admin_verify.py, module and capture checks in kinds/module.py and admin_records.py, and offline tests in test_score.py.
- Headless and visual runs passed after the fixes. The pre-review unpublished artifacts were archived in logs/kb/verify/local04-5605dcc27c67/pre-review. Final evidence in kb/verifications/module uses logs/kb/verify/local04-c0ad4ab33b8c and a new 800 by 450 capture. The viewport is centered, readable and identical in pixels after the input fix.
- All commands above passed. Validated 11 rows and re-created snapshot kbs-7334245f5d58bcb2. Ran 34 tests across score, visual, export, template packing and snapshot suites.
- Quick patched 0 high, 4 medium and 2 low. No rejects or deferrals. No follow-up risk remains from the patches after direct reproduction, engine replay, card execution and negative tests.
- Coverage limited to Windows Godot 4.5.1 mono, OpenGL and headless. Module export, language-specific fonts and consumer adoption remain outside this test.
