"""Isolated sibling and preset-only Windows export evidence (ADR-0033/35/36)."""
import os
from pathlib import Path
import platform
from tempfile import TemporaryDirectory

from .admin_template import VERSION, archive_files, load_template, run_directory
from .admin_verify import append_record, extract_template, isolate, preflight, run_engine
from .contracts import ROOT, digest, require

# Exercise the real main scene in each exported copy. Never patch registered files.
PROBE = '''
    _check_export.call_deferred()

func _check_export() -> void:
    var key := InputEventKey.new()
    key.physical_keycode = KEY_SPACE
    key.pressed = true
    get_viewport().push_input(key, true)
    var counts := [confirmation_count]
    key.pressed = false
    get_viewport().push_input(key, true)
    counts.append(confirmation_count)
    var click := InputEventMouseButton.new()
    click.button_index = MOUSE_BUTTON_LEFT
    click.pressed = true
    get_viewport().push_input(click, true)
    counts.append(confirmation_count)
    if counts == [1, 1, 2] and $Status.text == "Confirmations: 2":
        print("[export] ", ProjectSettings.get_setting("application/config/name"))
'''.replace("    ", "\t")

SAMPLE = {
    "project.godot": '''config_version=5
[application]
config/name="Local Game"
run/main_scene="res://original.tscn"
[input]
custom_event={"deadzone":0.25,"events":[Object(InputEventKey,"physical_keycode":65)]}
[rendering]
renderer/rendering_method="gl_compatibility"
''',
    "original.tscn": '''[gd_scene load_steps=2 format=3]
[ext_resource type="Script" path="res://original.gd" id="1"]
[node name="Original" type="Node"]
script = ExtResource("1")
[node name="UserEdit" type="Node" parent="."]
''',
    "original.gd": '''extends Node
func _ready() -> void:
    if name != &"Original" or get_child_count() != 1 or not has_node("UserEdit"):
        return
    if has_signal("confirmed") or "confirmation_count" in self:
        return
    if InputMap.has_action("project_confirm") or not InputMap.has_action("custom_event"):
        return
    var events := InputMap.action_get_events("custom_event")
    if events.size() == 1 and events[0].physical_keycode == KEY_A:
        if InputMap.action_get_deadzone("custom_event") == 0.25:
            print("[original] ", ProjectSettings.get_setting("application/config/name"))
''',
}
QUIT = ("--quit-after", "5")
PRESET = "Windows Desktop"


def original_hashes(project):
    return {name: digest((project / name).read_bytes()) for name in SAMPLE}


def check_output(text, identity, marker):
    require("ERROR:" not in text and
            [line for line in text.splitlines() if line.startswith(marker)] == [marker + identity],
            f"missing or conflicting smoke identity: {identity}")


def prepare(engine, run, project, data, identity):
    if project.name == "sample":
        project.mkdir()
        for name, source in SAMPLE.items():
            (project / name).write_text(source, encoding="utf-8", newline="\n")
        isolate(project, identity)
        before = original_hashes(project)
        text = run_engine(engine, project, run / "original.log", "--headless", *QUIT)
        check_output(text, identity, "[original] ")
        preset = archive_files(data, VERSION, keep_manifest=True)["export_presets.cfg"]
        (project / "export_presets.cfg").write_bytes(preset)
        require(before == original_hashes(project), "preset changed existing game")
        return "[original] ", before
    extract_template(data, project)
    isolate(project, identity)
    script = project / "scripts/main.gd"
    source = script.read_text(encoding="utf-8")
    anchor = 'print("[bootstrap] ready")'
    require(source.count(anchor) == 1, "unknown template startup")
    script.write_text(source.replace(anchor, anchor + PROBE), encoding="utf-8", newline="\n")
    return "[export] ", {}


