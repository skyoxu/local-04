"""Pinned reference guides and visible design gaps, ADR-0033 and ADR-0034."""
import re

from ..contracts import require
from ..paths import checked, directory


def validate(entry):
    source = entry["provenance"]
    if source["source"] == "Local 04 editorial":
        require(source.get("path") == directory(entry) + "/body.md" and
                entry["details"].get("design") and re.fullmatch("[0-9a-f]{64}", source["revision"]),
                "invalid editorial guide")
        if entry["archive_state"] == "present":
            require(entry["files"] and entry["files"][0]["sha256"] == source["revision"],
                    "editorial body drift")
    else:
        require(source.get("path") == f"docs/game-type-guides/{entry['id']}.md"
                and re.fullmatch("[0-9a-f]{40}", source["revision"]), "invalid guide source pin")
    require(entry["maturity"] == "guidance" and entry["facets"].get("primary_eligible") is False
            and entry["details"].get("role") == "reference-only", "guide must be reference-only")
    gaps = entry["details"].get("known_gaps")
    require(isinstance(gaps, list) and all(isinstance(g, str) and g.strip() for g in gaps),
            "invalid guide gaps")


def validate_archive(root, entry):
    if entry["archive_state"] != "present":
        return
    require([item["path"] for item in entry["files"]] == ["body.md"], "guide requires body.md")
    body = checked(root, directory(entry) + "/body.md").read_text(encoding="utf-8")
    sections = re.findall(r"^### (.+)$", body, re.MULTILINE)
    require(sections and sections == entry["details"].get("sections"), "guide headings mismatch")
    gaps = entry["details"]["known_gaps"]
    for field in re.findall(r"{{[^{}]+}}", body):
        require(field in gaps, "unlisted guide placeholder")
    for line in body.splitlines():
        if line.rstrip().endswith("?") or re.search(r"\b(TBD|TODO)\b", line):
            require(line.strip() in gaps, "unlisted guide question")
