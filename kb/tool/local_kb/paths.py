"""Shared kb-relative path boundary (ADR-0034)."""
import os
from pathlib import Path, PureWindowsPath
import stat

from .contracts import ROOT, require


def kb_root(option):
    return Path(option or os.environ.get("LOCAL_KB_ROOT") or ROOT).absolute()


def safe_relative(name):
    require(0 < len(name) <= 120, f"invalid path length: {name}")
    for part in name.split("/"):
        require(part and not part.endswith((" ", ".")) and
                not any(c in '\\:*?"<>|' or ord(c) < 32 for c in part) and
                not PureWindowsPath(part).is_reserved(), f"unsafe path: {name}")


def check_detail_paths(value, key=""):
    """Apply the kb-relative boundary to paths inside kind-specific payloads."""
    if isinstance(value, dict):
        for name, item in value.items():
            check_detail_paths(item, name)
    elif isinstance(value, list):
        for item in value:
            check_detail_paths(item, key)
    elif isinstance(value, str):
        if key in ("path", "paths") or key.endswith(("_path", "_paths")):
            safe_relative(value)
        else:
            require(not PureWindowsPath(value).root and not PureWindowsPath(value).drive,
                    "absolute path in details")


def reject_link(path):
    info = path.lstat()
    require(not stat.S_ISLNK(info.st_mode) and
            not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
            f"link or reparse point: {path}")


def checked(root, name):
    safe_relative(name)
    reject_link(root)
    for part in name.split("/"):
        if part not in os.listdir(root):
            raise FileNotFoundError(name)
        root = root / part
        reject_link(root)
    return root


def directory(row):
    return f"entries/{row['kind']}/{row['id']}/{row['version']}"


def files_for(entry):
    prefix = directory(entry)
    files = {}
    for item in entry["files"]:
        path = prefix + "/" + item["path"]
        safe_relative(path)
        require(path not in files and item["path"] != "entry.json", f"invalid file: {path}")
        files[path] = item["sha256"]
    return files
