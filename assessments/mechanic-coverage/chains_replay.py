"""Replay frozen 1.5.3 and 1.6.0 readers against 1.5.2. ADR-0062."""
import argparse
from collections import Counter
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import context_replay as prior
from blind_gdd import canonical, checked, digest, parse, require, save
from local_kb.chain_source import chains
from local_kb.gameplay_source import parsing

old = prior.old
ROOT, LIB = old.ROOT, old.LIB
EDITIONS = {"1.5.3":(parsing,"gameplay_reader"),"1.6.0":(chains,"chain_reader")}
FILES = (*prior.FILES,LIB/"passage_layout.py",LIB/"gameplay_reader.py",
         LIB/"chain_evidence.py",LIB/"chain_reader.py")
PREVIOUS = "99fb9f9d153115d48e1986a747d52044656fc4f1a7106901a5451e62d5b2c3da"
HISTORY = "9f630ddc90b10d8b1c7399c46411a1f9a8c0090b2fed9899c1575223f8419831"
TWELVE = "8c002c2d4575171be6fb04a1d3825b6efacdaaf8126abeecd9f94f65c86a8542"
LAST = "32328075a4f65ff1dcb9ee2cc3d9a0244d5b53b4419d3fe1c7351f227f3005b4"
FIXED = "7f62782540ee97ac254bfa49e02946193448c7f2fd4157ba81428705a3485220"
SAMPLE = "8702863d1ecec93b4803d7590faea8d9358d0311101f4365eb819a4b7c424295"
PACKET = "7d391e3613d9813632dd5e8a52d615ba18e468b06925ed24e8d01d1b14aa2e12"


def fingerprint():
    files = [*FILES,LIB/"chain_source.py",LIB/"gameplay_source.py",Path(__file__),
             LIB.parent/"mechanic_retrieve.py",ROOT/"context_replay.py"]
    return dict(files={p.name:digest(p.read_bytes()) for p in files},
                projections={v:digest(canonical(make())) for v,(make,_) in EDITIONS.items()},
                previous=PREVIOUS,history=HISTORY,twelve=TWELVE,regression=FIXED,
                sources=SAMPLE,packet=PACKET)


def predict(data,lock,texts):
    edition = data["inference_version"]
    require(lock["projections"][edition]==digest(canonical(data)),"wrong projection")
    script = old.WORKER.replace("from document import","from "+EDITIONS[edition][1]+" import")
    with TemporaryDirectory() as folder:
        for path in FILES:
            blob = path.read_bytes()
            require(digest(blob)==lock["files"][path.name],"changed "+path.name)
            (Path(folder)/path.name).write_bytes(blob)
        request = canonical(dict(data=data,texts=texts),compact=True)
        worker = subprocess.run([sys.executable,"-I","-S","-B","-c",script],cwd=folder,
                                input=request,capture_output=True,timeout=900)
        require(worker.returncode==0,worker.stderr.decode("utf-8","replace")[-500:])
        results = parse(worker.stdout)
    require(texts and len(results)==len(texts),"incomplete predictions")
    return list(zip(*results,strict=True))


def validate(text,out,edition):
    shown = out["presentation"]
    require(shown["version"]==edition and shown["confirmation_required"],"confirmation lost")
    require(not out["h2_eligible"],"unauthorized activation")
    added = out.get("hybrid",{}).get("added",{})
    if out["gaps"] and added:
        require(out["gaps"]==["unresolved_loop"] and out["status"]=="unresolved"
                and not out["loops"] and all(k.startswith("guides/") for k in added),
                "expansion before hard gap")
    spans = [(x["start"],x["end"]) for x in shown["masked"]]
    require(all(0<=a<b<=len(text) for a,b in spans),"bad mask")
    doc = out["document"]
    report = doc.get("chains",{})
    require(edition=="1.6.0" or not report,"version leak")
    for hit in [*report.get("matches",{}).values(),*report.get("review_only",{}).values()]:
        require(0<hit["end"]-hit["start"]<=480 and hit["lines"]<=5,"chain outside window")
        proof = hit["evidence"]
        require(len(proof)>=3 and len({x["slot"] for x in proof})==len(proof),"invalid slots")
        end = hit["start"]
        for point in proof:
            lo = point["offset"]
            hi = lo+len(point["term"])
            require(end<=lo<hi<=hit["end"] and text[lo:hi]==point["term"],"wrong quotation")
            require(not any(lo<b and hi>a for a,b in spans),"masked evidence")
            end = hi
    for p in out["pairings"]:
        require(p["host_confirmation_required"] and not p["h2_eligible"],"unsafe combination")
    # Reuse the frozen technical-proof contract with its version field normalized.
    prior.validate(text,dict(out,presentation=dict(shown,version="1.5.2")))


