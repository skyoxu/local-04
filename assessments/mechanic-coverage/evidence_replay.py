"""Paired replay of evidence-aware whole-document candidates. ADR-0065."""
import argparse
import os
from collections import Counter
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import scope_replay as prior
from blind_gdd import canonical,checked,digest,parse,require,save
from local_kb.evidence_source import evidence

old = prior.old
ROOT,LIB = old.ROOT,old.LIB
FILES = (*prior.FILES,LIB/"evidence_reader.py",LIB/"evidence_filter.py")
PREVIOUS = "9c07f68b296dc2fc99f0cc22ef01f376a6351a56f6454d1992cfc8e17c21ef56"
HISTORY = "fadc4e6ac2f504890ca287f7c0268baf68e28cbe26302fbf05c71b7ce36d20bb"
RECENT = "3d0c778bb6f6762175ae5f33e617f1801c70b9217a9a5174c22e30809fe72f2f"
LAYER = "2111e607cef98d26877aec30062cfd70474485bc54cb6dfffb0197e160d80c95"
LAST = "680bee91954cd14032e5fb0e852b086fae299bdc3a8a965710c9dc181fd3544b"
SECOND = "870d2b0a28699a4a8386b031dd9c4b8a5f312df17e8ade2bafc9ada3bcdca548"
SAMPLE = "38927508559c9c87f081945876877b7e2774caf7877fef01e3c53fbe63d13873"
PACKET = "85f914cb036bada00a75b41395755dbda472183258d0def855bf59f834cd17a3"
STRATA = "d33320ae2cfdb68af7b7d171a03fc3e7f1d8ff25dbe9d8c77d78b4ad30165b93"
CONTROLS = "a4da0f2994a162eed9d7cb8bee0b959d66d87a03a21f1a14df598cf6a9ab8aa6"
STRATA_PACKET = "d056301c243cfaf8d17b65866c09d388ed9eba57b820cf91399a740b750e10db"
TARGETS = {"draw_path":[8002,8081],
           "vehicle":[9309,9337],
           "auto":[7097,7066],
           "melee":[7168,7082],
           "turn_combat":[6046,7147],
           "constraints":[7193,9031]}


def fingerprint():
    files = [*FILES,LIB/"evidence_source.py",LIB.parent/"mechanic_evidence.py",Path(__file__),
             ROOT/"scope_replay.py",ROOT/"roles_replay.py",
             ROOT/"chains_replay.py",ROOT/"blind_gdd.py",ROOT/"document_replay.py"]
    return dict(files={p.name:digest(p.read_bytes()) for p in files},
                projection=digest(canonical(evidence())),previous=PREVIOUS,history=HISTORY,
                recent=RECENT,labels=LAST,sources=SAMPLE,packet=PACKET,targets=TARGETS,
                strata=STRATA,strata_packet=STRATA_PACKET,layer=LAYER,second=SECOND,
                controls=CONTROLS)


def predict(data,lock,texts):
    require(digest(canonical(data))==lock["projection"],"projection drift")
    script = old.WORKER.replace("from document import","from evidence_reader import")
    with TemporaryDirectory() as folder:
        for p in FILES:
            blob = p.read_bytes()
            require(digest(blob)==lock["files"][p.name],"reader changed")
            (Path(folder)/p.name).write_bytes(blob)
        request = canonical(dict(data=data,texts=texts),compact=True)
        worker = subprocess.run([sys.executable,"-I","-S","-B","-c",script],cwd=folder,
                                input=request,capture_output=True,timeout=1200)
        require(worker.returncode==0,worker.stderr.decode("utf-8","replace")[-500:])
        results = parse(worker.stdout)
    require(texts and len(results)==len(texts),"missing results")
    return list(zip(*results,strict=True))


def validate(text,out,data):
    shown = out["presentation"]
    require(shown["version"]==data["inference_version"]=="1.6.3","wrong version")
    prior.validate(text,dict(out,presentation=dict(shown,version="1.6.2")),
                   dict(data,inference_version="1.6.2"))
    trace = out["document"]
    review = trace.get("precision")
    if not review:
        require(out["gaps"],"missing evidence audit")
        return
    invalid = set(review["rejected"])
    active = set(out["loops"]+out["related"]) | set(out["references"]) | set(trace["promoted"])
    require(not invalid & active,"rejected mechanism still present")
    for key,item in review["rejected"].items():
        require(item["evidence"] and "items/"+key not in out.get("hybrid",{}).get("added",{}),
                "unexplained removal")
        for e in item["evidence"]:
            require(text.startswith(e["term"],e["offset"]),"bad rejection span")
    for key,rule in review["supported"].items():
        hit = trace["roles"]["matches"][key]
        require(rule in data["evidence_rules"] and hit["chain"]==rule,"missed proof")
    for key,change in review["retained"].items():
        require(key in review["supported"] and change["after"]>change["before"] and
                trace["weighting"][key]["role"]=="detail","unjustified recovery")


def compare(data,lock,name,texts,labels,baseline,predictions=None):
    answers = predictions if predictions is not None else predict(data,lock,texts)
    result = old.compare(name,data,texts,labels,baseline,answers)
    for mode,outputs in zip(("folded","expanded"),answers,strict=True):
        for text,row,out in zip(texts,result[mode]["rows"],outputs,strict=True):
            validate(text,out,data)
            row["precision"] = out["document"].get("precision",{})
            row["scope"] = out["document"]["scope"]
            row["roles"] = out["document"]["roles"]
            row["questions"] = out["retrieval"]["questions"]
    return result


