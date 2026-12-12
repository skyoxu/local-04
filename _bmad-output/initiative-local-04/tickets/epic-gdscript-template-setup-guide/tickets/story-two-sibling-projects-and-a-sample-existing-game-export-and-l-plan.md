---
title: 'Windows sibling and preset-only game export verification'
type: feature
ticket: 3
created: '2026-12-12'
status: built
baseline_revision: '5d06e6204b395b8329e1c4b26110c7cb7dd6e06c'
route: oneshot
route_source: pinned
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
followup_review_recommended: false
context:
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
  - scripts/ci/install_export_templates.ps1
  - _bmad-output/initiative-local-04/tickets/epic-gdscript-template-setup-guide/tickets/story-two-sibling-projects-and-a-sample-existing-game-export-and-l.md
  - AGENTS.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E02-REQ-19, E02-REQ-20, E02-REQ-21, E02-REQ-22, E02-REQ-23, E02-REQ-27, INV-12, INV-15, OKR-1, OKR-4

**Problem:** Existing template smoke leaves Windows package identity and selective adoption in an existing game unverified.

**Approach:** Add an independent verify-exports command over the registered distribution. Record the installed Windows 4.5.1 mono templates, export two sibling copies under the same build name and an isolated sample adopting only the preset, compare the sample's files and smoke before and after, then check project identities from empty directories with separate mono PCK and EXE evidence.

</intent-contract>

## Implementation Notes

Oneshot pinned for one maintenance command reusing 2.2's isolated extraction and append-only evidence.

- Registered verify-exports in local_kb_admin.py. admin_exports.py uses isolated copies and native pack/release exports. Automated input probes only run in the two sibling copies. The original scene, node, custom event binding and source hashes remain intact for the preset-only game.
- Added test_exports.py for UAC-14b and UAC-15. Windows 4.5.1 mono exported the three projects and launched nine artifacts from fresh empty working directories. VR-20261212-02 through 11 cover installation and headless launches. See logs/kb/verify/local04-edf535de7421.

## Plan Change Log

## Review Triage Log

### 2026-12-12 — Review pass
- verdicts: 2 findings — high 0, medium 2, low 0, false 0, maybe-false 0
- findings:
  - [medium] [patch] A release command error originally skipped all launch checks. Capture per-command errors, fail only the affected artifacts and verify all other packages. A simulated release error preserves the independent pack and sibling results.
  - [medium] [patch] The installation check accepted a mismatched manifest and EXE runtime. Check version.txt when present and compare the engine banner on each launch to the editor version. Added negative controls for both mismatches.

## Verification

- python -B -m unittest discover -s kb/tool/tests -p test_exports.py -v
- python kb/tool/local_kb_admin.py verify-exports --godot-bin <Windows Godot 4.5.1 mono console> must produce distinct UAC-14b sibling identities and UAC-15 original game results from both PCK and EXE.
- Run local_kb_admin.py validate and snapshot --catalog-version 2026.12.0.

## Auto Run Result

Status: built

Verified two sibling builds and the sample adopting only the preset on Windows 4.5.1 mono. All three retained their identities and the original sample retained its input mapping, scene, nodes and file digests.

- local_kb_admin.py registers verify-exports.
- admin_exports.py isolates builds, runs input probes, checks identities and records per-artifact results.
- test_exports.py covers launch order, adoption, failures and version mismatches.
- VR-20261212-02.json records installation. VR-20261212-03.json through VR-20261212-11.json record separate package launches.
- snapshots/current.json, index.json and kbs-f4514257ba9dc77b/catalog.json reference the candidate evidence.
- This plan records execution and review.

Patched 0 high, 2 medium and 0 low findings. Deferred 0, rejected 0. Follow-up review recommended false because both issues have regression tests and the real packages passed after the fixes.

Eight focused tests passed. The original nine launches were checked against runtime banners, project markers and artifact SHA-256 digests. The patched verify-exports command passed again against a private catalog copy, with logs/kb/verify/local04-9e4c530d3a4b for the second run. Catalog validation and snapshot checks passed. Three additional offscreen Windows EXE runs reported OpenGL and the expected identities (A-desktop.log, B-desktop.log, sample-desktop.log in the first run).

Limits: automated input on instrumented sibling copies and automated desktop rendering only. No human interaction, visual capture or standard non-mono verification.
