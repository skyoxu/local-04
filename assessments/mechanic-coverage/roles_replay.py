"""Paired replay of control-aware whole-document candidates. ADR-0063."""
import argparse
from collections import Counter
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import chains_replay as prior
from blind_gdd import canonical,checked,digest,parse,require,save
from local_kb.role_source import roles

old = prior.old
ROOT,LIB = old.ROOT,old.LIB
FILES = (*prior.FILES,LIB/"role_reader.py",LIB/"role_evidence.py")
PREVIOUS = "fb476056676798deeb014e1eac12ba75f0566ffdff9bbfac2e93133142d59467"
HISTORY = "2f7983b06bdfffbe9751713f7a5076140a54a84a97d8c6c7fec0174351470385"
RECENT = "4bdc8ab8fd43e8a821b0d6bf7ab4430bdb493e7297b7fe7caa0f6d278e441459"
LAST = "9db627d856578914ceaed43703fffe11b41ae9603e88bf046f53615ecd7e94a3"
SAMPLE = "c63980c4a7c8427933681df847e4438a0bf37cf0c7e95ab1a2dc9f1e64e1fe75"
PACKET = "590ac70ec5c71fbf1442041c47d7d609d6f028ca3c8db1438679e21aa4a16d07"


def fingerprint():
    files = [*FILES,LIB/"role_source.py",LIB.parent/"mechanic_actions.py",Path(__file__),
             ROOT/"chains_replay.py",ROOT/"blind_gdd.py",ROOT/"document_replay.py"]
    return dict(files={p.name:digest(p.read_bytes()) for p in files},
                projection=digest(canonical(roles())),previous=PREVIOUS,history=HISTORY,
                recent=RECENT,labels=LAST,sources=SAMPLE,packet=PACKET)


def predict(data,lock,texts):
    require(digest(canonical(data))==lock["projection"],"projection drift")
    script = old.WORKER.replace("from document import","from role_reader import")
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
    require(shown["version"]==data["inference_version"]=="1.6.1","wrong version")
    # Apply the pinned 1.6.0 parent contract to all inherited fields.
    prior.validate(text,dict(out,presentation=dict(shown,version="1.6.0")),"1.6.0")
    report = out["document"]["roles"]
    require(all(x in shown["masked"] for x in report["masked"]),"untracked mask")
    entries = {v["id"]:v for v in data["role_rules"]}
    if any(g!="unresolved_loop" for g in out["gaps"]):
        require(not out.get("hybrid",{}).get("added"),"hard requirement bypassed")
        require(not out["pairings"] and not any(p["settlement"] or p["initialize"] or p["destroy"]
                for p in out["suggestions"]),"unresolved binding")
    for bucket in ("matches","review_only"):
        for key,h in report[bucket].items():
            definition = entries[h["chain"]]
            is_question = bool(definition.get("review_only"))
            require(key==(definition["id"] if is_question else definition["key"])
                    and is_question==(bucket=="review_only")
                    and definition["agency"]==h["agency"],"controller drift")
            if is_question:
                require(h["question"]==definition["question"] and
                        h["compared_to"]==definition["key"],"wrong clarification")
                require(h not in out["document"]["promoted"].values(),"review-only activated")
            end = h["start"]
            require(0<h["end"]-end<=480 and 1<=h["lines"]<=5,"oversized relation")
            evidence = {e["slot"]:e for e in h["evidence"]}
            require(len(evidence)==len(h["evidence"]) and
                    set(evidence)=={slot for slot,_ in definition["slots"]},"missing relation")
            for e in h["evidence"]:
                lo = e["offset"]
                hi = lo+len(e["term"])
                require(end<=lo<hi<=h["end"] and text[lo:hi]==e["term"],"wrong evidence")
                require(not any(lo<x["end"] and hi>x["start"] for x in shown["masked"]),
                        "masked evidence")
                end = hi
            for a,b,limit in definition["links"]:
                left,right = sorted((evidence[a],evidence[b]),key=lambda v:v["offset"])
                require(right["offset"]-left["offset"]-len(left["term"])<=limit,"invalid link")


def compare(data,lock,name,texts,labels,baseline,predictions=None):
    answers = predictions if predictions is not None else predict(data,lock,texts)
    result = old.compare(name,data,texts,labels,baseline,answers)
    for mode,outputs in zip(("folded","expanded"),answers,strict=True):
        for text,row,out in zip(texts,result[mode]["rows"],outputs,strict=True):
            validate(text,out,data)
            row["roles"] = out["document"]["roles"]
            row["questions"] = out["retrieval"]["questions"]
    return result


