"""Select a conditional profile before composing candidates. ADR-0054."""
import re

if __package__:
    from .screening import infer as screen, find
else:
    from screening import infer as screen, find


def project(data, choices):
    items = dict(data["items"])
    for key, ref in choices.items():
        variant = data["variants"][ref]
        if variant["key"] != key:
            raise ValueError("variant owner mismatch")
        items[key] = dict(items[key], ref=ref, profile=variant["profile"])
    return dict(data, items=items)


def explicit(data, refs):
    variants = data.get("variants", {})
    choices = {variants[r]["key"]: r for r in refs if r in variants}
    if len(choices) != sum(r in variants for r in refs):
        raise ValueError("duplicate variant owner")
    if any(data["items"][key]["ref"] in refs for key in choices):
        raise ValueError("duplicate variant owner")
    return project(data, choices)


def policy_route(data, draft):
    if not {"zoning", "autonomy"} <= draft["phases"].keys():
        return
    items = data["items"]
    draft["policy_route"] = dict(
        source=items["zoning"]["ref"], target=items["autonomy"]["ref"],
        signal="zoning_resolved", argument="revision", destination="policy_revision",
        adapter="host_review_required", before="next_decision", reject="stale_revision")


def choose(data, text):
    intro = re.sub(r"\s+", " ", text[:4500].replace("*", "").casefold())[:3000]
    hits = {}
    for ref, spec in data["variants"].items():
        for term in spec["evidence"]:
            match = find(intro, term)
            if match:
                hits.setdefault(spec["key"], {})[ref] = match
                break
    chosen, uncertain = {}, {}
    for key, alternatives in hits.items():
        base = data["items"][key]
        topology = base["profile"]["space"]["topology"]
        counters = {"grid": [r"grid\b(?!\s*(?:[:=]\s*)?\d+\s*(?:tile|px))", "tile.based", "网格", "格子"],
                    "slots": ["slot.based", "槽位式", "纯槽位"]}
        if key != "equipment":
            for term in counters.get(topology, []):
                match = find(intro, term)
                if match:
                    alternatives[base["ref"]] = match
                    break
        if len(alternatives) == 1:
            chosen[key] = next(iter(alternatives))
        else:
            uncertain[key] = list(alternatives)
    return chosen, uncertain, hits


def conditions(data, refs):
    return {ref: {k: data["variants"][ref][k]
                  for k in ("base", "base_sha256", "condition", "requires", "conflict")}
            for ref in refs if ref in data["variants"]}


def infer(data, text):
    if "variants" not in data:
        return screen(data, text)
    choices, uncertain, hits = choose(data, text)
    adjusted = project(data, choices)
    out = screen(adjusted, text)
    relevant = set(out["related"] + out["loops"])
    out["selected_variants"] = {k: r for k, r in choices.items() if k in relevant}
    out["variant_evidence"] = {k: h for k, h in hits.items() if k in relevant}
    out["ambiguous"] = {k: a for k, a in uncertain.items() if k in relevant}
    out["conditions"] = conditions(data, out["selected_variants"].values())
    out["references"] = {k: adjusted["items"][k]["ref"] for k in relevant
                         if k not in uncertain}
    for draft in out["suggestions"]:
        policy_route(data, draft)
        for key in sorted(out["ambiguous"].keys() & draft["phases"].keys()):
            draft["gaps"].append("variant:" + key)
            draft["status"] = "partial"
            for field in ("settlement", "initialize", "destroy"):
                draft[field] = []
    if out["ambiguous"]:
        out["gaps"].extend("variant:" + k for k in sorted(out["ambiguous"]))
        if out["suggestions"]:
            out["status"] = "partial"
    return out
