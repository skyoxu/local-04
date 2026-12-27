"""Version the evidence profile without altering previous manifests. ADR-0065."""
from .contracts import ROOT, require
from .gameplay_source import read
from .scope_source import scope, PIN as BASE
from .role_source import validate

PIN = "207ed1f1c8b7ed920bcf1aed080aa52272d658e542e6b9c6cdf43603eb192cd4"


def evidence(root=ROOT):
    data = scope(root)
    rules = read(root,"evidence",PIN,BASE,"1.6.3",{"rules.json"})["rules.json"]
    require(isinstance(rules,list) and rules,"missing evidence rules")
    combined = data["role_rules"]+rules
    validate(data,combined)
    return dict(data,role_rules=combined,evidence_rules=[r["id"] for r in rules],
                inference_version="1.6.3",inference_sha256=PIN)
