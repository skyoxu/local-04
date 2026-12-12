"""Isolated Windows template smoke and append-only evidence, ADR-0033/35."""
from datetime import datetime, timezone
import os
from pathlib import Path
import platform
import subprocess

from .admin_template import VERSION, archive_files, load_template, run_directory
from .contracts import ROOT, canonical, digest, require, validate
from .paths import directory, reject_link, safe_relative

ENGINE = "4.5.1.stable.mono"


def append_record(root, row, record):
    validate(record, "verification")
    if record.get("raw_log"):
        safe_relative(record["raw_log"])
    parent = root
    reject_link(parent)
    for part in directory(row).replace("entries/", "verifications/", 1).split("/"):
        parent /= part
        parent.mkdir(exist_ok=True)
        reject_link(parent)
    day = datetime.now(timezone.utc).strftime("%Y%m%d")
    prefix = f"VR-{day}-"
    numbers = [int(path.stem[len(prefix):]) for path in parent.glob(prefix + "*.json")
               if path.stem[len(prefix):].isdigit()]
    number = max(numbers, default=0) + 1
    while True:
        path = parent / f"{prefix}{number:02}.json"
        name = path.relative_to(root).as_posix()
        safe_relative(name)
        try:
            out = path.open("xb")
        except FileExistsError:
            number += 1
            continue
        try:
            with out:
                out.write(canonical(record))
        except OSError:
            path.unlink(missing_ok=True)
            raise
        return name


def run_engine(engine, cwd, log, *args, expected=0, hidden=False):
    startup = None
    if hidden and os.name == "nt":
        startup = subprocess.STARTUPINFO()
        startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startup.wShowWindow = subprocess.SW_HIDE
    try:
        result = subprocess.run([engine, *args], cwd=cwd, timeout=90, startupinfo=startup,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except subprocess.TimeoutExpired as exc:
        log.write_bytes(exc.stdout or b"")
        raise ValueError(f"{log.name}: Godot timed out") from exc
    log.write_bytes(result.stdout)
    require(result.returncode == expected, f"{log.name}: Godot returned {result.returncode}")
    return result.stdout.decode("utf-8", errors="replace")


def preflight(option, run):
    path = option or os.environ.get("GODOT_BIN")
    require(path, "set GODOT_BIN or pass --godot-bin")
    engine = Path(path).resolve(strict=True)
    version = run_engine(engine, run, run / "version.log", "--version").strip()
    require(platform.system() == "Windows" and version.startswith(ENGINE + "."),
            f"Windows {ENGINE} required, got {platform.system()} {version}")
    templates = Path(os.environ["APPDATA"]) / "Godot/export_templates" / ENGINE
    installed = all((templates / f"windows_{mode}_x86_64.exe").is_file()
                    for mode in ("debug", "release"))
    return engine, version, ENGINE if installed else None


def isolate(project, identity):
    userdata = Path(os.environ["APPDATA"]) / identity
    require(not userdata.exists(), "user directory already exists")
    config = project / "project.godot"
    text = config.read_text(encoding="utf-8")
    require(text.count('config/name="Local Game"') == 1, "unexpected template name")
    custom = (f'config/name="{identity}"\nconfig/use_custom_user_dir=true\n'
              f'config/custom_user_dir_name="{identity}"')
    config.write_text(text.replace('config/name="Local Game"', custom),
                      encoding="utf-8", newline="\n")
    return userdata


def extract_template(data, project):
    files = archive_files(data, VERSION, keep_manifest=True)
    for name in files:
        require(len(str(project / name)) <= 180, f"insufficient Windows path budget: {name}")
    project.mkdir()
    for name, content in files.items():
        path = project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def smoke(engine, run, project, userdata):
    def headless(tag, *args, expected=0):
        return run_engine(engine, project, run / f"{tag}.log", "--headless", *args, expected=expected)

    headless("import", "--import")
    require("[bootstrap] ready" in headless("startup", "--quit-after", "3"), "startup failed")
    args = ("--script", "res://qa/smoke.gd")
    require("[smoke] passed" in headless("smoke", *args), "input smoke failed")
    raw = (userdata / "logs/godot.log").read_bytes()
    (run / "user.log").write_bytes(raw)
    lines = raw.decode("utf-8").splitlines()
    require("[bootstrap] ready" in lines and "[smoke] passed" in lines and
            [s for s in lines if s.startswith("[input]")] ==
            ["[input] project_confirm total=1", "[input] project_confirm total=2"],
            "expected startup and two input events in user log")
    script = project / "scripts/main.gd"
    source = script.read_text(encoding="utf-8")
    require(source.count("event.is_action_pressed") == 1, "unexpected input implementation")
    script.write_text(source.replace("event.is_action_pressed", "event.is_action_released"),
                      encoding="utf-8", newline="\n")
    require("Space press must update count, UI and signal immediately" in
            headless("negative", *args, expected=1), "release mutant did not fail at press")


def verify_template(root, option):
    row, data = load_template(root)
    run = run_directory("verify")
    engine, version, templates = preflight(option, run)
    details = dict(distribution_sha256=digest(data), export_templates=templates,
                   editor_variant="mono", check="UAC-14a")
    record = dict(schema="local-kb.verification.v1", engine_version=version, os=platform.system(),
                  run_mode="headless", evidence_level="repo-verified", attachments=[],
                  details=details, result="fail")
    try:
        project = run / "project"
        extract_template(data, project)
        smoke(engine, run, project, isolate(project, run.name))
        details.update(counts=[1, 1, 2], signals=[[1], [1], [1, 2]], release_mutant="failed-at-press")
        record["result"] = "pass"
    except (OSError, ValueError) as exc:
        (run / "failure.log").write_text(str(exc), encoding="utf-8", newline="\n")
    log = run / ("smoke.log" if record["result"] == "pass" else "failure.log")
    record["raw_log"] = log.relative_to(ROOT.parent / "logs").as_posix()
    path = append_record(root, row, record)
    require(record["result"] == "pass", f"template verification failed, see {path}")
    return dict(status="ok", ref=row["ref"], verification=path, raw_log=record["raw_log"])
