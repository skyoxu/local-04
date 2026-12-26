"""Pinned composition policy for the offline reader. ADR-0055."""
import re

from .adaptation_source import PIN as BASE, current
from .contracts import ROOT, parse, require
from .expanded_candidates import verified
from .pairing import proposal

PIN = "f4bd8338af2ff0719acda3960054317fa8ca4393031ab2042e55b22651ab3fb5"


def latest(root=ROOT):
    data = current(root)
    folder = "mechanics/pairing/"
    manifest = parse(verified(root, folder + "manifest.json", PIN))
    files = manifest["files"]
    require(manifest["base"] == BASE and manifest["version"] == "1.2.0"
            and manifest["h2_eligible"] is False and set(files) == {"pairs.json", "priority.json"},
            "pairing edition mismatch")
    for name, sha in files.items():
        data[name[:-5]] = parse(verified(root, folder + name, sha))
    require(set(data["priority"]) == {"loops", "guides"}, "priority domains")
    for name, rules in data["priority"].items():
        for target, terms in rules.items():
            require(target in (data["guides"] if name == "guides" else data["items"]) and
                    terms and all(t and not re.search(t, "") for t in terms), "invalid priority")
    for key, rule in data["pairs"].items():
        a, b = rule["root"], rule["other"]
        require(a != b and key == a + "+" + b and a in data["items"] and b in data["items"]
                and rule["mode"] in ("owner", "stage", "direct")
                and rule["guard"] and rule["route"], "invalid pair")
        refs = [data["items"][n]["ref"] for n in (a, b)]
        draft = proposal(data, dict(members=refs, policy=key))
        require(draft["status"] == "review" and bool(draft["original_conflicts"])
                == (rule["mode"] != "direct"), "unsupported policy: " + key)
        if rule["mode"] == "direct":
            links = data["rules"]["companions"].setdefault(a, [])
            if b not in links:
                links.append(b)
    data.update(inference_version="1.2.0", inference_sha256=PIN)
    return data
