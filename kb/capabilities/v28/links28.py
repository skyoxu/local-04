"""Source-declared references, never executable prerequisites. ADR-0040/0045."""
import hashlib
import json

EXTERNAL = {("progression.achievement_system", "external.platform_achievements", "supports"),
            ("time.slow_motion", "future.reduced_motion_settings", "requires")}
KINDS = {"requires": "prerequisites", "conflicts_with": "conflicts",
         "soft_conflicts_with": "related", "supports": "synergies", "enhances": "synergies",
         "consumes": "related", "feeds": "related", "balances": "related",
         "extends": "related", "unlocks": "related", "is_variant_of": "related"}


def require(condition):
    if not condition:
        raise ValueError("invalid relationship evidence")


def declarations(view, files):
    index = {n["original"]: ref for ref, n in view["nodes"].items() if ref.startswith("definition.o:")}
    require(len(index) == 223)
    public, omitted, seen = [], [], set()
    for origin, source in sorted(index.items()):
        key, = view["nodes"][source]["parents"]
        doc = view["documents"][key]
        data = files["objects/" + doc["sha256"]]
        require(doc["source"] == "ogm" and hashlib.sha256(data).hexdigest() == doc["sha256"])
        raw = json.loads(data)
        require(raw["id"] == origin)
        for i, rule in enumerate(raw.get("relationships", [])):
            dest, verb = rule["target"], rule["type"]
            require(verb in KINDS and rule["strength"] in {"weak", "medium", "strong"})
            require(isinstance(rule["reason"], str) and rule["reason"].strip())
            require(origin != dest and (origin, dest) not in seen)
            seen.add((origin, dest))
            ptr = f"/relationships/{i}"
            if dest not in index:
                require((origin, dest, verb) in EXTERNAL)
                omitted.append(dict(key=key, pointer=ptr, target=dest, relation=verb))
                continue
            # OGM supports means a useful combination, never L2 -> L1 support.
            proof = f"OGM {verb} ({rule['strength']}, advisory): {rule['reason']}"
            public.append({"from": source, "to": index[dest], "kind": KINDS[verb],
                           "key": key, "pointer": ptr, "basis": proof})
    require(len(public) == 532 and len(omitted) == 2)
    return public, omitted


def integrate(view, files):
    edges, omitted = declarations(view, files)
    require(not any(e["from"].startswith("definition.o:") and e["to"].startswith("definition.o:")
                    for e in view["edges"]))
    view["edges"].extend(edges)
    return dict(omitted=omitted, declarations=edges)
