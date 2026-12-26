"""Verify 1.3.0 action groups and their guide links. ADR-0056."""
from .contracts import ROOT, parse, require
from .expanded_candidates import verified
from .pairing_source import PIN as BASE, latest

PIN = "95c617d035645a502f79ba31789759b06e03d81d912302555d078f987c9d2bde"


def validate(data, signals, associations):
    require(signals.keys() == data["items"].keys(), "missing action coverage")
    for rules in signals.values():
        require(isinstance(rules, list) and rules, "missing action")
        for rule in rules:
            require(isinstance(rule, list) and 2 <= len(rule) <= 4, "invalid action context")
            for group in rule:
                require(isinstance(group, list) and group
                        and all(isinstance(t, str) and t.strip() == t and len(t) >= 1
                                for t in group) and len(set(group)) == len(group), "invalid term")
    for key, guides in associations.items():
        require(key in signals and data["items"][key]["role"] == "loop" and guides
                and set(guides) <= data["guides"].keys(), "invalid guide link")


def semantic(root=ROOT):
    data = latest(root)
    folder = "mechanics/semantic/"
    manifest = parse(verified(root, folder+"manifest.json", PIN))
    files = manifest["files"]
    require(manifest["base"] == BASE and manifest["version"] == "1.3.0"
            and manifest["h2_eligible"] is False and set(files) ==
            {"signals.json", "associations.json"}, "retrieval edition mismatch")
    parts = {n[:-5]: parse(verified(root, folder+n, sha)) for n, sha in files.items()}
    validate(data, **parts)
    return dict(data, **parts, inference_version="1.3.0", inference_sha256=PIN)
