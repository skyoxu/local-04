---
title: 'Local 02 can consult the 24 fixed type guides'
type: feature
ticket: '1'
created: '2026-12-12'
status: built
baseline_revision: '677f30e6bf3a776bf3d29bf627ed2da8844efa75'
route: oneshot
route_source: pinned
risk: low
review: none
review_source: pinned
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context:
  - docs/game-type-guides/README.md
  - docs/game-type-guides/game-types.csv
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E05-REQ-01 guide inventory, E05-REQ-02 unchanged sources, E05-REQ-03 known gaps, E05-REQ-04 reference role, INV-11 source pin, OKR-2 24 distinct guides.

**Problem:** Local 02 cannot reopen the fixed design guides or distinguish unfinished sections from gameplay decisions.

**Approach:** Import the 24 pinned originals with provenance and gaps, without modifying the source directory. Enforce the reference role and verify exact hits, no matches, hidden results, and module exclusion from primary selection.

</intent-contract>

## Implementation Notes

Oneshot is pinned. The existing kind plugin and snapshot mechanism support this isolated data import and validation.

Imported the CSV inventory into kb/entries/type-guide using the template baseline 8cc609834f389f2356542fb8d83bf5f9368c6235. The latest guide edit 4f65212aee6feca88ed626c390280e5f80cab9eb has the identical source tree. All 24 bodies match the pinned bytes and expose 142 placeholders in total.

Added kb/tool/local_kb/kinds/type-guide.py, guarded primary eligibility in kinds/module.py and added kb/tool/tests/test_type_guides.py. The verified snapshot kbs-1f97fe61e2ca85d9 is reproducible. The guide source directory remains unchanged. Evidence is in logs/kb/story-5.1/.

## Plan Change Log

## Review Triage Log

## Verification

- python -B kb/tool/local_kb_admin.py validate
- python -B kb/tool/local_kb_admin.py snapshot --catalog-version 2026.12.0
- python -B kb/tool/local_kb_admin.py stats
- python -B kb/tool/local_kb.py query --kind type-guide --text action-platformer
- python -B -m unittest discover -s kb/tool/tests -p test_type_guides.py
- git diff --exit-code HEAD -- docs/game-type-guides

## Auto Run Result

Status: built

- Registered 24 candidate type guides with fixed paths, commits and source gaps.
- kb/entries/type-guide holds the original texts and metadata. kb/snapshots contains the catalog and pointers.
- kb/tool/local_kb/kinds/type-guide.py validates source pins, headings and gaps. module.py excludes primary assignment. kb/tool/tests/test_type_guides.py covers these rules and visible, missing and invisible lookups.
- Review: none, no lenses launched.
- All verification commands passed. Stats reported 24 guides. The action-platformer query returned one hit across 24 guides. Five guide tests, score, feedback and offline entrypoint regressions passed. Staged diff checks passed.
- Residual scope: design placeholders remain open and Local 02 retains all H2 choices. No live consumer integration or publication was attempted.
