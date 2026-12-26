"""Prepare the author-graph-free profile projection. ADR-0053."""
from .candidate_pack import load_candidates, GUIDE, SK
from .catalog import load_catalog
from .contracts import parse, require, ROOT
from .depth import PIN, SCHEMA, add_profiles, check_depth
from .expanded_candidates import PIN as BASE, verified, expand_profiles


def edition(root, version, pin, fields):
    prefix = f"mechanics/{version}/"
    manifest = parse(verified(root, prefix + "manifest.json", pin))
    require(manifest["h2_eligible"] is False, "unexpected publication")
    files = {name: parse(verified(root, prefix + name, manifest["files"][name])) for name in fields}
    return manifest, files


def project(root=ROOT):
    _, rows, profiles, links = load_candidates(root)
    v3, third = edition(root, "v3", BASE, ["extensions.json", "presets.json",
                                          "skeletons.json", "associations.json"])
    pin = v3["snapshot_id"]
    verified(root, f"snapshots/{pin}/catalog.json", v3["catalog_sha256"])
    guides = {}
    for row in load_catalog(root, pin)["entries"]:
        if row["kind"] == GUIDE:
            terms = [row["title"], row["id"].replace("-", " "), *row["aliases"]]
            guides[row["id"]] = dict(ref=row["ref"], terms=sorted(set(terms)))
    expand_profiles(third, rows, profiles)
    v4, fourth = edition(root, "v4", PIN, ["extensions.json", "skeletons.json",
                                          "associations.json", "combinations.json"])
    require(v4["base_sha256"] == BASE, "wrong base")
    schema = parse(verified(ROOT, SCHEMA, v4["profile_schema_sha256"]))
    add_profiles({k[:-5]: v for k, v in fourth.items()}, rows, profiles, schema)
    items = {}
    for ref, row in rows.items():
        if row["kind"] == SK:
            require(row["lifecycle"] == "candidate", "unexpected lifecycle")
            items[row["id"][9:]] = dict(ref=ref, title=row["title"], profile=profiles[ref],
                                        role=row["details"].get("role", "loop"))
    pairs = [[a["guide"].split("@")[0], a["skeleton"].split("@")[0][9:]]
             for a in links + third["associations.json"] + fourth["associations.json"]]
    require(len(set(map(tuple, pairs))) == 114 and all(g in guides and s in items for g, s in pairs),
            "unresolved guide links")
    return dict(guides=guides, items=items, links=pairs, plans=fourth["combinations.json"],
                version="4.0.0", manifest_sha256=PIN, h2_eligible=False)

INFERENCE_PIN = "41df371b47bccf9fab56c47854b8ce469d8b29fe696f10b87a2725f01ba376dd"

def prepare(root=ROOT):
    data = project(root)
    folder = "mechanics/inference/"
    m = parse(verified(root, folder+"manifest.json", INFERENCE_PIN))
    require(m["base"] == PIN and not m["h2_eligible"], "inference base mismatch")
    new, rules = (parse(verified(root, folder+name, m["files"][name]))
                  for name in ("profiles.json", "rules.json"))
    schema = parse(verified(ROOT, SCHEMA, m["schema_sha256"]))
    require(not new.keys() & data["items"].keys(), "shadowed skeleton")
    require(not rules["guides"].keys() & data["guides"].keys(), "shadowed guide")
    data["guides"].update(rules["guides"])
    for key, item in new.items():
        check_depth(item["profile"], schema)
        require(item["ref"] == f"skeleton.{key}@0.5.0" and item["role"] in ("loop", "support")
                and item["profile"]["integration"]["owner"] == key, "profile identity")
        require(item["guide"] in data["guides"], "missing guide")
        data["links"].append([item["guide"], key])
    data["items"].update(new)
    keys = data["items"].keys()
    require(keys == rules["terms"].keys(), "unindexed skeleton")
    require(all(x["guide"] in data["guides"] for x in rules["terms"].values())
            and rules["genres"].keys() <= data["guides"].keys(), "bad guide target")
    for a, b in rules["excludes"]:
        require(a != b and {a, b} <= keys, "bad exclusion")
    for target, choices in rules["requires"].items():
        require(target in keys and choices and set(choices) <= keys and
                not set(choices) & rules["requires"].keys(), "unresolved provider")
    for name, related in rules["companions"].items():
        require(name in keys and set(related) <= keys and name not in related, "invalid companion")
    require(rules["secondary"].keys() <= keys and not keys & rules["missing"].keys(),
            "inconsistent screening policy")
    data.update(rules=rules, inference_sha256=INFERENCE_PIN, inference_version=m["version"])
    return data
