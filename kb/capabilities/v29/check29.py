"""Paired checks on isolated v2.8 and v2.9 readers, including rejected scopes."""
from pathlib import Path
import sys

from build29 import HERE, output_directory, canonical, check, digest, parent, parse, trusted
sys.path.insert(0, str(HERE.parent / "v28"))
from check28 import behavior, cases, Examples, labels, paraphrases, query, rejects, run, scenarios, verified


def phrases():
    for row in (HERE / "diagnostics.psv").read_text("utf8").splitlines():
        slug, zh, en = row.split("|")
        for text in (zh, en):
            yield "diagnostic", slug, text
    for row in (HERE / "variants.psv").read_text("utf8").splitlines():
        slug, zh, en, negative = row.split("|")
        for text in (zh, en):
            yield "variant", slug, text
        yield "negative", slug, negative
        for text in ("禁止" + zh, "never " + en, en + "?", zh.replace(" ", "\n", 1),
                     zh.replace(" ", "\u2028", 1), zh.replace(" ", " | ", 1)):
            yield "boundary", slug, text

    for text in ("回退 已读记录已被清除 下游进度仍保留", "回退 已读历史已经被删除 下游仍然保留",
                 "循环 日志已被清空 仍然保留场景", "旧结局可回看，本轮权限已经失效且该规则已失效",
                 "甲方击退敌人 乙方更新预警", "回退 已读被清除 下游保留", "回退 已读历史清除 下游进度保留", "循环 日志清空 保留场景",
                 "卖出 原价 回款 不返还升级费且该规则已作废", "出售旧塔\n该物品按原价返还押 金",
                 "出售旧塔\n该物品无 需按原价返还金币", "出售旧塔 按原价返还金币 规则已 废除",
                 "回退 清除 已读 保留 下游", "循环 清空 日志 保留 场景", "回退 清除-已读 保留-下游",
                 "出售旧塔 按原价返还金币 规则已失效", "sell an item refund the deposit at original price",
                 "rollback clear-the-read-history downstream", "规则已 失效 出售旧塔 按原价返还金币",
                 "出售旧塔 无需按原价返还", "失焦 无需暂停 松键", "回退 清除已读 保留下游", "重置清除日志 保留场景 循环", "除非击退 更新 预警",
                 "证件 缺件 矛盾 仅供参考", "planned conveyor conflict merge priority",
                 "除非出售旧塔 按原价返还金币", "出售旧塔 原价 不返还升级费",
                 "planned sell an item refund original cost", "出售旧塔 按原价返还金币 仅供参考",
                 "出售旧塔 修理费按原价返还", "sell an item and refund its original price revoked",
                 "出售旧塔 按原价返还押金", "出售旧塔 按原价返还 规则已废除", "证件缺件拒绝 矛盾退回"):
        yield "boundary", "resale", text


def target(slug):
    return "definition.c:" + slug + "@0.1.0"


def short_suite(files, pin, old_files, old_pin):
    rows = list(phrases())
    requests = query([text for _, _, text in rows])
    diagnostic = [r for r in rows if r[0] == "diagnostic"]
    check(len(diagnostic) == 22 and len(set(k for _, k, _ in diagnostic)) == 11)
    variants = [(k, t) for kind, k, t in rows if kind == "variant"]
    check([k for k, _ in variants] == [k for _, k, _ in diagnostic])
    check(len({t for kind, _, t in rows if kind in {"diagnostic", "variant"}}) == 44)
    check([k for kind, k, _ in rows if kind == "negative"] == [k for _, k, _ in diagnostic[::2]])
    controls = {target(k) for _, k, _ in diagnostic}
    answers = run(files, pin, requests)
    before = run(old_files, old_pin, requests)
    counts, old, details = {}, 0, []
    for i, ((kind, key, text), item) in enumerate(zip(rows, answers, strict=True)):
        shown = pin["mode"] == "author" or key == "resale"
        wanted = shown and kind in {"diagnostic", "variant"}
        hits = [(rank, m) for rank, m in enumerate(item["matches"], 1) if m["node"]["ref"] in controls]
        if [m["node"]["ref"] for _, m in hits] != ([target(key)] if wanted else []):
            raise ValueError((pin["mode"], kind, key, text, [m["node"]["ref"] for _, m in hits]))
        if kind == "diagnostic":
            old += any(m["node"]["ref"] == target(key) for m in before[i]["matches"][:3])
        for rank, match in hits:
            proof = match["comparison"]
            check(rank <= 3 and proof["relation"] == "related" and proof["candidate_only"])
            check(proof["lines"] == [1] and all(s in text for s in proof["signals"]))
            prior = next((m for m in before[i]["matches"] if m["node"]["ref"] == target(key)), None)
            if prior:
                check(proof == prior["comparison"])
            else:
                check((proof["basis"], proof["strength"]) == ("context", "reference"))
            if proof["basis"] == "context":
                check(proof["strength"] == "reference" and len(proof["signals"]) == 3)
                check("No action" in proof["reason"])
            else:
                check(proof["basis"] == "behavior" and proof["strength"] == "strong")
            name = kind + "_" + proof["strength"]
            counts[name] = counts.get(name, 0) + 1
            details.append(dict(case=i, ref=target(key), rank=rank, strength=proof["strength"]))
    check(old == (9 if pin["mode"] == "author" else 1))
    print(pin["mode"], "short queries", len(rows), "previous top3", old, counts, flush=True)
    distances = ["体力 5 格，方向键移动，斜向归一", "斜向移动，瞄准 6 格内目标",
                 "移动最多 3 格，按正交连通", "生命值5格，正交移动两格",
                 "每回合移动到正交相邻的一格", "移动力为3格，仅限正交", "仅限正交移动，最多3格"]
    distances.extend(["每回合最多三格的正交移动", "角色每回合可向正交方向移动约三格", "单位每回合可正交移动不多于两格",
                      "斜向移动，瞄准格子内目标", "体力三格的角色做正交移动", "按正交移动到相邻格子"])
    units = [None, None, "3 格", "两格", "一格", "3格", "3格", "三格", "三格", "两格", None, None, "格子"]
    for answer, unit in zip(run(files, pin, query(distances)), units, strict=True):
        grid = [m["comparison"] for m in answer["matches"] if m["node"]["id"] == "definition.g:tactics-grid-movement"]
        check(not grid if unit is None else len(grid) == 1 and unit in grid[0]["signals"])
    return dict(previous=old, counts=counts, details=details, tests=len(rows), grid=len(distances))


