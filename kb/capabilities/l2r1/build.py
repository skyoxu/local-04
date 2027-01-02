"""Compile the bilingual L2 revision from pinned evidence (ADR-0040/0041/0042/0066/0067)."""

from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

if __package__:
    from . import localize, supplement
else:
    import localize, supplement

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "releases"
DEST = ROOT / "l2-r5"
TRUST = HERE / "pins-r5.json"
MODES = ("evaluation", "author")
VERSIONS = tuple(f"v2.{i}" for i in range(6, 15))
BINDINGS = {
    "active_hit": "combat.active", "die_face": "physics.dice", "avoidance": "motion.group",
    "jump": "motion.jump", "occlusion": "terrain.light", "pathing": "motion.route",
    "surface_slide": "motion.body", "root_motion": "motion.body", "threat_lock": "combat.target",
    "staffing": "strategy.assign", "terrain_update": "terrain.grid", "formation": "strategy.assign",
    "haul": "economy.harvest", "jump_route": "motion.jump", "spin": "motion.ball",
    "supply": "economy.supply", "sweep": "motion.body", "combat_ai": "ai.plan",
    "grid_hop": "strategy.grid", "status": "combat.status", "action_stack": "action.queue",
    "piece_cycle": "puzzle.piece", "auto_target": "combat.target", "shot_flight": "combat.shot",
    "undo_move": "time.rewind", "drawn_shape": "input.trace", "excavate": "terrain.dig",
    "steer_shot": "combat.shot",
    "pierce": "combat.shot", "ball_pass": "motion.ball",
    "slow": "combat.status", "hot": "combat.status", "weaken": "combat.status",
    "strengthen": "combat.status", "grid_move": "strategy.grid", "horse_mount": "actor.mount",
    "line_build": "world.network", "ricochet": "combat.shot", "ammo": "economy.queue",
    "shared_budget": "resource.budget", "guard_shift": "strategy.assign",
    "nonogram": "puzzle.infer", "drop_input": "puzzle.piece",
    "trace": "input.trace", "expedition_order": "progress.sequence", "orbit_lane": "motion.lane",
    "snake": "strategy.grid", "surround": "motion.flock", "daily_labor": "resource.budget",
    "weapon_restore": "resource.refill", "tactical_pause": "time.freeze",
    "program": "action.queue", "energy_card": "resource.spend", "allocation": "resource.budget",
}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def base(version, mode):
    check(version in VERSIONS and mode in MODES, "Unsupported base")
    folder = ROOT / version / mode
    pin = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))[f"{version}/{mode}"]
    bundle = folder / "bundle.zip"
    check(sha(bundle.read_bytes()) == pin["zip_sha256"], "Bundle mismatch")
    raw = (folder / "receipt.json").read_bytes()
    check(sha(raw) == pin["receipt_sha256"], "Receipt mismatch")
    receipt = json.loads(raw.decode("utf-8"))
    with ZipFile(bundle) as arc:
        body = arc.read("view.json")
    check(sha(body) == receipt["view_sha256"], "View mismatch")
    view = json.loads(body.decode("utf-8"))
    check(view["mode"] == mode and view["snapshot_id"] == pin["snapshot_id"], "Identity mismatch")
    check(("a2z" in view["sources"]) == (mode == "author"), "Source mismatch")
    return view, pin


def plan(mode, kind):
    for source in (("glb", "a2z") if mode == "author" else ("glb",)):
        for row in (HERE / f"{source}-{kind}.psv").read_text(encoding="utf-8").splitlines():
            cols = row.split("|")
            check(all(x.strip() for x in cols), "Empty field")
            yield source, cols


def evidence(view, old, mode):
    with ZipFile(ROOT / "v2.14" / mode / "bundle.zip") as arc:
        for source, doc in view["documents"].items():
            if doc["source"] not in ("glb", "a2z"):
                continue
            raw = arc.read("objects/" + doc["sha256"])
            check(sha(raw) == doc["sha256"], "Original mismatch")
            old[source] = raw.decode("utf-8").splitlines()


def passage(documents, parent, pointer):
    match = re.fullmatch(r"L(\d+)-L(\d+)", pointer)
    check(match, "Invalid pointer")
    start, end = map(int, match.groups())
    check(1 <= start <= end <= len(documents[parent]), "Invalid range")
    return "\n".join(documents[parent][start - 1:end])


def anchor(graph, origin, source):
    ref = graph["refs"][origin]
    item = graph["old"][ref]
    parent, = item["parents"]
    check(graph["documents"][parent]["source"] == source, "Wrong source")
    text = passage(graph["texts"], parent, item["pointer"])
    check(text.strip() == item.get("quote", item["summary"]).strip(), "Quote mismatch")
    return ref, parent, item["pointer"], item["scope"]


