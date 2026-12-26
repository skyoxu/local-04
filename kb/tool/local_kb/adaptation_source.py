"""Verify the independently pinned 1.1 candidate overlay. ADR-0054."""
import re

from .contracts import ROOT, canonical, digest, parse, require
from .depth import SCHEMA, check_depth
from .expanded_candidates import verified
from .inference_source import INFERENCE_PIN, prepare

PIN = "d49d1a1d3cdd05c7385ff742c2f574f8305707f578f3a1b5f4adcfc9732c7821"


def validate_variant(ref, item, originals, schema):
    key = item["key"]
    require(key in originals and re.fullmatch(r"variant\." + re.escape(key)
            + r"\.[a-z_]+@0\.1\.0", ref), "invalid variant identity")
    origin = originals[key]
    require(item["base"] == origin["ref"] and item["base_sha256"] == digest(canonical(origin)),
            "variant base drift")
    profile = item["profile"]
    check_depth(profile, schema)
    host = profile["integration"]
    old = origin["profile"]["integration"]
    require(all(host[k] == old[k] for k in ("owner", "state", "events", "serialize",
                                            "save_scope", "order", "teardown")),
            "incompatible host contract")
    require(host["slots"] == old["slots"] + [dict(name=item["requires"], type="Resource",
                                                   required=True)], "variant dependency")
    require(item["condition"].strip() and item["conflict"].strip() and item["evidence"],
            "missing variant conditions")
    for pattern in item["evidence"]:
        require(pattern and not re.search(pattern, ""), "empty evidence")


def extend(data, profiles, rules, variants, schema):
    items, policy = data["items"], data["rules"]
    require(not profiles.keys() & items.keys() and profiles.keys() == rules["terms"].keys(),
            "unindexed or shadowed skeleton")
    for ref, record in variants.items():
        validate_variant(ref, record, items, schema)
    for key, item in profiles.items():
        check_depth(item["profile"], schema)
        require(item["ref"] == f"skeleton.{key}@0.6.0" and item["role"] in ("loop", "support")
                and item["profile"]["integration"]["owner"] == key, "profile identity")
        require(item["guide"] in data["guides"], "bad guide")
        data["links"].append([item["guide"], key])
        policy["terms"][key] = dict(guide=item["guide"], terms=rules["terms"][key])
        policy["missing"].pop(key, None)
    items.update(profiles)
    for name, terms in rules["more"].items():
        require(name in items, "unknown search target")
        policy["terms"][name]["terms"].extend(terms)
    for field, keys in (("secondary", items), ("genres", data["guides"])):
        for key, terms in rules[field].items():
            require(key in keys, "invalid signal target")
            policy[field].setdefault(key, []).extend(terms)
    for key, companions in rules["pairs"].items():
        require(key in items and items[key]["role"] == "loop" and key not in companions
                and set(companions) <= items.keys(), "invalid association")
        policy["companions"].setdefault(key, []).extend(companions)
    require({"network_authority", "vr"} <= policy["missing"].keys(), "lost boundary")
    data.update(variants=variants, inference_version="1.1.0", inference_sha256=PIN)
    # Tie breaks must match the canonical input delivered to the isolated reader.
    return parse(canonical(data))


def current(root=ROOT):
    folder = "mechanics/adaptation/"
    manifest = parse(verified(root, folder+"manifest.json", PIN))
    files = manifest["files"]
    require(manifest["base"] == INFERENCE_PIN and manifest["version"] == "1.1.0"
            and manifest["h2_eligible"] is False
            and set(files) == {"profiles.json", "rules.json", "variants.json"}, "edition mismatch")
    parts = {k[:-5]: parse(verified(root, folder+k, sha)) for k, sha in files.items()}
    schema = parse(verified(root, SCHEMA, manifest["schema_sha256"]))
    return extend(prepare(root), schema=schema, **parts)
