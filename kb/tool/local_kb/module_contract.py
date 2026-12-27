"""Validate authoring inputs and build immutable catalog projections (ADR-0050)."""
from graphlib import CycleError, TopologicalSorter
from pathlib import PurePosixPath
import re

from .admin_boundary import STRINGS, source_code, source_suffix
from .contracts import ROOT, digest, parse, require, validate
from .paths import check_detail_paths, checked, directory, safe_relative

CALLBACK = re.compile(r"(?m)^\s*func\s+_(?:process|physics_process|input|unhandled_input|"
                      r"unhandled_key_input|shortcut_input)\s*\(|\bInput\s*\.")
ASSIGN = re.compile(r"(?m)^\s*(\$?[\w.]+)\s*(?:[+*/-]?=(?!=))")
SOURCE = (".gd", ".tscn", ".tres")
# Preserve the notices supplied with the frozen 0.1.0 assets, even after a
# rename. New artwork and scripts still require independent provenance review.
DEMO_NOTICE = "fa7c29376d85c548b5ba7abfbb664faf55d407ddda7b4766c33022cfc9f385b0"
KNOWN_LICENSES = {
    # ui.score_display and ui.result_pulse scripts and scenes, respectively.
    "ce7821d074154abaa7eeb65873f00becd417ab01fa840dedcfd18d64bf49c865": DEMO_NOTICE,
    "a5231cc8114ef47f5922ecd9c0bfcfaa2a86346f1414bdcd7ee37c3f267c00ad": DEMO_NOTICE,
    "f6226f77666c3e33082ded18d9cdb24c383b9e8b619b15445ffa5ec4cf8d7848": DEMO_NOTICE,
    "fdd225d4fc11653119b98a2bd585587408d293b7850815463780b91a29feeee7": DEMO_NOTICE,
    # Xolonium-Regular.ttf and its OFL notice.
    "d6453340972bfa0d42a660765021a915703e4536adc37888fe8eba3981e0ad3d":
        "0e18b49e25c5697ca3c7e216ed39d0684a0d3a58a10435f699965e872105ab43",
}


def validate_behavior(c):
    validate(c, "module-contract")
    check_detail_paths(c)
    methods = {m["name"]: m["parameters"] for m in c["methods"]}
    require(len(methods) == len(c["methods"]), "duplicate method")
    bindings = set()
    for wire in c["connections"]:
        require(methods.get(wire["method"]) == wire["parameters"], "signal signature mismatch")
        key = (wire["signal"], wire["method"])
        require(key not in bindings, "duplicate connection")
        bindings.add(key)
    fields = [w["field"] for w in c["writes"]]
    require(len(fields) == len(set(fields)), "duplicate writer")
    require(not any(name.startswith("host.") for name in fields), "host state is read-only")
    domains = {w["domain"] for w in c["writes"]} - {"cache"}
    require(domains == set(c["effects"]), "side effects disagree with writes")
    if c["profile"] == "visual":
        require(domains <= {"visual", "audio"}, "visual module cannot settle gameplay")
    clock = {"sample": "absolute", "step": "delta", "event": "none"}[c["trigger"]]
    require(c["clock"] == clock and c["clock_owner"] == ("none" if clock == "none" else "host"),
            "inconsistent clock ownership")
    if clock == "absolute":
        require(re.fullmatch(r"\w+:\s*float", methods.get(c["sampler"], "")) is not None,
                "absolute sampling requires a float time method")
    else:
        require(not c["sampler"], "unexpected sampler")


def verified_bytes(root, entry, name):
    path = directory(entry) + "/" + name
    data = checked(root, path).read_bytes()
    require(digest(data) == entry["source_digests"][path], f"module source changed: {name}")
    return data


def document(root, entry, name):
    return source_code(name, verified_bytes(root, entry, name).decode("utf-8"))


def resource_paths(text):
    for match in STRINGS.finditer(text):
        value = match["value"]
        if value.startswith("res://"):
            yield value.removeprefix("res://")


def resources(root, entry, contract):
    """Resolve literal Godot references transitively inside a self-contained modules/ tree."""
    inventory = {f["path"] for f in entry["files"]}
    details = entry["details"]
    for key in ("scene_path", "host_path", "check_path", "card_path"):
        require(details.get(key) in inventory, f"missing {key}")
    licenses = set(contract["license_paths"])
    require(licenses <= inventory and all(n.startswith("modules/") and n.endswith((".md", ".txt"))
                                         for n in licenses), "missing runtime license")
    digests = entry["source_digests"]
    license_digests = {digests[directory(entry) + "/" + name] for name in licenses}
    for asset in set(digests.values()).intersection(KNOWN_LICENSES):
        require(KNOWN_LICENSES[asset] in license_digests, "missing known resource license")
    for name in licenses:
        verified_bytes(root, entry, name)
    root_scene = details["scene_path"]
    pending = [root_scene]
    graph = {}
    while pending:
        path = pending.pop()
        if path in graph:
            continue
        safe_relative(path)
        require(path.startswith("modules/") and path in inventory, f"missing module resource: {path}")
        refs = set()
        suffix = source_suffix(path)
        if suffix in SOURCE:
            text = document(root, entry, path)
            refs.update(resource_paths(text))
            if suffix == ".gd":
                require(not CALLBACK.search(text), f"host owns loop and global input: {path}")
            if suffix in (".tres", ".tscn"):
                for line in text.splitlines():
                    if line.startswith("[ext_resource"):
                        require(any(resource_paths(line)), "expected literal res:// resource")
        else:
            verified_bytes(root, entry, path)
        graph[path] = sorted(refs)
        pending.extend(refs)
    # A shared resource can be visited twice without forming a cycle.
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as exc:
        raise ValueError("module resource cycle") from exc
    require(contract["script_path"] in graph[root_scene], "root script not linked")
    package = {n for n in inventory if n.startswith("modules/")}
    require(package == set(graph) | licenses | {details["card_path"]}, "unbound runtime file")
    require(all(n.startswith(("modules/", "example/")) for n in inventory), "foreign package file")
    return dict(graph=graph, copy_paths=sorted(package), example_paths=sorted(inventory - package),
                entry_refs=entry["dependencies"])


