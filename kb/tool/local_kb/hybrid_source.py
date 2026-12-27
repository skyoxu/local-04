"""Load frozen bilingual reference passages. ADR-0057."""
from .contracts import ROOT, parse, require
from .expanded_candidates import verified
from .semantic_source import PIN as BASE, semantic

PIN = "d344ad7eadd6da632d922d1d2ac2672b83a1a8bcc1d052ccec2a365594b0a259"


def validate(data, prototypes):
    require(set(prototypes) == {"items", "guides"}, "invalid corpus domains")
    for domain, items in prototypes.items():
        require(items.keys() == data[domain].keys(), "prototype index drift")
        for n, pair in items.items():
            require(set(pair) == {"zh", "en"} and all(isinstance(t, str) and t.strip()
                    for t in pair.values()) and pair["en"].isascii()
                    and not pair["zh"].isascii(), "missing language: " + n)
    for groups in data["signals"].values():
        require(len(groups) == 2 and len(groups[0]) == len(groups[1]), "unaligned concepts")


def hybrid(root=ROOT):
    data = semantic(root)
    folder = "mechanics/hybrid/"
    m = parse(verified(root, folder+"manifest.json", PIN))
    require(m["version"] == "1.4.0" and m["base"] == BASE and m["h2_eligible"] is False
            and set(m["files"]) == {"prototypes.json"}, "hybrid version mismatch")
    samples = parse(verified(root, folder+"prototypes.json", m["files"]["prototypes.json"]))
    validate(data, samples)
    return dict(data, prototypes=samples, inference_version=m["version"], inference_sha256=PIN)
