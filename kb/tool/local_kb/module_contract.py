"""Validate authoring inputs and build immutable catalog projections (ADR-0050)."""
from pathlib import PurePosixPath
import re

from .contracts import ROOT, parse, require, validate
from .paths import check_detail_paths, checked, directory, safe_relative

RESOURCE = re.compile(r"""["']res://([^"']+)["']""")
CALLBACK = re.compile(r"(?m)^\s*func\s+_(?:process|physics_process|input|unhandled_input|"
                      r"unhandled_key_input|shortcut_input)\s*\(|\bInput\s*\.")
ASSIGN = re.compile(r"(?m)^\s*(\$?[\w.]+)\s*(?:[+*/-]?=(?!=))")
SOURCE = (".gd", ".tscn", ".tres")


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


def document(root, entry, name):
    return checked(root, directory(entry) + "/" + name).read_text(encoding="utf-8")


def resources(root, entry, contract):
    """Resolve literal Godot references transitively inside a self-contained modules/ tree."""
    inventory = {f["path"] for f in entry["files"]}
    details = entry["details"]
    for key in ("scene_path", "host_path", "check_path", "card_path"):
        require(details.get(key) in inventory, f"missing {key}")
    licenses = set(contract["license_paths"])
    require(licenses <= inventory and all(n.startswith("modules/") and n.endswith((".md", ".txt"))
                                         for n in licenses), "missing runtime license")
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
        if path.endswith(SOURCE):
            text = document(root, entry, path)
            refs.update(RESOURCE.findall(text))
            if path.endswith(".gd"):
                require(not CALLBACK.search(text), f"host owns loop and global input: {path}")
            if path.endswith((".tres", ".tscn")):
                for line in text.splitlines():
                    if line.startswith("[ext_resource"):
                        require(RESOURCE.search(line), "expected literal res:// resource")
        graph[path] = sorted(refs)
        pending.extend(refs)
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
    scripts = [n for n in RESOURCE.findall(host_scene) if n.endswith(".gd")]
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
    entry = dict(row, files=[{"path": p.removeprefix(base)} for p in row["files"]])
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


def close_packages(rows):
    """Project pinned dependencies once after cycle and missing-reference checks."""
    for row in rows.values():
        if row["kind"] != "module" or row["fixture"] or row["archive_state"] != "present":
            continue
        package = row["details"]["module_package"]
        pending = list(row["dependencies"])
        seen = set()
        destinations = {name.casefold() for name in package["copy_paths"]}
        while pending:
            ref = pending.pop()
            if ref in seen:
                continue
            seen.add(ref)
            dep = rows[ref]
            require(dep["kind"] == "module" and dep["archive_state"] == "present" and
                    not dep["fixture"], f"unavailable module package: {ref}")
            for name in dep["details"]["module_package"]["copy_paths"]:
                require(name.casefold() not in destinations, f"module copy conflict: {name}")
                destinations.add(name.casefold())
            pending.extend(dep["dependencies"])
        package["closure_refs"] = sorted(seen)
        row["facets"]["dependency"] = sorted(set(row["facets"]["dependency"]) | seen)