def build(engine, run, name, data):
    project = run / name
    identity = f"{run.name}-{name}"
    marker, before = prepare(engine, run, project, data, identity)
    out = project / "artifacts/windows/demo"
    out.mkdir(parents=True)
    (project / "artifacts/.gdignore").touch()

    def headless(tag, *args):
        return run_engine(engine, project, run / f"{name}-{tag}.log", "--headless", *args)

    headless("import", "--import")
    check_output(headless("smoke", *QUIT), identity, marker)
    errors = {}
    for tag, files in (("pack", ("package.pck",)), ("release", ("game.exe", "game.pck"))):
        try:
            headless(tag, f"--export-{tag}", PRESET, out / files[0])
        except (OSError, ValueError) as exc:
            for filename in files:
                errors[filename] = run / f"{name}-{tag}.log", exc
    details = dict(identity=identity, build="demo", check="UAC-14b")
    if before:
        require(before == original_hashes(project), "export changed existing game")
        details.update(check="UAC-15", original_sha256=before, unchanged=True)
    else:
        details.update(probe="automated input", counts=[1, 1, 2])
    return out, marker, details, errors


def launch(engine, version, run, out, marker, identity, filename, log):
    artifact = out / filename
    with TemporaryDirectory() as temporary:
        empty = Path(temporary).resolve()
        require(not empty.is_relative_to(ROOT.parent) and not any(empty.iterdir()),
                "launch requires an empty working directory outside the repository")
        if filename.endswith(".pck"):
            text = run_engine(engine, empty, log, "--headless", "--main-pack", artifact, *QUIT)
        else:
            run_engine(artifact, empty, run / f"{identity}-console.log",
                       "--headless", "--log-file", log, *QUIT)
            text = log.read_text(encoding="utf-8")
        require(text.startswith(f"Godot Engine v{version} "), "unexpected runtime version")
        check_output(text, identity, marker)


def verify_exports(root, option):
    row, data = load_template(root)
    run = run_directory("verify")
    engine, version, templates = preflight(option, run)
    require(templates, "install Windows debug and release x86_64 mono export templates")
    manifest = Path(os.environ["APPDATA"]) / "Godot/export_templates" / templates / "version.txt"
    if manifest.exists():
        require(manifest.read_text(encoding="utf-8").strip() == templates,
                "unexpected export template version")
    base = dict(schema="local-kb.verification.v1", engine_version=version, os=platform.system(),
                run_mode="export-launch", attachments=[])
    common = dict(distribution_sha256=digest(data), editor_variant="mono",
                  export_templates=templates, target="Windows x86_64")
    installed = dict(**base, evidence_level="locally-installed", result="pass", raw_log=None,
                     details=dict(**common, installed=["debug", "release"]))
    paths = [append_record(root, row, installed)]
    failures = []

    def record(log, details, error=None):
        if error:
            details.pop("counts", None)
            details.update(error=type(error).__name__ if isinstance(error, OSError) else str(error))
            if not log.is_file():
                log.write_text(str(error), encoding="utf-8", newline="\n")
        item = dict(**base, evidence_level="repo-verified", result="fail" if error else "pass",
                    details={**common, **details}, raw_log=log.relative_to(ROOT.parent / "logs").as_posix())
        paths.append(append_record(root, row, item))
        if error:
            failures.append(paths[-1])

    # Delay all launches until both siblings have exported under the same build name.
    try:
        projects = [build(engine, run, name, data) for name in ("A", "B", "sample")]
    except (OSError, ValueError) as exc:
        record(run / "build-failure.log", {"stage": "build"}, exc)
        raise ValueError(f"export preparation failed, see {paths[-1]}") from exc
    for out, marker, project, errors in projects:
        for filename in ("package.pck", "game.pck", "game.exe"):
            identity = project["identity"]
            log = run / f"{identity}-{filename}.log"
            details = dict(**project, artifact=filename, display="headless")
            if filename in errors:
                failed_log, error = errors[filename]
                record(failed_log, dict(**details, stage="export"), error)
                continue
            try:
                details.update(sha256=digest((out / filename).read_bytes()))
                launch(engine, version, run, out, marker, identity, filename, log)
            except (OSError, ValueError) as exc:
                record(log, details, exc)
            else:
                record(log, details)
    require(not failures, f"export verification failed, see {failures}")
    return dict(status="ok", ref=row["ref"], verifications=paths, run=run.name)
