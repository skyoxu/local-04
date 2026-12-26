"""Pinned same-draft coverage replay and evidence generation. ADR-0053."""
import argparse
import gzip
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "kb/tool"))
from local_kb.contracts import canonical, digest, parse, require
from local_kb.inference_source import prepare, project

LABELS = "325bafc4f913c252a8c594fbbc92a4e95b04ba4dba6b3bc03b5845de8f04f2a1"
TEXTS = "0278671dfea3b8eec992c56718a8c64f0456b07e94ff26586e0de8019dae020f"
ENGINE = HERE.parents[1] / "kb/tool/local_kb/screening.py"


def run_worker(data, texts, mode):
    with TemporaryDirectory() as tmp:
        code = ENGINE.read_bytes()
        path = Path(tmp) / "worker.py"
        path.write_bytes(code)
        request = dict(mode=mode, texts=texts, data=data)
        p = subprocess.run([sys.executable, "-I", "-B", "-S", str(path)], cwd=tmp,
                           input=canonical(request, compact=True), capture_output=True, timeout=180)
        if p.returncode:
            raise ValueError(p.stderr.decode("utf-8", "replace")[-600:])
        answers = parse(p.stdout)
        require(len(answers) == len(texts), "incomplete predictions")
    return answers


def score(answer, ref, data):
    candidates = [n for n in answer["loops"] if n in ref["loops"]]
    matched = [data["items"][n]["profile"] for n in candidates]
    exists = set(data["items"]).intersection(ref["loops"])
    return dict(first_guide=bool(set(answer["guides"][:1]).intersection(ref["guides"])),
                first_loop=bool(set(answer["loops"][:1]).intersection(ref["loops"])),
                guide=bool(set(answer["guides"]).intersection(ref["guides"])),
                loop=bool(matched), available=bool(exists),
                topology=any(x["space"]["topology"] == ref["space"] for x in matched),
                complete_axes=any(len(x) == 8 for x in matched),
                secondary=None if ref["aux"] == "-" else ref["aux"] in answer["related"],
                gap_flag=None if exists else bool(set(answer["gaps"]).intersection(ref["loops"])))


def totals(records):
    return {name: [sum(r[name] is True for r in records),
                   sum(r[name] is not None for r in records)] for name in records[0]}



def controls(data):
    from local_kb.screening import assemble
    tests = parse((HERE / "compatibility.json").read_bytes())
    cases = []
    for probe in tests:
        result = assemble(data, probe["members"], probe.get("phases"), probe.get("bindings"))
        detected = {e[0] for e in result["conflicts"]}
        detected.update(gap.split(":")[0] for gap in result["gaps"])
        if result["status"] == "review":
            detected.add("review")
        cases.append(dict(expected=probe["expected"], detected=sorted(detected),
                          matched=probe["expected"] in detected))
    require(len(cases) == 24 and all(x["matched"] for x in cases), "compatibility regression")
    return cases


def replay():
    blob, gold = (HERE / "gdds.json.gz").read_bytes(), (HERE / "reference.json").read_bytes()
    require(digest(blob) == TEXTS and digest(gold) == LABELS, "corpus drift")
    texts, labels = parse(gzip.decompress(blob)), parse(gold)
    require(len(texts) == len(labels) == 100 and len({x["sha256"] for x in labels}) == 100,
            "missing or duplicate GDD")
    require(all(digest(t.encode()) == r["sha256"] for t,r in zip(texts,labels)), "source drift")
    results = dict(texts=TEXTS, labels=LABELS, engine=digest(ENGINE.read_bytes()), h2_eligible=False)
    for mode, data in (("baseline", project()), ("infer", prepare())):
        answers = run_worker(data, texts, mode)
        records = [score(a, r, data) for a,r in zip(answers, labels)]
        results[mode] = dict(pin=data.get("inference_sha256", data["manifest_sha256"]),
                             totals=totals(records), big=totals(records[:50]), small=totals(records[50:]),
                             cases=[dict(path=r["path"], scores=s, output=a)
                                    for r,s,a in zip(labels,records,answers)])
    results["controls"] = controls(data)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = replay()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as f:
        f.write(canonical(result))
    print(json.dumps({k: result[k]["totals"] for k in ("baseline","infer")}))
