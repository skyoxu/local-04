"""Candidate loops need explicit owners and progress, ADR-0033."""
from ..contracts import require
from .mechanics import filled, require_terms, validate_common


def validate(entry):
    details = validate_common(entry)
    for key in ("state_owner", "progress_condition", "difference"):
        require(filled(details.get(key)), f"missing {key}")
    require_terms(details, "roles")
    roles = details["roles"]
    require(set(roles) <= {"primary", "secondary"} and len(set(roles)) == len(roles),
            "invalid skeleton roles")
    shared = details.get("shared_terms")
    require(isinstance(shared, list) and
            all(filled(word) and word in entry["aliases"] for word in shared),
            "shared terms must be searchable aliases")
