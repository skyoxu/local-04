"""Run unlabelled retrieval in fresh subprocesses. ADR-0040/0043/0044/0045/0065."""
import argparse
import json
from pathlib import Path
import sys

from trial225 import HERE, canonical, require
from generate225 import verified
from generator225 import hashfile
from measure224 import batch, LANGS, sources, emitted, journal, save, digest


def code():
    return sources() | {"v225/" + name: hashfile(HERE / name) for name in (
        "generator225.py", "generate225.py", "selection225.py",
        "topology225.py", "trial225.py", "measure225.py")}


def panels(generated):
    if generated:
        return [("author", lang) for lang in LANGS]
    return [(mode, lang) for mode in ("author", "evaluation") for lang in LANGS]


def inputs(mode, lang, e5, generated):
    _, _, cases, data = batch(mode, lang, e5, e5)
    if generated:
        cases = [(group, item) for group, item in cases if item["sha256"] in generated]
        require(mode == "author" and len(cases) == 5, "wrong generator panel")
    cmd = [sys.executable, "-B", "-X", "utf8", str(HERE / "trial225.py"), mode,
           lang, str(e5.resolve()), *(r["path"] for _, r in cases)]
    choices = {r["sha256"]: generated[r["sha256"]] for _, r in cases} if generated else {}
    payload = canonical(json.loads(canonical(choices))).encode()
    return cmd, payload, cases, data


def validate_e5(model):
    from hybrid215 import HERE as root, base
    config = base.read(root / "model.json", base.MODEL)
    for name, (size, digest_value) in config["files"].items():
        target = model / Path(name).name
        require(target.is_file() and target.stat().st_size == size and
                hashfile(target) == digest_value, "E5 model mismatch")
    return base.MODEL


def spec(generated):
    return dict(sources=code(), panels=panels(generated),
                generation=generated.stamp if generated else None,
                decisions=digest(canonical(generated).encode()))


def snapshot(folder, generated):
    keys = [mode + "-" + lang for mode, lang in panels(generated)]
    return {name: hashfile(folder / name) for name in ["inputs.json", "progress"] +
            [k + ext for k in keys for ext in (".jsonl", ".exit")]}


def seal(folder, generated):
    require(canonical(json.loads((folder / "inputs.json").read_bytes())) == canonical(spec(generated))
            and json.loads((folder / "progress").read_bytes().splitlines()[-1]) == {"step": "complete"},
            "wrong observations")
    data = json.loads((folder / "sealed.json").read_bytes())
    require(snapshot(folder, generated) == data, "changed observations")
    return data


def collect(folder, e5, generated):
    require(not folder.exists(), "existing run")
    folder.mkdir(parents=True, exist_ok=False)
    validate_e5(e5)
    before = spec(generated)
    save(folder / "inputs.json", before)
    observed = {"inputs.json": hashfile(folder / "inputs.json")}
    with journal(folder / "progress") as emit:
        for mode, lang in panels(generated):
            name = mode + "-" + lang
            emit("running", name=name)
            cmd, payload, cases, _ = inputs(mode, lang, e5, generated)
            print(name, len(cases), flush=True)
            body = emitted(folder / name, cmd, True, payload)
            require(len(body.splitlines()) == len(cases), "missing reports")
            observed[name + ".jsonl"] = digest(body)
            observed[name + ".exit"] = hashfile(folder / (name + ".exit"))
            del body
            require(before == spec(generated), "trial drift")
        validate_e5(e5)
        for mode, lang in panels(generated):
            name = mode + "-" + lang
            cmd, payload, _, _ = inputs(mode, lang, e5, generated)
            body = emitted(folder / name, cmd, False, payload)
            require(digest(body) == observed[name + ".jsonl"], "changed observations")
            del body
        require(before == spec(generated) and all(hashfile(folder / name) == value
                                                 for name, value in observed.items()),
                "changed collection")
        # Bind the final progress record that progress220.journal emits on success.
        # Keep the journal open so a failed seal or read-back is recorded as failed.
        end = (json.dumps({"step": "complete"}) + "\n").encode()
        progress = (folder / "progress").read_bytes()
        observed["progress"] = digest(progress + end)
        save(folder / "sealed.json", observed)
        require(json.loads((folder / "sealed.json").read_bytes()) == observed and
                snapshot(folder, generated) == dict(observed, progress=digest(progress)),
                "changed seal inputs")


def arguments(description, scoring=False):
    cli = argparse.ArgumentParser(description=description, allow_abbrev=False)
    cli.add_argument("folder", type=Path)
    cli.add_argument("e5", type=Path)
    if scoring:
        cli.add_argument("output", type=Path)
        cli.add_argument("--check", action="store_true")
    cli.add_argument("--generated", type=Path, nargs=2, metavar=("RUN", "MODEL"))
    options = cli.parse_args()
    return options, verified(*options.generated) if options.generated else {}


if __name__ == "__main__":
    args, decisions = arguments(__doc__)
    collect(args.folder, args.e5, decisions)
