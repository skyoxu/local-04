"""Frozen 1.5.0 whole-design comparison, development and unseen batches. ADR-0059."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import blind_gdd as blind
from blind_gdd import canonical, checked, digest, parse, prior, require, rr, save
from local_kb.document_source import document
from local_kb.pairing import proposal

ROOT = prior.ROOT
LIB = rr.SCRIPT.parent
SOURCES = (*prior.MODULES, rr.SCRIPT, LIB/"document.py", LIB/"document_passages.py")
SEVEN = "54f3dbb356603e76d11cf4377c8487e35c5548d60737441b19a18b93e5c6b1ca"
HISTORY = "1f4f76c2f98e6650093505d20d169a5d66a50af351917d832c9db00c6c0ac10b"
SAMPLE = "58e9f945855d2e020873f06bc687dabeab1293e6015e95d6fcb79c5785e82431"
PACKET = "e8007be66b82b3b4a6b59a20a6127880dee8243188c38aef8485d74db1cdcc44"
WORKER = """
import json, sys
sys.path.insert(0, ".")
from document import Reader
batch = json.loads(sys.stdin.buffer.read())
reader = Reader(batch["data"])
out = [[reader.read(t, flag) for flag in (False, True)] for t in batch["texts"]]
sys.stdout.buffer.write(json.dumps(out,allow_nan=False,sort_keys=True).encode())
"""


def fingerprint(data):
    files = [*SOURCES, LIB/"document_source.py", LIB.parent/"mechanic_document.py",
             ROOT/"blind_gdd.py", ROOT/"document_replay.py"]
    return dict(files={p.name:digest(p.read_bytes()) for p in files},
                projection=digest(canonical(data)), prior=blind.READER, new_packet=PACKET,
                old_labels=SEVEN, new_sources=SAMPLE, baseline=HISTORY)


def predict(data, lock, texts):
    require(texts and all(t and isinstance(t,str) for t in texts), "empty batch")
    with TemporaryDirectory() as folder:
        for file in SOURCES:
            blob = file.read_bytes()
            require(digest(blob) == lock["files"][file.name], "changed "+file.name)
            (Path(folder)/file.name).write_bytes(blob)
        payload = canonical(dict(data=data, texts=texts),compact=True)
        p = subprocess.run([sys.executable,"-I","-S","-B","-c",WORKER],cwd=folder,
                           input=payload,capture_output=True,timeout=600)
        require(p.returncode==0, p.stderr.decode("utf8","replace")[-500:])
        answers = parse(p.stdout)
    require(len(answers)==len(texts), "incomplete result")
    return list(zip(*answers,strict=True))


def verify(data, text, out):
    prior.validate(data,out,out,text)
    trace = out["document"]
    require(len(text)==trace["scanned"] and len(set(out["loops"]))==len(out["loops"]),
            "bad document trace")
    require(out["guide_refs"] == {k:data["guides"][k]["ref"] for k in out["guides"]},
            "guide drift")
    for key,hit in trace["promoted"].items():
        require(key in out["loops"] and len(hit["evidence"])>=2,"invalid evidence key")
        for entry in hit["evidence"]:
            pos = entry["offset"]
            require(0 <= hit["start"] <= pos < hit["end"] <= len(text) and
                    text.startswith(entry["term"],pos), "invalid evidence span")
    if out["gaps"]:
        require(not out["pairings"] and all(not (s["settlement"] or s["initialize"] or s["destroy"])
                for s in out["suggestions"]), "unresolved binding")
    else:
        require([s["root"] for s in out["suggestions"]] == [out["references"][k] for k in out["loops"]],
                "stale root")
        require(all(p==proposal(data,p["request"]) for p in out["pairings"]), "stale pairing")
    require(all(data["items"][k]["role"]=="loop" for k in out["loops"]), "support promoted")


def view(name, data, texts, labels, answers):
    result = prior.summarize(name,data,texts,labels,answers,answers)
    for row,answer in zip(result["rows"],answers,strict=True):
        row["added"] = sorted(row["added"])
        row["promoted"] = sorted(answer["document"]["promoted"])
        row["displaced"] = answer["document"]["displaced"]
        row["gaps"] = answer["gaps"]
        row["withheld"] = answer["document"]["withheld"]
    return result


def compare(name, data, texts, labels, baseline, predictions):
    result = {"previous":baseline}
    require([digest(t.encode()) for t in texts] == [r["id"] for r in baseline["rows"]],
            "wrong baseline input")
    for key, rows in zip(("folded","expanded"),predictions,strict=True):
        for text,out in zip(texts,rows,strict=True):
            require(out["presentation"]["view"] == ("rules" if key=="folded" else "expanded"),
                    "wrong review mode")
            verify(data,text,out)
        result[key] = view(name,data,texts,labels,rows)
    print(name,result["expanded"]["totals"],flush=True)
    return result


def batch(folder, seal, expected):
    sealed = checked(folder/"sealed.json",seal)
    if expected:
        require(sealed["batch"] == expected,"wrong fresh batch")
    docs = blind.load_batch(folder,sealed["batch"])
    require(docs.keys()==sealed["labels"].keys() and sealed["kind"] in ("pilot","human"),
            "wrong label set")
    return list(docs.values()), [sealed["labels"][k] for k in docs], sealed["kind"]


def baseline_answers(texts, labels, runtime):
    answers = rr.predict(runtime[0],texts,runtime[1],runtime[2])
    return rr.compare("full_design",runtime[0],texts,labels,answers)["expanded"]


def history(args, data, lock, runtime):
    baseline = checked(args.baseline,HISTORY)["cases"]
    old = prior.datasets(args.archives,runtime[0],runtime[1])
    held,excluded = rr.holdout(args.archives,runtime[0],old)
    results = {}
    for name,(texts,labels) in {**old,**held}.items():
        if name=="supported":
            continue
        pred = predict(data,lock,texts)
        results[name] = compare(name,data,texts,labels,baseline[name]["expanded"],pred)
        if name=="gdi":
            results["supported"] = compare("supported",data,texts,old["supported"][1],
                                           baseline["supported"]["expanded"],pred)
    texts,labels,kind = batch(args.seven,SEVEN,None)
    results["seven"] = compare("seven",data,texts,labels,baseline_answers(texts,labels,runtime),
                               predict(data,lock,texts))
    return dict(cases=results,excluded=excluded,seven_kind=kind,controls=prior.replay.controls(data))


def fresh(args, data, lock, runtime):
    manifest = checked(args.batch/"manifest.json",PACKET)
    rows = checked(ROOT/"document-sources.json",SAMPLE)
    require(sorted(rows,key=lambda x:x["file"]) ==
            sorted(manifest["sources"].values(),key=lambda x:x["file"]), "wrong material")
    texts,labels,kind = batch(args.batch,args.seal,PACKET)
    old,_,_ = batch(args.seven,SEVEN,None)
    previous = checked(args.seven/"manifest.json",checked(args.seven/"sealed.json",SEVEN)["batch"])
    owners = {x["url"].split("/blob/")[0] for x in previous["sources"].values()}
    require(len(texts)==len(rows)==12 and all(x["url"].split("/blob/")[0] not in owners
            for x in rows) and not any(blind.overlap(t,old) for t in texts), "reused content")
    results = compare("fresh",data,texts,labels,baseline_answers(texts,labels,runtime),
                      predict(data,lock,texts))
    return dict(cases={"fresh":results},kind=kind,seal=args.seal)


def main():
    cli = argparse.ArgumentParser(allow_abbrev=False)
    cmd = cli.add_subparsers(dest="task",required=True)
    old = cmd.add_parser("history")
    old.add_argument("--archives",type=Path,required=True)
    old.add_argument("--baseline",type=Path,required=True)
    new = cmd.add_parser("fresh")
    new.add_argument("--batch",type=Path,required=True)
    new.add_argument("--seal",required=True)
    for sub in (new,old):
        sub.add_argument("--seven",type=Path,required=True)
        sub.add_argument("--output",type=Path,required=True)
    args = cli.parse_args()
    require(not args.output.exists(),"existing result")
    runtime = blind.runtime()
    data = document()
    lock = parse((ROOT/"document-reader.json").read_bytes())
    require(fingerprint(data)==lock,"document reader drift")
    result = (history if args.task=="history" else fresh)(args,data,lock,runtime)
    save(args.output,dict(result,reader=digest(canonical(lock))))


if __name__ == "__main__":
    main()
