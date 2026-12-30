"""Freeze strata and capture separate, source-only generation receipts. ADR-0043/0045."""
import argparse
from contextlib import ExitStack, contextmanager
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys

from generator225 import PASSES, canonical, check, decode, hashfile, model_files, subset
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v220"))
from inputs220 import ROOT, panel, source, save
from progress220 import journal


def fixed():
    cases = []
    for lang in ("zh", "en"):
        grouped = groupby(panel(lang), lambda pair: pair[0])
        for rank, (name, rows) in zip((0, 2, 4, 1, 3), grouped, strict=True):
            ordered = sorted((len(source(item).decode("utf-8-sig")), item["sha256"], item["path"])
                             for _, item in rows)
            size, rev, path = ordered[rank]
            cases.append(dict(lang=lang, group=name, rank=rank, length=size, sha256=rev, path=path))
    check(len({r["sha256"] for r in cases}) == 10, "repeated sample")
    return cases


def fields(model):
    return dict(model=model_files(model), runner=hashfile(Path(__file__)), samples=fixed())


def command(model, cases, task):
    return [sys.executable, "-B", "-X", "utf8", str(HERE / "generator225.py"), str(model.resolve()),
            task, *(r["path"] for r in cases)]


def outputs(folder, task, cases):
    result = {}
    lines = (folder / (task + ".jsonl")).read_bytes().splitlines()
    for sample, line in zip(cases, lines, strict=True):
        raw = (ROOT / sample["path"]).read_bytes()
        rev = sample["sha256"]
        check(sha256(raw).hexdigest() == rev, "source changed")
        item = json.loads(line)
        check(line == canonical(item).encode(), "noncanonical output")
        result[rev] = decode(subset(raw.decode("utf-8-sig")), rev, task, item)
    return result


def stamp(folder, model, spec):
    receipts = {}
    for task in PASSES:
        record = json.loads((folder / (task + ".exit")).read_bytes())
        err = (folder / (task + ".stderr")).read_bytes()
        known = b"llama_context: n_ctx_seq (4096) < n_ctx_train (32768) -- the full capacity of the model will not be utilized"
        check(err.strip() in (b"", known), "unexpected generator diagnostics")
        expected = dict(command=command(model, spec["samples"], task), code=0,
                        stderr=sha256(err).hexdigest(), output=hashfile(folder / (task + ".jsonl")))
        check(canonical(expected) == canonical(record), "wrong process receipt")
        receipts[task] = record
    return dict(spec=spec, receipts=receipts)


class Projection(dict):
    """Bind retrieval to this exact generation receipt, including measured costs."""
    def __init__(self, data, stamp):
        super().__init__(data)
        self.stamp = stamp


def verified(folder, model):
    return verify_projection(folder, model, fields(model))


def verify_projection(folder, model, spec):
    check(json.loads((folder / "progress").read_bytes().splitlines()[-1]) == {"step": "complete"},
          "incomplete or stale generation")
    return validate_projection(folder, model, spec)


def validate_projection(folder, model, spec):
    sealed = json.loads((folder / "sealed.json").read_bytes())
    check(canonical(spec) == canonical(json.loads((folder / "inputs.json").read_bytes())) and
          canonical(sealed) == canonical(stamp(folder, model, spec)),
          "incomplete or stale generation")
    branches = {k: outputs(folder, k, spec["samples"]) for k in PASSES}
    check(canonical(sealed) == canonical(stamp(folder, model, spec)), "changed generation")
    data = {rev: {k: branches[k][rev] for k in PASSES} for rev in branches["extract"]}
    return Projection(data, sha256(canonical(sealed).encode()).hexdigest())


def collect(folder, model):
    folder.mkdir(parents=True, exist_ok=False)
    spec = fields(model)
    save(folder / "inputs.json", spec)
    observed = {folder / "inputs.json": hashfile(folder / "inputs.json")}
    with journal(folder / "progress") as emit:
        for task in PASSES:
            emit("running", task=task)
            cmd = command(model, spec["samples"], task)
            output = folder / (task + ".jsonl")
            error = folder / (task + ".stderr")
            with output.open("xb") as stream, error.open("xb") as err:
                proc = subprocess.run(cmd, cwd=ROOT, stdin=subprocess.DEVNULL,
                                      stdout=stream, stderr=err, timeout=2400)
            receipt = folder / (task + ".exit")
            observed.update({output: hashfile(output), error: hashfile(error)})
            save(receipt, dict(command=cmd, code=proc.returncode,
                               stderr=observed[error], output=observed[output]))
            observed[receipt] = hashfile(receipt)
            check(proc.returncode == 0, "generation failed")
            outputs(folder, task, spec["samples"])
            check(fields(model) == spec, "input drift")
        sealed = stamp(folder, model, spec)
        check(all(hashfile(path) == digest for path, digest in observed.items()), "changed generation")
        save(folder / "sealed.json", sealed)
        validate_projection(folder, model, fields(model))
        check(all(hashfile(path) == value for path, value in observed.items()), "changed generation")


@contextmanager
def receipt_guard():
    """Deny writes and replacement across passes on Windows, even if bytes would be restored."""
    versions = {}

    def version(path):
        info = path.stat()
        return info.st_dev, info.st_ino, info.st_ctime_ns, info.st_mtime_ns, info.st_size

    def hold(files):
        for path, digest in files.items():
            if sys.platform == "win32":
                import _winapi
                # FILE_SHARE_READ only. The read handle cannot be inherited by workers.
                handle = _winapi.CreateFile(str(path), _winapi.GENERIC_READ, 1, 0,
                                            _winapi.OPEN_EXISTING, 0, 0)
                stack.callback(_winapi.CloseHandle, handle)
            versions[path] = version(path)
            check(hashfile(path) == digest, "changed receipt before protection")

    def verify():
        check(all(version(path) == original for path, original in versions.items()),
              "changed receipt version")

    with ExitStack() as stack:
        try:
            yield hold, verify
        except PermissionError as error:
            if any(name and Path(name) in versions for name in (error.filename, error.filename2)):
                raise ValueError("changed protected receipt") from error
            raise


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("folder", type=Path)
    cli.add_argument("model", type=Path)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    (verified if args.check else collect)(args.folder, args.model)
