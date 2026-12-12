---
title: 'Find official Godot checks by Chinese symptom'
type: feature
ticket: '2'
created: '2026-12-12'
status: built
baseline_revision: 'ed31699a8be081291e87953e2ded83f44dc4a65e'
route: oneshot
route_source: pinned
risk: low
review: none
review_source: pinned
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E06-REQ-09 troubleshooting data, E06-REQ-10 high-speed collision lookup, E06-REQ-11 unknown symptom, E06-REQ-12 alias guards, E06-REQ-13 entry counts, E06-REQ-14 UAC-13 evidence, INV-5 zero-hit scope, INV-10 offline, INV-11 provenance, OKR-1 acceptance, OKR-2 catalog size.

**Problem:** Local 02 needs authoritative checks and separate project retest steps for five common symptoms in the offline catalog.

**Approach:** Register five pinned Godot 4.5 summaries. Validate fields and attribution. Route positional symptom lookup through the shared query pipeline, reject kind overrides and empty symptoms, and compare CLI output for hits, zero hits, snapshots, filters and invisible scopes. Verify both tool and troubleshooting counts.

</intent-contract>

## Implementation Notes

Pinned oneshot uses the existing query, alias and kind-validation hooks.

Checked all five upstream records against the starter and the pinned Godot documentation license. Added credit, source links and a distinction between official summaries and local retest advice. Added kind validation and a positional alias through reader.py. The query pipeline retains visibility filtering and canonical results. CLI tests use private trees for restricted scope cases.

## Plan Change Log

## Review Triage Log

## Verification

- python -B kb/tool/local_kb_admin.py validate
- python -B kb/tool/local_kb_admin.py snapshot --catalog-version 2026.12.0
- python -B kb/tool/local_kb_admin.py stats
- python -B -m unittest discover -s kb/tool/tests -p test_troubleshooting.py
- python -B -m unittest discover -s kb/tool/tests -p test_recipe.py
- python -B -m unittest discover -s kb/tool/tests -p test_query.py

## Auto Run Result

Status: built

- Registered five candidate symptom summaries under kb/entries/troubleshooting with fixed sources, credit, and local reproduction steps.
- kb/tool/local_kb/kinds/troubleshooting.py validates searchable symptoms, scope, checks, retest and pinned source fields.
- kb/tool/lookup_debug.py and kb/tool/local_kb/reader.py route positional symptoms to the canonical read-only CLI.
- kb/tool/tests/test_troubleshooting.py verifies scoped results, invalid input, source integrity, and counts.
- kb/snapshots/ includes catalog kbs-c9f5e7f95f04d643 and updated pointers.
- Review: none, no lenses launched.
- Validation passed for 52 versions. Snapshot repeated identically, with five tools and five troubleshooting cards. All 40 tests passed across troubleshooting, recipe, query, entrypoint and tool tests. See logs/kb/story-6.2/.
- Actual diagnosis and retesting of individual games remain with Local 02.
