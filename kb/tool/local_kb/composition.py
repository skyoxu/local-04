"""Compose reviewed, fixed candidate examples without selecting H2. ADR-0052."""
from .candidate_pack import SK
from .contracts import require


def node_contract(ref, phase, p):
    host = p["integration"]
    owner = host["owner"]
    return dict(ref=ref, phase=phase, clock=p["time"]["scheduler"],
                state=[owner + "." + s["name"] for s in host["state"]],
                actions=host["actions"], slots=[owner + "." + s["name"] for s in host["slots"]
                                                if s["required"]])


def validate_plan(ref, plan, rows, profiles):
    require(ref == plan["id"] + "@0.1.0" and plan["title"].strip() and
            plan["condition"].strip() and plan["conflict_reason"].strip(), "invalid example")
    nodes = plan["members"]
    ids = [item["ref"] for item in nodes]
    forbidden = plan["excludes"]
    require(len(set(ids)) == len(ids) and len(ids) >= 2 and forbidden and
            not set(ids).intersection(forbidden), "conflicting membership")
    for name in ids + forbidden:
        require(name in profiles and rows[name]["kind"] == SK and
                rows[name]["lifecycle"] == "candidate", "unresolved candidate")
    root = ids[0]
    require(root == plan["root"] and rows[root]["details"].get("role", "loop") == "loop",
            "invalid loop role")
    require(plan["input_owner"] == plan["clock_owner"] == "host", "competing driver")
    require(plan["settlement"] == ids and plan["destroy"] == ids[::-1], "invalid ordering")
    claims, controls, ready, frequencies = set(), set(), set(), {}
    optional = set(plan["optional"])
    require(optional < set(ids) and root not in optional, "invalid optional list")
    for node in nodes:
        name, phase = node["ref"], node["phase"]
        profile = profiles[name]
        require(phase.strip() and node == node_contract(name, phase, profile), "incorrect bindings")
        require(not claims.intersection(node["state"]), "duplicate state writer")
        claims.update(node["state"])
        keys = {(phase, a) for a in node["actions"]}
        require(not controls.intersection(keys), "duplicate active input")
        controls.update(keys)
        if node["clock"] == "fixed":
            hz = profile["time"]["fixed_hz"]
            require(frequencies.setdefault(phase, hz) == hz, "conflicting fixed rates")
        if name != root:
            edge = plan["routes"].get(name)
            require(edge and edge["from"] in ready and edge["guard"].strip(), "dependency order")
            source = edge["from"]
            require(source not in optional, "optional dependency is not a leaf")
            require(edge["signal"] in profiles[source]["integration"]["events"], "invalid signal")
        ready.add(name)
    require(set(plan["routes"]) == set(ids[1:]), "incomplete routes")


def compose(plan, profiles, without=()):
    omitted = set(without)
    require(omitted <= set(plan["optional"]), "only optional members may be omitted")
    members = [m for m in plan["members"] if m["ref"] not in omitted]
    order = [m["ref"] for m in members]
    bindings = {m["ref"]: dict(setup=profiles[m["ref"]]["integration"]["order"],
                               teardown=profiles[m["ref"]]["integration"]["teardown"])
                for m in members}
    return dict(plan, members=members, initialize=order, destroy=order[::-1], settlement=order,
                lifecycle=bindings, optional=[r for r in plan["optional"] if r not in omitted],
                routes={k: v for k, v in plan["routes"].items() if k not in omitted})
