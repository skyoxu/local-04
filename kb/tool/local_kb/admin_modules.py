"""Run contract-backed standalone and host checks without publishing (ADR-0035/50)."""
from .admin_score import copy_package, execute
from .admin_snapshot import validate_root
from .admin_template import load_template, run_directory
from .admin_verify import extract_template, isolate, preflight
from .contracts import ROOT, canonical, digest, require


def stage(root, rows, ref, target, example=False):
    row = rows[ref]
    package = row["details"]["module_package"]
    for name in [ref, *package["closure_refs"]]:
        copy_package(root, rows[name], target, "modules/")
    if example:
        copy_package(root, row, target, "example/")


def verify_module(root, ref, option):
    template, data = load_template(root)
    catalog, _ = validate_root(root)
    rows = {r["ref"]: r for r in catalog["entries"]}
    row = rows.get(ref)
    require(row and row["kind"] == "module" and not row["fixture"] and
            row["archive_state"] == "present", "module unavailable")
    details = row["details"]
    require(details.get("template") == template["ref"], "unsupported test template")
    contract = details["module_contract"]
    run = run_directory("verify")
    engine, version, _ = preflight(option, run)
    standalone = run / "standalone"
    standalone.mkdir()
    config = 'config_version=5\n[application]\nconfig/name="Local Game"\n'
    (standalone / "project.godot").write_text(config, encoding="utf-8", newline="\n")
    isolate(standalone, run.name + "-standalone")
    stage(root, rows, ref, standalone)
    execute(engine, standalone, run / "module-import.log", "--headless", "--import")
    execute(engine, standalone, run / "module.log", "--headless", "--quit-after", "3",
            "res://" + details["scene_path"])
    project = run / "project"
    extract_template(data, project)
    isolate(project, run.name)
    stage(root, rows, ref, project, example=True)
    execute(engine, project, run / "import.log", "--headless", "--import")
    output = execute(engine, project, run / "host.log", "--headless", "--script",
                     "res://" + details["check_path"])
    marker = contract["verification"]["pass_marker"]
    require(marker in output.splitlines(), "host checks did not complete")
    record = dict(status="ok", ref=ref, entry_sha256=row["entry_sha256"], engine=version,
                  template=template["ref"], template_sha256=digest(data),
                  projection_sha256=digest(canonical(details)), pass_marker=marker,
                  dependencies=details["module_package"]["closure_refs"],
                  logs=run.relative_to(ROOT.parent).as_posix())
    (run / "module-result.json").write_bytes(canonical(record))
    return record