def link(graph, origin, kind, target, parent, pointer, **extra):
    graph["edges"].append({"from": origin, "kind": kind, "to": target,
                           "key": parent, "pointer": pointer, **extra})


def insert(graph, ident, title, zh, summary, translation, parent, pointer, version="1.1.0", **fields):
    check(ident not in graph["refs"], f"Duplicate identity {ident}")
    check(re.search("[\u4e00-\u9fff]", zh) and re.search("[\u4e00-\u9fff]", translation), ident)
    check(title.isascii() and summary.isascii(), ident)
    node = dict(id=ident, level="L2", version=version, title=title, summary=summary,
                parents=[parent], pointer=pointer, aliases=[], translations=[zh], **fields)
    node["sha256"] = sha(encode([node, zh, translation]))
    ref = ident + "@" + version
    graph["refs"][ident] = ref
    graph["nodes"][ref] = node
    graph["zh"][ref] = dict(title=zh, summary=translation)
    return ref


def definitions(graph, chinese, mode):
    for ref, node in graph["nodes"].items():
        if ref.startswith("definition."):
            info = chinese[node["id"]]
            check(info["en"] == (node["title"], node["summary"]), "Translation mismatch")
            graph["zh"][ref] = info["zh"]
    locations = {(owner, dest): ptr for _, (owner, dest, _, _, ptr, _) in plan(mode, "maps")}
    for source, (ident, owner, title, zh, summary, translation) in plan(mode, "definitions"):
        _, parent, ptr, _ = anchor(graph, owner, source)
        ptr = locations[owner, ident]
        passage(graph["texts"], parent, ptr)
        ref = insert(graph, ident, title, zh, summary, translation, parent, ptr, scope="mechanism")
        capability = BINDINGS.get(ident.split(":")[1])
        if capability:
            link(graph, ref, "supports", graph["refs"][capability], parent, ptr,
                 basis="scoped behavior", candidate_only=True)


def map_rows(mode, revision):
    check(revision in ("r2", "r3"), "Invalid build revision")
    for source, row in plan(mode, "maps"):
        if revision == "r3" and row[:2] == ["play.chroma_bastion", "definition.m:jump"]:
            continue
        yield source, row, "1.1.0"
    if revision == "r3":
        for source, row in plan(mode, "maps-r3"):
            # The GLB tower has evidence, but the referenced definition is A2Z-only.
            if mode == "evaluation" and row[:2] == ["task.repo_youtd2_attack_cycle", "definition.m:auto_fire"]:
                continue
            yield source, row, "1.2.0"


def maps(graph, mode, revision):
    old_links = {(e["from"], e["to"]): e for e in graph["out"]
                 if e["kind"] == "uses_definition"}
    used = set()
    for source, (owner, target, en, zh, ptr, capabilities), version in map_rows(mode, revision):
        origin, parent, _, scope = anchor(graph, owner, source)
        dest = graph["refs"][target]
        check(target.startswith("definition."), "Invalid map destination")
        edge = old_links.get((origin, dest))
        if edge:
            check(edge["key"] == parent, "Wrong evidence owner")
            check(ptr == edge["pointer"], f"Changed prior evidence: {owner} {target}")
            used.add((origin, dest))
        check(passage(graph["texts"], parent, ptr).strip(), "Empty map evidence")
        name = source + "/" + scope + "/" + target.partition(":")[2]
        ident = "map." + name
        ref = insert(graph, ident, graph["nodes"][dest]["title"], graph["zh"][dest]["title"],
                     en, zh, parent, ptr, scope=scope, map=scope, version=version,
                     map_type="gdd" if source == "a2z" else "scenario",
                     mechanic_slug=target.partition(":")[2], quality="curated",
                     curation="local04", candidate_only=True)
        link(graph, ref, "uses_definition", dest, parent, ptr, quality="curated")
        link(graph, graph["refs"]["source." + parent], "contains", ref, parent, ptr)
        if capabilities != "-":
            for ident in capabilities.split(","):
                dest_ref = graph["refs"][ident]
                check(graph["nodes"][dest_ref]["level"] == "L1", "Expected L1")
                link(graph, ref, "supports", dest_ref, parent, ptr,
                     basis="reviewed instance", candidate_only=True)
        graph["routes"][origin].append(ref)
    check(used == set(old_links), "Lost definition association")
    if mode == "author" and revision == "r3":
        old = "map.a2z/chroma_bastion/jump@1.1.0"
        new = graph["refs"]["map.a2z/chroma_bastion/teleport_blink"]
        check(old not in graph["nodes"] and new in graph["nodes"], "Invalid correction")
        graph["routes"][old].append(new)


