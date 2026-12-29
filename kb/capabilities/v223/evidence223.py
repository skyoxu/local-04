"""Independent evidence and bounded pre-retrieval supplementation. ADR-0043/0044/0065."""
from collections import defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v222"))
from blocks222 import partition, plan_for, quality, base, require, identity
from atoms222 import features, overlap, shingles

METHODS = ("prior", "max", "independent", "structure")
RESERVE = 3


def categories(row):
    """Specific categories must come from the source scan, never from the judge."""
    return {k for k in features(row["atoms"])
            if k.startswith(("effect/", "action/", "object/", "scope/", "trigger/"))}


def supplement(text, rows, choices):
    """Allocate all slots before search. The original plan is a separate control."""
    fixed = choices[:base.LINES-RESERVE]
    if len(choices) < base.LINES:
        return choices, []
    used = {identity(text, r) for r in fixed}
    covered = set().union(*(categories(r) for r in fixed))
    extra = []
    eligible = [(r, identity(text, r), categories(r)) for r in rows
                if r["weight"] and r["strong"] and "duplicate_of" not in r]
    for _ in range(RESERVE):
        options = [(r, seq, tags - covered) for r, seq, tags in eligible
                   if seq and seq not in used and tags - covered]
        if not options:
            break
        pick, key, new = max(options, key=lambda v: (len(v[2]), quality(v[0]), -v[0]["line"]))
        fixed.append(pick)
        used.add(key)
        covered.update(new)
        extra.append(dict(line=pick["line"], missing=sorted(new)))
    for r in choices:
        if len(fixed) == base.LINES:
            break
        key = identity(text, r)
        if key not in used:
            fixed.append(r)
            used.add(key)
    require(len(fixed) == base.LINES, "incomplete refill")
    return fixed, extra


def prepare(text, lang):
    rows, plans, selected = partition(text, lang)
    together, extra = supplement(text, rows, selected)
    plans["supplement"] = plan_for(rows, together)
    scan = {r["line"] for r in rows if r["strong"]}
    audit = {}
    queries = {}
    for key, (items, why) in plans.items():
        chosen = {r["line"] for r in items}
        audit[key] = dict(both=sorted(scan & chosen), search_only=sorted(chosen - scan),
                          scan_only=[dict(line=i, reason=why[i-1]) for i in sorted(scan - chosen)])
        for r in items:
            literal = text[r["start"]:r["end"]]
            i = str(r["line"])
            require(literal and queries.setdefault(i, literal) == literal, "literal drift")
    before = {row["line"] for row in selected}
    after = {row["line"] for row in together}
    return rows, plans, queries, dict(refill=extra, added=sorted(after-before),
                                      removed=sorted(before-after), overlap=audit)


def signatures(part, row, text):
    seq = identity(text, row)
    facts = features(row["atoms"])
    # A large overlap alone must never erase a short condition or direction.
    guard = tuple(x for x in seq if x not in {"the", "a", "an"})
    return dict(sequence=seq, grams=shingles(seq), facts=facts, guard=guard, root=row["root"],
                line=part["line"], strong=row["strong"], kind=row["kind"])


def dependent(a, b):
    if a["sequence"] == b["sequence"] or a["root"] == b["root"]:
        return True
    return (a["guard"] == b["guard"] and a["facts"] == b["facts"]
            and overlap(a["grams"], b["grams"]) >= .72)


def confidence(part, sig, method):
    raw = part["routes"][0]
    agreement = set(raw["dense"][:5]).intersection(raw["lexical"][:5])
    factor = 1.0
    if method == "structure":
        factor += .20 * sig["strong"]
        factor += .10 * (sig["strong"] and sig["kind"] in ("parameter", "table", "list"))
    for rank, key in enumerate(part["final"], 1):
        yield key, factor * (1 + .5 * (key in agreement)) / (3 + rank)


def combine(passages, rows, text, method):
    """Discount independent runners-up. Keep scored evidence distinct from other mentions."""
    require(method in METHODS, "unknown aggregation")
    if method == "prior":
        from ranking221 import grounded
        return grounded(passages)
    votes = defaultdict(list)
    for part in passages:
        sig = signatures(part, rows[part["line"]-1], text)
        for key, strength in confidence(part, sig, method):
            votes[key].append((strength, sig))
    weights = (1,) if method == "max" else (1, .20, .10)
    result = []
    for key, items in votes.items():
        score, leaders, aliases = 0, [], []
        for value, sig in sorted(items, key=lambda v: (-v[0], v[1]["line"])):
            if any(dependent(sig, other) for other in leaders):
                aliases.append(sig["line"])
            elif len(leaders) < len(weights):
                score += weights[len(leaders)] * value
                leaders.append(sig)
        result.append(dict(id=key, score=score, lines=[s["line"] for s in leaders],
                           corroborating=sorted(aliases)))
    return sorted(result, key=lambda r: -r["score"])[:30]