def verify_sources(root, entry, c):
    details = entry["details"]
    scene = document(root, entry, details["scene_path"])
    script = document(root, entry, c["script_path"])
    check = document(root, entry, details["check_path"])
    host_scene = document(root, entry, details["host_path"])
    scripts = [n for n in resource_paths(host_scene) if n.lower().endswith(".gd")]
    require(scripts and all(n.startswith("example/") and n in {f["path"] for f in entry["files"]}
                            for n in scripts), "missing host script")
    host = "\n".join(document(root, entry, n) for n in scripts)
    node = re.search(r'(?m)^\[node .*?\btype="([^"]+)"', scene)
    require(node and node[1] == c["root_type"] and
            re.search(r"(?m)^extends\s+" + re.escape(c["root_type"]) + r"\s*$", script),
            "scene root mismatch")
    for method in c["methods"]:
        signature = f'func {method["name"]}({method["parameters"]})'
        require(re.search(r"(?m)^" + re.escape(signature) + r"\s*(?:->\s*\w+\s*)?:", script),
                "method signature mismatch")
    for wire in c["connections"]:
        signal = wire["signal"]
        require(f'signal {signal}({wire["parameters"]})' in host and
                re.search(re.escape(signal) + r"\.connect\(\w+\." + re.escape(wire["method"]) + r"\)", host)
                and wire["disconnect"] in host, "host signal wiring mismatch")
    require("res://" + details["scene_path"] in host and ".instantiate()" in host and
            "add_child(" in host, "host does not instantiate module")
    require("res://" + details["host_path"] in check and c["verification"]["pass_marker"] in check
            and "queue_free()" in host + check, "incomplete host checks")
    if c["sampler"]:
        require("." + c["sampler"] + "(" in host, "host does not sample")
    if c["profile"] == "visual":
        fields = {w["field"] for w in c["writes"]}
        # Scratch resources created inside a method do not belong to the scene tree.
        scratch = set(re.findall(r"(?m)^\s+var (\w+)\s*:?=\s*AudioStreamWAV\.new\(\)", script))
        for target in ASSIGN.findall(script):
            if target.partition(".")[0] in scratch:
                continue
            name = target.removeprefix("$")
            require(name in fields or c["root_type"] + "." + name in fields,
                    f"undeclared visual write: {name}")


def project(root, row):
    """Keep the source entry and its historical digests intact."""
    if row["kind"] != "module" or row["fixture"] or row["archive_state"] != "present":
        return row
    base = directory(row) + "/"
    entry = dict(row, source_digests=row["files"],
                 files=[{"path": p.removeprefix(base)} for p in row["files"]])
    details = row["details"]
    c = details.get("module_contract")
    if c is None:
        bindings = parse((ROOT / "contracts/module-bindings.v1.json").read_bytes())
        c = bindings.get(row["entry_sha256"])
    require(c is not None, "missing module contract")
    validate_behavior(c)
    package = resources(root, entry, c)
    verify_sources(root, entry, c)
    facets = {key: c[key] for key in ("profile", "driver", "trigger", "clock", "clock_owner",
                                      "global_input", "reads", "effects", "root_type")}
    paths = package["copy_paths"]
    facets.update(method=[m["name"] for m in c["methods"]],
                  signal=[link["signal"] for link in c["connections"]] + c["outputs"],
                  writes=[w["field"] for w in c["writes"]],
                  presentation_only=c["profile"] == "visual",
                  dependency=sorted(set(paths + [PurePosixPath(n).name for n in paths] +
                                        package["entry_refs"])))
    for key, value in facets.items():
        require(row["facets"].get(key, value) == value, f"inconsistent module facet: {key}")
    return dict(row, facets={**row["facets"], **facets},
                details=dict(details, module_contract=c, module_package=package))


def reserve_paths(paths, files, directories):
    """Check Windows file and parent-directory collisions in either copy order."""
    for name in paths:
        key = name.casefold()
        require(key not in files and key not in directories, f"module copy conflict: {name}")
        for parent in PurePosixPath(name).parents:
            folder = parent.as_posix().casefold()
            require(folder not in files, f"module copy conflict: {parent}")
            directories.add(folder)
        files.add(key)


def close_packages(rows):
    """Project pinned dependencies once after cycle and missing-reference checks."""
    for row in rows.values():
        if row["kind"] != "module" or row["fixture"] or row["archive_state"] != "present":
            continue
        package = row["details"]["module_package"]
        pending = list(row["dependencies"])
        seen = set()
        files, directories = set(), set()
        reserve_paths(package["copy_paths"], files, directories)
        while pending:
            ref = pending.pop()
            if ref in seen:
                continue
            seen.add(ref)
            dep = rows[ref]
            require(dep["kind"] == "module" and dep["archive_state"] == "present" and
                    not dep["fixture"], f"unavailable module package: {ref}")
            reserve_paths(dep["details"]["module_package"]["copy_paths"], files, directories)
            pending.extend(dep["dependencies"])
        package["closure_refs"] = sorted(seen)
        row["facets"]["dependency"] = sorted(set(row["facets"]["dependency"]) | seen)
