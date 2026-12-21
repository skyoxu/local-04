"""Verify a single published Local 04 package. Optional Local 01 layout. ADR-0045."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def require(valid, message):
    if not valid:
        raise ValueError(message)


def check_reader(archive, pin):
    ref = "definition.c:shield_absorb@0.1.0"
    request = {key: pin[key] for key in ("mode", "snapshot_id", "filter_sha256")}
    request.update(schema="local-capability.request.v2", items=[
        dict(id="query", command="query", text="Shield capacity absorption", level="L2"),
        dict(id="open", command="open", ref=ref),
        dict(id="links", command="relations", ref=ref, kind="uses_definition", direction="in")])
    with TemporaryDirectory() as temp:
        archive.extractall(temp)
        args = [sys.executable, "-I", "-B", "reader25.py", "--mode", pin["mode"],
                "--view-sha256", pin["view_sha256"]]
        reply = json.loads(subprocess.check_output(args, cwd=temp, input=json.dumps(request).encode(), timeout=180))
        query, opened, links = reply["items"]
        require(query["matches"][0]["node"]["ref"] == ref, "query failed")
        require(opened["status"] == "ok" and opened["originals"], "open failed")
        require(any(edge["to"] == ref for edge in links["edges"]), "relations failed")
        cmd = [sys.executable, "-I", "-B", "contrast.py", "--folder", str(HERE / pin["mode"]),
               "--mode", pin["mode"], "--snapshot-id", pin["snapshot_id"], "--ref", ref,
               "--filter-sha256", pin["filter_sha256"], "--receipt-sha256", pin["receipt_sha256"]]
        contrast = json.loads(subprocess.check_output(cmd, cwd=temp, timeout=180))
        require({v["kind"] for v in contrast["counterexamples"]} ==
                {"different", "insufficient", "coexists"}, "contrast failed")


def install(mode, data):
    destination = REPO / "logs/kb/capability-v2.6" / mode
    require(destination.resolve() == destination, "refusing redirected destination")
    if destination.exists():
        for name, raw in data.items():
            path = destination / name
            require(path.resolve() == path and path.is_file() and path.read_bytes() == raw,
                    "existing release incomplete or different, no overwrite")
        print("Already installed:", destination)
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp:
        stage = Path(temp) / mode
        stage.mkdir()
        for name, raw in data.items():
            (stage / name).write_bytes(raw)
        stage.rename(destination)
    print("Installed:", destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["author", "evaluation"])
    parser.add_argument("--install", action="store_true", help="Also populate the existing Local 01 lookup path")
    args = parser.parse_args()
    mode = args.mode
    pins = json.loads((REPO / "kb/capabilities/v26/receipts.json").read_bytes())
    pin, = [p for p in pins if p["mode"] == mode]
    data = {}
    for name, field in (("receipt.json", "receipt_sha256"), ("bundle.zip", "zip_sha256")):
        data[name] = (HERE / mode / name).read_bytes()
        require(sha256(data[name]).hexdigest() == pin[field], name + " digest mismatch")
    require(json.loads(data["receipt.json"]) == {k: v for k, v in pin.items() if k != "receipt_sha256"},
            "receipt mismatch")
    with ZipFile(BytesIO(data["bundle.zip"])) as archive:
        check_reader(archive, pin)
    print("Verified:", mode, pin["snapshot_id"], pin["zip_sha256"])
    if args.install:
        install(mode, data)


if __name__ == "__main__":
    main()
