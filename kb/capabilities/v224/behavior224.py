"""Compare explicit, local behavior bindings, never missing fields. ADR-0043/0044/0045."""
from decimal import Decimal
from functools import lru_cache
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v223"))
from evidence223 import require
from atoms222 import atoms
from blocks222 import mask, CUT
from ranking221 import order

ARMS = ("original", "rules", "bge", "combined")
ZONES = ((0, 3), (7, 12))
BUDGET = 2
BREAK = re.compile(r"[\r\n;|?\u2028\u2029\u3002\uff01\uff1f\uff1b]|!(?!=)|[.](?=\s|$)")
OPPOSITE = ({"gain", "loss"}, {"open", "close"}, {"draw", "discard"},
            {"single", "all"}, {"local", "global"})
AUX = re.compile(r"^(?>\s|cannot|can|may|must|will|does?|not|never|n['\u2019]t|\u53ef\u4ee5|\u4e0d\u80fd|\u4e0d|\u4f1a|\u65e0\u6cd5|\u5c06)*$", re.I)
LIMIT = re.compile(r"(>=?|<=?|!=|=)([-+]?\d+(?:\.\d+)?)(%?)")


def one(hits, role):
    values = {h["value"] for h in hits if h["role"] == role}
    return values.pop() if len(values) == 1 else ""


def binding(clause):
    """Only unambiguous predicates have polarity, agent or effect arguments."""
    if CUT.search(clause):
        return None
    hits = atoms(clause)
    verbs = [h for h in hits if h["role"] in ("effect", "action")]
    if len(verbs) != 1:
        return None
    verb = verbs[0]
    before = [h for h in hits if h["end"] <= verb["start"]]
    after = [h for h in hits if h["start"] >= verb["end"]]
    if any(h["role"] == "negative" for h in after):
        return None
    subjects = [h for h in before if h["role"] == "actor"]
    actor = ""
    if len(subjects) == 1 and AUX.fullmatch(clause[subjects[0]["end"]:verb["start"]]):
        actor = subjects[0]["value"]
    # Unbound noun phrases do not establish the polarity of a predicate.
    if not actor:
        return None
    # The subject of a following condition is not an argument of this verb.
    boundary = min((h["start"] for h in after if h["role"] == "trigger"), default=len(clause))
    arguments = [h for h in after if h["start"] < boundary]
    recipients = [h for h in arguments if h["role"] == "actor"]
    if len(recipients) > 1:
        return None
    recipient = one(recipients, "actor")
    target = one(arguments, "object")
    guards = [h for h in hits if h["role"] == "condition"]
    condition = variable = ""
    if len(guards) > 1:
        return None
    if guards:
        guard = guards[0]
        variables = [h for h in hits if h["role"] == "object" and h["end"] <= guard["start"]]
        if variables and guard["start"] - variables[-1]["end"] <= 8:
            condition, variable = guard["value"], variables[-1]["value"]
            target = one([h for h in arguments if h != variables[-1]], "object")
    neg = [h for h in before if h["role"] == "negative"]
    if len(neg) > 1 or (neg and verb["start"] - neg[0]["end"] > 4):
        return None
    if not (target or recipient):
        if verb["value"] not in ("jump", "move", "die"):
            return None
        if clause[verb["end"]:].strip(" ,\uff0c:\uff1a"):
            return None
    return dict(actor=actor, verb=verb["value"], target=target, recipient=recipient,
                scope=one(before + arguments, "scope"),
                negative=bool(neg), variable=variable, condition=condition)


@lru_cache(maxsize=2048)
def profile(text):
    prose = mask(text)
    clauses = [c.strip() for c in BREAK.split(prose) if c.strip()]
    facts, incomplete = [], False
    for clause in clauses:
        value = binding(clause)
        if value:
            facts.append(value)
        elif any(h["role"] in ("action", "effect") for h in atoms(clause)):
            incomplete = True
    return facts, incomplete


