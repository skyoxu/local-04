"""Rebuild the pinned capability chain from the published v2.0 views. ADR-0041..0045."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
STEPS = {
    "v2.1": ("refine", "verify"),
    "v2.2": ("build", "check22"),
    "v2.3": ("release23", "verify23"),
    "v2.4": ("release24", "verify24"),
    "v2.5": ("build25", "check25", "author25", "audit25"),
    "v2.6": ("build26", "check26", "author26"),
}


def rebuild(target):
    for version, scripts in STEPS.items():
        for script in scripts:
            path = HERE / version.replace(".", "") / (script + ".py")
            print("Running", path.name, flush=True)
            subprocess.run([sys.executable, "-B", "-X", "utf8", str(path)], check=True)
        published = HERE.parent / "releases" / version
        built = HERE.parents[1] / "artifacts/kb" / ("capability-" + version)
        for mode in ("author", "evaluation"):
            for name in ("bundle.zip", "receipt.json"):
                if sha256((published / mode / name).read_bytes()).digest() != sha256(
                        (built / mode / name).read_bytes()).digest():
                    raise ValueError(f"{version}/{mode}/{name} differs from publication")
        print("Matched published files", version, flush=True)
        if version == target:
            return


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", choices=STEPS, default="v2.6")
    rebuild(parser.parse_args().through)
