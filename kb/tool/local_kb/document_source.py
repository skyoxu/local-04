"""Load the fixed full-document profile and the 1.4.0 candidate graph. ADR-0059."""
from .contracts import ROOT, parse, require
from .expanded_candidates import verified
from .hybrid_source import PIN as BASE, hybrid
from .semantic_source import validate

PIN = "5ac0e0f4cbdb0239990a00c227e2ae1915be5874a4da417e39c4df3805c1e228"


def document(root=ROOT):
    data = hybrid(root)
    folder = "mechanics/document/"
    spec = parse(verified(root, folder+"manifest.json", PIN))
    require(spec["version"] == "1.5.0" and spec["base"] == BASE and spec["h2_eligible"] is False
            and set(spec["files"]) == {"actions.json"}, "wrong document profile")
    extra = parse(verified(root, folder+"actions.json", spec["files"]["actions.json"]))
    require(extra and all(data["items"].get(k, {}).get("role") == "loop" for k in extra),
            "invalid document key")
    merged = {k: groups+extra.get(k, []) for k, groups in data["signals"].items()}
    validate(data, merged, data["associations"])
    return dict(data, document_actions=extra, inference_version=spec["version"], inference_sha256=PIN)
