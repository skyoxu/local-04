"""Evidence-based associations for the frozen material cohort. ADR-0042."""
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys

from reader import check, digest, fingerprint, parse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tool"))
from local_kb.kinds.capability import validate as validate_term

KEYS = "5fd10f097d2910fd6f3c26029d04e4e0f60d3dd20139a9669e6e1fe3316c40cb"
VERSION = "0.1.0"


def table(name):
    rows = (HERE / name).read_text("utf-8").splitlines()
    return [line.split("|") for line in rows]


def frozen(view):
    cohort = {r["key"]: r for r in view["decisions"] if r["decision"] == "material"}
    raw = "".join(k + "\n" for k in sorted(cohort)).encode()
    check(digest(raw) == KEYS and raw == (HERE / "material.keys").read_bytes())
    check(Counter(k.split(":")[0] for k in cohort) == {"gdi": 228, "ogm": 196})
    rows = table("review.psv")
    check(len(cohort) == len(rows) and set(cohort) == {row[0] for row in rows})
    anchors = defaultdict(list)
    owners = set()
    for key, spec, reason in rows:
        check(reason.strip() and spec.strip())
        if spec not in ("-", "?"):
            tokens = spec.split()
            check(len({s.lstrip("*+") for s in tokens}) == len(tokens))
            for token in tokens:
                if token.startswith("*"):
                    check(token[1:] not in owners)
                    owners.add(token[1:])
                    anchors[token[1:]].insert(0, key)
                elif token.startswith("+"):
                    anchors[token[1:]].append(key)
    check(owners == anchors.keys())
    return rows, anchors, cohort


def extend(view, anchors):
    nodes = view["nodes"]
    refs = {n["id"]: ref for ref, n in nodes.items() if n["level"] == "L1"}
    kept, added = sorted(refs.values()), []
    for name, zh, title, behavior in table("terms.psv"):
        parents = anchors[name]
        doc = view["documents"][parents[0]]
        source = view["sources"][doc["source"]]
        check(name not in refs and all(view["documents"][p]["source"] in ("gdi", "ogm") for p in parents))
        check(re.search(r"[\u3400-\u9fff]", zh) and title.isascii() and behavior)
        ref = name + "@" + VERSION
        scope = name.split(".")[0]
        aliases = [title]
        entry = dict(id=name, kind="capability", ref=ref, version=VERSION, title=zh,
                     lifecycle="candidate", aliases=[title, zh],
                     provenance=dict(source=source["url"], url=source["url"], revision=doc["revision"]),
                     facets=dict(coverage_scope=scope, relation="reference"),
                     details=dict(behavior=behavior, difference=behavior, suggested_term=zh, scope=scope,
                                  relation="reference", public_reference=True, project_evidence=False))
        validate_term(entry)
        node = dict(id=name, version=VERSION, level="L1", lifecycle="candidate", origin="added",
                    parents=parents, title=title, translations=[zh], summary=behavior, scope=scope,
                    aliases=aliases, entry=entry)
        nodes[ref] = dict(node, sha256=fingerprint(node))
        refs[name] = ref
        added.append(ref)
    check(len(added) == len(anchors))
    view["changes"] = dict(preserved=kept, added=sorted(added), retired=[], mappings=[])
    return refs


def support(doc, pointer, start, end, basis, reason, definition):
    return {"kind": "supports", "from": start, "to": end, "key": doc["key"], "pointer": pointer,
            "revision": doc["revision"], "basis": basis, "definition": definition, "reason": reason,
            "scope": start, "coverage": "behavior_only"}


def decisions(view, rows, anchors, cohort, refs, archive):
    ledger = []
    for key, spec, reason in rows:
        row, doc = cohort[key], view["documents"][key]
        ref = row["instance"]
        statement = view["nodes"][ref]["summary"]
        field = "summary" if doc["source"] == "gdi" else "description"
        raw = archive.read("objects/" + doc["sha256"])
        check(digest(raw) == doc["sha256"] and parse(raw)[field] == statement)
        targets = {}
        for token in ([] if spec in ("-", "?") else spec.split()):
            name = token.lstrip("*+")
            target = refs[name]
            term = view["nodes"][target]
            decision = "linked"
            if name in anchors and key in anchors[name]:
                decision = "merged" if len(anchors[name]) > 1 else "added"
            targets[target] = dict(decision=decision, parents=term["parents"], reason=reason,
                                   behavior=term["summary"])
            view["edges"].append(support(doc, "/" + field, ref, target, "definition", reason, ref))
        statuses = {t["decision"] for t in targets.values()}
        main = next((s for s in ("added", "merged", "linked") if s in statuses),
                    "pending" if spec == "?" else "material")
        row.update(decision=main, targets=targets, capabilities=sorted(targets), reason=reason)
        ledger.append(dict(row, previous="material", document=doc, pointer="/" + field,
                           license=view["sources"][doc["source"]]["license"], statement=statement))
    return ledger


