---
title: 'Replay a result cue from an absolute presentation clock'
type: feature
ticket: '3'
created: '2026-12-12'
status: built
baseline_revision: '981a54975585bbf8cd2c7928966151892f6c6e11'
route: oneshot
route_source: pinned
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
followup_review_recommended: false
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - _bmad-output/initiative-local-04/initiative-local-04.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E04-REQ-08 host evidence, E04-REQ-19 result cue, E04-REQ-20 absolute clock, E04-REQ-21 no settlement, E04-REQ-22 muted state, E04-REQ-24 boundary, E04-REQ-25 UAC-12 coverage, INV-11 source, INV-12 environment, INV-15 host limits, OKR-1 evidence, OKR-2 catalog size, OKR-4 Windows verification.

**Problem:** A score readout cannot demonstrate that timed feedback can be replayed without changing gameplay or losing meaning when muted.

**Approach:** Register a pinned module derived from Dodge the Creeps HUD and audio roles. Isolate the host under GameMount, test repeated samples, pause, rewind, interruption, muted states, input passthrough and teardown, and record real Windows 4.5.1 runs separately from visual evidence.

</intent-contract>

## Implementation Notes

Pinned oneshot because the score runner, template and catalog already provide the needed interfaces.

Adapted the pinned HUD and sound roles with a generated tone. Reused admin_score helpers for standalone import, isolated runs and PNG evidence. Added ui.result_pulse, verify-feedback, validation and tests. The optional capture shows a muted rejection at 120 ms. Audio playback uses Dummy and does not certify physical speakers.

## Plan Change Log

## Review Triage Log

### 2026-12-12 — Review pass
- verdicts: 2 findings — high 0, medium 2, low 0, false 0, maybe-false 0
- findings:
  - [medium] [patch] The example counted suspended wall time. The host now advances its clock only during processing. A 700 ms pause checks the first resumed frame and an injected one-second jump fails the check.
  - [medium] [patch] A failed capture could borrow successful headless claims. Build separate records with fresh mode details and verify an injected graphics startup failure retains no result claims.

## Verification

- python -B kb/tool/local_kb_admin.py verify-feedback --godot-bin "$env:GODOT_BIN" --capture
- python -B kb/tool/local_kb_admin.py validate
- python -B kb/tool/local_kb_admin.py snapshot --catalog-version 2026.12.0
- python -B kb/tool/local_kb.py open ui.result_pulse@0.1.0
- python -B -m unittest discover -s kb/tool/tests -p test_feedback.py

## Auto Run Result

Status: built

- New ui.result_pulse entry provides a clock-sampled view, minimal host, test scene driver, six-question card and MIT notice. The module validator checks the pinned package. The admin CLI dispatches verify-feedback using shared score import helpers.
- The headless and OpenGL verification records, screenshot and catalog snapshot kbs-09f57e04faaea6d1 register independent Windows evidence. The captured frame shows REJECTED in amber while muted. Raw logs are in logs/kb/verify/local04-1d312aad0121/.
- Quick review patched 2 medium findings, 0 high, 0 low, 0 rejected, 0 deferred. Follow-up review recommendation is false. Both paths have targeted failure cases and successful reruns, with no specific remaining review risk.
- All listed commands passed. 24 targeted tests passed, including 5 in test_feedback.py. A separate accelerated replay exposed an audio cleanup warning. The test driver now waits for real audio mixing time at shutdown. Fixed 10, 60 and 144 fps reruns were clean. Additional diagnostics are in logs/kb/story-4.3/.
- Physical sound quality, module exports and other platforms remain unverified.
