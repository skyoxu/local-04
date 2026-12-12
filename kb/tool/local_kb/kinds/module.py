"""Module package checks, ADR-0033 and ADR-0035."""
from ..contracts import require
from ..paths import checked, directory

PULSE = "ui.result_pulse@0.1.0"
PULSE_SCENE = "modules/result_pulse/pulse.tscn"
PULSE_CHECK = "example/check_pulse.gd"
PULSE_HOST = "example/pulse_host.tscn"
SCORE = "ui.score_display@0.1.0"
SCENE = "modules/score_display/score_display.tscn"
CHECK = "example/check_score_display.gd"
HOST = "example/score_host.tscn"


def validate_pulse(entry):
    require(entry.get("visual_verification_required"), "pulse requires visual evidence")
    require(entry["provenance"]["revision"] == "14fcc0e133d7eca12596bc6cc92b381d1fa622b1"
            and entry["license"]["license"] == "MIT", "invalid pulse source")
    if entry["archive_state"] == "present":
        paths = {"card_path": "modules/result_pulse/CARD.md", "scene_path": PULSE_SCENE,
                 "host_path": PULSE_HOST, "check_path": PULSE_CHECK}
        require(all(entry["details"].get(k) == v for k, v in paths.items()), "pulse layout mismatch")
        expected = set(paths.values()) | {"example/pulse_host.gd", "modules/result_pulse/pulse.gd",
                                         "modules/result_pulse/LICENSE-demo.txt"}
        require(expected == {f["path"] for f in entry["files"]}, "pulse files or license mismatch")


def validate(entry):
    require(entry["facets"].get("primary_eligible", False) is False
            and entry["details"].get("role") != "primary", "module cannot be a primary skeleton")
    if not entry.get("fixture") and entry["id"] + "@" + entry["version"] == PULSE:
        return validate_pulse(entry)
    if entry.get("fixture") or entry["id"] + "@" + entry["version"] != SCORE:
        return
    require(entry.get("visual_verification_required"), "score requires visual evidence")
    require(entry["provenance"]["revision"] == "14fcc0e133d7eca12596bc6cc92b381d1fa622b1",
            "unpinned score source")
    if entry["archive_state"] == "present":
        paths = {"card_path": "modules/score_display/CARD.md", "scene_path": SCENE,
                 "host_path": HOST, "check_path": CHECK}
        require(all(entry["details"].get(k) == v for k, v in paths.items()), "score layout mismatch")
        expected = set(paths.values()) | {"example/score_host.gd", "modules/score_display/score_display.gd",
                                         "modules/score_display/fonts/Xolonium-Regular.ttf",
                                         "modules/score_display/fonts/LICENSE.txt",
                                         "modules/score_display/LICENSE-demo.txt"}
        require(expected == {f["path"] for f in entry["files"]}, "score files or licenses mismatch")


def validate_archive(root, entry):
    from ..admin_template import check_source

    for item in entry["files"]:
        name = item["path"]
        check_source(name, checked(root, directory(entry) + "/" + name).read_bytes())
