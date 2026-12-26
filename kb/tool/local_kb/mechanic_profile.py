"""Versioned candidate profile invariants, ADR-0033 and ADR-0048."""
from .contracts import ROOT, parse, require, validate
from .mechanic_revision import check_binding
from .kinds.mechanics import DIMENSIONS

NA = "not_applicable"


def unique(items, name):
    require(len(set(items)) == len(items), f"duplicate {name}")
    return set(items)


def numeric(value, label, *, zero=False, unknown=False):
    if unknown and value == "unknown":
        return
    require(type(value) in (int, float) and (value >= 0 if zero else value > 0),
            f"invalid {label}")


def check_motion(space, motion, *, depth=False):
    grid = space["topology"] == "grid"
    three = space["dimension"] == "3D"
    require((space["unit"] == "m") == three, "world unit mismatch")
    if three:
        require(space["perspective"] in {"third_person", "first_person", "top_down", "side"}, "view mismatch")
    else:
        require(space["perspective"] not in ("first_person", "third_person"), "view mismatch")
    require((space["perspective"] in {"board", "interface"}) ==
            (space["topology"] in ("slots", "graph")), "topology mismatch")
    if grid:
        numeric(space["cell_size"], "cell_size", unknown=True)
        numeric(motion["grid_step"], "grid_step", unknown=True)
        require(motion["grid_step"] == "unknown" or type(motion["grid_step"]) is int,
                "grid_step must be integral")
    else:
        require(space["cell_size"] == motion["grid_step"] == NA, "unexpected grid parameters")
    if motion["backend"] == "manual":
        require(motion["body"] == "none" and motion["ground"] == NA, "unexpected physics body")
        require(motion["collision"] == ("occupancy" if grid else "none"), "manual collision")
        require(motion["layer"] == motion["mask"] == 0, "manual collision bits")
        require(all(motion[k] == NA for k in ("gravity", "acceleration", "max_speed")),
                "manual parameters")
    else:
        suffix = space["dimension"]
        require(space["topology"] == "continuous" and motion["collision"] == "body",
                "physics requires continuous space")
        bodies = {"CharacterBody" + suffix}
        if depth and suffix == "2D":
            bodies.add("RigidBody2D")
        require(motion["body"] in bodies and
                motion["backend"] == "godot_" + suffix.lower(), "physics dimension mismatch")
        for key in ("mask", "layer"):
            require(0 < motion[key] <= 0xffffffff, "invalid collision bits")
        numeric(motion["gravity"], "gravity", zero=True, unknown=True)
        numeric(motion["acceleration"], "acceleration", unknown=True)
        numeric(motion["max_speed"], "max_speed", unknown=True)
        if motion["gravity"] not in (0, "unknown"):
            require(motion["ground"] != NA, "gravity requires ground policy")


def validate_profile(profile, *, revised=None, expanded=False, depth_schema=None):
    if depth_schema is not None:
        revised = expanded = True
    if revised is None:
        loop = profile.get("loop") if isinstance(profile, dict) else None
        revised = isinstance(loop, dict) and "respawn" in loop
    if revised:
        edition = "v3" if expanded else "v2"
        schema = ROOT / f"contracts/local-kb-mechanic-profile.{edition}.schema.json"
        validate(profile, depth_schema if depth_schema is not None else parse(schema.read_bytes()))
        check_binding(profile)
        if expanded:
            check_expanded(profile)
    else:
        validate(profile, "mechanic-profile")
    require(set(profile) == DIMENSIONS, "profile dimensions mismatch")
    check_motion(profile["space"], profile["motion_physics"], depth=depth_schema is not None)
    clock = profile["time"]
    if clock["fixed_hz"] != NA:
        numeric(clock["fixed_hz"], "fixed_hz", unknown=True)
    if profile["motion_physics"]["backend"] != "manual":
        require(clock["mode"] == "realtime" and clock["fixed_hz"] != NA, "physics clock")
    numeric(profile["camera"]["zoom"], "zoom")
    controls = profile["input"]["bindings"]
    for item in controls:
        require((item["kind"] == "axis") == (item["axis"] != NA), "axis mismatch")
        require(item["axis"] != "z" or profile["space"]["dimension"] == "3D", "unexpected z axis")
    host = profile["integration"]
    require(unique([b["action"] for b in controls], "input") ==
            unique(host["actions"], "action"), "unbound input action")
    for key in ("state", "slots", "events"):
        unique([s["name"] for s in host[key]], key)
    for event in host["events"]:
        unique([s["name"] for s in event["args"]], "event parameter")
    require(profile["resources_rules"]["resource"] in {s["name"] for s in host["state"]},
            "resource must name a state field")
    unique(host["order"], "mount step")
    require(host["order"][-1] == "enable_input", "input must be enabled last")
    unique(profile["loop"]["stages"], "phase")


def check_expanded(profile):
    """ADR-0051: distinguish coordinate systems, timing and collision semantics."""
    s, t = profile["space"], profile["time"]
    camera = profile["camera"]
    solver = profile["motion_physics"]["resolution"]
    if s["topology"] == "graph":
        require(s["perspective"] == "interface" and s["dimension"] == "2D", "graph view")
    if s["perspective"] == "isometric":
        require(s["topology"] == "grid" and s["dimension"] == "2D", "isometric grid")
    if s["perspective"] == "first_person":
        require(camera["mode"] == "follow" and camera["orientation"] == "facing", "first person")
    projection = ("perspective" if s["dimension"] == "3D" else
                  "canvas" if s["topology"] in {"slots", "graph"} else "orthographic")
    require(camera["projection"] == projection, "projection mismatch")
    modes = {"event": {"event", "queue"}, "turn": {"round", "initiative", "queue"},
             "realtime": {"fixed", "periodic", "audio"}}
    require(t["scheduler"] in modes[t["mode"]], "invalid scheduler")
    require((t["scheduler"] == "audio") == (t["presentation"] == "audio"), "audio clock")
    if t["scheduler"] == "fixed":
        numeric(t["fixed_hz"], "fixed frequency")
    allowed = {"none": {"none"}, "occupancy": {"path", "occupancy"},
               "body": {"body", "hitbox", "raycast", "sight"}}
    require(solver in allowed[profile["motion_physics"]["collision"]], "resolution mismatch")
    require(profile["input"]["context"] != "route" or s["topology"] == "graph", "invalid route")
