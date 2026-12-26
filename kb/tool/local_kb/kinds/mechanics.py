"""Shared dimension checks for engineering choices, ADR-0033 sections 1 and 5a."""
import re

from ..contracts import require


DIMENSIONS = {"space", "time", "input", "motion_physics", "camera", "integration", "loop",
              "resources_rules"}


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def require_terms(details, name):
    values = details.get(name)
    require(isinstance(values, list) and values and all(map(filled, values)),
            f"missing {name}")


def validate_common(entry):
    details = entry["details"]
    scope = details.get("scope")
    require(filled(scope) and scope == entry["facets"].get("coverage_scope"),
            "missing or inconsistent coverage scope")
    dimensions = details.get("dimensions")
    require(isinstance(dimensions, dict) and DIMENSIONS <= dimensions.keys() and
            all(filled(dimensions[key]) for key in DIMENSIONS) and
            len({dimensions[key].strip().casefold() for key in DIMENSIONS}) > 1,
            "eight distinct mechanism dimensions required")
    defaults = details.get("defaults")
    require(isinstance(defaults, dict) and defaults and
            all(filled(key) and (filled(value) or type(value) in (bool, int, float))
                for key, value in defaults.items()), "invalid defaults")
    require_terms(details, "conflicts")
    if not entry.get("fixture"):
        source = entry["provenance"]
        require(filled(source.get("path") or source.get("url")) and
                re.fullmatch("[0-9a-f]{40}(?:[0-9a-f]{24})?", source["revision"]),
                "pin source by commit or document hash")
    if "profile" in details:
        from ..mechanic_profile import validate_profile
        validate_profile(details["profile"])
    return details
