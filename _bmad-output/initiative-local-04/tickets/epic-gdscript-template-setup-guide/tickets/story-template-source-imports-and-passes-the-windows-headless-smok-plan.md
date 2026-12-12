---
title: 'Windows GDScript template input and isolation'
type: feature
ticket: 1
created: '2026-12-12'
status: built
baseline_revision: '0bd5850cc8aa26d190053e06e6ea13a87a4ecf12'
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
  - _bmad-output/initiative-local-04/upstream-load-bearing-details.md
  - export_presets.cfg
  - .gitignore
  - docs/adr/ADR-0036-local-kb-source-archives.md
  - AGENTS.md
  - _bmad-output/initiative-local-04/tickets/epic-gdscript-template-setup-guide/tickets/story-template-source-imports-and-passes-the-windows-headless-smok.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E02-REQ-01, E02-REQ-02, E02-REQ-03, E02-REQ-04, E02-REQ-05, E02-REQ-06, E02-REQ-07, E02-REQ-08, E02-REQ-09, E02-REQ-27, INV-12, INV-15, OKR-1, OKR-4

**Problem:** Users need the original 0.1.1 GDScript template to import independently on Windows Godot 4.5.1 mono. The root game must neither import nor export kb/.

**Approach:** Register the pinned ZIP, extracted source and corresponding distribution. Retain the original GameMount Node, pure GDScript settings and smoke assertions. Verify [bootstrap] ready, confirmation count and UI 1/1/2, signal history [1]/[1]/[1,2] and two [input] records in user://logs/godot.log for Space down, Space up and left click. Prove that switching to release fails at Space down on an isolated copy. Add UAC-14a coverage and ensure the root ignore marker and export exclusion protect the template. Leave snapshot publication, packaging commands and release verification to later stories.

</intent-contract>

## Implementation Notes

Oneshot was pinned for a single verified source transfer and isolated checks with no new API.

- Registered the ADR-0036 original and derivative with the source UIDs. Preserved artifacts/.gdignore exclusively in the original archive. Updated .gitignore, .gitattributes and the root export filter. Added static unittest coverage and an explicit Windows-only smoke harness in kb/tool/tests.

- Windows 4.5.1.stable.mono.official.f62fdbde1 passed import, startup, smoke and user log checks at logs/kb/verify/local04-smoke-800bff99a09e. The release mutant failed at the press assertion. Three source checks and one runtime test passed. validate returned ok for one entry.

## Plan Change Log

## Review Triage Log

### 2026-12-12 — Review pass

- verdicts: 2 findings — high 0, medium 1, low 1, false 0, maybe-false 0
- findings:
  - [medium] [patch] E02-REQ-09 root filter used newlines. An isolated Godot export included kb/probe.tscn with newlines and excluded it with commas. Converted the preset to comma-separated patterns and updated the regression test.
  - [low] [patch] ADR-0036 distribution guidance. Compared both manifests and archive members. Documented the missing artifacts marker, manifest differences and local evidence location in entry.json while keeping the original README byte-identical.

## Verification

- `python -B -m unittest discover -s kb/tool/tests -p test_template_source.py -v` checks payload, project boundaries and the root preset.
- `python -B kb/tool/tests/smoke_template_source.py` with GODOT_BIN set runs import, startup, input smoke and negative mutation under logs/kb/verify.
- `python -B kb/tool/local_kb_admin.py validate` verifies the entry and its registered hashes.

## Auto Run Result

Status: built

Registered and verified the Windows GDScript 0.1.1 template and isolated it from the root game.

- kb/entries/engineering-template/local04.godot.windows-gdscript/0.1.1/ contains the entry, original ZIP, extracted files and distribution ZIP.
- .gitattributes and .gitignore preserve UID files and exclude runtime caches.
- export_presets.cfg excludes the knowledge tree from the root package.
- kb/tool/tests/test_template_source.py checks archive identity, mount and isolation.
- kb/tool/tests/smoke_template_source.py checks the isolated Windows project and mutation.
- This plan records the build, evidence and review.

Review patched 0 high, 1 medium and 1 low finding. Deferred 0 and rejected 0. Follow-up review recommended false.

All verification commands passed after the patches. Three static checks and one Windows runtime check passed. validate returned ok for one entry. Runtime evidence is under logs/kb/verify/local04-smoke-7bcbf322c715 and the export filter comparison under logs/kb/verify/filter-d2fa18636.

Residual risks: release verification and broader engine coverage remain outside this ticket. Git whitespace inspection flags terminal blank lines in src/README.md and src/qa/smoke.gd. Both are required by the byte-identical source pin in ADR-0036.
