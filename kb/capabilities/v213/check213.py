"""Offline regression for v2.13 releases. ADR-0043/0044/0045."""
import sys
from pathlib import Path

from build213 import OUT, canonical, check, parent, parse, trusted, verified
from check211 import history, short_suite, prior28, behavior, paraphrases, phrases, query, run, target
from check29 import Examples, rejects
from fixed211 import cases as fixed_cases, replay


def contrasts(home, files, view, pin, source, base):
    check(set(files) == set(source))
    check({name for name in files if files[name] != source[name]} ==
          {"ranking.py", "reader25.py", "view.json", "counterexamples.json"})
    check(files["ranking.py"].startswith(source["ranking.py"]))
    check(set(view) == set(base))
    check({k for k in view if view[k] != base[k]} == {"snapshot_id", "retrieval", "baseline"})
    check(view["baseline"] == base["snapshot_id"])
    previous = parse(source["counterexamples.json"])
    previous["snapshot_id"] = pin["snapshot_id"]
    check(parse(files["counterexamples.json"]) == previous)
    mode = pin["mode"]
    signed = pin["receipt_sha256"]
    actual = pin["snapshot_id"]
    stamp = pin["filter_sha256"]
    reader = Examples(home / mode, signed, mode, actual, stamp)
    other = trusted("evaluation" if mode == "author" else "author")
    rejects(Examples, home / mode, signed, mode, base["snapshot_id"], stamp)
    rejects(Examples, home / mode, signed, other["mode"], actual, stamp)
    rejects(Examples, home / mode, signed, mode, actual, other["filter_sha256"])
    rejects(Examples, home / mode, other["receipt_sha256"], mode, actual, stamp)
    for key in ("history", "merge"):
        check(reader.lookup(target(key))["status"] == ("ok" if mode == "author" else "ref_missing"))
    missing = next(r for r in sorted(reader.references) if r not in reader.entries["counterexamples"])
    check(reader.lookup(missing)["status"] == "unknown")
    return reader


def tamper(home, pin):
    from tempfile import TemporaryDirectory
    from build213 import digest

    with TemporaryDirectory() as scratch:
        folder = Path(scratch)
        original = home / pin["mode"]
        bundle = folder / "bundle.zip"
        bundle.write_bytes((original / "bundle.zip").read_bytes() + b"\n")
        receipt = folder / "receipt.json"
        receipt.write_bytes((original / "receipt.json").read_bytes())
        for reseal in (False, True):
            if reseal:
                local = parse(receipt.read_bytes())
                local["zip_sha256"] = digest(bundle.read_bytes())
                receipt.write_bytes(canonical(local))
            try:
                verified(folder, pin)
            except ValueError as exc:
                check(str(exc) == "invalid manifest or request")
            else:
                raise AssertionError("modified archive accepted")


def verify(home, mode):
    pin = trusted(mode)
    tamper(home, pin)
    files, view = verified(home / mode, pin)
    old, source, base = parent(mode)
    reader = contrasts(home, files, view, pin, source, base)
    stats = history(mode, reader, files, pin, source, old)
    requests = query([text for _, _, text in phrases()])
    previous, actual = run(source, old, requests), run(files, pin, requests)
    check(len(previous) == len(actual) == 156)
    changes = []
    for i, ((kind, _, _), before, now) in enumerate(zip(phrases(), previous, actual, strict=True)):
        if before != now:
            changes.append(i)
            check(kind in ("variant", "diagnostic"))
    print(mode, "paired short queries", len(actual), "changed", changes, flush=True)
    controls = {target(key) for _, key, _ in phrases()} & view["nodes"].keys()
    check(len(controls) == (11 if mode == "author" else 1))
    pin28, files28 = prior28(mode)
    stats.update(snapshot=pin["snapshot_id"], short=short_suite(files, pin, files28, pin28),
                 composite=behavior(files, pin, controls), probes=paraphrases(view, files, pin))
    rows = fixed_cases()
    previous = replay(rows, source, base, old)
    actual = replay(rows, files, view, pin)
    print(mode, "fixed", previous["target"], actual["target"], flush=True)
    check(not actual["control"] and not actual["adverse"])
    check(previous["term"] == actual["term"])
    check(set(previous["target"]) <= set(actual["target"]))
    stats.update(fixed=actual)
    return stats


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    print(canonical({mode: verify(folder, mode) for mode in ("evaluation", "author")}).decode("utf8"))
