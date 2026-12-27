"""Pin the behavior vocabulary separately from the previous reader. ADR-0061."""
from .contracts import ROOT, parse, require
from .expanded_candidates import verified
from .precision_source import PIN as BASE, precision

PIN = "a218eaec04dd3dfb184d3a86cf6d6895424a62733b9e4331307f661d6ac17538"


def terms(group):
    return (isinstance(group,list) and all(isinstance(s,str) and 0<len(s)<=48
            and s==s.strip().casefold() for s in group) and len(group)==len(set(group)))


def validate(data, rules):
    require(isinstance(rules,list) and rules,"missing context rules")
    for rule in rules:
        require(isinstance(rule,dict) and set(rule)=={"key","commands","conditions","groups"}
                and isinstance(rule["key"],str) and
                data["items"].get(rule["key"],{}).get("role")=="loop","invalid context role")
        commands, conditions, groups = rule["commands"],rule["conditions"],rule["groups"]
        require(terms(commands) and terms(conditions) and (commands or not conditions)
                and not set(commands).intersection(conditions),"invalid identifiers")
        require(isinstance(groups,list) and 2<=len(groups)<=4 and all(g and terms(g) for g in groups)
                and (commands or len(groups)>=3),"invalid context evidence")


def context(root=ROOT):
    data = precision(root)
    folder = "mechanics/context/"
    manifest = parse(verified(root,folder+"manifest.json",PIN))
    require(manifest["base"]==BASE and manifest["version"]=="1.5.2"
            and manifest["h2_eligible"] is False and set(manifest["files"])=={"rules.json"},
            "wrong context profile")
    rules = parse(verified(root,folder+"rules.json",manifest["files"]["rules.json"]))
    validate(data,rules)
    return dict(data,context_rules=rules,inference_version="1.5.2",inference_sha256=PIN)