def disjoint(a, b):
    lhs, rhs = LIMIT.fullmatch(a), LIMIT.fullmatch(b)
    if not lhs or not rhs or lhs[3] != rhs[3]:
        return False
    x, y = Decimal(lhs[2]), Decimal(rhs[2])
    if "!=" in (lhs[1], rhs[1]):
        return x == y and "=" in (lhs[1], rhs[1])

    def contains(m, point):
        bound = Decimal(m[2])
        return {"<": point < bound, "<=": point <= bound, ">": point > bound,
                ">=": point >= bound, "=": point == bound}[m[1]]

    if lhs[1] == "=" or rhs[1] == "=":
        return not (contains(rhs, x) if lhs[1] == "=" else contains(lhs, y))
    if lhs[1][0] == rhs[1][0]:
        return False
    low, high = (x, y) if lhs[1][0] == ">" else (y, x)
    return low > high or low == high and (len(lhs[1]) == 1 or len(rhs[1]) == 1)


def conflict(q, d):
    if q["target"] != d["target"] or q["recipient"] != d["recipient"]:
        return []
    if q["verb"] != d["verb"]:
        if (q["target"] and q["negative"] == d["negative"] and not q["negative"]
                and {q["verb"], d["verb"]} in OPPOSITE):
            return ["effect"]
        return []
    out = []
    if q["actor"] and d["actor"] and q["actor"] != d["actor"]:
        out.append("actor")
    if q["negative"] != d["negative"]:
        out.append("polarity")
    if {q["scope"], d["scope"]} in OPPOSITE:
        out.append("scope")
    if q["variable"] and q["variable"] == d["variable"] and disjoint(q["condition"], d["condition"]):
        out.append("condition")
    return out


def matching(q, d):
    if (q["verb"] != d["verb"] or q["negative"] != d["negative"]
            or q["target"] != d["target"] or q["recipient"] != d["recipient"] or conflict(q, d)):
        return []
    shared = ["verb/" + q["verb"]]
    for k in ("actor", "target", "recipient", "scope"):
        if q[k] and q[k] == d[k]:
            shared.append(k + "/" + q[k])
    if q["variable"] and q["variable"] == d["variable"] and q["condition"] == d["condition"]:
        shared.append("condition/" + q["variable"] + q["condition"])
    return shared


def compare(query, definition):
    source, unclear = profile(query)
    candidate, partial = profile(definition)
    definite = not (unclear or partial) and len(source) == len(candidate) == 1
    opposed = conflict(source[0], candidate[0]) if definite else []
    # A second sentence may offer an alternative. It cannot supply missing
    # arguments for a predicate, nor turn a mismatch into a contradiction.
    shared = max((matching(q, d) for q in source for d in candidate), default=[], key=len)
    return dict(shared=shared, conflicts=opposed,
                adjustment=(-4.0 if opposed else min(2.5, .8 * len(shared))))


def ambiguous(row):
    """Close dense leaders plus disagreement. No label, id or filename inputs."""
    if not row["routes"]:
        return None
    first = row["routes"][0]
    gap = first["similarities"][0] - first["similarities"][1]
    lex = first["lexical"]
    if gap <= .04 and ((lex and lex[0] != first["dense"][0]) or gap <= .01):
        return gap
    return None


def shortlist(keys, records):
    options = []
    for k in keys:
        gap = ambiguous(records[k])
        if gap is not None:
            options.append((gap, int(k), k))
    result = {}
    for _, _, k in sorted(options)[:BUDGET]:
        ranking = order(records[k], "adaptive", False)
        result[k] = [i for a, b in ZONES for i in ranking[a:b]]
    return result


def model_adjustment(ranking, scored):
    if not scored:
        return {}
    keys = [i for a, b in ZONES for i in ranking[a:b]]
    require(set(keys) == set(scored) and all(type(x) is float and math.isfinite(x)
                                              for x in scored.values()), "invalid BGE scores")
    movement = {}
    for a, b in ZONES:
        zone = ranking[a:b]
        local = sorted(zone, key=scored.get, reverse=True)
        for n, key in enumerate(zone):
            movement[key] = .8 * (n - local.index(key)) if len(set(scored[i] for i in zone)) > 1 else 0
    return movement


def rankings(row, text, corpus, scored):
    initial = order(row, "adaptive", False)
    evidence = {k: compare(text, corpus[k]) for k in initial}
    moves = model_adjustment(initial, scored)
    positions = {k: n for n, k in enumerate(initial)}
    arms = {}
    for arm in ARMS:
        def priority(k):
            bonus = evidence[k]["adjustment"] if arm in ("rules", "combined") else 0
            delta = moves.get(k, 0) if arm in ("bge", "combined") else 0
            return positions[k] - bonus - delta

        arms[arm] = sorted(initial, key=priority)
    return arms, {k: v for k, v in evidence.items() if v["adjustment"]}
