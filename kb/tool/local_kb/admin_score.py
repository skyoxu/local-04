"""Exercise the isolated Windows score host and capture its own viewport, ADR-0033/35."""
from importlib import import_module

from .admin_snapshot import validate_root
from .admin_template import check_source, load_template, run_directory
from .admin_verify import append_record, extract_template, isolate, preflight, run_engine
from .contracts import ROOT, digest, require
from .kinds.module import CHECK, HOST, SCENE, SCORE
from .paths import checked, directory, reject_link


def copy_package(root, row, project, prefix=""):
    base = directory(row) + "/"
    for path, expected in row["files"].items():
        name = path.removeprefix(base)
        if not name.startswith(prefix):
            continue
        data = checked(root, path).read_bytes()
        require(digest(data) == expected, f"{path}: content changed")
        check_source(name, data)
        target = project / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as out:
            out.write(data)


def execute(engine, project, log, *args):
    output = run_engine(engine, project, log, "--audio-driver", "Dummy", *args, hidden=True)
    require("ERROR:" not in output and "leaked" not in output, f"Godot errors in {log.name}")
    return output


def independent_import(root, row, engine, run, scene=SCENE):
    project = run / "standalone"
    project.mkdir()
    config = 'config_version=5\n[application]\nconfig/name="Local Game"\n'
    (project / "project.godot").write_text(config, encoding="utf-8", newline="\n")
    isolate(project, run.name + "-standalone")
    copy_package(root, row, project, "modules/")
    execute(engine, project, run / "module-import.log", "--headless", "--import")
    execute(engine, project, run / "module.log", "--headless", "--quit-after", "3", "res://" + scene)


def run_host(engine, run, project, capture):
    mode = "visual-capture" if capture else "headless"
    args = ["--position", "-10000,-10000", "--rendering-method", "gl_compatibility"] if capture else ["--headless"]
    args += ["--script", "res://" + CHECK]
    if capture:
        args += ["--", "capture"]
    log = run / (mode + ".log")
    output = execute(engine, project, log, *args)
    require("[score] passed: repeat=7 isolation=7 HUD=7->9 connections=1 released=true" in output,
            f"score checks failed in {log.name}")
    require(not capture or "[score] captured SCORE  7" in output, "missing capture marker")
    return log.relative_to(ROOT.parent / "logs").as_posix()


def save_capture(root, row, record, data, filename):
    plugin = import_module(".kinds.visual-ref", __package__)
    require(plugin.png_dimensions(data) == (800, 450), "unexpected template viewport")
    parent = checked(root, directory(row).replace("entries/", "verifications/", 1))
    reject_link(parent)
    attachment = parent / filename
    with attachment.open("xb") as out:
        try:
            out.write(data)
            out.flush()
        except OSError:
            out.close()
            attachment.unlink(missing_ok=True)
            raise
    try:
        record["attachments"] = [dict(path=filename, sha256=digest(data))]
        return append_record(root, row, record)
    except (ValueError, OSError):
        attachment.unlink(missing_ok=True)
        raise


def verify_score(root, option):
    template, data = load_template(root)
    catalog, _ = validate_root(root)
    row = next((r for r in catalog["entries"] if r["ref"] == SCORE), None)
    require(row and row["kind"] == "module" and row["archive_state"] == "present",
            "score display not available")
    run = run_directory("verify")
    engine, version, _ = preflight(option, run)
    independent_import(root, row, engine, run)
    project = run / "project"
    extract_template(data, project)
    userdata = isolate(project, run.name)
    copy_package(root, row, project)
    execute(engine, project, run / "import.log", "--headless", "--import")
    log = run_host(engine, run, project, False)
    details = dict(scene=HOST, template=template["ref"], distribution_sha256=digest(data),
                   entry_sha256=row["entry_sha256"], mount="GameMount",
                   checks=["UAC-06", "UAC-09", "UAC-16"], template_counts=[1, 1, 2],
                   independent_import=True, repeated=7, transition=[7, 9], connections=1,
                   isolated=True, released=True)
    record = dict(schema="local-kb.verification.v1", engine_version=version, os="Windows",
                  run_mode="headless", evidence_level="repo-verified", result="pass",
                  raw_log=log, details=details, attachments=[])
    headless = append_record(root, row, record)
    log = run_host(engine, run, project, True)
    record.update(run_mode="visual-capture", raw_log=log)
    details.update(state="SCORE  7", input=7, viewport=[800, 450], renderer="gl_compatibility")
    png = checked(userdata, "score-7.png").read_bytes()
    capture = save_capture(root, row, record, png, run.name + "-score-7.png")
    return dict(status="ok", ref=SCORE, headless=headless, capture=capture, raw_log=log)
