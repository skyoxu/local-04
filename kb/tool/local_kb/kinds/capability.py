"""Public capability terms and source boundaries, ADR-0033 section 1."""
import re

from ..contracts import require


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def validate(entry):
    # The isolated contract-l01 cases exercise the generic envelope, not public terms.
    if entry.get("fixture"):
        return
    details = entry["details"]
    facets = entry["facets"]
    require(entry["aliases"] and all(filled(item) for item in entry["aliases"]),
            "capability aliases required")
    for field in ("suggested_term", "behavior", "difference", "scope", "relation"):
        require(filled(details.get(field)), f"capability requires {field}")
    require(details.get("public_reference") is True and details.get("project_evidence") is False,
            "capability must be a public reference only")
    require(facets.get("relation") == details["relation"] and
            facets.get("coverage_scope") == details["scope"], "capability facets mismatch")
    if details["relation"] in ("equivalent", "new_rule"):
        original = details.get("original_text")
        require(filled(original), "comparison requires original text")
        if details["relation"] == "new_rule":
            require(all(a.strip().casefold() != original.strip().casefold() for a in entry["aliases"]),
                    "a new rule cannot alias the original text")
    source = entry["provenance"]
    revision = source["revision"]
    # Validate the three supported public source URL forms entirely offline.
    link = re.fullmatch(r"https://(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(/[^?#\s\\]*)"
                        r"(?:[?#][^\s\\]*)?", source.get("url", ""))
    require(link and
            re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", revision) and
            (len(revision) == 64 or revision in link[1].split("/")),
            "capability requires a pinned commit link or a page digest")
    if "A2Z-GameSpec-Bench" in source["source"]:
        require(filled(details.get("task")) and filled(details.get("design_question")),
                "A2Z requires a task and design question")