def compare(data,name,texts,labels,baseline,predictions):
    result = old.compare(name,data,texts,labels,baseline,predictions)
    for mode,answers in zip(("folded","expanded"),predictions,strict=True):
        for t,row,out in zip(texts,result[mode]["rows"],answers,strict=True):
            validate(t,out,data["inference_version"])
            doc = out["document"]
            row["corroborated"] = sorted(doc["context"]["added"])
            row["chains"] = doc.get("chains",{})
    return result


def known(args):
    extra = old.batch(args.context,LAST,prior.PACKET)
    return dict(prior.known(args),round152=extra[:2])


def regression(result,texts,labels):
    fixed = checked(ROOT/"chains-regression.json",FIXED)
    mapping = {digest(t.encode()):v["loops"] for t,v in zip(texts,labels,strict=True)}
    before = result["previous"]["rows"]
    missing = {r["id"] for r in before if r["scores"]["loop"] is False}
    require(missing=={r["id"] for r in fixed} and len(fixed)==5,"changed miss list")
    summary = []
    for case in fixed:
        index = next(i for i,r in enumerate(before) if r["id"]==case["id"])
        require(mapping[case["id"]]==case["target"] and
                before[index]["loops"]==case["baseline"],"changed reference")
        info = dict(case)
        for mode in ("folded","expanded"):
            row = result[mode]["rows"][index]
            require(row["id"]==case["id"] and not set(row["loops"]) & set(case["excluded"]),
                    "false cue returned: "+case["project"])
            info[mode] = dict(loops=row["loops"],hit=row["scores"]["loop"],chains=row["chains"])
        summary.append(info)
    return summary


def history(args,data,lock):
    history = checked(args.baseline,HISTORY)
    previous = checked(args.previous,TWELVE)
    require(history["reader"]==previous["reader"]==PREVIOUS,"baseline mismatch")
    baseline = dict(history["cases"],round152=previous["cases"]["fresh"])
    runtime = old.blind.runtime()
    initial = old.prior.datasets(args.archives,*runtime[:2])
    held,excluded = old.rr.holdout(args.archives,runtime[0],initial)
    require(excluded==history["excluded"],"holdout drift")
    cases = {}
    sets = {**initial,**held,**known(args)}
    for name,(texts,labels) in sets.items():
        if name=="supported":
            continue
        pred = predict(data,lock,texts)
        for key in (("gdi","supported") if name=="gdi" else (name,)):
            cases[key] = compare(data,key,texts,sets[key][1],baseline[key]["expanded"],pred)
    require(cases.keys()==baseline.keys(),"missing comparison")
    controls = old.prior.replay.controls(data)
    require(len(controls)==24 and all(x["matched"] for x in controls),"control regressions")
    repairs = []
    for repair in history["repairs"]:
        rows = cases[repair["group"]]["expanded"]["rows"]
        row = next(r for r in rows if r["id"]==repair["id"])
        require(row["scores"]["loop"] and set(repair["lost"])<=set(row["loops"]),"lost GLB")
        repairs.append(row["id"])
    for mode in ("folded","expanded"):
        require(not any(r["loops"] or r["guides"] for r in cases["negatives"][mode]["rows"]),
                "false positives")
    return dict(cases=cases,excluded=excluded,controls=controls,repairs=repairs,
                fixed=regression(cases["round152"],*sets["round152"]))


