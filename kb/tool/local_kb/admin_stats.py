"""Maintenance-only distinct catalog identifiers, ADR-0034 section 3."""
from .contracts import schema


def stats(catalog):
    counts = {k: set() for k in schema("entry")["properties"]["kind"]["enum"]}
    templates = {"runtime": set(), "guidance": set()}
    for row in catalog["entries"]:
        if row["fixture"] or row["archive_state"] != "present" or row["lifecycle"] == "retired":
            continue
        counts[row["kind"]].add(row["id"])
        if row["kind"] == "engineering-template":
            bucket = "guidance" if row["maturity"] == "guidance" else "runtime"
            templates[bucket].add(row["id"])
    return {"status": "ok", "counts": {k: len(v) for k, v in counts.items()},
            "engineering_template": {k: len(v) for k, v in templates.items()}}
