"""Separate sample coverage, retrieval rates and precision. ADR-0043/0044."""
from collections import Counter


def fraction(numerator, denominator):
    if not 0 <= numerator <= denominator:
        raise ValueError("invalid fraction")
    return {"n": numerator, "of": denominator,
            "percent": round(100 * numerator / denominator, 2) if denominator else None}


def evaluate(rows, reachable, reviewed):
    """One observation per source document. Missing reviews stay unscored."""
    if not rows or len({r["i"] for r in rows}) != len(rows):
        raise ValueError("empty or duplicate document")
    if any(type(r["support"]) not in (float, int) or r["support"] not in (0, 0.5, 1)
           or (r["support"] > 0 and not r["target"]) for r in rows):
        raise ValueError("invalid evidence weight")
    n = len(rows)
    direct = [r for r in rows if r["support"] == 1]
    found = [r for r in direct if r["hit"]]
    targets = {r["target"] for r in rows if r["target"]}
    emitted = {(r["i"], x[2]) for r in rows for x in r["emitted"]}
    if reviewed.keys() - emitted or any(type(v) is not bool for v in reviewed.values()):
        raise ValueError("unobserved or invalid judgment")
    complete = emitted == reviewed.keys()
    controls = sum(r["false_control"] for r in rows)
    terms = sum(1 <= r["term"] <= 3 for r in rows)
    valid = sum(reviewed.values())
    legacy = None
    if complete:
        legacy = round(50 * len(found) / n + 30 * valid / (len(emitted) or 1) + 20 * terms / n, 1)
    return dict(documents=n, languages=dict(Counter(r["lang"] for r in rows)),
                content=round(100 * sum(r["support"] for r in rows) / n, 1),
                direct=fraction(len(direct), n), named=len(targets),
                structural=fraction(len(targets & reachable), len(targets)),
                natural=fraction(len(found), n), direct_recall=fraction(len(found), len(direct)),
                anywhere=fraction(sum(bool(r["whole"]) for r in direct), n),
                reviewed=fraction(len(reviewed), len(emitted)),
                precision=fraction(valid, len(emitted)) if complete else None,
                false_controls=fraction(controls, n), terms=fraction(terms, n), legacy=legacy)
