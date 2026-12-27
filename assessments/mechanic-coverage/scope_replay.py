"""Paired replay of scope-aware whole-document candidates. ADR-0064."""
import argparse
from collections import Counter
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import roles_replay as prior
from blind_gdd import canonical,checked,digest,parse,require,save
from local_kb.scope_source import scope

old = prior.old
ROOT,LIB = old.ROOT,old.LIB
FILES = (*prior.FILES,LIB/"scope_reader.py",LIB/"scope_evidence.py",LIB/"scope_relations.py")
PREVIOUS = "06152e94393e1ba30881ff5b8d493c2269fff8d679cc00883266f3c59d6064ad"
HISTORY = "06231b1eb96ebab0376ade0e7d11f7cdfea35ffa3d4662726ebe03d261c4355a"
RECENT = "f0b965532c6c37d5ffc0bae616de6ffcca33d4d36de3a37bb98bbaaeaacb0f87"
LAST = "37454cd425fc66c784d4cfd3051ab3c85799aa557be1a9860fff3461499b79c9"
TARGETS = {"run_build":[1083,5006],
           "vehicle":[6100,994],
           "production":[1138,2354],
           "risk_bank":[5003,6039],
           "typing":[738,2203],
           "waves":[833,2277]}
SAMPLE = "9a500c64d092756b19d467053e368f56c2ad04f04969fa1d44e0ce2d7f590667"
PACKET = "9ca096130b0d0a78ec23d4e61da65940d4828b9e1022097b5d6be33781713ad2"
STRATA = "867ac113ee92b8ca868487e47d36b0b3a798f904cb8f6af287e6c21fb32e50c9"
STRATA_PACKET = "3e17a347b4c9135d4ee5de99017cd82b09fe9aed00be2b8a0fb9eb912da7f01d"


def fingerprint():
    files = [*FILES,LIB/"scope_source.py",LIB.parent/"mechanic_scope.py",Path(__file__),
             ROOT/"roles_replay.py",
             ROOT/"chains_replay.py",ROOT/"blind_gdd.py",ROOT/"document_replay.py"]
    return dict(files={p.name:digest(p.read_bytes()) for p in files},
                projection=digest(canonical(scope())),previous=PREVIOUS,history=HISTORY,
                recent=RECENT,labels=LAST,sources=SAMPLE,packet=PACKET,targets=TARGETS,
                strata=STRATA,strata_packet=STRATA_PACKET)


def predict(data,lock,texts):
    require(digest(canonical(data))==lock["projection"],"projection drift")
    script = old.WORKER.replace("from document import","from scope_reader import")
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
    require(shown["version"]==data["inference_version"]=="1.6.2","wrong version")
    prior.validate(text,dict(out,presentation=dict(shown,version="1.6.1")),
                   dict(data,inference_version="1.6.1"))
    area = out["document"]["scope"]
    active = {r["key"] for r in area["requirements"] if r["kind"]=="current"}
    require(active==set(area["current"]) and active<=set(out["gaps"]),"lost constraint")
    for r in area["requirements"]:
        token = text[r["start"]:r["end"]].casefold()
        require(token in data["rules"]["missing"][r["key"]],"wrong scope evidence")
    require(all(s in shown["masked"] for s in area["masked"]),"untracked scope mask")
    if area["view"]=="offline":
        require(area["local"] and active=={"network_authority"} and
                "confirm_offline_scope" in out["retrieval"]["questions"],"unscoped fallback")
        require(not out["document"]["context"]["added"],"supplemental evidence leaked")
    else:
        require(area["view"]=="whole","unknown mode")
    for hit in out["document"]["promoted"].values():
        for e in hit["evidence"]:
            lo,hi = e["offset"],e["offset"]+len(e["term"])
            require(not any(lo<x["end"] and hi>x["start"] for x in area["masked"]),
                    "out-of-scope promotion")


def compare(data,lock,name,texts,labels,baseline,predictions=None):
    answers = predictions if predictions is not None else predict(data,lock,texts)
    result = old.compare(name,data,texts,labels,baseline,answers)
    for mode,outputs in zip(("folded","expanded"),answers,strict=True):
        for text,row,out in zip(texts,result[mode]["rows"],outputs,strict=True):
            validate(text,out,data)
            row["scope"] = out["document"]["scope"]
            row["roles"] = out["document"]["roles"]
            row["questions"] = out["retrieval"]["questions"]
    return result


