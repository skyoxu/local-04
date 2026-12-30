"""Paired substitutions with unchanged actual route costs. ADR-0043/0044/0045/0065."""
from collections import defaultdict
from hashlib import sha256

from topology225 import inspect, ledger, reconcile, require, base, detail, mask, IGNORE, PLAIN_PERIOD
from ranking221 import grounded, order, tagged_body
from budget219 import BLOCK

BASE = ("line", "extract", "audit")
MODEL = ("generated", "reconciled")


def single(q, lang):
    """Only replace a route when its cost is known before retrieval."""
    if not q.strip():
        return False
    if tagged_body(q, lang):
        return True
    try:
        reason, spans = base.plan(q, lang, "local")
    except ValueError:
        return False
    return not reason and (len(spans) == 1 or bool(BLOCK.search(" ".join(q.split()))))


def proposal(row, method):
    primary = row["strong"] or (row["primary"] in "CREN" and row["kind"] == "parameter")
    second = {e["type"] for e in row["audit"]}
    paired = "E" in second and len(second) >= 2
    minority = "P" in second or "N" in second
    rating = 2 * int(primary)
    if method in ("audit", "generated", "reconciled"):
        rating += 2 * int(paired) + int(minority)
    if method in MODEL and row["generated"]:
        direct = row["generated"]["extract"] in "RCEN"
        audited = row["generated"]["audit"] in "RCEN"
        if method == "generated":
            rating += 3 * direct
        elif direct and audited:
            rating += 3
    return rating


def options(rows, text, lang):
    kept, victims, available, occupied = set(), [], [], set()
    for r in rows:
        if not r["base"]:
            continue
        q = text[r["start"]:r["end"]]
        duplicate = q in kept
        kept.add(q)
        occupied.add(r["heading"])
        if (duplicate or (r["base"]["weight"] == 1 and not r["strong"])) and single(q, lang):
            victims.append((not duplicate, len(r["atoms"]), -r["line"]))
    for r in rows:
        if r["base"] or r["kind"] in IGNORE or r["reason"] not in ("weak", "budget", "excluded"):
            continue
        q = text[r["start"]:r["end"]]
        if (q in kept or len(q) > 420 or not r["weight"] or mask(q) != q or
                not single(q, lang) or (r["reason"] == "excluded" and not tagged_body(q, lang))):
            continue
        available.append((r, q, r["heading"] not in occupied))
    return [-n for _, _, n in sorted(victims)[:2]], available


def variant(rows, victims, available, method):
    chosen = {r["line"]: r["base"] for r in rows if r["base"]}
    priority = []
    for r, q, fresh in available:
        rating = proposal(r, method)
        if rating:
            priority.append((-fresh, -rating, -r["weight"], r["line"], q))
    used = set()
    for _, _, _, n, q in sorted(priority):
        if len(used) >= len(victims):
            break
        if q in used:
            continue
        del chosen[victims[len(used)]]
        chosen[n] = detail(rows[n-1])
        used.add(q)
    return [chosen[n] for n in sorted(chosen)]


def prepare(raw, lang, generated):
    text = raw.decode("utf-8-sig")
    independent = inspect(text)
    rows = ledger(raw, lang)
    reconcile(rows, independent, generated)
    plans = {"line": [r["base"] for r in rows if r["base"]]}
    victims, available = options(rows, text, lang)
    for method in BASE[1:] + (MODEL if generated else ()):
        plans[method] = variant(rows, victims, available, method)
    literals = {str(p["line"]): text[p["start"]:p["end"]] for plan in plans.values() for p in plan}
    return rows, plans, literals


def group_ids(rows):
    """Every parent counts, even when absent from the returned passages."""
    roots = {}
    for n, row in enumerate(rows, 1):
        roots[n] = roots[row["link"]] if row["link"] else n
    return roots


def period_key(words):
    # Preserve the original tokens in the ledger. Only collapse unambiguous
    # frequency phrases when matching repeated supporting text.
    if (len(words) in (2, 3) and words[0] in ("each", "every", "per")
            and PLAIN_PERIOD.fullmatch(" ".join(words))):
        count = (words[1].lstrip("0") or "0") if len(words) == 3 else "1"
        return "every", count, words[-1].removesuffix("s")
    return tuple(words)


def identity(part, row):
    # Only use the period in scope at this occurrence, never a later continuation.
    period = tuple(map(period_key, row.get("cadence", ())))
    return part["literal"], period


def independent_votes(members, roots, signatures):
    """Join chains through any repeated supporting line before selecting winners."""
    parent = {roots[n]: roots[n] for _, n in members}

    def find(group):
        while group != parent[group]:
            group = parent[group]
        return group

    seen = {}
    for _, n in members:
        group = roots[n]
        earlier = seen.setdefault(signatures[n], group)
        parent[find(group)] = find(earlier)
    winners = {}
    for value, n in sorted(members, key=lambda x: (-x[0], x[1])):
        winners.setdefault(find(roots[n]), (value, n))
    return list(winners.values())[:3]


def aggregate(parts, rows, weights=(1, .20, .10)):
    """Each definition has its own supporting chains and duplicate links."""
    votes, roots = defaultdict(list), group_ids(rows)
    signatures = {p["line"]: identity(p, rows[p["line"]-1]) for p in parts}
    for p in parts:
        n = p["line"]
        route = p["routes"][0]
        agree = set(route["dense"][:5]) & set(route["lexical"][:5])
        for rank, code in enumerate(p["final"], 1):
            strength = (1 + .5 * (code in agree)) / (3+rank)
            votes[code].append((strength, n))
    result = []
    for code, members in votes.items():
        best = independent_votes(members, roots, signatures)
        score = sum(w * score for w, (score, _) in zip(weights, best))
        result.append(dict(id=code, score=score, lines=[n for _, n in best]))
    return sorted(result, key=lambda r: -r["score"])[:30]


def rankings(ctx, records):
    rows, plans, literals = ctx
    require(records.keys() == literals.keys(), "wrong observation set")
    orders = {n: order(record, "adaptive", False) for n, record in records.items()}
    cases = {}
    original = {p["line"] for p in plans["line"]}
    cost = sum(len(records[str(n)]["routes"]) for n in original)
    for arm, plan in plans.items():
        parts = []
        for item in plan:
            n = str(item["line"])
            parts.append(dict(**item, final=orders[n], routes=records[n]["routes"],
                              literal=sha256(literals[n].encode()).hexdigest()))
        calls = sum(len(p["routes"]) for p in parts)
        selected = {p["line"] for p in parts}
        require(len(original) == len(selected) == len(parts) <= 24 and calls == cost and
                len(selected - original) <= 2, "unequal budget")
        ranking = dict(prior=grounded(parts), grouped=aggregate(parts, rows),
                       capped=aggregate(parts, rows, (1, .10, .05)))
        cases[arm] = dict(selected=sorted(selected), added=sorted(selected-original),
                          removed=sorted(original-selected), calls=calls, ranking=ranking)
    return cases, orders
