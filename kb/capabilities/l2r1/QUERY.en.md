# Local 04 bilingual R5 retrieval

[中文](QUERY.md) · [Reader](query.py) · [Pinned identities](../../releases/l2-query-v1.json) · [Request](query.request.v1.schema.json) · [Result](query.result.v1.schema.json) · [ADR-0071](../../../docs/adr/ADR-0071-r5-fragment-evidence.md)

Use v2.14 author for design work. Select the v2.10 author revision to align with the earlier baseline. The same reader supports each version from v2.6 through v2.14 with separately bound author and evaluation modes. Evaluation excludes A2Z. Results are design references. Adoption and H1 approval stay with the project.

## Using the reader

Run from the repository root with Python 3.12. All commands are offline and read-only.

```powershell
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.14 --mode author --identity
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.14 --mode author --query "Jump again while airborne."
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.14 --mode author --query "空中再跳" --channel definition
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.14 --mode author --query "Second Coil unlocks a second jump that resets on ground or wall contact." --channel map --scope afterglow
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.14 --mode author --open definition.o:double_jump@0.1.1 --examples
python -B -X utf8 kb/capabilities/l2r1/query.py --version v2.14 --mode author --relations definition.g:boss-gated-progression@0.1.1 --kind prerequisites --direction in
```

For a batch, use the [Python example](QUERY.md) with an independently trusted copy of the pinned identities. Send a UTF-8 JSON object to `query.py --version v2.14 --mode author --request -`. The object takes `schema` set to `local04.l2-query.request.v1`, the selected `reader_id`, and an ordered `items` array. The identity binds the protocol, reader code, vocabulary, baseline, mode, snapshot, source receipt, filter and R5 graph. Store the complete identity together with each versioned reference. Use `--identity` for diagnostics.

- Send 1 to 32 items with unique IDs, up to 1 MiB per request. Provide 1 to 1,024 characters of text per query. Preserve the original text separately when looking up an inferred label.
- `query` searches both definitions and instance bodies by default. `channel=definition` uses only definitions for retrieval and can show linked examples. `channel=map` returns only independently matched instances and their parent definitions. `scope` filters on an exact instance scope before Curated takes priority over Template for each definition. For Map-only matches, quality selection applies to matching bodies, so an unrelated Curated body cannot suppress a matching Template. For new projects, include a separate unscoped query to avoid discarding definitions without examples.
- The default page contains up to five definitions and three instances per definition. Set `limit` and `map_limit` from 1 to 50. Their products across all queries must sum to at most 2,500. Use `next_offset` and `next_map_offset` as the next `offset` and `map_offset`. Keep other inputs fixed and stop at null. CLI options use hyphens.
- `open` reads a complete L1 or L2 `ref`, including direct support evidence. Enable `examples` on a query or an open request to retrieve constructed bilingual counterexamples from the matching verified archive. Missing examples are marked `unknown`.
- `relations` accepts an L2 `ref`, `direction` (in, out or both), optional `kind`, `offset` and `limit` (default 10). Look up `depends_on` on individual Maps and `prerequisites`, `synergies`, `conflicts` or `related` on Definitions. The result preserves original orientation, provenance, pointer and available quality metadata for one hop. Such edges never establish project dependencies on their own.
- A valid batch returns exit code 0 and `items` in request order. Candidate counts precede pagination. Item statuses include `hit`, `multiple`, `zero_hit`, `ok` and `ref_missing`. Invalid requests, an incorrect pin, unavailable files and integrity failures return exit code 2 with `invalid_request`, `reader_mismatch`, `snapshot_missing` or `snapshot_corrupt`. A failed batch yields no partial items and never falls back to another snapshot. Both `--identity` and `--request -` report `snapshot_missing` for an absent `concepts.psv` and `snapshot_corrupt` for malformed vocabulary.

## Reading the evidence

`paths` identifies the contributing channels. A linked example with `body_match=false` comes from its parent. A `same_fragment_match` requires evidence on the same input fragment from a definition and a distinct Curated body. Repeated titles and Template text provide no corroboration bonus. GDI preserves 9,969 original English bodies. The Chinese title of each such Map is labeled `zh_title_source=definition`. The definition summary is never substituted for a translated instance.

Inspect `comparison`, matched signals, unmatched roles, `provenance` and `pointer`. The zero-based `input_span` counts Unicode code points in the original input and excludes its end. A linked example may have no input span. Each match carries its own `negated` and `question` flags. Neither kind of evidence earns a joint ranking bonus.

When a reference matches multiple fragments, `comparison.fragments` contains all observations in source order, including the primary observation. The primary observation favors sufficient evidence, then a higher score. For “Double jump is unavailable at first. After collecting the feather you can double jump.” the first observation retains `negated=true` and `insufficient`. The primary observation comes from the second sentence and is `related`. A separate question leaves that statement intact.

In “This character cannot sprint, dash, or double jump.” all three actions share the prohibition. Each `input_span` still points to the matched fragment, which can omit the shared verb. In “Double jump is disabled by default, after upgrading you can double jump.” the second clause keeps its own positive evidence.

Only reviewed independent or shared turret cooldown statements can generate a `reviewed` match. A turret in one sentence and an unrelated cooldown in another cannot supply that evidence. Ordinary text matches within one fragment can still be `insufficient`. Each inventory entry in `alternatives` identifies its complete input sentence with `input_span`.

Text and role overlap can suggest related behavior. Weak or negated matches require further evidence. Only reviewed statements about a particular effect can establish equivalence or a different effect within that scope. Short labels, unfamiliar paraphrases and compound rules may produce ambiguous results. Verify them against design evidence.

Run `python -B -X utf8 kb/capabilities/l2r1/verify_query.py --full` to check seven Chinese and seven English rules per binding, all identities, existing bilingual fields, scoped and unscoped Map lookups, source separation and relationships. Run `python -B -X utf8 -m unittest kb.tool.tests.test_l2_query kb.tool.tests.test_l2_query_protocol kb.tool.tests.test_l2_query_evidence` for behavioral and transport regression tests. Original text lookup does not measure recall on unseen designs. See the [revision guide](README.md) for legacy lookup and migration. The [previous reader and manifest](../../releases/l2-query-history/1e0ed949783d0371.zip) are for isolated replay with the original R5 data. Keep the old identity with prior results. Adopt a new pin explicitly for new queries.
