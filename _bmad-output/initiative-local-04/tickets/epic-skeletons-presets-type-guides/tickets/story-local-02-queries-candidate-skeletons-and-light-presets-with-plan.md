---
title: 'Local 02 compares candidate mechanic skeletons and scoped presets'
type: feature
ticket: '2'
created: '2026-12-12'
status: built
baseline_revision: '1a18033506a0ba8120393efef768348f522615b0'
route: oneshot
route_source: pinned
risk: medium
review: none
review_source: pinned
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context:
  - _bmad-output/initiative-local-04/prd-local-04/prd-local-04.md
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E05-REQ-05 eight dimensions, E05-REQ-06 reject single axes, E05-REQ-07 preset fields, E05-REQ-08 shared scope resolution, E05-REQ-09 query context, E05-REQ-11 tie reasons, E05-REQ-13 counts, E05-REQ-14 UAC-18 evidence, INV-11 fixed sources, OKR-1 coverage, OKR-2 catalog size.

**Problem:** Local 02 needs specific loops and progress conditions when two candidates match the same movement terms. Overrides sharing one owner must describe how to resolve conflicts.

**Approach:** Register two eight-dimensional candidates and three scoped presets with pinned sources, explicit coexistence rules and design boundaries. Validate both kinds and check the public commands for ties, filtering, precise reopens and rejected malformed content. Leave H2 decisions to Local 02.

</intent-contract>

## Implementation Notes

Pinned oneshot reuses existing kind validation plugins, generic query details and immutable snapshots. No reader schema or ranking changes are needed.

Registered two skeletons and three presets under kb/entries with source hashes and documented defaults. The optional combat focus preset exercises the choice between two cameras in the same scope. Added validators in kb/tool/local_kb/kinds and consumer checks in kb/tool/tests/test_mechanics.py. Shared terms may be empty when no aliases are shared, as in the H2 draft fixture. Repeated snapshot kbs-9561bcd399392cbf was byte-identical.

## Plan Change Log

## Review Triage Log

## Verification

- python -B kb/tool/local_kb_admin.py validate
- python -B kb/tool/local_kb_admin.py snapshot --catalog-version 2026.12.0
- python -B kb/tool/local_kb_admin.py stats
- python -B kb/tool/local_kb.py query --kind mechanic-skeleton --text "turn-based movement"
- python -B -m unittest discover -s kb/tool/tests -p test_mechanics.py

## Auto Run Result

Status: built

- Registered card battle and grid exploration with eight dimensions, state ownership and separate progress conditions. Added three scoped camera presets.
- kb/entries/mechanic-skeleton and kb/entries/light-preset contain metadata and human-readable bodies. kb/snapshots stores the catalog and pointers.
- kb/tool/local_kb/kinds/mechanics.py shares dimension checks. mechanic-skeleton.py and light-preset.py check roles, scope and conflict rules. kb/tool/tests/test_mechanics.py covers queries and negative cases.
- Review: none, no lenses launched.
- All verification commands passed. 30 tests passed across mechanics, guides, query and entrypoint. Stats returned 24 guides, two skeletons and three presets. Both languages produced a tie with distinct progress conditions. Validated the six-entry preparatory H2 fixture in isolation. Evidence is in logs/kb/story-5.2/.
- Residual scope: parameter values are design suggestions. The catalog only offers candidates. Publication, project decisions and real integration are outside this story.
