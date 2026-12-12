---
title: 'Filter engine tools by operation and diagnose local conditions'
type: feature
ticket: '1'
created: '2026-12-12'
status: built
baseline_revision: '68a12398e9f2fe2fe58ab36ecbfd09d37203da30'
route: oneshot
route_source: pinned
risk: medium
review: none
review_source: pinned
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context:
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - _bmad-output/initiative-local-04/arch-spine-local-04/arch-spine-local-04.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E06-REQ-01 tool metadata, E06-REQ-02 scene creation, E06-REQ-03 version limits, E06-REQ-04 unknown conditions, E06-REQ-05 readiness, E06-REQ-06 evidence, E06-REQ-07 no installation, E06-REQ-08 unranked stars, E06-REQ-14 UAC-13 coverage, INV-10 offline, INV-11 pinned sources, INV-12 separate evidence, OKR-1 acceptance, OKR-2 scale.

**Problem:** Local 02 cannot find the five pinned tools in the main catalog. Optional language support and a capture-only desktop constraint must not prevent scene editing.

**Approach:** Register and validate five cards against pinned source metadata, diagnose selected operations from caller inputs, separate upstream claims from caller-reported installation and project evidence, and test the CLI without installing anything. Check Godot 4.5 vs 4.6 with Python 3.13, missing conditions, plugins, .NET, capture, guidance and stable ranking.

</intent-contract>

## Implementation Notes

Pinned oneshot uses existing snapshot, kind validation and soft compatibility hooks in ADR-0033.

Added five licensed summaries under kb/entries/tool, validation in kinds/tool.py and optional language checks plus caller evidence in compatibility.py. Captures require a desktop. The shared operation evaluator also handles the stricter UID version. Tests in test_tools.py cover the diagnostics and no-install boundary. License pins and Star counts match the starter metadata and source records.

## Plan Change Log

## Review Triage Log

## Verification

- python -B kb/tool/local_kb_admin.py validate
- python -B kb/tool/local_kb_admin.py snapshot --catalog-version 2026.12.0
- python -B kb/tool/local_kb_admin.py stats
- python -B -m unittest discover -s kb/tool/tests -p test_tools.py
- python -B -m unittest discover -s kb/tool/tests -p test_query.py

## Auto Run Result

Status: built

- Registered five candidate tool cards and generated reproducible snapshot kbs-9b444404ca66623b.
- kb/entries/tool/ contains the five entry.json and body.md pairs with commit links and license notices.
- kb/tool/local_kb/kinds/tool.py validates metadata, facets and per-operation environment requirements.
- kb/tool/local_kb/compatibility.py separates optional language compatibility and caller installation claims.
- kb/tool/tests/test_tools.py covers environment changes, Star neutrality and offline operation.
- kb/snapshots/ contains the updated index, current pointer and new catalog.
- Review: none, no lenses launched.
- Validation passed on 47 versions. Repeated snapshot was identical. Stats counted five tools. All 7 tool, 15 query and 4 entrypoint tests passed. See logs/kb/story-6.1/.
- Tool behavior and installation remain unverified on consumer projects. No tool was installed or executed.
