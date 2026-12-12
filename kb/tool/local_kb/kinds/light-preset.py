"""Scoped overrides declare conflict resolution and design limits, ADR-0033."""
from ..contracts import require
from .mechanics import filled, require_terms, validate_common


def validate(entry):
    details = validate_common(entry)
    require(entry["facets"].get("primary_eligible") is False, "presets cannot own primary role")
    require_terms(details, "dependencies")
    require_terms(details, "integration_order")
    for key in ("coexistence", "design_boundary"):
        require(filled(details.get(key)), f"missing {key}")
