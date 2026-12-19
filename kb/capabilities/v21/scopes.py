"""Pure comparison over declared Cartesian scopes. ADR-0041."""
from itertools import combinations
import json
import sys


def require(ok):
    if not ok:
        raise ValueError("invalid scope comparison")


def atom(x):
    return type(x) is str and x.strip() == x and 0 < len(x) <= 256


def region(data):
    if data is None:
        return None
    require(type(data) is dict and len(data) <= 16)
    result = {}
    for axis, values in sorted(data.items()):
        require(atom(axis) and type(values) is list and 1 <= len(values) <= 64 and all(map(atom, values)))
        result[axis] = sorted(set(values))
    return result


def overlap(left, right):
    if left is None or right is None:
        return "unknown", None
    shared = {}
    for axis in sorted(left.keys() | right.keys()):
        common = set(left.get(axis, right.get(axis))) & set(right.get(axis, left.get(axis)))
        if not common:
            return "disjoint", None
        shared[axis] = sorted(common)
    if shared == left == right:
        return "identical", shared
    if shared == left or shared == right:
        return "contained", shared
    return "partial", shared


def member(scope, point):
    if scope is None:
        return None
    if any(k in point and point[k] not in values for k, values in scope.items()):
        return False
    return True if scope.keys() <= point.keys() else None


PRIORITY = {"preset": 0, "confirmed": 1, "override": 2}


def compare_group(key, rows, point):
    applicable = [r for r in rows if member(r["scope"], point) is True]
    unknown = [r for r in rows if member(r["scope"], point) is None]
    top = max((PRIORITY[r["authority"]] for r in applicable), default=-1)
    winners = [r for r in applicable if PRIORITY[r["authority"]] == top]
    values = {r["value"] for r in winners}
    if any(PRIORITY[r["authority"]] >= top for r in unknown):
        status = "unknown"
    elif len(values) > 1:
        status = "conflict"
    else:
        status = "selected" if winners else "outside"
    comparisons = []
    for a, b in combinations(rows, 2):
        relation, shared = overlap(a["scope"], b["scope"])
        if relation == "disjoint" or a["value"] == b["value"]:
            continue
        at_point = member(shared, point)
        record = dict(left=a, right=b, intersection=shared, relation=relation, active=at_point)
        if at_point is None:
            record["decision"] = "unknown"
        elif not at_point:
            record["decision"] = "outside"
        elif a in winners and b in winners:
            record["decision"] = status
        else:
            record["decision"] = "shadowed" if status == "selected" else status
        comparisons.append(record)
    return dict(object=key[0], property=key[1], status=status, differences=comparisons,
                value=winners[0]["value"] if status == "selected" else None,
                active=[r["source"] for r in applicable], unknown=[r["source"] for r in unknown],
                selected=[r["source"] for r in winners] if status == "selected" else [])


def compare(request):
    require(type(request) is dict and set(request) == {"schema", "settings", "points"})
    require(request["schema"] == "local-scope.request.v1")
    settings, points = request["settings"], request["points"]
    require(type(settings) is list and 1 <= len(settings) <= 64)
    require(type(points) is list and 1 <= len(points) <= 64)
    groups, seen = {}, set()
    for row in settings:
        require(type(row) is dict and set(row) == {"source", "object", "property", "scope", "value", "authority"})
        require(all(atom(row[k]) for k in row if k != "scope"))
        require(row["authority"] in PRIORITY)
        key = (row["object"], row["property"])
        identity = (key, row["source"])
        require(identity not in seen)
        seen.add(identity)
        groups.setdefault(key, []).append(dict(row, scope=region(row["scope"])))
    output = []
    for point in points:
        require(type(point) is dict and all(atom(k) and atom(v) for k, v in point.items()))
        values = [compare_group(key, sorted(rows, key=lambda r: r["source"]), point)
                  for key, rows in sorted(groups.items())]
        output.append(dict(point=point, results=values))
    return dict(schema="local-scope.result.v1", points=output)


if __name__ == "__main__":
    try:
        response = compare(json.loads(sys.stdin.buffer.read().decode("utf-8")))
    except (TypeError, ValueError, RecursionError):
        print('{"schema":"local-scope.result.v1","status":"invalid_request"}')
        sys.exit(2)
    sys.stdout.buffer.write(json.dumps(response, ensure_ascii=False, sort_keys=True).encode("utf-8"))
