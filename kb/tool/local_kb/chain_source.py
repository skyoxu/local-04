"""Version and validate gameplay chains. ADR-0062."""
from .contracts import ROOT, require
from .gameplay_source import PARSING, parsing, read
from .context_source import terms

PIN = "8477a05dd3929c0b5c414dac74dc90dd3d1408003517679d69fee9501fb31ba6"


def validate(data,rules):
    require(isinstance(rules,list) and 1<=len(rules)<=64,"invalid chain list")
    ids = set()
    for rule in rules:
        fields = {"id","key","guide","slots"}
        require(isinstance(rule,dict) and set(rule) in (fields,fields|{"review_only"})
                and isinstance(rule.get("review_only",False),bool),"invalid chain fields")
        require(all(isinstance(rule[k],str) and rule[k] for k in ("id","key","guide"))
                and rule["id"] not in ids and rule["guide"] in data["guides"]
                and data["items"].get(rule["key"],{}).get("role")=="loop","invalid chain target")
        ids.add(rule["id"])
        slots = rule["slots"]
        require(isinstance(slots,list) and 3<=len(slots)<=6,"invalid chain length")
        keys = set()
        for slot in slots:
            require(isinstance(slot,list) and len(slot)==2 and isinstance(slot[0],str)
                    and slot[0].isidentifier() and slot[0] not in keys and slot[1]
                    and terms(slot[1]),"invalid chain slot")
            keys.add(slot[0])


def chains(root=ROOT):
    data = parsing(root)
    rules = read(root,"chains",PIN,PARSING,"1.6.0",{"rules.json"})["rules.json"]
    validate(data,rules)
    return dict(data,chain_rules=rules,inference_version="1.6.0",inference_sha256=PIN)
