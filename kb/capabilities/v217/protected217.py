"""Opt-in, same-language candidate selection for Local 04 (ADR-0040, ADR-0045)."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "v215"))
from hybrid215 import Index, LIMIT, fuse, require

ARMS = ("dense", "hybrid", "leader", "protected")
WINDOW = 10
DENSE_FLOOR = WINDOW // 2
LEXICAL_FLOOR = 3


def _reserve(order, width, required):
    """Keep relative order, removing the lowest optional items first."""
    keep = set(required)
    require(len(keep) <= width and keep.issubset(order), "unsatisfiable reservation")
    spare = width - len(keep)
    selected = []
    for item in order:
        if item not in keep:
            if not spare:
                continue
            spare -= 1
        selected.append(item)
    require(len(selected) == width, "insufficient candidates")
    return selected


def select(dense, lexical, arm):
    """Accept zero-based document indices from two independent rankings."""
    require(arm in ARMS, "invalid strategy")
    require(len(dense) == LIMIT and len(lexical) <= LIMIT, "invalid depth")
    for ids in (dense, lexical):
        require(all(type(i) is int and i >= 0 for i in ids), "invalid index")
        require(len(set(ids)) == len(ids), "duplicate index")
    if arm == "dense":
        return list(dense)
    if arm == "hybrid":
        return fuse(dense, lexical)
    first = dense[0]
    # Compute the full order before either cut. A required item may be
    # outside the legacy top 30. Stable ties follow dense then lexical.
    scores = {}
    for route in (dense, lexical):
        for rank, item in enumerate(route, 1):
            scores[item] = scores.get(item, 0) + 1 / (60 + rank)
    order = sorted(scores, key=scores.get, reverse=True)
    order.remove(first)
    order.insert(0, first)
    if arm == "leader":
        return order[:LIMIT]

    pool = _reserve(order, LIMIT, [*dense[:LIMIT - DENSE_FLOOR], *lexical[:DENSE_FLOOR]])
    head = _reserve(pool, WINDOW, [*dense[:DENSE_FLOOR], *lexical[:LEXICAL_FLOOR]])
    used = set(head)
    return head + [item for item in pool if item not in used]


def search(index, query, arm="protected"):
    """Use only the verified view and the two rankings, never judgments."""
    require(arm in ARMS and ((index.lex is None) == (arm == "dense")), "invalid index strategy")
    dense, lexical, _, similarities = index.recall(query)
    require(all(i < len(index.ids) for i in dense + lexical), "unbound index")
    order = select(dense, lexical, arm)
    final = [index.ids[i] for i in order]
    return dict(arm=arm, mode=index.view["mode"], lang=index.lang,
                snapshot=index.view["snapshot_id"], catalog_version=index.view["catalog_version"],
                dense=[index.ids[i] for i in dense], similarities=similarities,
                lexical=[index.ids[i] for i in lexical], final=final,
                picks=final[:WINDOW], refs=[index.refs[item] for item in final])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("author", "evaluation"))
    parser.add_argument("lang", choices=("zh", "en"))
    parser.add_argument("model", type=Path)
    parser.add_argument("query")
    parser.add_argument("--arm", choices=ARMS, default="protected")
    args = parser.parse_args()
    engine = Index(args.mode, args.lang, args.model, args.arm != "dense")
    print(json.dumps(search(engine, args.query, args.arm), ensure_ascii=False, allow_nan=False))
