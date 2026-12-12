"""Run two recipe scenes in a private template project, ADR-0035."""
from .admin_score import copy_package, execute
from .admin_snapshot import validate_root
from .admin_template import load_template, run_directory
from .admin_verify import append_record, extract_template, isolate, preflight
from .contracts import ROOT, digest, require
from .kinds.module import SCORE
from .kinds.recipe import CHECK, RECIPE


def verify_recipe(root, option):
    template, data = load_template(root)
    catalog, _ = validate_root(root)
    rows = {r["ref"]: r for r in catalog["entries"]}
    for ref, kind in ((RECIPE, "recipe"), (SCORE, "module")):
        row = rows.get(ref)
        require(row and row["kind"] == kind and not row["fixture"] and row["archive_state"] == "present",
                f"recipe component unavailable: {ref}")
    run = run_directory("verify")
    engine, version, _ = preflight(option, run)
    details = dict(checks=["UAC-11"], template=template["ref"], distribution_sha256=digest(data),
                   entry_sha256=rows[RECIPE]["entry_sha256"], dependency=SCORE,
                   module_sha256=rows[SCORE]["entry_sha256"], hosts=["timer", "pickup"],
                   mount="GameMount")
    result = "fail"
    try:
        project = run / "project"
        extract_template(data, project)
        isolate(project, run.name)
        copy_package(root, rows[SCORE], project, "modules/")
        copy_package(root, rows[RECIPE], project, "recipe/")
        execute(engine, project, run / "import.log", "--headless", "--import")
        log = run / "recipe.log"
        output = execute(engine, project, log, "--headless", "--script", "res://" + CHECK)
        require("[recipe] passed: timer=1 pickup=1 replay=1 stopped=0 released=true" in output,
                "recipe host checks failed")
        details.update(reset=True, released=True, updates_per_event=1)
        result = "pass"
    except (ValueError, OSError) as exc:
        log = run / "failure.log"
        log.write_text(str(exc), encoding="utf-8", newline="\n")
    raw_log = log.relative_to(ROOT.parent / "logs").as_posix()
    record = dict(schema="local-kb.verification.v1", engine_version=version, os="Windows",
                  run_mode="headless", evidence_level="repo-verified", result=result,
                  raw_log=raw_log, details=details, attachments=[])
    path = append_record(root, rows[RECIPE], record)
    require(result == "pass", f"recipe verification failed, see {path}")
    return dict(status="ok", ref=RECIPE, raw_log=raw_log, headless=path)