def reference_view(data,texts,labels,answers):
    """Score the immutable old reader verbatim, retaining failed legacy assertions as failures."""
    rows,failures = [],[]
    for t,label,out in zip(texts,labels,answers,strict=True):
        key = digest(t.encode())
        prior.validate(t,out)
        try:
            old.verify(data,t,out)
        except ValueError as exc:
            require(str(exc)=="gap bypass" and data["inference_version"]=="1.5.2"
                    and out["status"]=="partial" and out["gaps"]
                    and out["hybrid"]["added"] and not out["h2_eligible"]
                    and not out["pairings"] and not any(s["settlement"] or s["initialize"]
                    or s["destroy"] for s in out["suggestions"]),"unsafe historical baseline")
            failures.append(dict(id=key,error=str(exc),gaps=out["gaps"]))
        rows.append(dict(id=key,loops=out["loops"],guides=out["guides"],gaps=out["gaps"],
                         status=out["status"],scores=old.prior.gdi_audit.transfer.score(out,label)))
    return dict(rows=rows,totals=old.prior.replay.totals([x["scores"] for x in rows]),
                validation_failures=failures)


def unseen(args,data,lock,reference):
    sources = checked(ROOT/"chains-sources.json",SAMPLE)
    packet = checked(args.batch/"manifest.json",PACKET)
    require(sorted(sources,key=lambda x:x["file"])==
            sorted(packet["sources"].values(),key=lambda x:x["file"]),"changed sources")
    texts,labels,kind = old.batch(args.batch,args.seal,PACKET)
    owners = {r["url"].split("/blob/")[0].casefold()
              for p in (args.seven,args.twelve,args.latest,args.context)
              for r in parse((p/"manifest.json").read_bytes())["sources"].values()}
    projects = {r["url"].split("/blob/")[0].casefold() for r in sources}
    require(projects.isdisjoint(owners) and len(texts)==len(projects)==24,"reused project")
    langs = Counter()
    seen = [t for docs,_ in known(args).values() for t in docs]
    for text in texts:
        row = packet["sources"][digest(text.encode())]
        old.blind.source_check(row["url"])
        require(not old.blind.overlap(text,seen),"overlap")
        seen.append(text)
        lang = "zh" if sum("\u4e00"<=c<="\u9fff" for c in text)>1200 else "en"
        require("("+lang+")" in row["coverage"],"language drift")
        langs[lang]+=1
    require(langs=={"zh":12,"en":12},"unbalanced sample")
    answers = prior.predict(reference[0],reference[1],texts)[1]
    baseline = reference_view(reference[0],texts,labels,answers)
    result = compare(data,"fresh",texts,labels,baseline,predict(data,lock,texts))
    return dict(cases={"fresh":result},kind=kind,seal=args.seal,languages=dict(langs))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--edition",choices=list(EDITIONS),required=True)
    cmd = parser.add_subparsers(dest="task",required=True)
    historic = cmd.add_parser("history",allow_abbrev=False)
    fresh = cmd.add_parser("fresh",allow_abbrev=False)
    for flag in ("archives","baseline","previous"):
        historic.add_argument("--"+flag,type=Path,required=True)
    fresh.add_argument("--batch",type=Path,required=True)
    fresh.add_argument("--seal",required=True)
    for mode in (historic,fresh):
        for flag in ("seven","twelve","latest","context","output"):
            mode.add_argument("--"+flag,type=Path,required=True)
    args = parser.parse_args()
    require(not args.output.exists(),"existing result")
    prior_data = prior.context()
    pin = checked(ROOT/"context-reader.json",PREVIOUS)
    require(prior.fingerprint(prior_data)==pin,"previous version changed")
    lock = parse((ROOT/"chains-reader.json").read_bytes())
    require(fingerprint()==lock,"reader drift")
    data = EDITIONS[args.edition][0]()
    if args.task=="history":
        output = history(args,data,lock)
    else:
        output = unseen(args,data,lock,(prior_data,pin))
    save(args.output,dict(output,reader=digest(canonical(lock)),edition=args.edition))


if __name__ == "__main__":
    main()
