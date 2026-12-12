"""Pinned originals and reproducible GDScript distributions, ADR-0035/36."""
from io import BytesIO
from pathlib import PurePosixPath
import re
import stat
import uuid
from zipfile import BadZipFile, ZipFile, ZipInfo

from .admin_snapshot import validate_root
from .contracts import ROOT, canonical, digest, parse, require
from .paths import checked, directory, reject_link, safe_relative

TEMPLATE = "local04.godot.windows-gdscript"
VERSION = "0.1.1"
ORIGINALS = {
    "0.1.0": "c651f4daa3e2d6d8c4a80681a0c08f7fffa140a61546b1be4a87bdf5f4dbe0ac",
    VERSION: "01e3892fb4af8f63ef6461b35940d577fc4237ec06d2c39ed86864d7a8a34994",
}
MANIFEST = "template-manifest.json"
SCRIPT = {".gd", ".tscn", ".tres", ".cfg", ".godot"}
TEXT = SCRIPT | {".json", ".md", ".uid", ".import", ".txt"}
FORBIDDEN = re.compile(r"http://|\bOS\s*\.\s*(execute|shell_open|create_process|create_instance)\b"
                       r"|\.gdextension\b|\bProjectSettings\s*\.\s*load_resource_pack\b", re.I)
LITERAL = re.compile(r"""["']([^"'\n]*)["']""")


def check_source(name, data):
    safe_relative(name)
    require(name.isascii() and name != MANIFEST, f"invalid source name: {name}")
    suffix = PurePosixPath(name).suffix.lower()
    if suffix in TEXT:
        require(b"\r\n" not in data, f"{name}: CRLF in source")
    if suffix not in SCRIPT:
        return
    text = data.decode("utf-8")
    require(not FORBIDDEN.search(text), f"{name}: unsafe host operation")
    for line in text.splitlines():
        for match in LITERAL.finditer(line):
            value = match[1]
            path = value.replace("\\", "/")
            require(".." not in path.split("/"), f"{name}: path traversal")
            prefix = line[:match.start()]
            if re.search(r"\b(?:load|preload)\s*\(\s*$", prefix):
                require(path.startswith("res://"), f"{name}: external path in resource load")
            if re.search(r"\b(?:open|save)\s*\(\s*$", prefix):
                require(path.startswith(("res://", "user://")), f"{name}: external path in file access")
            if path.startswith(("res://", "user://", "https://")):
                continue
            if name == "export_presets.cfg" and line.startswith(("export_path=", "exclude_filter=")):
                require(not path.startswith("/") and ":" not in path, f"{name}: absolute export path")
                continue
            if path == "application/run/main_scene" and "ProjectSettings.get_setting(" in line:
                continue
            require("/" not in path and not re.match(r"^[A-Za-z]:", path),
                    f"{name}: external path")


def archive_files(data, version, *, keep_manifest=False):
    """Check the complete member set without extracting any untrusted paths."""
    files = {}
    seen = set()
    try:
        with ZipFile(BytesIO(data)) as archive:
            for info in archive.infolist():
                name = info.filename
                safe_relative(name)
                require(name == info.orig_filename and name.isascii() and name.casefold() not in seen,
                        f"invalid or duplicate archive path: {name}")
                seen.add(name.casefold())
                require(stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG),
                        f"unexpected archive member type: {name}")
                files[name] = archive.read(info)
    except (BadZipFile, RuntimeError) as exc:
        raise ValueError("invalid template ZIP") from exc
    raw = files.pop(MANIFEST, b"{}")
    manifest = parse(raw)
    require(isinstance(manifest, dict) and manifest.get("id") == TEMPLATE and
            manifest.get("version") == version, "template manifest identity mismatch")
    items = manifest.get("files")
    require(isinstance(items, list) and len(items) == len(files) > 0 and
            all(isinstance(row, dict) and isinstance(row.get("path"), str) for row in items) and
            {row["path"]: row.get("sha256") for row in items} ==
            {name: digest(data) for name, data in files.items()}, "template manifest mismatch")
    if keep_manifest:
        files[MANIFEST] = raw
    return files


def distribution(files, version):
    for name, data in files.items():
        check_source(name, data)
    manifest = dict(id=TEMPLATE, version=version,
                    files=[dict(path=p, sha256=digest(files[p])) for p in sorted(files)])
    payload = {**files, MANIFEST: canonical(manifest)}
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        for name in sorted(payload, key=lambda s: s.split("/")):
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, payload[name])
    return output.getvalue()


def verify_registered(root, entry):
    version = entry["version"]
    require(entry.get("expected_archive_sha256") == ORIGINALS[version],
            "original archive pin mismatch")
    if entry["archive_state"] == "missing":
        require(version == "0.1.0", "0.1.1 must be present")
        return
    base = directory(entry)
    names = {f["path"] for f in entry["files"]}
    require("original.zip" in names and entry["details"].get("original") == "original.zip",
            "original.zip not registered")
    raw = checked(root, base + "/original.zip").read_bytes()
    require(digest(raw) == ORIGINALS[version], "original archive mismatch")
    original = archive_files(raw, version)
    if version == "0.1.0":
        require(names == {"original.zip"}, "only the restored original may be registered")
        return
    original.pop("artifacts/.gdignore", None)
    name = f"{TEMPLATE}-{version}.zip"
    require(name in names and entry["details"].get("distribution") == name,
            "distribution not registered")
    files = {p[4:]: checked(root, base + "/" + p).read_bytes()
             for p in names if p.startswith("src/")}
    data = distribution(files, version)
    require(files == original, "source differs from pinned original")
    require(checked(root, base + "/" + name).read_bytes() == data, "distribution differs from source")
    return data


def load_template(root):
    catalog, _ = validate_root(root)
    row = next((r for r in catalog["entries"] if r["ref"] == TEMPLATE + "@" + VERSION), None)
    require(row and row["kind"] == "engineering-template", "template not registered")
    entry = parse(checked(root, directory(row) + "/entry.json").read_bytes())
    return row, verify_registered(root, entry)


def run_directory(operation):
    parent = ROOT.parent
    for part in ("logs", "kb", operation):
        parent /= part
        parent.mkdir(exist_ok=True)
        reject_link(parent)
    run = parent / ("local04-" + uuid.uuid4().hex[:12])
    run.mkdir()
    return run


def build_template(root):
    row, data = load_template(root)
    output = run_directory("build") / row["details"]["distribution"]
    output.write_bytes(data)
    return dict(status="ok", ref=row["ref"], path=output.relative_to(ROOT.parent).as_posix(),
                sha256=digest(data))
