"""Module package checks, ADR-0033 and ADR-0035."""
from ..contracts import require
from ..paths import checked, directory

SCORE = "ui.score_display@0.1.0"
SCENE = "modules/score_display/score_display.tscn"
CHECK = "example/check_score_display.gd"
HOST = "example/score_host.tscn"


def validate(entry):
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
