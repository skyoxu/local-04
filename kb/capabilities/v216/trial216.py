"""Start fresh workers and seal outputs only after exit. ADR-0040, ADR-0045."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

from benchmark216 import identity
from rerank216 import ARMS, HERE, base, require


def plan(phase):
    for i, arm in enumerate(ARMS):
        if phase == "repeat" and not arm.endswith("-bge"):
            continue
        for lang in (("zh", "en") if i % 2 == 0 else ("en", "zh")):
            yield arm, lang, arm + "-" + lang


def write(path, obj):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(obj, stream, ensure_ascii=False, indent=1, allow_nan=False)
        stream.write("\n")


def run(args):
    folder = args.folder / args.phase
    folder.mkdir(parents=True, exist_ok=False)
    sources = identity()
    receipts = {}
    for arm, lang, key in plan(args.phase):
        path = folder / (key + ".json")
        cmd = [sys.executable, "-B", "-X", "utf8", str(HERE / "benchmark216.py"),
               arm, lang, args.e5, args.evidence, args.paired, str(path)]
        if arm.endswith("-bge"):
            cmd.extend(["--bge", args.bge])
        instance = uuid4().hex
        print("start", args.phase, key, flush=True)
        with path.with_suffix(".stream").open("xb") as stream:
            env = dict(os.environ, LOCAL04_WORKER=instance, TOKENIZERS_PARALLELISM="false")
            with subprocess.Popen(cmd, env=env, stdout=stream, stderr=subprocess.STDOUT) as child:
                status = child.wait()
        receipt = dict(command=cmd, pid=child.pid, instance=instance, code=status)
        write(path.with_suffix(".exit"), receipt)
        require(status == 0, "worker failed: " + key)
        receipt["digest"] = base.digest(path)
        report = base.read(path, receipt["digest"])
        require(report["pid"] == child.pid and report["instance"] == instance and
                report["sources"] == sources == identity(), "wrong worker")
        receipts[key] = receipt
        print("completed", key, report["latency"], report["peak_mib"], flush=True)
    write(folder / "complete.json", receipts)


def verified_workers(folder):
    seen = set()
    workers = {}
    for phase in ("measure", "repeat"):
        path = folder / phase
        receipts = json.loads((path / "complete.json").read_bytes())
        require(set(receipts) == {key for _, _, key in plan(phase)}, "incomplete run")
        for key, record in receipts.items():
            stamp = json.loads((path / (key + ".exit")).read_bytes())
            require(stamp["code"] == 0 and stamp["instance"] and stamp["instance"] not in seen and
                    record == dict(stamp, digest=record["digest"]), "invalid exit")
            seen.add(stamp["instance"])
            report = base.read(path / (key + ".json"), record["digest"])
            require(report["instance"] == stamp["instance"] and report["pid"] == stamp["pid"] and
                    report["sources"] == identity() and report["arm"] + "-" + report["lang"] == key,
                    "worker mismatch")
            workers[phase, key] = report
    return workers


def replay(original, repeat):
    fields = ("mode", "lang", "snapshot", "catalog_version", "i", "source", "part", "dense",
              "similarities", "lexical", "pre", "logits", "refs", "final", "picks", "visible")
    for row, other in zip(original, repeat, strict=True):
        require(all(row[k] == other[k] for k in fields), "independent replay mismatch")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase", choices=("repeat", "measure"))
    cli.add_argument("folder", type=Path)
    for key in ("e5", "bge", "evidence", "paired"):
        cli.add_argument(key)
    run(cli.parse_args())
