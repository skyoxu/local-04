---
title: 'Deterministic GDScript archive and isolated Windows verification'
type: feature
ticket: 2
created: '2026-12-12'
status: built
baseline_revision: '9a8afc90259bf35666a14348638a326a04b4b6e6'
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
  - docs/adr/ADR-0033-local-kb-catalog-and-readonly-query-contract.md
  - docs/adr/ADR-0034-local-kb-repository-layout-and-tooling.md
  - docs/adr/ADR-0036-local-kb-source-archives.md
  - AGENTS.md
  - _bmad-output/initiative-local-04/tickets/epic-gdscript-template-setup-guide/tickets/story-maintainer-packs-verifies-and-registers-the-template-determi.md
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Traces:** E02-REQ-10, E02-REQ-11, E02-REQ-12, E02-REQ-13, E02-REQ-14, E02-REQ-15, E02-REQ-16, E02-REQ-17, E02-REQ-18, E02-REQ-27, INV-3, INV-7, INV-11, INV-12, INV-15, OKR-1, OKR-2, OKR-4

**Problem:** The 0.1.1 template has a pinned original and a distribution, but no administrative verification of their correspondence, runtime evidence or snapshot with 0.1.0 explicitly unavailable.

**Approach:** Compare the original manifest and source bytes, reject unsafe paths, links, CRLF and host boundary violations, and reproduce the distribution with its own per-file manifest during build and validation. Import, smoke and mutate only an isolated extraction under logs/kb/verify with unique user data, append a Windows headless verification record, then snapshot both candidates and check UAC-01 before restoration.

</intent-contract>

## Implementation Notes

Oneshot pinned for the existing entry and maintenance CLI. Export and restoration belong to 2.3 and 7.2 respectively.

- Added admin_template.py and admin_verify.py, command dispatch and kind validation. The build checks the pinned original and registered source, then writes a fresh distribution under logs/kb/build. The verification helper uses the same assertions as the 2.1 smoke harness on the extracted distribution.
- Registered the missing 0.1.0 candidate and activated snapshot kbs-beb6720e79f76439. Added six tests in test_template_pack.py. Windows 4.5.1.stable.mono.official.f62fdbde1 passed the input sequence and rejected the mutant at press. See VR-20261212-01.json and logs/kb/verify/local04-086ef337f625.

## Plan Change Log

## Review Triage Log

### 2026-12-12 — Review pass

- verdicts: 3 findings — high 0, medium 2, low 1, false 0, maybe-false 0
- findings:
  - [medium] [patch] Unpinned template versions bypassed the archive check because entry files can be empty. The kind plugin now rejects unsupported versions. A 0.1.2 empty candidate exercises this case.
  - [low] [patch] The original pin rejected changed scripts but the local boundary rule allowed load and preload from user data and HTTPS. Check the call before permitting a literal and exercise both cases.
  - [medium] [patch] An I/O error after exclusive creation could leave a broken VR that blocked later validation. Remove only the record just created on write or close failure. A simulated disk error leaves the first record intact.

## Verification

- python -B -m unittest discover -s kb/tool/tests -p test_template_pack.py -v
- Run local_kb_admin.py build-template twice and compare bytes, verify-template with Windows Godot 4.5.1 mono, validate and snapshot --catalog-version 2026.12.0.
- Run local_kb.py open for 0.1.1 and 0.1.0 to check the distribution hash and missing state.

## Auto Run Result

Status: built

Rebuilt the pinned GDScript distribution, verified it with the Windows mono editor and activated the pre-restoration candidate snapshot.

- local_kb_admin.py dispatches build-template and verify-template.
- admin_sources.py and kinds/engineering-template.py check registered archives after declared file digests.
- admin_template.py validates paths, source, manifests and pinned original before comparing ZIP bytes.
- admin_verify.py isolates Godot, checks the input sequence and appends evidence.
- test_template_pack.py covers UAC-01, reproducibility, negative controls and failure handling.
- 0.1.0/entry.json pins the expected original. VR-20261212-01.json records 0.1.1 evidence. snapshots/index.json, current.json and kbs-beb6720e79f76439/catalog.json activate both candidates.
- This plan records implementation and review.

Patched 0 high, 2 medium and 1 low finding. Deferred 0 and rejected 0. Follow-up review recommended false because all three paths have regression coverage and the complete verification sequence passed after patching.

Eight pack tests and three source checks passed. Two builds matched the registered distribution. The post-review isolated copy passed Windows import, startup, smoke and the expected mutant failure at logs/kb/verify/local04-f4037d6e952b. Validation passed on the copy and the formal root. Both snapshots returned ok with the distribution digest for 0.1.1 and unavailable for 0.1.0.

Residual scope: export checks belong to 2.3. Broader host analysis and explicit archive restoration remain in E07.
