"""Candidate revision invariants for typed recovery and published prose, ADR-0049."""
from .contracts import require
from .paths import checked, directory

ORDER = ["mount_resources", "restore_state", "bind_events", "setup_camera", "enable_input"]
PROGRESS = {"platform_jump": {"checkpoint"}, "third_person": {"checkpoints"},
            "circuit_drive": {"laps", "next_gate"}}


def render_rules(profile):
    rules = profile["resources_rules"]
    return (f"- **\u7ed3\u7b97**\u3000{rules['consume_when']}\u3002\n"
            f"- **\u62d2\u7edd**\u3000\u62d2\u7edd\u65f6{rules['on_reject']}\u3002\n"
            f"- **\u5c40\u90e8\u91cd\u7f6e**\u3000{rules['reset']['effect']}\u3002\n"
            f"- **\u4e0d\u53d8\u91cf**\u3000{rules['limit']}\u3002")


def render_loop(profile):
    loop = profile["loop"]
    respawn = loop["respawn"]["effect"]
    recovery = "\u4e0d\u9002\u7528\u91cd\u751f" if respawn == "not_applicable" else "\u91cd\u751f\u65f6" + respawn
    return (f"- **\u8fdb\u5165**\u3000{loop['entry']}\u3002\n"
            f"- **\u51b3\u7b56**\u3000{loop['decision']}\u3002\n"
            f"- **\u63a8\u8fdb**\u3000{loop['advance']}\u3002\n"
            f"- **\u62d2\u7edd**\u3000{loop['reject']}\u3002\n"
            f"- **\u5b8c\u6210**\u3000{loop['complete']}\u3002\n"
            f"- **\u91cd\u5f00**\u3000{loop['restart']['effect']}\u3002\n"
            f"- **\u91cd\u751f**\u3000{recovery}\u3002")


def check_text(folder, row):
    details = row["details"]
    profile = details["profile"]
    body = checked(folder, directory(row) + "/body.md").read_text(encoding="utf-8")
    for key, heading, expected in (
        ("resources_rules", "\u8d44\u6e90\u4e0e\u89c4\u5219\u8fb9\u754c", render_rules(profile)),
        ("loop", "\u5faa\u73af\u4e0e\u8f6c\u573a", render_loop(profile)),
    ):
        marker = "## " + heading + "\n"
        require(body.count(marker) == 1 and details["dimensions"][key] == expected and
                body.split(marker)[1].split("\n## ")[0].strip() == expected,
                f"{row['ref']}: inconsistent {key} prose")


def check_recovery(profile, fields):
    loop = profile["loop"]
    restart, respawn = loop["restart"], loop["respawn"]
    reset = profile["resources_rules"]["reset"]
    for step in (restart, respawn, reset):
        names = step["restore"] + step["preserve"]
        require(len(names) == len(fields) and set(names) == fields, "invalid state partition")
        require(bool(step["restore"]) == (step["effect"] != "not_applicable"),
                "inconsistent recovery applicability")
    require(not restart["preserve"] and reset["restore"], "incomplete restart or reset")
    keep = PROGRESS.get(profile["integration"]["owner"])
    if keep:
        require(set(respawn["preserve"]) == keep and "position" in respawn["restore"]
                and "velocity" in respawn["restore"], "lost checkpoint progress")
        require(keep <= set(reset["preserve"]), "local reset loses progress")
    else:
        require(not respawn["restore"], "unexpected respawn")


def check_binding(profile):
    host = profile["integration"]
    require(host["order"] == ORDER, "incomplete or out-of-order setup")
    require(profile["input"]["owner"] == host["owner"], "unbound input owner")
    dim = profile["space"]["dimension"]
    expected = "Vector3" if dim == "3D" else "Vector2"
    state = {s["name"]: s["type"] for s in host["state"]}
    if profile["motion_physics"]["backend"] != "manual":
        require({"position", "velocity"} <= state.keys(), "missing physics state")
    args = [a for e in host["events"] for a in e["args"]]
    for field in host["state"] + args:
        name, kind = field["name"], field["type"]
        if name in {"position", "velocity", "direction", "aim"}:
            require(kind == expected, "world vector dimension mismatch")
        if name in {"cell", "preview"}:
            require(kind == "Vector2i" and profile["space"]["topology"] == "grid",
                    "invalid grid coordinate")
        if name in state:
            require(kind == state[name], "state and event type mismatch")
    check_recovery(profile, set(state))


def check_defaults(row, profile):
    details = row["details"]
    defaults = details["defaults"]
    require(defaults.get("camera", profile["camera"]["mode"]) == profile["camera"]["mode"],
            "camera default mismatch")
    require(defaults.get("zoom", profile["camera"]["zoom"]) == profile["camera"]["zoom"],
            "zoom default mismatch")
    owner = profile["input"]["owner"]
    require(defaults["input_owner"] in (details["scope"], owner), "input default mismatch")
    if row["kind"] == "light-preset":
        deps = row["dependencies"]
        require(len(deps) == 1 and deps[0].split("@")[0] == "skeleton." + owner,
                "incompatible preset owner")


def check_preset(row, entries, profiles):
    ref = row["dependencies"][0]
    require(ref in entries and entries[ref]["kind"] == "mechanic-skeleton" and
            entries[ref]["details"]["scope"] == row["details"]["scope"],
            "incompatible preset scope")
    for axis in ("space", "time", "input", "motion_physics", "integration", "loop", "resources_rules"):
        require(profiles[ref][axis] == profiles[row["ref"]][axis],
                f"unexpected non-camera override: {axis}")
