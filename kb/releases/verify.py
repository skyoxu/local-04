"""Validate tracked packages in isolation, without a build checkout. ADR-0039, ADR-0045."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
READERS = {
    "v2.0/sample": "reader.py", "v2.0/catalog": "reader.py", "v2.0/full": "reader.py",
    "v2.1": "reader21.py", "v2.2": "reader22.py", "v2.3": "reader23.py",
    "v2.4": "reader24.py", "v2.5": "reader25.py", "v2.6": "reader25.py", "v2.7": "reader25.py",
    "v2.8": "reader25.py",
    "v2.9": "reader25.py",
    "v2.10": "reader25.py",
    "v2.11": "reader25.py",
    "v2.12": "reader25.py",
    "v2.13": "reader25.py",
    "v2.14": "reader25.py",
}
VERSIONS = ("gdd-v1", *READERS)
MODES = ("author", "evaluation")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def probe(version, pin, directory):
    gdd = version == "gdd-v1"
    args = {key: pin[key] for key in ("snapshot_id", "filter_sha256", "mode")}
    if gdd:
        entry = "read_view.py"
        args.update(schema="local-gdd.request.v1", command="batch", id="verify", items=[
            dict(id="q", command="query", text="背包满时不入包", kind="capability"),
            dict(id="o", command="open", key="inventory.reject_full@0.1.0"),
            dict(id="a", command="open", key="input.sort_side@0.1.0")])
    else:
        entry = READERS[version]
        early = version.startswith("v2.0/") or version == "v2.1"
        args.update(schema="local-capability.request.v2", items=[
            dict(id="q", command="query", text="Hand management" if early else "Checkpoint recording",
                 level="L1", profile="C"),
            dict(id="o", command="open", ref="card.hand@0.1.0" if early else "save.mark@0.1.0"),
            dict(id="a", command="open", ref="input.sort_side@0.1.0" if entry == "reader.py" else "play.bin_bit@0.2.0")])
    command = [sys.executable, "-I", "-B", entry, "--mode", pin["mode"], "--view-sha256", pin["view_sha256"]]
    result = json.loads(subprocess.check_output(command, input=json.dumps(args).encode(), cwd=directory, timeout=180))
    query, opened, restricted = result["items"]
    require(query["status"] in ("hit", "multiple") and opened["status"] == "ok", "query or open failed")
    require(restricted["status"] == ("ok" if pin["mode"] == "author" else "id_missing"), "source isolation failed")


def verify(version, mode):
    name = version + "/" + mode
    home = ROOT / name
    expected = json.loads((ROOT / "manifest.json").read_bytes())[name]
    receipt = (home / "receipt.json").read_bytes()
    require(sha256(receipt).hexdigest() == expected["receipt_sha256"], "receipt mismatch")
    pin = json.loads(receipt)
    require(pin["mode"] == mode and pin["snapshot_id"] == expected["snapshot_id"], "wrong snapshot or mode")
    data = (home / "bundle.zip").read_bytes()
    require(sha256(data).hexdigest() == pin["zip_sha256"] == expected["zip_sha256"], "archive mismatch")
    with TemporaryDirectory() as tmp, ZipFile(BytesIO(data)) as archive:
        raw = archive.read("view.json")
        require(sha256(raw).hexdigest() == pin["view_sha256"], "view mismatch")
        view = json.loads(raw)
        for field in ("mode", "filter_sha256", "snapshot_id", "catalog_version"):
            require(view[field] == pin[field], field + " mismatch")
        if version == "gdd-v1":
            has_source = any(r.get("source") == "a2z" for r in view["rows"])
        else:
            has_source = "a2z" in view["sources"]
            if version.startswith("v2.0/"):
                require(pin["stage"] == view["stage"] == version.split("/")[1], "wrong stage")
        require(has_source == ("author" == mode), "unexpected sources")
        archive.extractall(tmp)
        probe(version, pin, tmp)
    print("Verified", name, expected["snapshot_id"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=VERSIONS + ("all",))
    parser.add_argument("mode", choices=MODES + ("both",))
    options = parser.parse_args()
    for version in VERSIONS if options.version == "all" else (options.version,):
        for mode in MODES if options.mode == "both" else (options.mode,):
            verify(version, mode)
