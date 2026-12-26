"""Validated offline overlay and capability joins, ADR-0052."""
from .admin_sources import inventory
from .candidate_pack import SK, GUIDE
from .composition import validate_plan
from .contracts import ROOT, parse, require
from .expanded_candidates import (PIN as BASE, candidate, check_capabilities, check_links,
                                  load_expanded, verified)
from .mechanic_profile import validate_profile
from .paths import checked

VERSION = "4.0.0"
PIN = "b8c3f9f813259bb812776d710a2f2770c8da07eb791a5bf6354b557835ab874c"
SCHEMA = "contracts/local-kb-mechanic-profile.v4.schema.json"
FILTERS = {"regions": ("space", "regions"), "coordinates": ("space", "coordinates"),
           "timer": ("time", "timers"), "scale": ("time", "scale"),
           "gesture": ("input", "gestures"), "response": ("motion_physics", "responses"),
           "effect": ("camera", "effects"), "serialize": ("integration", "serialize"),
           "subcycle": ("loop", "subcycle"), "interrupt": ("loop", "interrupt"),
           "stack": ("resources_rules", "stack"), "exclusive": ("resources_rules", "exclusive")}


def check_depth(p, schema):
    validate_profile(p, depth_schema=schema)
    space, time, controls = p["space"], p["time"], p["input"]
    motion, host = p["motion_physics"], p["integration"]
    for items in (time["clocks"], time["timers"], controls["gestures"], motion["responses"],
                  p["camera"]["effects"], host["serialize"]):
        require(len(items) == len(set(items)) and ("none" not in items or len(items) == 1),
                "ambiguous policy")
    grid = space["topology"] == "grid"
    coord = "local_to_world" if grid else "world" if space["topology"] == "continuous" else "local"
    require(space["coordinates"] == coord, "coordinate mismatch")
    require(space["regions"] != "layered" or grid, "invalid layered topology")
    primary = {"realtime": "simulation", "event": "event", "turn": "turn"}[time["mode"]]
    audio = time["scheduler"] == "audio"
    require(time["clocks"] == [primary, "audio" if audio else "presentation"], "clock mismatch")
    require(time["scale"] == "locked" or (primary == "simulation" and not audio), "invalid scale")
    require(0 <= controls["buffer_ms"] <= 1000 and
            (controls["buffer_ms"] > 0) == ("buffered" in controls["gestures"]), "input buffer")
    if set(controls["gestures"]) & {"chord", "sequence"}:
        require(len(controls["bindings"]) >= 2, "insufficient controls")
    responses = set(motion["responses"])
    require((motion["body"] == "RigidBody2D") == ("rigid" in responses), "rigid body mismatch")
    require(("bounce" not in responses or "rigid" in responses) and
            (motion["backend"] == "manual") == (responses == {"none"}), "response mismatch")
    if "vehicle" in responses:
        require(controls["context"] == "drive" and "brake" in host["actions"], "vehicle controls")
    if "projectile" in responses:
        require(motion["resolution"] == "body" and "fire" in host["actions"], "projectile contact")
    if "target_lock" in p["camera"]["effects"]:
        require(p["camera"]["mode"] == "follow", "target lock requires following")
    require(set(host["serialize"]) == set(p["resources_rules"]["reset"]["preserve"]),
            "serialization must preserve committed state only")
    require(host["teardown"] == ["disable_input", "unbind_events", "release_resources"],
            "unsafe teardown")
    rules = p["resources_rules"]
    require((rules["exclusive"] == "cell") == grid, "invalid cell owner")
    require(rules["priority"] == ["validate", "reserve", "resolve", "commit", "notify"],
            "invalid settlement order")
    require(p["loop"]["interrupt"] != "rollback" or primary == "event", "invalid rollback clock")


def read_parts(root):
    folder = checked(root, "mechanics/v4")
    m = parse(verified(folder, "manifest.json", PIN))
    require(m["version"] == VERSION and m["base_sha256"] == BASE
            and m["h2_eligible"] is False, "invalid v4 baseline")
    require(inventory(folder) == set(m["files"]) | {"manifest.json"}, "unexpected inventory")
    schema = parse(verified(ROOT, SCHEMA, m["profile_schema_sha256"]))
    data = {name[:-5]: parse(verified(folder, name, sha)) for name, sha in m["files"].items()}
    return schema, data


def add_profiles(data, rows, profiles, schema):
    for ref, item in data["skeletons"].items():
        p = item["profile"]
        host = p["integration"]
        require(ref not in rows and ref == "skeleton." + host["owner"] + "@0.4.0"
                and item["role"] in ("loop", "support"), "bad skeleton")
        require(item["dependencies"] == [s["name"] for s in host["slots"] if s["required"]],
                "missing host slot")
        profiles[ref] = p
        rows[ref] = candidate(ref, item, p, [])
    require(profiles.keys() == data["extensions"].keys(), "missing depth")
    for ref, profile in profiles.items():
        additions = data["extensions"][ref]
        require(profile.keys() == additions.keys(), "missing axis")
        for axis, overlay in additions.items():
            require(not overlay.keys() & profile[axis].keys(), "base field overwritten")
            profile[axis].update(overlay)
        check_depth(profile, schema)


def load_depth(root):
    schema, data = read_parts(root)
    header, rows, profiles, links, graph = load_expanded(root)
    add_profiles(data, rows, profiles, schema)
    skeletons = {ref for ref, row in rows.items() if row["kind"] == SK}
    guides = {ref: row for ref, row in rows.items() if row["kind"] == GUIDE}
    pairs = check_links(guides, data["skeletons"], data["associations"])
    require({sk for _, sk in pairs} == data["skeletons"].keys(), "guide gap")
    links.extend(data["associations"])
    for key in ("definitions", "capabilities"):
        extra = data["connections"][key]
        require(not graph[key].keys() & extra.keys(), "overlapping graph")
        graph[key].update(extra)
    check_capabilities(root, header, graph, skeletons)
    plans = data["combinations"]
    for ref, plan in plans.items():
        validate_plan(ref, plan, rows, profiles)
    header.update(schema="local04.mechanics.candidates.v4", version=VERSION,
                  manifest_sha256=PIN, base_sha256=BASE, combinations=len(plans))
    return header, rows, profiles, links, graph, plans
