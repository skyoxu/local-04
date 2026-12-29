"""Finite countermodels for constructed contrasts only. No game session or knowledge writes."""
from itertools import permutations


def enabled(facts, alternatives):
    """Compute grounded consequences. A support cycle cannot justify itself."""
    result = set(facts)
    while True:
        new = {node for node, clauses in alternatives.items() if any(c <= result for c in clauses)}
        if new <= result:
            return result
        result |= new


def revisit(read, choices, drop, rules):
    # Rebuild from surviving direct choices, never seed with earlier derived permissions.
    return frozenset(read), enabled(set(choices) - set(drop), rules)


def advance(cells, outlets, tick):
    """Single step on acyclic routes. Each source cell has at most one outlet."""
    result = dict(cells)
    pending = set(outlets.values())
    while pending:
        ready = {d for d in pending if outlets.get(d) not in pending}
        if not ready:
            raise ValueError("cycle outside the example")
        for dest in sorted(ready):
            eligible = [s for s, d in outlets.items() if d == dest and s in cells]
            if dest not in result and eligible:
                src = min(eligible, key=lambda s: (cells[s][1], s))
                token, _ = result.pop(src)
                result[dest] = token, tick
        pending -= ready
    return result


def exercise():
    if not __debug__:
        raise RuntimeError("Run contrast checks without optimization")
    rules = {"pass": [{"left"}, {"right"}], "gate": [{"pass"}],
             "recap": [{"other"}], "cycle": [{"cycle"}, {"gate"}]}
    read = frozenset({"gate", "ending"})
    saved = {"left", "other"}
    assert revisit(read, saved, {"left"}, rules) == (read, {"other", "recap"})
    assert revisit(read, saved | {"right"}, {"left"}, rules) == (
        read, {"right", "other", "pass", "gate", "cycle", "recap"})
    assert revisit(read, saved, {"left"}, rules) == revisit(read, {"other"}, set(), rules)
    assert saved == {"left", "other"}
    a, b, c, d, e = (2, 1), (1, 5), (1, 3), (3, 3), (4, 3)
    routes = {a: d, b: d, c: d, d: e}
    for order in permutations(routes.items()):
        links = dict(order)
        wait = {a: ("a", 1), b: ("b", 2), c: ("c", 2), d: ("d", 0)}
        blocked = dict(wait)
        blocked[e] = "full", 0
        assert advance(blocked, links, 3) == blocked
        assert advance(wait, links, 3) == {b: ("b", 2), c: ("c", 2), d: ("a", 3), e: ("d", 3)}
        wait[a] = ("a", 2)
        assert advance(wait, links, 3)[d] == ("c", 3)
        del wait[d]
        assert e not in advance(wait, links, 3)
    try:
        advance({}, {a: b, b: a}, 1)
    except ValueError:
        return
    raise AssertionError("cycle accepted")
