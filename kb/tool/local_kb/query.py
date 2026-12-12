"""Scope first, rank second, annotate conditions last. ADR-0033 section 5a."""
from .compatibility import assess, tool_facets
from .matching import matches, order, score, tokens
from .reopen import visual_status
from .result import result


def candidate(match, request):
    row, (points, reasons, matched) = match
    item = {name: row[name] for name in (
        "ref", "id", "version", "kind", "maturity", "title", "aliases", "summary", "archive_state",
        "lifecycle", "facets", "dependencies", "verification_summary")}
    # The earliest v1 snapshots lack these projections. Never hydrate from a newer archive.
    details = row.get("details", {})
    item.update(provenance=row.get("provenance"), license=row.get("license"), details=details,
                score=points, reasons=reasons, matched_tokens=matched,
                difference=details.get("difference", row["summary"]))
    item.update(assess(row, details, request))
    if marker := visual_status(row):
        item["visual_status"] = marker
    return item


def query(request, catalog):
    scope = request["scope"]
    if scope not in catalog["visibility_scopes"]:
        return result(request, "invalid_request", catalog, reason="unknown_scope")
    text = request.get("text", "").casefold().strip()
    terms = tokens(text)
    visible = False
    searched = 0
    found = []
    for row in catalog["entries"]:
        if scope not in row["visibility"]:
            continue
        visible = True
        if row["kind"] not in request["kind"]:
            continue
        if row["lifecycle"] == "retired" and not request["include_retired"]:
            continue
        facets = tool_facets(row, request["filters"])
        if facets is None or (facets is row["facets"] and not matches(facets, request["filters"])):
            continue
        if facets is not row["facets"]:
            row = dict(row, facets=facets)
        searched += 1
        rating = score(row, text, terms)
        if rating is not None:
            found.append((row, rating))
    found.sort(key=order)
    limit = request["limit"]
    status = "zero_hit" if not found else "hit" if len(found) == 1 else "multiple"
    data = result(request, status, catalog, candidates=[candidate(m, request) for m in found[:limit]])
    if visible:
        data["searched_count"] = searched
    if len(found) > limit:
        data["truncated"] = True
    return data
