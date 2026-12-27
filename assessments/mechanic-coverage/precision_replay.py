"""Reproduce 1.5.1 history or compare one independently sealed batch. ADR-0060."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import document_replay as old
from blind_gdd import canonical, checked, digest, parse, require, save
from local_kb.precision_source import precision

ROOT = old.ROOT
LIB = old.LIB
FILES = (*old.SOURCES, LIB/"precision_context.py", LIB/"precision.py")
PREVIOUS = "b604f66c13cf3141dcc274e8c9b4908d99d5ff29f9e79512f43eca2cd79a4ab3"
HISTORY = "58f860302544cf63ab1f4d7670eef71b4996ded7fd015e450a12842ecb437799"
TWELVE = "4319b88dba8f24b3a2b2f8b97066f8bb29b44e997afd3dbccce2fce1e75fff92"
SAMPLE = "b5b59df537c23530357a34ba897c56424668c0a0d057d5604c336009f01f0632"
PACKET = "dadd428fd585cc3a460378d094c18cf80dabdf139b550966778780f759f3656f"
WORKER = old.WORKER.replace("from document import Reader","from precision import Reader")


def fingerprint(data):
    files = [*FILES, LIB/"precision_source.py", LIB.parent/"mechanic_search.py", Path(__file__)]
    return dict(files={p.name:digest(p.read_bytes()) for p in files},
                projection=digest(canonical(data)), previous=PREVIOUS, history=HISTORY,
                twelve=TWELVE, sources=SAMPLE, packet=PACKET)


def predict(data, lock, texts):
    require(texts and all(isinstance(t,str) and t for t in texts), "invalid text batch")
    with TemporaryDirectory() as folder:
        for path in FILES:
            blob = path.read_bytes()
            require(digest(blob)==lock["files"][path.name],"changed "+path.name)
            (Path(folder)/path.name).write_bytes(blob)
        request = canonical(dict(data=data,texts=texts),compact=True)
        worker = subprocess.run([sys.executable,"-I","-S","-B","-c",WORKER], cwd=folder,
                                input=request, capture_output=True, timeout=600)
        require(worker.returncode==0,worker.stderr.decode("utf-8","replace")[-500:])
        results = parse(worker.stdout)
    require(len(results)==len(texts),"incomplete predictions")
    return list(zip(*results,strict=True))


def validate(text, result):
    shown = result["presentation"]
    require(shown["version"]=="1.5.1" and shown["confirmation_required"],"confirmation lost")
    spans = [(s["start"],s["end"]) for s in shown["masked"] if s["reason"]=="technical"]
    require(all(0<=a<b<=len(text) for a,b in spans),"invalid mask")
    for hit in result["document"]["promoted"].values():
        for evidence in hit["evidence"]:
            start = evidence["offset"]
            end = start+len(evidence["term"])
            require(not any(start < b and end > a for a,b in spans),"technical evidence")
    for p in result["pairings"]:
        require(p["host_confirmation_required"] and not p["h2_eligible"],"unsafe handoff")


def compare(data, lock, name, texts, labels, baseline, predictions=None):
    results = predictions if predictions is not None else predict(data,lock,texts)
    require(len(results)==2,"missing review mode")
    for text, rules, expanded in zip(texts,*results,strict=True):
        require(rules["presentation"]["masked"]==expanded["presentation"]["masked"],"mask drift")
        require("hybrid" not in rules,"leaked expansion")
        for answer in (rules,expanded):
            validate(text,answer)
    return old.compare(name,data,texts,labels,baseline,results)


def known(args):
    previous = checked(args.twelve/"sealed.json",
                       "83649b29fb27b9ed199fe2cf68d16e0842ba3f3b74abcb2bb9b95f142dc7878e")
    require(previous["batch"]==old.PACKET,"wrong preceding batch")
    seven = old.batch(args.seven,old.SEVEN,None)
    twelve = old.batch(args.twelve,digest(canonical(previous)),old.PACKET)
    return {"seven":seven[:2],"twelve":twelve[:2]}


def history(args, data, lock, runtime):
    history = checked(args.baseline,HISTORY)
    preceding = checked(args.previous,TWELVE)
    require(history["reader"]==preceding["reader"]==PREVIOUS,"changed base version")
    baseline = dict(history["cases"],twelve=preceding["cases"]["fresh"])
    initial = old.prior.datasets(args.archives,*runtime[:2])
    held,excluded = old.rr.holdout(args.archives,runtime[0],initial)
    require(excluded==history["excluded"],"holdout drift")
    results = {}
    for name,(texts,labels) in {**initial,**held,**known(args)}.items():
        if name=="supported":
            continue
        pred = predict(data,lock,texts)
        results[name] = compare(data,lock,name,texts,labels,baseline[name]["expanded"],pred)
        if name=="gdi":
            results["supported"] = compare(data,lock,"supported",texts,initial["supported"][1],
                                           baseline["supported"]["expanded"],pred)
    require(results.keys()==baseline.keys(),"missing suite")
    controls = old.prior.replay.controls(data)
    require(len(controls)==24 and all(x["matched"] for x in controls),"compatibility failed")
    return dict(cases=results,excluded=excluded,controls=controls)


def check_scope(rows, earlier, texts):
    owners = {r["url"].casefold().split("/blob/")[0] for r in earlier}
    projects = {r["url"].casefold().split("/blob/")[0] for r in rows}
    require(len(rows)==len(texts)==len(projects)==12 and projects.isdisjoint(owners),
            "previous or repeated project")
    for row in rows:
        old.blind.source_check(row["url"])


def unseen(args, data, lock, previous):
    rows = checked(ROOT/"precision-sources.json",SAMPLE)
    manifest = checked(args.batch/"manifest.json",PACKET)
    require(sorted(rows,key=lambda x:x["file"])==
            sorted(manifest["sources"].values(),key=lambda x:x["file"]),"wrong source list")
    texts,labels,kind = old.batch(args.batch,args.seal,PACKET)
    earlier = [row for b in (args.seven,args.twelve)
               for row in parse((b/"manifest.json").read_bytes())["sources"].values()]
    seen = [text for documents,_ in known(args).values() for text in documents]
    check_scope(rows,earlier,texts)
    for text in texts:
        require(not old.blind.overlap(text,seen),"overlap with another manuscript")
        seen.append(text)
    reference = old.predict(previous[0],previous[1],texts)[1]
    for text,answer in zip(texts,reference,strict=True):
        old.verify(previous[0],text,answer)
    baseline = old.view("fresh",previous[0],texts,labels,reference)
    result = compare(data,lock,"fresh",texts,labels,baseline)
    return dict(cases={"fresh":result},seal=args.seal,kind=kind)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    modes = parser.add_subparsers(dest="task",required=True)
    prior = modes.add_parser("history",allow_abbrev=False)
    fresh = modes.add_parser("fresh",allow_abbrev=False)
    for flag in ("archives","baseline","previous"):
        prior.add_argument("--"+flag,type=Path,required=True)
    fresh.add_argument("--batch",type=Path,required=True)
    fresh.add_argument("--seal",required=True)
    for mode in (prior,fresh):
        for flag in ("seven","twelve","output"):
            mode.add_argument("--"+flag,type=Path,required=True)
    args = parser.parse_args()
    require(not args.output.exists(),"existing result")
    runtime = old.blind.runtime()
    base = old.document()
    earlier = checked(ROOT/"document-reader.json",PREVIOUS)
    require(old.fingerprint(base)==earlier,"old reader drift")
    data = precision()
    lock = parse((ROOT/"precision-reader.json").read_bytes())
    require(fingerprint(data)==lock,"precision reader drift")
    if args.task=="history":
        result = history(args,data,lock,runtime)
    else:
        result = unseen(args,data,lock,(base,earlier))
    save(args.output,dict(result,reader=digest(canonical(lock))))


if __name__ == "__main__":
    main()
