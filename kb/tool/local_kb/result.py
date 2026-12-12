"""Canonical result envelope and exit status (ADR-0033)."""
from .contracts import canonical, validate

EXIT = {"ok": 0, "hit": 0, "multiple": 0, "zero_hit": 0, "invalid_request": 2,
        "no_catalog": 3, "snapshot_missing": 3, "id_missing": 4, "version_missing": 4,
        "unavailable": 4}


def result(request, status, catalog=None, **fields):
    selected = {k: catalog[k] if catalog else None for k in ("catalog_version", "snapshot_id")}
    scope = dict(selected, scope=None, kind=None, filters=None, include_retired=None)
    if catalog:
        scope.update(scope=request.get("scope"), kind=request.get("kind", []),
                     filters=request.get("filters", {}),
                     include_retired=request.get("include_retired", True))
    return dict(schema="local-kb.result.v1", command=request["command"], request=request,
                status=status, searched_scope=scope, **selected, **fields)


def encode(value):
    validate(value, "result")
    return canonical(value), EXIT[value["status"]]