def rehome(graph):
    assignments = {e["from"]: e["to"] for e in graph["edges"] if e["kind"] == "uses_definition"}
    supports = {(e["from"], e["to"]) for e in graph["edges"] if e["kind"] == "supports"}
    for edge in graph["out"]:
        owner, dest, kind = edge["from"], edge["to"], edge["kind"]
        check(kind in ("detail", "supports", "preset", "uses_definition"), "Unknown edge")
        if owner.startswith("variant."):
            if kind == "detail":
                check(edge["key"] in graph["nodes"], "Missing inventory capability")
                link(graph, edge["key"], "detail", dest, edge["key"], edge["pointer"],
                     candidate_only=True)
                link(graph, graph["refs"]["definition.o:inventory_limit"], "detail", dest,
                     edge["key"], edge["pointer"], alternative=True, candidate_only=True)
                graph["routes"][owner].append(dest)
            continue
        refs = graph["routes"][owner]
        check(refs, "Lost instance")
        if kind == "uses_definition":
            continue
        # Only transfer a capability to the exact instance that also has definition support.
        # Other links apply to the original passage, not necessarily to every split map.
        if kind == "supports":
            for ref in refs:
                if (assignments[ref], dest) in supports and (ref, dest) not in supports:
                    link(graph, ref, kind, dest, edge["key"], edge["pointer"],
                         basis="source and definition agreement", candidate_only=True)
        if kind in ("detail", "preset", "supports"):
            link(graph, graph["refs"]["source." + edge["key"]], "source_context", dest,
                 edge["key"], edge["pointer"], original_kind=kind, candidate_only=True)


def material_audit(graph):
    stats = Counter()
    pointers = defaultdict(list)
    for e in graph["edges"]:
        if e["kind"] == "uses_definition" and e["from"].startswith(("map.glb/", "map.a2z/")):
            pointers[e["key"]].append(tuple(map(int, re.findall("[0-9]+", e["pointer"]))))
    for node in graph["nodes"].values():
        if node["level"] != "material":
            continue
        parent, = node["parents"]
        if node["id"].startswith("passage."):
            ptr = node["pointer"]
            check(passage(graph["texts"], parent, ptr).strip() == node["summary"].strip(),
                  "Passage does not match source")
            a, b = map(int, re.findall("[0-9]+", ptr))
            overlap = any(lo <= b and a <= hi for lo, hi in pointers[parent])
            stats["passages_touched" if overlap else "passages_unmapped"] += 1
        else:
            stats["sources"] += 1
    return dict(stats)


def validate_paths(graph):
    links = defaultdict(set)
    targets = {}
    for edge in graph["edges"]:
        if edge["kind"] == "supports":
            links[edge["from"]].add(edge["to"])
        if edge["kind"] == "uses_definition" and edge["from"].startswith("map."):
            targets[edge["from"]] = edge["to"]
    visible = {cap for k, caps in links.items() if graph["nodes"][k]["level"] == "L2"
               for cap in caps}
    for edge in graph["out"]:
        owner = edge["from"]
        if edge["kind"] != "supports" or owner.startswith("variant."):
            continue
        check(edge["to"] in visible, f"Lost L1 path: {edge['to']}")
        check(any(links[m] or links[targets[m]] for m in graph["routes"][owner]),
              f"No public path for {owner}")


def validate(graph, removed, mode):
    nodes, edges = graph["nodes"], graph["edges"]
    check(removed <= graph["routes"].keys(), "Unresolved migration")
    check(all(e["from"] in nodes and e["to"] in nodes for e in edges), "Dangling edge")
    check(all(p in graph["documents"] for r in nodes.values() for p in r["parents"]), "Parent missing")
    counts = Counter(k.split(".")[0] for k, r in nodes.items() if r["level"] == "L2")
    check(set(counts) == {"map", "definition"}, "Unexpected L2 class")
    assigned = Counter(e["from"] for e in edges if e["kind"] == "uses_definition")
    pairs = set()
    for k, r in nodes.items():
        if k.startswith("definition."):
            check(k in graph["zh"], "Missing bilingual definition")
        if k.startswith("map.") and r["level"] == "L2":
            check(assigned[k] == 1, "Map reference mismatch")
            pairs.add((r["map_type"], r["map"], r["mechanic_slug"]))
    check(len(pairs) == counts["map"], "Duplicate map")
    check(len(graph["zh"]) == sum(counts.values()) - 9969, "Missing map translation")
    check(len(removed) == (178 if mode == "author" else 74), "Wrong input scope")
    return dict(counts, **material_audit(graph))


