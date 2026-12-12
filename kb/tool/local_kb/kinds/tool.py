"""Operation and provenance checks for tool guidance, ADR-0033 sections 1 and 5a."""
from datetime import date
import re

from ..contracts import require, validate as check


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def labels(values, allow_empty=False):
    return (isinstance(values, list) and (allow_empty or values) and
            all(map(filled, values)) and len(set(values)) == len(values))


def conditions(data):
    check({"schema": "local-kb.request.v1", "command": "query", "env": data}, "request")
    require("installed_tool" not in data, "installation is caller evidence only")


def validate(entry):
    if entry.get("fixture"):
        return
    info = entry["details"]
    source = entry["provenance"]
    repo, revision = source["source"], source["revision"]
    require(re.fullmatch(r"[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+", repo)
            and re.fullmatch(r"[a-f0-9]{40}", revision), "tool requires a pinned repository")
    prefix = f"https://github.com/{repo}/blob/{revision}/"
    for url in (source.get("url"), info.get("license_url")):
        require(filled(url) and url.startswith(prefix) and
                re.fullmatch(r"[\w.-]+", url[len(prefix):]), "invalid pinned tool source")
    require(info.get("evidence_level") == "upstream-claim" and
            type(info.get("reference_only")) is bool, "invalid tool evidence")
    for field in ("tool_type", "recommendation", "difference", "observed_on"):
        require(filled(info.get(field)), f"tool requires {field}")
    date.fromisoformat(info["observed_on"])
    for key in ("stars_snapshot", "stars_observed"):
        require(type(info.get(key)) is int and info[key] >= 0, f"invalid {key}")
    for key, facet in (("operations", "operation"), ("mode", "mode"),
                       ("supported_languages", "language")):
        require(labels(info.get(key)) and info[key] == entry["facets"].get(facet),
                f"invalid tool {key} or inconsistent facet")
    conditions(info.get("requirements"))
    base = info["requirements"]
    require("godot_version" in base, "missing Godot version")
    extra = info.get("operation_requirements")
    require(isinstance(extra, dict) and extra.keys() <= set(info["operations"]),
            "unknown tool operation")
    for constraints in extra.values():
        conditions(constraints)
    desktop = info.get("desktop_conditions")
    require(labels(desktop, allow_empty=True) and set(desktop) == {
        op for op in info["operations"] if extra.get(op, {}).get("desktop", base.get("desktop"))
    }, "inconsistent desktop operations")
