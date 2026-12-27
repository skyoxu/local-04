"""Read a digest-pinned refinement without altering the 1.5.0 corpus. ADR-0060."""
from .contracts import ROOT, parse, require
from .document_source import PIN as BASE, document
from .expanded_candidates import verified
from .semantic_source import validate

PIN = "0779262754f895212af8f0f96502d33d7b44a1d57441f2c33011be0c59d7c8f4"


def precision(root=ROOT):
    data = document(root)
    folder = "mechanics/precision/"
    manifest = parse(verified(root, folder+"manifest.json", PIN))
    require(manifest["version"] == "1.5.1" and manifest["base"] == BASE
            and manifest["h2_eligible"] is False and set(manifest["files"]) == {"actions.json"},
            "wrong precision profile")
    more = parse(verified(root, folder+"actions.json", manifest["files"]["actions.json"]))
    require(more and all(data["items"].get(k,{}).get("role") == "loop" for k in more),
            "invalid precision action")
    actions = dict(data["document_actions"])
    for k, rules in more.items():
        actions[k] = actions.get(k, []) + rules
    merged = {k:v + actions.get(k, []) for k,v in data["signals"].items()}
    validate(data, merged, data["associations"])
    return dict(data, document_actions=actions, inference_version="1.5.1", inference_sha256=PIN)