def regression(home, mode):
    pin = trusted(mode)
    files, view = verified(home / mode, pin)
    old, original = parent(mode)
    base = parse(original["view.json"])
    check(old["zip_sha256"] == pin["parent_zip_sha256"] and pin["baseline"] == old["snapshot_id"])
    check(set(files) == set(original))
    check({n for n in files if files[n] != original[n]} == {"ranking.py", "view.json", "counterexamples.json"})
    check({k for k in view if base[k] != view[k]} == {"snapshot_id", "baseline", "retrieval"})
    check(base.keys() == view.keys() and (mode == "author") == ("a2z" in view["sources"]))
    check(dict(base["retrieval"], **{"ranking.py": digest(files["ranking.py"])}) == view["retrieval"])
    bridge = b"        phrase_exclusions = (change, denied, revoked)\n"
    check(files["ranking.py"].count(bridge) == 1)
    normalized = files["ranking.py"].replace(bridge, b"")
    narrow = (b'                    if tag == "strategy.grid":\n'
              b"                        matches = _grid_roles(sentence, roles, matches)\n")
    check(normalized.count(narrow) == 1)
    normalized = normalized.replace(narrow, b"")
    denial = b" or denied.search(_veto_text(frame[:hi]))"
    check(normalized.count(denial) == 1)
    normalized = normalized.replace(denial, b"")
    frame = b" or _invalid_part(part, change, revoked)"
    check(normalized.count(frame) == 1)
    normalized = normalized.replace(frame, b"")
    check(normalized.startswith(original["ranking.py"]))
    if mode == "evaluation":
        added = normalized[len(original["ranking.py"]):]
        for line in (HERE / "author.psv").read_text("utf8").splitlines():
            check(line.split("|")[1].encode() not in added)
    index = parse(original["counterexamples.json"])
    check(dict(index, snapshot_id=pin["snapshot_id"]) == parse(files["counterexamples.json"]))
    reader = Examples(home / mode, pin["receipt_sha256"], mode, pin["snapshot_id"], pin["filter_sha256"])
    rejects(Examples, home / mode, pin["receipt_sha256"], mode, pin["baseline"], pin["filter_sha256"])
    controls = {target(key) for _, key, _ in phrases()} & view["nodes"].keys()
    check(len(controls) == (11 if mode == "author" else 1))
    short = short_suite(files, pin, original, old)
    scoped = behavior(files, pin, controls)
    probes = paraphrases(view, files, pin)
    history = labels() + cases(mode) + scenarios(reader)
    queries = query([r["text"] for r in history])
    for q, record in zip(queries, history, strict=True):
        q["id"] = record["id"]
    before, after = run(original, old, queries), run(files, pin, queries)
    changed = [q["id"] for q, a, b in zip(queries, before, after, strict=True) if a != b]
    print(mode, "paired", len(history), "changed", changed, flush=True)
    check(not changed)
    return dict(snapshot=pin["snapshot_id"], zip_sha256=pin["zip_sha256"], short=short,
                prior_composites=scoped, probes=probes, paired=len(history), differences=changed)


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else output_directory()
    report = {m: regression(folder, m) for m in ("evaluation", "author")}
    print(canonical(report).decode("utf8"))
