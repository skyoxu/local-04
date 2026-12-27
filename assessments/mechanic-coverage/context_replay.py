"""Reproduce 1.5.2 history or compare one independently sealed batch. ADR-0061."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import document_replay as old
import precision_replay as prior
from blind_gdd import canonical, checked, digest, parse, require, save
from local_kb.context_source import context

ROOT = old.ROOT
LIB = old.LIB
FILES = (*prior.FILES, LIB/"context_evidence.py", LIB/"context_reader.py")
PREVIOUS = "eaedc3902c840fbd3de33964b3b101d7cec3640921097496178fd1f1492b4147"
HISTORY = "e2d3df56191e749d0bf946d6656328a6a828e269ee95dc6b10c509b53b0a9e33"
TWELVE = "44e31dd890c3af6a982f69ef515a48f42d902e17c4a9036253f08a9fb421e10b"
SAMPLE = "da2b8e250f57e73f2c29216d592eefad350b0b155bf8beb555b3289c3ad86921"
PACKET = "d4d9012ba2b7c98fa3f5e100372303623dfee90140f41ce3a32df441fd710ce5"
WORKER = old.WORKER.replace("from document import Reader","from context_reader import Reader")


def fingerprint(data):
    files = [*FILES, LIB/"context_source.py", Path(__file__)]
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
    require(shown["version"]=="1.5.2" and shown["confirmation_required"],"confirmation lost")
    spans = {(s["start"],s["end"]) for s in shown["masked"] if s["reason"]=="technical"}
    require(all(0<=a<b<=len(text) for a,b in spans),"invalid mask")
    trace = result["document"]["context"]
    extra = trace["added"]
    require(result["loops"]==trace["prior_loops"]+list(extra) or
            (result["loops"][:len(trace["prior_loops"])]==trace["prior_loops"] and
             set(result["loops"][len(trace["prior_loops"]):])==set(extra)), "replaced a prior")
    require(result["guides"][:len(trace["prior_guides"])]==trace["prior_guides"],"lost guide")
    require(not extra or (not result["gaps"] and not result["ambiguous"]
            and result["retrieval"]["needs_clarification"]),"binding guard bypass")
    for key,hit in extra.items():
        a,b = hit["start"],hit["end"]
        require(0<=a<b<=len(text) and len(hit["evidence"])>=2,"invalid context")
        require(hit["evidence"]==result["evidence"][key],"unlinked context")
        for marker in hit["identifiers"]:
            lo,hi = marker["start"],marker["end"]
            require((lo,hi) in spans and a<=lo<hi<=b and
                    marker["name"] in text[lo:hi].casefold(),"unmasked marker")
        if not hit["identifiers"]:
            require(len(hit["evidence"])>=3,"unconfirmed behavior")
    for hit in [*extra.values(),*result["document"]["promoted"].values()]:
        for ev in hit["evidence"]:
            lo = ev["offset"]
            hi = lo+len(ev["term"])
            require(hit["start"]<=lo<hi<=hit["end"] and text[lo:hi]==ev["term"],"wrong evidence")
            require(not any(lo<b and hi>a for a,b in spans),"technical value used as prose")
    for pair in result["pairings"]:
        require(pair["host_confirmation_required"] and not pair["h2_eligible"],"unsafe handoff")


def compare(data, lock, name, texts, labels, baseline, predictions=None):
    results = predictions if predictions is not None else predict(data,lock,texts)
    require(len(results)==2,"missing review mode")
    for text, rules, expanded in zip(texts,*results,strict=True):
        require(rules["presentation"]["masked"]==expanded["presentation"]["masked"],"mask drift")
        require("hybrid" not in rules,"leaked expansion")
        for answer in (rules,expanded):
            validate(text,answer)
    output = old.compare(name,data,texts,labels,baseline,results)
    for mode,answers in zip(("folded","expanded"),results,strict=True):
        for row,answer in zip(output[mode]["rows"],answers,strict=True):
            trace = answer["document"]["context"]
            row["corroborated"] = sorted(trace["added"])
    for prev,now in zip(baseline["rows"],output["expanded"]["rows"],strict=True):
        for field in ("loops","guides"):
            require(prev[field]==now[field][:len(prev[field])],"lost earlier "+field)
    return output


def known(args):
    extra = old.batch(args.latest,"7ed7cb15468d3949163109f3171487fdffde49ae1ffd81ec5de2a5510e81692f",
                      prior.PACKET)
    return dict(prior.known(args),round151=extra[:2])


def recoveries(previous, results):
    changes = []
    for name in ("full","glb"):
        v = previous["cases"][name]
        for first,second,last in zip(v["previous"]["rows"],v["expanded"]["rows"],
                                     results[name]["expanded"]["rows"],strict=True):
            if not first["scores"]["loop"] or second["scores"]["loop"]:
                continue
            require(first["id"]==second["id"]==last["id"],"unpaired loss")
            lost = set(first["loops"])-set(second["loops"])
            changes.append(dict(group=name,id=first["id"],lost=sorted(lost),
                                restored=bool(last["scores"]["loop"] and lost<=set(last["loops"])),
                                first_kept=not first["scores"]["first_loop"] or last["scores"]["first_loop"],
                                guide_kept=not first["scores"]["guide"] or last["scores"]["guide"]))
    require(len(changes)==5,"unexpected loss count")
    return changes


def history(args, data, lock, runtime):
    history = checked(args.baseline,HISTORY)
    preceding = checked(args.previous,TWELVE)
    require(history["reader"]==preceding["reader"]==PREVIOUS,"changed base version")
    baseline = dict(history["cases"],round151=preceding["cases"]["fresh"])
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
    return dict(cases=results,excluded=excluded,controls=controls,repairs=recoveries(history,results))


def unseen(args, data, lock, previous):
    rows = checked(ROOT/"context-sources.json",SAMPLE)
    manifest = checked(args.batch/"manifest.json",PACKET)
    require(sorted(rows,key=lambda x:x["file"])==
            sorted(manifest["sources"].values(),key=lambda x:x["file"]),"wrong source list")
    texts,labels,kind = old.batch(args.batch,args.seal,PACKET)
    earlier = [row for b in (args.seven,args.twelve,args.latest)
               for row in parse((b/"manifest.json").read_bytes())["sources"].values()]
    seen = [text for documents,_ in known(args).values() for text in documents]
    prior.check_scope(rows,earlier,texts)
    for text in texts:
        require(not old.blind.overlap(text,seen),"overlap with another manuscript")
        seen.append(text)
    reference = prior.predict(previous[0],previous[1],texts)[1]
    for text,answer in zip(texts,reference,strict=True):
        old.verify(previous[0],text,answer)
        prior.validate(text,answer)
    baseline = old.view("fresh",previous[0],texts,labels,reference)
    result = compare(data,lock,"fresh",texts,labels,baseline)
    return dict(cases={"fresh":result},seal=args.seal,kind=kind)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    modes = parser.add_subparsers(dest="task",required=True)
    history_mode = modes.add_parser("history",allow_abbrev=False)
    fresh = modes.add_parser("fresh",allow_abbrev=False)
    for flag in ("archives","baseline","previous"):
        history_mode.add_argument("--"+flag,type=Path,required=True)
    fresh.add_argument("--batch",type=Path,required=True)
    fresh.add_argument("--seal",required=True)
    for mode in (history_mode,fresh):
        for flag in ("seven","twelve","latest","output"):
            mode.add_argument("--"+flag,type=Path,required=True)
    args = parser.parse_args()
    require(not args.output.exists(),"existing result")
    runtime = old.blind.runtime()
    require(old.fingerprint(old.document())==checked(ROOT/"document-reader.json",prior.PREVIOUS),
            "old reader drift")
    base = prior.precision()
    earlier = checked(ROOT/"precision-reader.json",PREVIOUS)
    require(prior.fingerprint(base)==earlier,"previous reader drift")
    data = context()
    lock = parse((ROOT/"context-reader.json").read_bytes())
    require(fingerprint(data)==lock,"context reader drift")
    if args.task=="history":
        result = history(args,data,lock,runtime)
    else:
        result = unseen(args,data,lock,(base,earlier))
    save(args.output,dict(result,reader=digest(canonical(lock))))


if __name__ == "__main__":
    main()
