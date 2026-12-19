"""Verify a local package in a fresh directory. No model, host repository or network required."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def verify(base, archive, mode):
    receipt = json.loads((base / "frozen" / (mode + ".receipt.json")).read_bytes())
    if sha256(archive.read_bytes()).hexdigest() != receipt["zip_sha256"]:
        raise ValueError("package digest mismatch")
    request = (base / "examples" / (mode + "-request.json")).read_bytes()
    expected = json.loads((base / "examples" / (mode + "-expected.json")).read_bytes())
    with TemporaryDirectory() as tmp, ZipFile(archive) as z:
        z.extractall(tmp)
        p = subprocess.run([sys.executable, "-I", "-B", "read_view.py", "--mode", mode,
                            "--view-sha256", receipt["view_sha256"]], cwd=tmp, input=request,
                           timeout=45, check=True, capture_output=True)
        actual = json.loads(p.stdout)
        elapsed = actual.pop("elapsed_us")
        if p.stderr or actual != expected:
            raise ValueError("result drift")
        print(mode, [item["status"] for item in actual["items"]], elapsed, "us")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("--mode", required=True, choices=("author", "evaluation"))
    args = parser.parse_args()
    verify(Path(__file__).resolve().parent, args.archive, args.mode)
