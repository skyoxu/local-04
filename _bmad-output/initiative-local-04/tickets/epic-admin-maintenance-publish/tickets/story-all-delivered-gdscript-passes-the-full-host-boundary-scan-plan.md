---
title: 'Scan delivered Godot sources and fixture trees before catalog validation'
type: feature
ticket: '3'
created: '2026-12-12'
status: built
baseline_revision: '9b5eea8f2f697e8f3f4e619bdb49d30a1a244ebc'
route: oneshot
route_source: pinned
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
followup_review_recommended: false
context:
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E07-REQ-14, E07-REQ-15, E07-REQ-16, E07-REQ-17, INV-15, INV-16, OKR-1 (UAC-19 maintenance).

**Problem:** The template packer checks a subset of operations. The admin validator misses other delivered Godot files and fixtures, including subtrees skipped by catalog inventory.

**Approach:** Run ADR-0035 section 2 checks over the entire authoring and fixture trees before catalog processing. Fail with a file and rule for prohibited file paths, resource loading, host operations, cleartext or unguarded networking. Treat only fixtures/<set>/negative/ as intentional examples. Exercise each forbidden rule through CLI validation and preserve the registered template, fixture isolation, root import exclusion and exported reader behavior.

</intent-contract>

## Implementation Notes

Pinned oneshot fits a single offline maintenance gate and its test corpus. Reuse the source checks for template packing. The reader and archived entries remain unchanged.

Added admin_boundary.py shared by admin_template and admin_snapshot, the negative examples under kb/fixtures/host/negative and test_host_boundary.py. A dedicated walk includes ignored artifacts and nested fixture roots. Export masks are patterns. Network syntax must provide verifiable offline and host gates tied to the literal destination.

## Plan Change Log

## Review Triage Log

### 2026-12-12 — Review pass
- verdicts: 6 findings — high 3, medium 3, low 0, false 0, maybe-false 0
- findings:
  - [high] [patch] Scene-created clients and direct calls were missed. Check type attributes and network methods independently. Tests reject both paths.
  - [high] [patch] Autoload values lacked resource constraints. Check every singleton assignment in the project section and support the local star prefix. Positive and negative tests pass.
  - [high] [patch] Dynamic file arguments escaped literal checks. Require provable local arguments, including ResourceSaver's second parameter, and reject concatenation.
  - [medium] [patch] Unrelated functions could borrow a main-scene variable declaration. Scope the sole nonliteral resource call to the exact pinned template smoke path and digest. Reject other paths and changed sources.
  - [medium] [patch] Ordinary path variables and local configuration data were misclassified as resources. Separate data calls and restrict metadata checks to non-script formats.
  - [medium] [patch] Node paths were misclassified as files. Recognize node APIs and scene parent/connection attributes. Test both multi-level cases.

## Verification

- python -B kb/tool/local_kb_admin.py validate
- python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_host_boundary.py
- python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_template*.py
- python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_admin*.py
- python -B -m unittest discover -s kb/tool/tests -t kb/tool -p test_exports.py

## Auto Run Result

Status: built

- Added kb/tool/local_kb/admin_boundary.py to enforce ADR-0035 section 2. Wired admin_snapshot.py into validation before inventory, and admin_template.py into the same source checks for packing.
- Added 20 inert violation examples in kb/fixtures/host/negative/ and CLI plus direct regression checks in kb/tool/tests/test_host_boundary.py.
- Quick review patched three high and three medium findings. No rejections or deferrals. Follow-up recommendation false because all six identified behaviors have dedicated passing regressions on the patched scan.
- Validation accepted 52 registered versions. Host boundary 6, template 11, maintenance 43 and export 8 tests all passed on the final files. Evidence under logs/kb/story-7.3/. Each negative example failed with its file and rule when moved to a checked location.
- Static source validation uses recognizable syntax and conservatively rejects unresolved calls. It cannot establish arbitrary runtime behavior. The tests inspected the host boundary and packaging without executing negative examples. No formal snapshot changed.