def known(args):
    extra = old.batch(args.roles,LAST,prior.PACKET)
    return dict(prior.known(args),round161=extra[:2])


def verify_fixed(cases,baseline):
    fixed = checked(ROOT/"chains-regression.json",prior.prior.FIXED)
    require([x["id"] for x in fixed]==baseline["fixed"],"wrong regression")
    for mode in ("folded","expanded"):
        rows = {r["id"]:r for r in cases["round152"][mode]["rows"]}
        for case in fixed:
            row = rows[case["id"]]
            require(not set(row["loops"])&set(case["excluded"]),"false cue returned")
            if "grid_place" in case["target"]:
                require("confirm_site_choice" in row["questions"],"lost site question")
            else:
                require(row["loops"] and row["loops"][0] in case["target"],"lost first choice")
        paper = "cfc5b5f0ec9cfdc4ed6e24053780e5340a7ba5316a4e54b6f37ccb609056e069"
        row = next(r for r in cases["seven"][mode]["rows"] if r["id"]==paper)
        require(row["loops"][0]=="projectile" and row["scope"]["view"]=="offline" and
                "network_authority" in row["gaps"] and row["status"]=="partial","lost mixed mode")
        require(all(not r["loops"] and not r["guides"]
                    for r in cases["negatives"][mode]["rows"]),"negative regression")
    for key in baseline["repairs"]:
        rows = [x for k in ("full","glb") for x in cases[k]["expanded"]["rows"] if x["id"]==key]
        require(rows and all(x["scores"]["loop"] for x in rows),"lost GLB repair")
    return baseline["fixed"]


def history(args,data,lock):
    history = checked(args.baseline,HISTORY)
    previous = checked(args.previous,RECENT)
    require(history["reader"]==previous["reader"]==PREVIOUS,"wrong baseline")
    baseline = dict(history["cases"],round161=previous["cases"]["fresh"])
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
    controls = old.prior.replay.controls(data)
    require(len(controls)==24 and all(x["matched"] for x in controls),"control regressions")
    return dict(cases=cases,excluded=excluded,controls=controls,
                fixed=verify_fixed(cases,history),repairs=history["repairs"])


def unseen(args,data,lock,previous):
    prefix,sample,pin,count = ("strata",STRATA,STRATA_PACKET,12) if args.strata else (
                                "scope",SAMPLE,PACKET,24)
    sources = checked(ROOT/(prefix+"-sources.json"),sample)
    packet = checked(args.batch/"manifest.json",pin)
    require(sorted(sources,key=lambda x:x["file"])==
            sorted(packet["sources"].values(),key=lambda x:x["file"]),"changed source")
    texts,labels,kind = old.batch(args.batch,args.seal,pin)
    folders = [args.seven,args.twelve,args.latest,args.context,args.chains,args.roles]
    seen = [t for docs,_ in known(args).values() for t in docs]
    require(len(seen)==91,"missing earlier projects")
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
    reference = prior.roles()
    outputs = prior.predict(reference,previous,texts)[1]
    for t,out in zip(texts,outputs,strict=True):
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
    for flag in ("archives","baseline","previous"):
        historic.add_argument("--"+flag,type=Path,required=True)
    fresh.add_argument("--strata",action="store_true")
    fresh.add_argument("--natural",type=Path)
    fresh.add_argument("--batch",type=Path,required=True)
    fresh.add_argument("--seal",required=True)
    for mode in (historic,fresh):
        for flag in ("seven","twelve","latest","context","chains","roles","output"):
            mode.add_argument("--"+flag,type=Path,required=True)
    args = parser.parse_args()
    require(not args.output.exists(),"existing result")
    previous = checked(ROOT/"roles-reader.json",PREVIOUS)
    require(prior.fingerprint()==previous,"baseline drift")
    lock = parse((ROOT/"scope-reader.json").read_bytes())
    require(fingerprint()==lock,"reader drift")
    data = scope()
    result = history(args,data,lock) if args.task=="history" else unseen(args,data,lock,previous)
    save(args.output,dict(result,reader=digest(canonical(lock)),edition="1.6.2"))


if __name__=="__main__":
    main()
