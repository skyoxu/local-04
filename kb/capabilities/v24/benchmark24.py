"""Paired offline measurements. Never shipped in a reader ZIP. ADR-0044."""
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess
import sys
from time import perf_counter

from release24 import HERE, PREV, OLD, OUT, load, store
from reader import REQUEST, canonical, check, digest, parse

# The child imports the exact reader from an already checked archive. It sees only
# questions, not their labels, old answers or any project files.
WORKER = r"""
import importlib, sys, time, statistics
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
module = importlib.import_module(sys.argv[1])
items = module.parse(sys.stdin.buffer.read())
start = time.perf_counter()
raw = Path('view.json').read_bytes()
assert module.digest(raw) == sys.argv[2]
view = module.parse(raw)
engine = module.ScopedReader(view, Path.cwd())
header = {k: view[k] for k in ('mode','snapshot_id','filter_sha256')}
header['schema'] = 'local-capability.request.v2'
def once():
    replies = []
    for i in range(0, len(items), 32):
        replies.extend(engine.run(dict(header, items=items[i:i+32]))['items'])
    return replies
engine.one(items[0])
setup = time.perf_counter() - start
times = []
for i in range(3):
    start = time.perf_counter()
    answers = once()
    times.append(time.perf_counter() - start)
    if i == 0:
        frozen = answers
    else:
        assert answers == frozen
sys.stdout.buffer.write(module.canonical(dict(items=frozen, seconds=times, setup=setup,
                                               median=statistics.median(times))))
"""


def labels():
    rows = []
    for split in ("controls", "holdout"):
        for i, line in enumerate((HERE / (split + ".psv")).read_text("utf-8").splitlines(), 1):
            scenario, requested, expected, text = line.split("|")
            target = requested.lstrip("!")
            if scenario == "reverse":
                polarity = "work"
            elif requested.startswith("!") or requested == "-":
                polarity = "negative"
            else:
                polarity = "positive"
            if polarity != "work" and target != "-" and not target.startswith("map."):
                target = "definition." + (target if target.startswith("g:") else "o:" + target)
            rows.append(dict(split=split, id=split + str(i), group=scenario, target=target,
                             expected=expected, polarity=polarity, text=text.replace("\\n", "\n")))
    for split in ("scenarios", "holdout"):
        for i, line in enumerate((PREV / (split + ".psv")).read_text("utf-8").splitlines(), 1):
            group, target, text = line.split("|")
            polarity = "work" if group == "reverse" else "negative" if target == "-" else "positive"
            rows.append(dict(split="legacy", id="old-" + split + str(i), group=group, target=target,
                             expected="any", polarity=polarity, text=text))
    check(len({row["id"] for row in rows}) == len(rows))
    return rows


def execute(root, module, pin, queries):
    args = [sys.executable, "-I", "-B", "-c", WORKER, module, pin["view_sha256"]]
    started = perf_counter()
    result = parse(subprocess.check_output(args, cwd=root, input=canonical(queries), timeout=240))
    result["wall"] = perf_counter() - started
    items = result.pop("items")
    header = {k: pin[k] for k in ("mode", "snapshot_id", "filter_sha256")}
    sample = queries[::8][:32]
    payload = dict(header, schema=REQUEST, items=sample)
    cmd = [sys.executable, "-I", "-B", module + ".py", "--mode", pin["mode"], "--view-sha256", pin["view_sha256"]]
    cli = parse(subprocess.check_output(cmd, cwd=root, input=canonical(payload), timeout=120))
    check(cli["items"] == items[::8][:32])
    check([i["id"] for i in items] == [q["id"] for q in queries])
    result.update(cli=len(sample), queries=len(items))
    return items, result


def project(item):
    hits = []
    for match in item["matches"]:
        node, proof = match["node"], match["comparison"]
        check(node["provenance"] and proof["relation"] in ("related", "insufficient"))
        hits.append(dict(ref=node["ref"], id=node["id"], work=node.get("map"),
                         parents=node["parents"], matched=match["matched"], comparison=proof))
    return dict(id=item["id"], total=item["total"], hits=hits)


def rank(label, item):
    hits, target = item["hits"], label["target"]
    if label["polarity"] == "work":
        if target == "-":
            return int(not hits)
        return int(bool(hits) and all(h["work"] == target and h["comparison"]["basis"] == "work"
                                     and h["comparison"]["relation"] == "insufficient" for h in hits))
    if target == "-":
        return int(bool(hits))
    return next((i for i, h in enumerate(hits, 1) if h["id"] == target), 0)


def score(label, before, after):
    old, new = rank(label, before), rank(label, after)
    kind = label["polarity"]
    counts = Counter({kind: 1})
    errors = []
    if kind == "positive":
        counts.update(old_first=int(old == 1), first=int(new == 1), old_top10=int(old > 0),
                      top10=int(new > 0), recovered=int(not old and new > 0), lost=int(old > 0 and not new))
        if not new:
            errors.append("lost" if old else "miss")
        else:
            proof = after["hits"][new - 1]["comparison"]
            grade, expected = proof["strength"], label["expected"]
            counts[grade] += 1
            if expected == "joined":
                if len(proof.get("lines", [])) != 2 or grade != "strong":
                    errors.append("missing_join")
            elif expected not in ("any", grade):
                errors.append("strength")
    elif kind == "negative":
        counts.update(old_fp=int(old > 0), fp=int(new > 0), fixed=int(old > 0 and not new),
                      new_fp=int(not old and new > 0))
        if new:
            errors.append("false_positive")
    else:
        counts.update(old_reverse=old, reverse=new)
        if not new:
            errors.append("work")
    return counts, errors, old, new


def assess(rows, outputs):
    totals = defaultdict(Counter)
    by_group = defaultdict(lambda: defaultdict(Counter))
    issues, details = [], []
    for row, before, after in zip(rows, outputs["v23"], outputs["v24"], strict=True):
        check(row["id"] == before["id"] == after["id"])
        counts, errors, old, new = score(row, before, after)
        totals[row["split"]].update(counts)
        by_group[row["split"]][row["group"]].update(counts)
        result = dict(row, old_rank=old, new_rank=new, issues=errors)
        details.append(result)
        if errors:
            issues.append(result)
    return dict(totals=totals, groups=by_group, cases=details, issues=issues)


def compare(root, receipt, previous):
    rows = labels()
    folder = OUT / "evaluation"
    queries = [dict(id=r["id"], level="L2", profile="D", command="query", text=r["text"], limit=10) for r in rows]
    outputs, timings = {}, {}
    with TemporaryDirectory(dir=OUT) as tmp, ZipFile(OLD / "evaluation/bundle.zip") as archive:
        for name in (*previous["retrieval"], "view.json"):
            archive.extract(name, tmp)
        for tag, location, pin, module in [("v23", tmp, previous, "reader23"), ("v24", root, receipt, "reader24")]:
            items, timings[tag] = execute(location, module, pin, queries)
            outputs[tag] = [project(i) for i in items]
    store(folder / "frozen.json", dict(outputs, queries=queries, previous=previous["zip_sha256"],
                                      current=receipt["zip_sha256"]))
    report = assess(rows, outputs)
    report.update(frozen_sha256=digest((folder / "frozen.json").read_bytes()))
    store(folder / "comparison.json", report)
    if not (folder / "timing.json").exists():
        store(folder / "timing.json", timings)
    print("Timing", timings, flush=True)
    print("Open cases", [(i["id"], i["issues"]) for i in report["issues"]], flush=True)
    return report