def known(args):
    extra = old.batch(args.scope,LAST,prior.PACKET)
    other = old.batch(args.layer,SECOND,prior.STRATA_PACKET)
    return dict(prior.known(args),round162=extra[:2],layer162=other[:2])


def history(args,data,lock):
    history = checked(args.baseline,HISTORY)
    previous = checked(args.previous,RECENT)
    layer = checked(args.stratified,LAYER)
    require(history["reader"]==previous["reader"]==layer["reader"]==PREVIOUS,"wrong baseline")
    baseline = dict(history["cases"],round162=previous["cases"]["fresh"],layer162=layer["cases"]["fresh"])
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
            cases[key] = compare(data,lock,key,texts,sets[key][1],baseline[key]["expanded"],pred)
    require(cases.keys()==baseline.keys(),"missing comparison")
    tests = checked(ROOT/"compatibility.json",CONTROLS)
    controls = old.prior.replay.controls(data)
    require(tests==checked(ROOT/"compatibility.json",CONTROLS) and
            controls==history["controls"],"compatibility data changed")
    require(len(controls)==24 and all(x["matched"] for x in controls),"control regressions")
    return dict(cases=cases,excluded=excluded,controls=controls,
                fixed=prior.verify_fixed(cases,history),repairs=history["repairs"])


def unseen(args,data,lock,previous):
    prefix,sample,pin,count = ("evidence-strata",STRATA,STRATA_PACKET,12) if args.strata else (
                                "evidence",SAMPLE,PACKET,24)
    sources = checked(ROOT/(prefix+"-sources.json"),sample)
    packet = checked(args.batch/"manifest.json",pin)
    require(sorted(sources,key=lambda x:x["file"])==
            sorted(packet["sources"].values(),key=lambda x:x["file"]),"changed source")
    texts,labels,kind = old.batch(args.batch,args.seal,pin)
    folders = [args.seven,args.twelve,args.latest,args.context,args.chains,args.roles,args.scope,args.layer]
    seen = [t for docs,_ in known(args).values() for t in docs]
    require(len(seen)==127,"missing earlier projects")
    if args.strata:
        require(args.natural,"missing natural sample")
        seen.extend(old.blind.load_batch(args.natural,PACKET).values())
        folders.append(args.natural)
    used = {s["url"].split("/blob/")[0].casefold()
            for p in folders for s in parse((p/"manifest.json").read_bytes())["sources"].values()}
    projects = {s["url"].split("/blob/")[0].casefold() for s in sources}
    owners = {s["project"].split("/")[0].casefold() for s in sources}
    require(len(texts)==len(projects)==len(owners)==count and projects.isdisjoint(used),
            "reused project")
    langs = Counter()
    for t in texts:
        row = packet["sources"][digest(t.encode())]
        old.blind.source_check(row["url"])
        require(not old.blind.overlap(t,seen),"overlap")
        seen.append(t)
        lang = "zh" if sum("\u4e00"<=c<="\u9fff" for c in t)>=1200 else "en"
        require("("+lang+")" in row["coverage"],"language drift")
        langs[lang]+=1
    if not args.strata:
        require(langs=={"zh":12,"en":12},"unbalanced sample")
    old.blind.runtime()  # Includes the shared scoring code used by both editions.
    reference = prior.scope()
    outputs = prior.predict(reference,previous,texts)[1]
    for t,out in zip(texts,outputs,strict=True):
        require(out["presentation"]["view"]=="expanded","wrong baseline view")
        prior.validate(t,out,reference)
        old.verify(reference,t,out)
    baseline = old.view("fresh",reference,texts,labels,outputs)
    scores = compare(data,lock,"fresh",texts,labels,baseline)
    groups = {}
    if args.strata:
        groups = {k:[d for d,s in packet["sources"].items() if s["file"] in
                  {"design"+str(i)+".md" for i in ids}] for k,ids in TARGETS.items()}
        require(all(len(ids)==2 for ids in groups.values()) and
                set(sum(groups.values(),[]))==set(packet["sources"]),"strata drift")
    return dict(cases={"fresh":scores},kind=kind,seal=args.seal,languages=dict(langs),groups=groups)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    cmd = parser.add_subparsers(dest="task",required=True)
    historic = cmd.add_parser("history",allow_abbrev=False)
    fresh = cmd.add_parser("fresh",allow_abbrev=False)
    for flag in ("archives","baseline","previous","stratified"):
        historic.add_argument("--"+flag,type=Path,required=True)
    fresh.add_argument("--strata",action="store_true")
    fresh.add_argument("--natural",type=Path)
    fresh.add_argument("--batch",type=Path,required=True)
    fresh.add_argument("--seal",required=True)
    for mode in (historic,fresh):
        for flag in ("seven","twelve","latest","context","chains","roles","scope","layer","output"):
            mode.add_argument("--"+flag,type=Path,required=True)
    args = parser.parse_args()
    require(not args.output.exists(),"existing result")
    previous = checked(ROOT/"scope-reader.json",PREVIOUS)
    require(prior.fingerprint()==previous,"baseline drift")
    lock = parse((ROOT/"evidence-reader.json").read_bytes())
    require(fingerprint()==lock,"reader drift")
    data = evidence()
    result = history(args,data,lock) if args.task=="history" else unseen(args,data,lock,previous)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as folder:
        pending = Path(folder)/"result.json"
        save(pending,dict(result,reader=digest(canonical(lock)),edition="1.6.3"))
        os.link(pending,args.output)  # Publish only complete bytes and never overwrite.


if __name__=="__main__":
    main()
