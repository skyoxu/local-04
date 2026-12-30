"""Label-side source ablations only. Never imported by the retrieval worker. ADR-0044/0045."""
from collections import Counter
import json

from trial225 import HERE, require
from generator225 import hashfile, sample_lines
from behavior224 import profile
from document_score220 import evaluate
from atoms222 import atoms
from generate225 import fixed

ANNOTATIONS = HERE / "annotations.json"
LABEL_PIN = "d4618f06da8260a79d230f85f79b74ffc17a6ef3a84572c333e395587133f07f"


def annotations():
    require(hashfile(ANNOTATIONS) == LABEL_PIN, "annotation version")
    data = json.loads(ANNOTATIONS.read_bytes())
    for sample, row in zip(fixed(), data, strict=True):
        require((row["sha256"], row["lang"]) == (sample["sha256"], sample["lang"]),
                "wrong sample")
        numbers = row["positive"] + row["contrast"]
        require(len(row["positive"]) >= 2 and len(row["contrast"]) == 1 and
                all(type(n) is int and n > 0 for n in numbers) and len(set(numbers)) == len(numbers),
                "wrong evidence")
    return {row["sha256"]: row for row in data}


def probe(graph, text, label):
    if not label:
        return {}
    indices = sample_lines(text)
    require(len(indices) == 24 and list(map(int, label["probe"])) ==
            [indices[i] for i in (0, 3, 6, 12, 18)], "changed probes")
    observations = {}
    for n, tag in label["probe"].items():
        src = graph["nodes"][n]
        observed = dict(primary=src["projection"], **src["generated"])
        observations[n] = dict(expected=tag, results=observed)
    return observations


def agreement(items):
    table = {}
    for item in items:
        for row in item["probe"].values():
            target = row["expected"]
            for name, value in row["results"].items():
                stats = table.setdefault(name, Counter())
                stats["blocks"] += 1
                stats["role_exact"] += int(value == target)
                stats["abstentions"] += int(value == "U")
                if target == "U":
                    stats["excluded_unclear"] += 1
                else:
                    good = target in "RCEN"
                    yes = value in "RCEN"
                    stats[("true" if good == yes else "false") + ("_positive" if yes else "_negative")] += 1
    return table


def evidence(case, replies, label):
    selected = set(case["selected"])
    good, bad = set(label["positive"]), set(label["contrast"])
    by_result = [set(r["lines"]) for r in replies[:10]]
    exposed = set().union(*by_result)
    return dict(eligible=len(good), selected=len(good & selected), exposed=len(good & exposed),
                contrasts=len(bad), contrast_selected=len(bad & selected),
                contrast_exposed=len(bad & exposed),
                multiple=int(any(len(lines & good) >= 2 for lines in by_result)),
                joint=int(any(lines & good and lines & bad for lines in by_result)))


def features(literal):
    roles = {a["role"] for a in atoms(literal)}
    facts, partial = profile(literal)
    return Counter(total=1, actor=int("actor" in roles), action=int(bool(roles & {"action", "effect"})),
                   object=int("object" in roles), bound=int(bool(facts)),
                   trigger=int("trigger" in roles), condition=int("condition" in roles),
                   bound_condition=int(any(f["condition"] and f["variable"] for f in facts)),
                   four_roles=int(any(f["condition"] and f["variable"] and
                                      (f["target"] or f["recipient"]) for f in facts)),
                   single_fact=int(
                       not partial and len(facts) == 1))


def audit(data, text, label):
    graph = data["graph"]
    nodes = graph["nodes"]
    stats = Counter(node["disposition"] for node in nodes.values())
    stats.update(blocks=len(nodes), assertions=len(graph["assertions"]),
                 edges=sum(len(v) for v in graph["definitions"].values()))
    for node in nodes.values():
        if g := node["generated"]:
            stats["generated"] += 1
            stats["disagree"] += int(g["extract"] != g["audit"])
            stats["second_only"] += int(g["extract"] in "XU" and g["audit"] in "RCEN")
        for ref in node.get("candidates", []):
            stats["agreement"] += bool(ref["shared"])
            stats["conflict"] += bool(ref["conflicts"])
    return dict(source=graph["source"], stats=stats, probe=probe(graph, text, label))


def adjudicate(group, item, data, ctx, text, support, label):
    rows, plans, literals = ctx
    for arm, case in data["cases"].items():
        parts = []
        for p in plans[arm]:
            source = data["graph"]["nodes"][str(p["line"])]
            parts.append(dict(**p, final=source.get("query_only") or
                              [c["id"] for c in source["candidates"]]))
        selected = set(case["selected"])
        reasons = [("selected" if r["line"] in selected else
                    "displaced" if r["base"] else r["reason"]) for r in rows]
        for name, top in case["ranking"].items():
            hit = evaluate(group, item, dict(passages=parts, top=top), text, reasons, support)
            yield arm + "/" + name, dict(**hit, lines=len(parts), calls=case["calls"],
                                           added=case["added"], removed=case["removed"]), (
                evidence(case, top, label) if label else {})
