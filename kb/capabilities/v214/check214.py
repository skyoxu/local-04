"""Check public readers, rejection and language views. ADR-0040/0045."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import build214 as build
from build214 import (HERE, RELEASES, canonical, check, digest, load, parse, previous_pin,
                      trusted, verified)
from evaluate214 import corpus

sys.path.insert(0, str(HERE.parent / "v26"))
from contrast import Examples


def rejects(func, *args):
    try:
        func(*args)
    except (ValueError, KeyError):
        return
    raise AssertionError("unexpected acceptance")


def open_refs(pin, files, refs):
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        for filename, data in files.items():
            target = path / filename
            check(target.resolve().is_relative_to(path.resolve()))
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(data)
        request = dict(schema="local-capability.request.v2",
                       items=[dict(command="open", id=str(i), ref=ref) for i, ref in enumerate(refs)])
        request.update({k: pin[k] for k in ("mode", "snapshot_id", "filter_sha256")})
        args = [sys.executable, "-I", "-B", "reader25.py", "--mode", pin["mode"],
                "--view-sha256", pin["view_sha256"]]
        proc = subprocess.run(args, cwd=tmp, input=canonical(request), capture_output=True, timeout=120)
        result = parse(proc.stdout)
        check(proc.returncode == 0 and result["snapshot_id"] == pin["snapshot_id"])
        for ref, row in zip(refs, result["items"], strict=True):
            if row["status"] == "ok":
                check(row["node"]["ref"] == ref and row["originals"])
        return [r["status"] for r in result["items"]]


def verify_access(mode, pin, files, view):
    old = previous_pin(mode)
    old_files, old_view = verified(RELEASES / "v2.13" / mode, old)
    check(old_view["snapshot_id"] == view["baseline"])
    refs = ["definition.o:air_dash@0.1.0", "definition.o:air_dash@0.1.1",
            "definition.g:cover-based-positioning@0.1.1", "definition.g:cover-based-positioning@0.1.2",
            "definition.c:board_merge@0.1.1"]
    check(open_refs(old, old_files, refs) ==
          ["ok", "version_missing", "ok", "version_missing",
           "version_missing" if mode == "author" else "id_missing"])
    check(open_refs(pin, files, refs) ==
          ["version_missing", "ok", "version_missing", "ok", "ok" if mode == "author" else "id_missing"])
    check(digest(files["contrast.py"]) == digest((HERE.parent / "v26/contrast.py").read_bytes()))
    args = (RELEASES / "v2.14" / mode, pin["receipt_sha256"], mode, pin["snapshot_id"], pin["filter_sha256"])
    examples = Examples(*args)
    check(examples.lookup("definition.c:shield_absorb@0.1.1")["status"] == "ok")
    check(examples.lookup("definition.o:oxygen@0.1.1")["status"] == "unknown")
    check(examples.lookup("definition.c:history@0.1.1")["status"] ==
          ("ok" if mode == "author" else "ref_missing"))
    check(examples.lookup(refs[0])["status"] == "ref_missing")
    for i, other in enumerate(("0" * 64, "evaluation" if mode == "author" else "author",
                               old["snapshot_id"], "0" * 64), 1):
        rejects(Examples, *args[:i], other, *args[i+1:])
    print(mode, "old/new opens and contrast checks passed", flush=True)


def verify_fields(view):
    for lang, label, wrong in (("zh", "空中突进", "midair dash"), ("en", "midair dash", "空中突进")):
        sets = {}
        for fields in ("titles", "core", "expanded"):
            keys, texts = corpus(view, lang, fields)
            sets[fields] = dict(zip(keys, texts, strict=True))
        key = "definition.o:air_dash"
        check(label in sets["expanded"][key] and wrong not in sets["expanded"][key])
        check(label not in sets["core"][key] and sets["core"][key] != sets["titles"][key])
        if lang == "en":
            key = "definition.c:resale"
            check(sets["expanded"][key] == sets["core"][key])
    rejects(corpus, view, "mixed", "titles")
    print("language isolation and alias checks passed", flush=True)


def verify_rejection(mode, view, pin):
    refs = {k: v for k, v in view["definitions_zh"].items()}
    previous = {row["previous"]: row for row in refs.values()}
    original = build.content
    data = original("shared.psv")
    first, rest = data.split(b"\n", 1)
    for wrong in (rest, data + first + b"\n", data.replace(b"@0.1.0", b"@0.1.9", 1)):
        def fake(name):
            return wrong if name == "shared.psv" else original(name)
        with patch.object(build, "content", fake):
            rejects(build.localized, mode, previous)
    items = view["relations_zh"]
    rejects(build.check_data, dict(view, relations_zh=[dict(items[0], description="wrong")] + items[1:]))
    rejects(build.check_data, dict(view, definition_terms_zh={}))
    root = RELEASES / "v2.14" / mode
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        data = (root / "bundle.zip").read_bytes() + b"modified"
        (folder / "bundle.zip").write_bytes(data)
        receipt = (root / "receipt.json").read_bytes()
        (folder / "receipt.json").write_bytes(receipt)
        rejects(verified, folder, pin)
        (folder / "receipt.json").write_bytes(canonical(dict(parse(receipt), zip_sha256=digest(data))))
        rejects(verified, folder, pin)
    print(mode, "missing, duplicate, stale, changed text, directory, archive and reseal rejected", flush=True)


if __name__ == "__main__":
    for mode in ("evaluation", "author"):
        pin = trusted(mode)
        files, view = verified(RELEASES / "v2.14" / mode, pin)
        build.check_data(view)
        verify_access(mode, pin, files, view)
        verify_rejection(mode, view, pin)
        if mode == "author":
            verify_fields(view)
