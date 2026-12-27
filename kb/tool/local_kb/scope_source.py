"""Pin the mode-aware profile over the 1.6.1 catalog. ADR-0064."""
from .contracts import ROOT
from .gameplay_source import read
from .role_source import PIN as BASE, roles, validate

PIN = "1ad78b353bfb035fd277dd1e92ef1fdbecfb71f8d0a8b80e252757a8f556e12f"


def scope(root=ROOT):
    data = roles(root)
    rules = read(root,"scope",PIN,BASE,"1.6.2",{"rules.json"})["rules.json"]
    combined = data["role_rules"]+rules
    validate(data,combined)
    return dict(data,role_rules=combined,scope_rules=[r["id"] for r in rules],
                inference_version="1.6.2",inference_sha256=PIN)
