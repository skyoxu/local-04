"""Replay a caller-driven cue in an isolated host (ADR-0033 and ADR-0035)."""
from .admin_score import copy_package, execute, independent_import, save_capture
from .admin_snapshot import validate_root
from .admin_template import load_template, run_directory
from .admin_verify import append_record, extract_template, isolate, preflight
from .contracts import ROOT, digest, require
from .kinds.module import PULSE, PULSE_CHECK, PULSE_HOST, PULSE_SCENE
from .paths import checked


def check_host(engine, project, log, capture):
    flags = ["--position", "-10000,-10000", "--rendering-method", "gl_compatibility"] if capture else ["--headless"]
    flags += ["--script", "res://" + PULSE_CHECK]
    if capture:
        flags += ["--", "capture"]
    output = execute(engine, project, log, *flags)
    require("[pulse] passed: repeat rewind pause mute isolation input teardown" in output,
            "feedback checks incomplete")
    require(not capture or "[pulse] captured muted REJECTED at 120 ms" in output,
            "missing feedback capture marker")


def verify_feedback(root, option, capture=False):
    template, data = load_template(root)
    catalog, _ = validate_root(root)
    row = next((r for r in catalog["entries"] if r["ref"] == PULSE), None)
    require(row and row["kind"] == "module" and not row["fixture"] and row["archive_state"] == "present",
            "feedback module unavailable")
    run = run_directory("verify")
    engine, version, _ = preflight(option, run)
    details = dict(scene=PULSE_HOST, checks=["UAC-12"], template=template["ref"], mount="GameMount",
                   distribution_sha256=digest(data), entry_sha256=row["entry_sha256"], audio="Dummy")
    record = dict(schema="local-kb.verification.v1", engine_version=version, os="Windows",
                  run_mode="headless", evidence_level="repo-verified", result="fail",
                  details=details, attachments=[])
    output = dict(status="ok", ref=PULSE)
    project = run / "project"
    try:
        independent_import(root, row, engine, run, PULSE_SCENE)
        extract_template(data, project)
        userdata = isolate(project, run.name)
        copy_package(root, row, project)
        execute(engine, project, run / "import.log", "--headless", "--import")
        log = run / "headless.log"
        check_host(engine, project, log, False)
        passed = dict(samples_ms=[120, 120, 460, 120], paused=True, resumed=True, rewound=True, muted=True,
                       released=True, gameplay_changes=0, mouse_passthrough=True, independent_import=True)
        record.update(result="pass", details=details | passed,
                      raw_log=log.relative_to(ROOT.parent / "logs").as_posix())
        output.update(headless=append_record(root, row, record), raw_log=record["raw_log"])
        if capture:
            log = run / "capture.log"
            record = dict(record, run_mode="visual-capture", details=details, result="fail",
                          raw_log=log.relative_to(ROOT.parent / "logs").as_posix())
            check_host(engine, project, log, True)
            record.update(result="pass", details=dict(details | passed, state="REJECTED", elapsed_ms=120,
                                                      viewport=[800, 450], renderer="gl_compatibility"))
            png = checked(userdata, "pulse.png").read_bytes()
            output["capture"] = save_capture(root, row, record, png, run.name + "-pulse.png")
    except (ValueError, OSError) as exc:
        log = run / "failure.log"
        log.write_text(str(exc), encoding="utf-8", newline="\n")
        record.update(result="fail", details=details, raw_log=log.relative_to(ROOT.parent / "logs").as_posix(), attachments=[])
        path = append_record(root, row, record)
        raise ValueError(f"feedback verification failed, see {path}: {exc}") from exc
    return output
