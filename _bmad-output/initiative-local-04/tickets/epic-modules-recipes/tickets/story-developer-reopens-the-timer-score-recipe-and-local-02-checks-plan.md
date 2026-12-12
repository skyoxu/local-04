---
title: 'Pinned score recipe, two event sources and Local 02 fixture'
type: feature
ticket: '2'
created: '2026-12-12'
status: built
baseline_revision: '59969a297871c5c434b42898891ffd3a3a1bba77'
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
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - docs/adr/ADR-0035-gdscript-template-packaging-and-windows-verification.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E04-REQ-11, E04-REQ-12, E04-REQ-13 pinned recipe and missing references. E04-REQ-14, E04-REQ-15, E04-REQ-16 host wiring and single updates. E04-REQ-17, E04-REQ-18 isolated fixtures and alias. E04-REQ-23, E04-REQ-24, E04-REQ-25 size, boundary and evidence. INV-3, INV-11, INV-15, INV-16. OKR-1, OKR-2.

**Problem:** The score view exists but a consumer cannot reopen its composition, exercise two event sources or test adoption against independent project cases.

**Approach:** Expose verified recipe text and exact module pins through the reader and constrained alias. Register the starter-derived recipe, run timer and pickup hosts with the pinned module at GameMount, record independent updates, resets and release, and deliver synthetic Local 02 cases without making project decisions.

</intent-contract>

## Implementation Notes

Pinned oneshot. The catalog, dependency walker and 4.1 isolated Godot runner already define the contracts.

Implemented the local_kb reader and result schema extensions, alias, recipe plugin, verify-recipe, two scenes, and isolated recipe-l02. Both scenes share host code and own independent state. Synthetic module 0.2.0 makes wrong-version conflicts distinguishable from missing dependencies. The runtime check uses a real timeout and explicit pickup identifiers. An extra guard rejects repeated pickups within a round.

## Plan Change Log

## Review Triage Log

### 2026-12-12 — Review pass
- verdicts: 4 findings — high 1, medium 2, low 1, false 0, maybe-false 0
- findings:
  - [high] [patch] Closed v1 envelope would reject extra keys. Restored the schema and projected recipe body and dependencies into existing entry.details only. Shared CLI contract and pinned recipe replay both pass.
  - [medium] [patch] Project examples lacked evidence links. Added fixture candidate, binding, selection and evidence lookup by project batch or confirmed Flow. Assertions cover affected flows, including the empty list.
  - [medium] [patch] Import and run failures bypassed evidence. The verifier appends a failed record before exiting. A simulated extraction failure verifies the log and absence of successful update claims.
  - [low] [patch] A stopped clock caused an unbounded wait. Return after the failed assertion and free the host. An independent stopped-clock mutation exits with code 1.

## Verification

- python -B kb/tool/local_kb_admin.py verify-recipe --godot-bin "$env:GODOT_BIN"
- python -B kb/tool/local_kb_admin.py validate
- python -B kb/tool/local_kb_admin.py snapshot --catalog-version 2026.12.0
- python -B kb/tool/open_recipe.py recipe.timer_score_display@0.1.0
- python -B -m unittest discover -s kb/tool/tests -p test_recipe.py

## Auto Run Result

Status: built

- Added kb/entries/recipe/recipe.timer_score_display with two runnable host scenes, shared host and check script. Earlier uncommitted evidence was archived to logs/kb/story-4.2/pre-review before final checks.
- Added kb/tool/open_recipe.py, local_kb reader and reopen integration, kind validator, admin_recipe and command dispatch. Recipe references and text are exposed as entry.details.dependencies and entry.details.body.
- Added kb/fixtures/recipe-l02 with 19 synthetic adoption cases, kb/tool/tests/test_recipe.py and Windows verification VR-20261212-01. Active snapshot kbs-720fb8102ff2ca66.
- Patched one high, two medium and one low finding. Nothing deferred or rejected. No further review recommended because each identified risk now has a direct test or mutation and the closed v1 schema is unchanged.
- Windows Godot 4.5.1 mono headless passed in logs/kb/verify/local04-317bee3f5a5c. Both hosts scored once, stopped, reset, replayed, preserved input and released. A stopped timer mutation failed promptly.
- validate, stats, snapshot and alias passed. 25 tests passed across recipe, open, shared contract, entrypoint and result contract. Evidence under logs/kb/story-4.2.
- Local 02 project adoption remains a consumer-side test. No real project was changed. Visual and export tests are outside this recipe run.
