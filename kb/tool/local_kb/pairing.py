"""Explicit two-member alternatives with scoped control handoff, ADR-0055."""
import re
from copy import deepcopy

if __package__:
    from .adaptation import conditions, explicit, infer as previous
    from .screening import assemble, find
else:
    from adaptation import conditions, explicit, infer as previous
    from screening import assemble, find


def delegate(data, draft, owner):
    """Create a draft projection, leaving ownership and the original records intact."""
    items = dict(data["items"])
    handoff = []
    for kind, port, first, second in draft["conflicts"]:
        if kind not in ("input", "camera") or owner not in (first, second):
            raise ValueError("uncovered conflict")
        reader = second if owner == first else first
        if items[reader] is data["items"][reader]:
            items[reader] = deepcopy(items[reader])
        profile = items[reader]["profile"]
        if kind == "input":
            profile["integration"]["actions"].remove(port)
            controls = profile["input"]
            controls["bindings"] = [b for b in controls["bindings"] if b["action"] != port]
        else:
            profile["camera"]["mode"] = "fixed"
        handoff.append(dict(kind=kind, port=port, owner=owner, disabled_on=reader))
    # Platform motion owns both axes even when vertical input is replaced by gravity.
    if owner == "platform_jump":
        readers = {h["disabled_on"] for h in handoff if h["port"] == "move_x"}
        for reader in sorted(readers):
            profile = items[reader]["profile"]
            if "move_y" in profile["integration"]["actions"]:
                profile["integration"]["actions"].remove("move_y")
                inputs = profile["input"]
                inputs["bindings"] = [b for b in inputs["bindings"] if b["action"] != "move_y"]
                handoff.append(dict(kind="input", port="move_y", owner=owner, disabled_on=reader))
    return dict(data, items=items), handoff


def proposal(data, request):
    key = request.get("policy")
    refs = request.get("members")
    if (set(request) != {"members", "policy"} or not isinstance(key, str)
            or key not in data.get("pairs", {}) or not isinstance(refs, list)
            or len(refs) != 2 or not all(isinstance(r, str) for r in refs)):
        raise ValueError("invalid pairing request")
    rule = data["pairs"][key]
    names = [rule["root"], rule["other"]]
    actual = explicit(data, refs)
    if [actual["items"][n]["ref"] for n in names] != refs:
        raise ValueError("policy does not match selected versions")
    original = assemble(actual, names)
    draft = original
    handoff = []
    if original["conflicts"] and not original["gaps"]:
        if rule["mode"] == "stage":
            draft = assemble(actual, names, {names[1]: rule["control"]})
        elif rule["mode"] == "owner":
            projected, handoff = delegate(actual, original, rule["control"])
            draft = assemble(projected, names)
            draft["host_before_step"] = dict(
                driver=rule["control"], consumers=sorted({h["disabled_on"] for h in handoff}),
                guard=rule["guard"], on_missing="block")
    draft.update(policy=key, request=request, guard=rule["guard"], route=rule["route"],
                 mode=rule["mode"], handoff=handoff, conditions=conditions(data, refs),
                 original_conflicts=original["conflicts"], host_confirmation_required=True)
    return draft


def rank(out, text, priority):
    intro = re.sub(r"\s+", " ", text[:1600].replace("*", "").casefold())[:1100]
    out["priority_evidence"] = {}
    for field, rules in priority.items():
        hits = {}
        for name in out[field]:
            for term in rules.get(name, []):
                match = find(intro, term)
                if match and match["term"] == "chases" and not (
                        {"horror", "stealth"} & set(out["guides"])):
                    continue
                if match and (name not in hits or match["offset"] < hits[name]["offset"]):
                    hits[name] = match
        out["priority_evidence"][field] = hits
        out[field].sort(key=lambda n: hits[n]["offset"] if n in hits else len(intro))
    order = [out["references"].get(k) for k in out["loops"]]
    out["suggestions"].sort(key=lambda s: order.index(s["root"]) if s["root"] in order else 3)


def infer(data, text):
    out = previous(data, text)
    if "pairs" not in data:
        return out
    if not out["ambiguous"]:
        rank(out, text, data["priority"])
    out["pairings"] = []
    if out["gaps"]:
        return out
    for root in out["loops"]:
        for other in out["related"]:
            name = root + "+" + other
            if name not in data["pairs"] or other not in out["evidence"]:
                continue
            refs = [out["references"][n] for n in (root, other)]
            out["pairings"].append(proposal(data, dict(members=refs, policy=name)))
    return out
