"""CPU measurements in independent language processes. ADR-0043/0044/0045."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
from time import monotonic

from generate225 import ROOT, PASSES, hashfile, check, verified, fixed, command, outputs, save, journal, receipt_guard
from generator225 import canonical


def profile_run(root, args, lang, task, reference, sample, replay):
    tag = lang + "-" + task
    dest = root / tag
    cmd = command(args.model, sample, task)
    record = dest / "receipt.json"
    body, err = dest / (task + ".jsonl"), dest / "diagnostic"
    if not replay:
        dest.mkdir()
        start = monotonic()
        with body.open("xb") as stdout, err.open("xb") as stderr:
            proc = subprocess.run(cmd, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=stdout,
                                  stderr=stderr, timeout=2400)
        produced = dict(command=cmd, seconds=monotonic()-start, code=proc.returncode,
                        digest=hashfile(body), diagnostics=hashfile(err))
        save(record, produced)
    artifacts = {path: hashfile(path) for path in (record, body, err)}
    receipt = json.loads(record.read_bytes())
    if not replay:
        check(canonical(receipt) == canonical(produced), "changed process receipt")
    elapsed = receipt["seconds"]
    check(type(elapsed) in (int, float) and 0 < elapsed < 2500 and
          err.read_bytes().strip() == (args.main / (task + ".stderr")).read_bytes().strip() and
          canonical(receipt) == canonical(dict(command=cmd, seconds=elapsed, code=0, digest=artifacts[body],
                                              diagnostics=artifacts[err])), "wrong process")
    matches = outputs(dest, task, sample)
    stats = [json.loads(line) for line in body.read_bytes().splitlines()]
    different = sum(label != reference[src][task][k] for src, rows in matches.items()
                    for k, label in rows.items())
    measurement = dict(process=receipt, peak_mib=max(r["peak_mib"] for r in stats),
                       cpu=sum(r["cpu"] for r in stats), inference_wall=sum(r["seconds"] for r in stats),
                       blocks=sum(len(row) for row in matches.values()), differences=different)
    return measurement, artifacts


def run(args, replay):
    with receipt_guard() as (hold, verify):
        _measure(args, replay, hold, verify)


def _measure(args, replay, hold, verify):
    folder = args.folder
    reference = verified(args.main, args.model)
    source = hashfile(Path(__file__))
    samples = fixed()

    def one(pair, check_only=replay):
        lang, task = pair
        cases = [r for r in samples if r["lang"] == lang]
        return profile_run(folder, args, lang, task, reference, cases, check_only)

    by_language, artifacts = {}, {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        # Finish both languages and freeze their receipts before starting the next pass.
        for task in PASSES:
            tasks = [(lang, task) for lang in ("zh", "en")]
            for pair, (row, observed) in zip(tasks, pool.map(one, tasks), strict=True):
                by_language["-".join(pair)] = row
                hold(observed)
                artifacts.update(observed)
    check(all(hashfile(path) == digest for path, digest in artifacts.items()), "changed profile receipt")
    for key, initial in by_language.items():
        final, files = one(tuple(key.split("-")), True)
        check(canonical(final) == canonical(initial) and
              all(artifacts[path] == digest for path, digest in files.items()), "profile replay drift")
    check(all(hashfile(path) == digest for path, digest in artifacts.items()), "changed profile receipt")
    check(verified(args.main, args.model).stamp == reference.stamp and hashfile(Path(__file__)) == source,
          "changed run")
    verify()
    report = dict(main=reference.stamp, code=source, measurements=by_language)
    if not replay:
        save(folder / "complete.json", report)
    check(canonical(json.loads((folder / "complete.json").read_bytes())) == canonical(report),
          "profile drift")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for role in ("main", "model", "folder"):
        cli.add_argument(role, type=Path)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    if args.check:
        check(json.loads((args.folder / "progress").read_bytes().splitlines()[-1]) == {"step": "complete"},
              "unfinished")
        run(args, True)
    else:
        args.folder.mkdir(parents=True, exist_ok=False)
        with journal(args.folder / "progress"):
            run(args, False)