def approvals(refs):
    rules = {}
    for key, names, expression in table("expressions.psv"):
        check((key, expression) not in rules)
        rules[key, expression] = sorted(refs[n] for n in names.split())
    return rules


def inheritance(text, statement):
    # Only verbatim reuse or the source's fixed game-name prefix is eligible.
    return (text == statement or
            re.fullmatch(r"In [^,\n]{1,120}, " + re.escape(statement[0].lower() + statement[1:]), text))


def exception(slug):
    return {
        "life-based-retry-system": "No confirmed finite retry or recorded return point in this expression.",
        "mid-level-checkpoint": "Checkpoint effect or restoration destination not confirmed for this instance.",
        "depletable-health-pool": "Insufficient evidence of health depletion. Instant death or pressure alone cannot establish it.",
        "warp-escape-ability": "A temporary jump off the rim does not prove instant relocation.",
        "escalating-drop-speed": "Faster actors or formations are not accelerating puzzle pieces.",
        "precision-platforming": "Timing or acceleration alone cannot prove input without inertia.",
        "patterned-boss-encounter": "Need an explicit cycle or advance signal in the instance.",
    }.get(slug, "Expression differs from the definition and has no approved local binding. Retain for review.")


def instances(view, archive, refs, ledger):
    nodes = view["nodes"]
    defs = {r["instance"]: r for r in view["decisions"]}
    rules = approvals(refs)
    seen, used, docs, logs = set(), set(), {}, []
    old = defaultdict(set)
    remain = []
    for edge in view["edges"]:
        if edge["kind"] == "supports" and edge["from"].startswith("map."):
            old[edge["from"]].add(edge["to"])
        else:
            remain.append(edge)
    view["edges"] = remain
    for edge in list(remain):
        if edge["kind"] != "uses_definition":
            continue
        ref, definition = edge["from"], edge["to"]
        check(ref not in seen)
        seen.add(ref)
        node, row = nodes[ref], defs[definition]
        doc = view["documents"][node["parents"][0]]
        if doc["key"] not in docs:
            raw = archive.read("objects/" + doc["sha256"])
            check(digest(raw) == doc["sha256"])
            docs[doc["key"]] = parse(raw)
        text, pointer = node["summary"], node["pointer"]
        original = docs[doc["key"]]["mechanics"][int(pointer.split("/")[-1])]
        check(original["expression"] == text and original["mechanic_slug"] == row["original"])
        rule = row["key"], text
        targets, basis, reason = [], "withheld", exception(row["original"])
        if rule in rules:
            used.add(rule)
            targets, basis = rules[rule], "direct"
            reason = "Only the following local effects are supported: " + ", ".join(nodes[t]["title"] for t in targets)
        elif inheritance(text, nodes[definition]["summary"]):
            targets, basis, reason = row["capabilities"], "inherited", row["reason"]
            if not targets:
                basis = "unmatched"
        for target in targets:
            remain.append(support(doc, pointer + "/expression", ref, target, basis, reason, definition))
        logs.append(dict(instance=ref, definition=definition, key=doc["key"], revision=doc["revision"],
                         pointer=pointer + "/expression", expression=text, quality=node["quality"],
                         map=node["map"], map_type=node["map_type"], basis=basis, reason=reason,
                         previous=sorted(old.get(ref, [])), targets=targets))
    check(used == rules.keys() and len(seen) == 9969 and old.keys() <= seen)
    related = defaultdict(list)
    for record in logs:
        related[record["definition"]].append(record)
    for row in ledger:
        group = related[row["instance"]]
        row.update(instances=len(group), curated=sum(r["quality"] == "curated" for r in group),
                   games=sum(r["map_type"] == "game" for r in group),
                   applied=sum(bool(r["targets"]) for r in group))
    return logs
