"""Bind reviewed action relations to the immutable 1.6.0 catalog. ADR-0063."""
from .chain_source import chains, validate as validate_chains, PIN as BASE
from .contracts import ROOT, require
from .context_source import terms
from .gameplay_source import read


PIN = "ab686575670e4090276dd250e7d633b2f006a5042a9952f6cfe7eb02c8ae24e3"


def validate(data,rules):
    require(isinstance(rules,list) and rules,"missing relations")
    compact = []
    for rule in rules:
        require(isinstance(rule,dict) and rule.get("agency") in ("player","system","shared"),
                "unknown controller")
        evidence = {k:v for k,v in rule.items() if k not in ("agency","links","question")}
        compact.append(evidence)
    validate_chains(data,data["chain_rules"]+compact)
    for rule in rules:
        question = rule.get("question")
        require(("question" not in rule and not rule.get("review_only")) or
                (isinstance(question,str) and question.startswith("confirm_")
                 and question.isidentifier() and rule.get("review_only")),"invalid review target")
        names = {s for s,_ in rule["slots"]}
        edges = rule.get("links")
        require(isinstance(edges,list) and 1<=len(edges)<=5,"missing action links")
        for link in edges:
            require(isinstance(link,list) and len(link)==3 and
                    all(isinstance(v,str) and v in names for v in link[:2]) and
                    link[0]!=link[1] and type(link[2]) is int and 1<=link[2]<=96,
                    "invalid relation")


def roles(root=ROOT):
    data = chains(root)
    package = read(root,"roles",PIN,BASE,"1.6.1",{"rules.json","network.json"})
    rules,online = package["rules.json"],package["network.json"]
    validate(data,rules)
    require(online and terms(online) and all(t.isalpha() and not t.isascii() for t in online),
            "invalid online requirements")
    missing = data["rules"]["missing"]
    extra = dict(missing,network_authority=missing["network_authority"]+online)
    return dict(data,rules=dict(data["rules"],missing=extra),role_rules=rules,online_terms=online,
                inference_version="1.6.1",inference_sha256=PIN)
