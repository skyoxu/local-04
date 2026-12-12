"""Pinned score composition and minimal host boundaries, ADR-0033/34/35."""
from ..contracts import require
from ..paths import checked, directory
from .module import SCORE

RECIPE = "recipe.timer_score_display@0.1.0"
CHECK = "recipe/check_recipe.gd"
ORDER = ["mount_label", "connect_score_changed(int)", "show_initial_value", "start_timer"]
STARTER = "ca08a623c18bb9808a00df1a1d80475db40173ca8cc70c89a322909cfb20398c"


def validate(entry):
    if entry.get("fixture") or entry["id"] + "@" + entry["version"] != RECIPE:
        return
    require(entry["dependencies"] == [SCORE], "recipe must pin the score display")
    require(entry["provenance"]["revision"] == STARTER, "recipe starter digest mismatch")
    info = entry["details"]
    require(info.get("order") == ORDER, "recipe wiring order mismatch")
    if entry["archive_state"] == "present":
        paths = {"body_path": "body.md", "check_path": CHECK, "timer_path": "recipe/timer.tscn",
                 "pickup_path": "recipe/pickup.tscn"}
        require(all(info.get(key) == path for key, path in paths.items()), "recipe layout mismatch")
        expected = set(paths.values()) | {"recipe/host.gd"}
        require(expected == {f["path"] for f in entry["files"]}, "recipe files mismatch")


def validate_archive(root, entry):
    from ..admin_template import check_source

    for item in entry["files"]:
        name = item["path"]
        content = checked(root, directory(entry) + "/" + name).read_bytes()
        check_source(name, content)
        if name == "body.md":
            require(content.decode("utf-8").strip(), "empty recipe body")