def compile_view(view, chinese, mode, revision="r5"):
    old = view["nodes"]
    removed = {k for k in old if k.startswith(("variant.", "task.", "play."))}
    graph = dict(nodes={k: r for k, r in old.items() if k not in removed}, old=old,
                 refs={r["id"]: k for k, r in old.items()}, routes=defaultdict(list),
                 documents=view["documents"], texts={}, edges=[], out=[], zh={})
    for edge in view["edges"]:
        if edge["from"] in removed:
            graph["out"].append(edge)
        elif edge["to"] in removed:
            check(edge["kind"] == "contains", "Unhandled incoming edge")
        else:
            graph["edges"].append(edge)
    evidence(view, graph["texts"], mode)
    definitions(graph, chinese, mode)
    maps(graph, mode, "r3" if revision in ("r4", "r5") else revision)
    rehome(graph)
    validate_paths(graph)
    stats = validate(graph, removed, mode)
    if revision in ("r4", "r5"):
        stats["capability"] = supplement.apply(graph, mode, view["sources"], plan, passage, encode)
    packed = dict(schema="local04.l2-" + revision, mode=mode, statistics=stats, sources=view["sources"],
                  filter_sha256=view["filter_sha256"], documents=graph["documents"],
                  nodes=graph["nodes"], edges=graph["edges"], zh=graph["zh"])
    if revision == "r5":
        localize.extend(packed, encode)
    return packed, graph["routes"]


def bilingual(view):
    return {node["id"]: dict(en=(node["title"], node["summary"]),
                             zh={k: view["definitions_zh"][ref][k] for k in ("title", "summary", "aliases")})
            for ref, node in view["nodes"].items() if ref.startswith("definition.")}


def stage_mode(mode, stage):
    modern, _ = base("v2.14", mode)
    common, _ = base("v2.8", mode)
    chinese = bilingual(modern)
    folder = stage / mode
    folder.mkdir(parents=True, exist_ok=True)
    manifests = {}
    for group, selected in [("classic", common), ("bilingual", modern)]:
        packed, routes = compile_view(selected, chinese, mode)
        body = encode(packed)
        (folder / (group + ".json.gz")).write_bytes(gzip.compress(body, compresslevel=5, mtime=0))
        (folder / (group + "-migration.json")).write_bytes(encode(routes) + b"\n")
        manifests[group] = dict(sha256=sha(body), routes_sha256=sha(encode(routes)),
                                counts=packed["statistics"])
    versions = {}
    for version in VERSIONS:
        view, pin = base(version, mode)
        group = "bilingual" if version == "v2.14" else "classic"
        target = modern if group == "bilingual" else common
        check(view["documents"] == target["documents"] and view["sources"] == target["sources"]
              and view["filter_sha256"] == target["filter_sha256"], "Source boundary changed")
        check(all(target["nodes"].get(k) == r for k, r in view["nodes"].items()), "Base changed")
        check(not (Counter(map(encode, view["edges"])) - Counter(map(encode, target["edges"]))),
              "Removed source edges")
        versions[version] = dict(pin, group=group, added_before_migration=len(target["nodes"])-len(view["nodes"]),
                                 revision=version + "+l2.r5." + manifests[group]["sha256"][:16])
    receipt = dict(schema="local04.l2-r5.receipt", mode=mode, versions=versions, catalogs=manifests)
    (folder / "revision.json").write_bytes(encode(receipt) + b"\n")
    return sha((folder / "revision.json").read_bytes())


def verify_stage(stage, pins):
    for mode in MODES:
        path = stage / mode
        raw = (path / "revision.json").read_bytes()
        check(sha(raw) == pins[mode], "Unexpected receipt")
        receipt = json.loads(raw.decode("utf-8"))
        check(receipt["mode"] == mode and set(receipt["versions"]) == set(VERSIONS), "Incomplete")
        for group, meta in receipt["catalogs"].items():
            body = gzip.decompress((path / (group + ".json.gz")).read_bytes())
            check(sha(body) == meta["sha256"], "Staged graph mismatch")
            routes = (path / (group + "-migration.json")).read_bytes()
            check(sha(routes.removesuffix(b"\n")) == meta["routes_sha256"], "Staged route mismatch")


def publish(destination=DEST, trust=TRUST):
    # One immutable directory for both modes. The reader trusts only the external pin file.
    with TemporaryDirectory(dir=destination.parent, prefix=".stage-l2-") as tmp:
        stage = Path(tmp) / "ready"
        pins = {mode: stage_mode(mode, stage) for mode in MODES}
        verify_stage(stage, pins)
        if trust.exists():
            check(json.loads(trust.read_text(encoding="utf-8")) == pins,
                  "Pinned R5 differs. Publish a new revision.")
        if destination.exists():
            verify_stage(destination, pins)
        else:
            stage.rename(destination)
        if not trust.exists():
            # Rename on the same volume. A failed first install leaves prior releases usable.
            with TemporaryDirectory(dir=trust.parent, prefix=".pins-") as work:
                draft = Path(work) / "pins.json"
                draft.write_bytes(encode(pins) + b"\n")
                draft.rename(trust)
        return pins


if __name__ == "__main__":
    print(publish())
