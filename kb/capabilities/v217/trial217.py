"""Run each v2.17 measurement in a fresh process and close its receipt after exit."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

from measure217 import ARMS, HERE, PIN, digest, environment, require, sources, START


def store(path, value):
    with path.open("x", encoding="utf8", newline="\n") as f:
        json.dump(value, f, indent=1, allow_nan=False)
        f.write("\n")


def schedule():
    for lang, arms in (("zh", ARMS), ("en", reversed(ARMS))):
        for arm in arms:
            yield lang, arm, arm + "-" + lang


def run(folder, model):
    folder.mkdir(parents=True, exist_ok=False)
    receipts = {}
    for lang, arm, tag in schedule():
        require(sources() == START, "sources changed")
        path = folder / (tag + ".json")
        nonce = uuid4().hex
        cmd = [sys.executable, "-B", "-X", "utf8", str(HERE / "measure217.py"),
               lang, arm, str(model), str(path)]
        env = dict(os.environ, TOKENIZERS_PARALLELISM="false", LOCAL04_WORKER=nonce)
        print("started", tag, flush=True)
        with path.with_suffix(".stream").open("xb") as stream:
            with subprocess.Popen(cmd, env=env, stdout=stream, stderr=subprocess.STDOUT) as proc:
                status = proc.wait()
        stamp = dict(code=status, pid=proc.pid, instance=nonce, command=cmd)
        store(path.with_suffix(".exit"), stamp)
        require(status == 0, "worker failed: " + tag)
        raw = path.read_bytes()
        report = json.loads(raw)
        require((report["pid"], report["instance"]) == (proc.pid, nonce), "worker changed")
        require(report["sources"] == START == sources(), "code changed")
        receipts[tag] = dict(stamp, sha256=digest(raw))
        print("finished", tag, digest(raw), flush=True)
    store(folder / "complete.json", receipts)


def checked_receipts(folder):
    stamps = json.loads((folder / "complete.json").read_bytes())
    require(set(stamps) == {tag for _, _, tag in schedule()}, "incomplete run")
    seen = set()
    workers = {}
    for lang, arm, tag in schedule():
        path = folder / (tag + ".json")
        stamp = json.loads(path.with_suffix(".exit").read_bytes())
        raw = path.read_bytes()
        status = stamp["code"]
        require(type(status) is int and status == 0 and stamps[tag] == dict(stamp, sha256=digest(raw)),
                "failed or altered worker")
        row = json.loads(raw)
        nonce = stamp["instance"]
        require(isinstance(nonce, str) and len(nonce) == 32 and nonce not in seen and
                row["pid"] == stamp["pid"] and row["instance"] == nonce, "worker mismatch")
        seen.add(nonce)
        require(row["lang"] == lang and row["arm"] == arm and row["panel"] == PIN and
                row["sources"] == START, "worker identity changed")
        require(row["environment"] == environment(), "timing environment differs")
        workers[tag] = stamps[tag]["sha256"]
    require(START == sources(), "sources changed")
    return workers


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("model", type=Path)
    args = cli.parse_args()
    run(args.folder, args.model)
    checked_receipts(args.folder)
