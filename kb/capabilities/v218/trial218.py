"""Run each v2.18 measurement in a fresh process and close its receipt after exit. ADR-0040/0045."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

from measure218 import ARMS, HERE, PIN, digest, environment, require, sources, START


def store(path, value):
    with path.open("x", encoding="utf8", newline="\n") as f:
        json.dump(value, f, indent=1, allow_nan=False)
        f.write("\n")


def schedule():
    for lang, arms in (("zh", ARMS), ("en", reversed(ARMS))):
        for arm in arms:
            yield lang, arm, arm + "-" + lang


def run(folder, model, timeout=1200):
    require(type(timeout) is int and timeout > 0, "invalid timeout")
    folder.mkdir(parents=True, exist_ok=False)
    receipts = {}
    for lang, arm, tag in schedule():
        require(sources() == START, "sources changed")
        path = folder / (tag + ".json")
        nonce = uuid4().hex
        cmd = [sys.executable, "-B", "-X", "utf8", str(HERE / "measure218.py"),
               lang, arm, str(model.resolve()), str(path.resolve())]
        env = dict(os.environ, TOKENIZERS_PARALLELISM="false", LOCAL04_WORKER=nonce)
        print("started", tag, flush=True)
        with path.with_suffix(".stream").open("xb") as stream:
            with subprocess.Popen(cmd, env=env, stdout=stream, stderr=subprocess.STDOUT) as proc:
                expired = False
                try:
                    status = proc.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    expired = True
                    proc.kill()
                    status = proc.wait()
        stamp = dict(code=status, pid=proc.pid, instance=nonce, command=cmd, timed_out=expired)
        store(path.with_suffix(".exit"), stamp)
        require(not expired and status == 0, "worker failed: " + tag)
        raw = path.read_bytes()
        report = json.loads(raw)
        require((report["pid"], report["instance"]) == (proc.pid, nonce), "worker changed")
        require(report["sources"] == START == sources(), "code changed")
        receipts[tag] = dict(stamp, sha256=digest(raw))
        print("finished", tag, digest(raw), flush=True)
    validate(folder, receipts)
    pending = folder / (uuid4().hex + ".pending")
    store(pending, receipts)
    pending.rename(folder / "complete.json")


def checked_receipts(folder):
    return validate(folder, json.loads((folder / "complete.json").read_bytes()))


def validate(folder, stamps):
    require(set(stamps) == {tag for _, _, tag in schedule()}, "incomplete run")
    seen = set()
    workers = {}
    models = set()
    for lang, arm, tag in schedule():
        path = folder / (tag + ".json")
        stamp = json.loads(path.with_suffix(".exit").read_bytes())
        raw = path.read_bytes()
        status = stamp["code"]
        require(type(status) is int and status == 0 and stamp["timed_out"] is False and
                stamps[tag] == dict(stamp, sha256=digest(raw)),
                "failed or altered worker")
        row = json.loads(raw)
        cmd = stamp["command"]
        require(len(cmd) == 9 and cmd[:7] == [sys.executable, "-B", "-X", "utf8",
                str(HERE / "measure218.py"), lang, arm] and Path(cmd[8]).resolve() == path.resolve(),
                "worker command changed")
        require(isinstance(cmd[7], str) and cmd[7] == row["model"] and Path(cmd[7]).is_absolute(),
                "worker model mismatch")
        models.add(cmd[7])
        require(len(models) == 1, "mixed model locations")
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
    cli.add_argument("--timeout", type=int, default=1200, help="seconds per worker")
    args = cli.parse_args()
    run(args.folder, args.model, args.timeout)
    checked_receipts(args.folder)