def known(args):
    extra = old.batch(args.chains,LAST,prior.PACKET)
    return dict(prior.known(args),round160=extra[:2])


def verify_fixed(cases,baseline):
    fixed = checked(ROOT/"chains-regression.json",prior.FIXED)
    require({x["id"] for x in baseline["fixed"]}=={x["id"] for x in fixed},"wrong regression")
    for mode in ("folded","expanded"):
        rows = {r["id"]:r for r in cases["round152"][mode]["rows"]}
        for case in baseline["fixed"]:
            row = rows[case["id"]]
            require(not set(row["loops"])&set(case["excluded"]),"false cue returned")
            if case[mode]["hit"]:
                require(row["loops"] and row["loops"][0] in case["target"],"lost first choice")
            else:
                require("confirm_site_choice" in row["questions"],"lost site question")
        require(all(not r["loops"] and not r["guides"]
                    for r in cases["negatives"][mode]["rows"]),"negative regression")
    for key in baseline["repairs"]:
        rows = [x for k in ("full","glb") for x in cases[k]["expanded"]["rows"] if x["id"]==key]
        require(rows and all(x["scores"]["loop"] for x in rows),"lost GLB repair")
    return [r["id"] for r in fixed]


def history(args,data,lock):
    history = checked(args.baseline,HISTORY)
    previous = checked(args.previous,RECENT)
    require(history["reader"]==previous["reader"]==PREVIOUS,"wrong baseline")
    baseline = dict(history["cases"],round160=previous["cases"]["fresh"])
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
    sources = checked(ROOT/"roles-sources.json",SAMPLE)
    packet = checked(args.batch/"manifest.json",PACKET)
    require(sorted(sources,key=lambda x:x["file"])==
            sorted(packet["sources"].values(),key=lambda x:x["file"]),"changed source")
    texts,labels,kind = old.batch(args.batch,args.seal,PACKET)
    used = {s["url"].split("/blob/")[0].casefold()
            for p in (args.seven,args.twelve,args.latest,args.context,args.chains)
            for s in parse((p/"manifest.json").read_bytes())["sources"].values()}
    projects = {s["url"].split("/blob/")[0].casefold() for s in sources}
    owners = {s["project"].split("/")[0].casefold() for s in sources}
    require(len(texts)==len(projects)==len(owners)==24 and projects.isdisjoint(used),"reused project")
    seen = [t for docs,_ in known(args).values() for t in docs]
    require(len(seen)==67,"missing earlier projects")
    langs = Counter()
    for t in texts:
        row = packet["sources"][digest(t.encode())]
        old.blind.source_check(row["url"])
        require(not old.blind.overlap(t,seen),"overlap")
        seen.append(t)
        lang = "zh" if sum("\u4e00"<=c<="\u9fff" for c in t)>=1200 else "en"
        require("("+lang+")" in row["coverage"],"language drift")
        langs[lang]+=1
    require(langs=={"zh":12,"en":12},"unbalanced sample")
    reference = prior.chains()
    outputs = prior.predict(reference,previous,texts)[1]
    for t,out in zip(texts,outputs,strict=True):
        prior.validate(t,out,"1.6.0")
        old.verify(reference,t,out)
    baseline = old.view("fresh",reference,texts,labels,outputs)
    scores = compare(data,lock,"fresh",texts,labels,baseline)
    return dict(cases={"fresh":scores},kind=kind,seal=args.seal,languages=dict(langs))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    cmd = parser.add_subparsers(dest="task",required=True)
    historic = cmd.add_parser("history",allow_abbrev=False)
    fresh = cmd.add_parser("fresh",allow_abbrev=False)
    for flag in ("archives","baseline","previous"):
        historic.add_argument("--"+flag,type=Path,required=True)
    fresh.add_argument("--batch",type=Path,required=True)
    fresh.add_argument("--seal",required=True)
    for mode in (historic,fresh):
        for flag in ("seven","twelve","latest","context","chains","output"):
            mode.add_argument("--"+flag,type=Path,required=True)
    args = parser.parse_args()
    require(not args.output.exists(),"existing result")
    previous = checked(ROOT/"chains-reader.json",PREVIOUS)
    require(prior.fingerprint()==previous,"baseline drift")
    lock = parse((ROOT/"roles-reader.json").read_bytes())
    require(fingerprint()==lock,"reader drift")
    data = roles()
    result = history(args,data,lock) if args.task=="history" else unseen(args,data,lock,previous)
    save(args.output,dict(result,reader=digest(canonical(lock)),edition="1.6.1"))


if __name__=="__main__":
    main()
