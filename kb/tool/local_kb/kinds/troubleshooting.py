"""Pinned Chinese Godot troubleshooting summaries, ADR-0033 and ADR-0034."""
import re

from ..contracts import require


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def validate(entry):
    details = entry["details"]
    require(entry["aliases"] and all(map(filled, entry["aliases"])), "symptom aliases required")
    for key in ("symptom", "applicable", "check", "project_recheck", "source_section", "docs_version"):
        require(filled(details.get(key)), f"troubleshooting requires {key}")
    require(re.search(r"[\u3400-\u9fff]", details["symptom"]) and
            entry["title"] == details["symptom"], "expected a searchable Chinese symptom")
    version = details["docs_version"]
    require(re.fullmatch(r"\d+\.\d+", version) and entry["facets"].get("godot_version") == version,
            "inconsistent documentation version")
    source = entry["provenance"]
    path = source.get("path", "")
    require(source["source"] == "godotengine/godot-docs" and
            re.fullmatch("[0-9a-f]{40}", source["revision"]) and
            re.fullmatch(r"(?:[\w-]+/)*[\w-]+\.rst", path) and
            source.get("url") == f"https://docs.godotengine.org/en/{version}/{path[:-4]}.html",
            "expected a pinned official Godot page")
    license_info = entry["license"]
    require(filled(license_info.get("attribution")) and filled(license_info.get("license")),
            "missing Godot documentation attribution")
