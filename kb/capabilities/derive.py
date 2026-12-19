"""Derive references only from an already projected inventory (ADR-0039/0040)."""
from collections import defaultdict
import json
from pathlib import Path

from reader import VIEW, check, fingerprint, validate

HERE = Path(__file__).resolve().parent
VERSION = "0.1.0"
SPIRE = "gdi:data/source/maps/slay-the-spire.json"
BIN = "a2z:gdds/small/bin_bit.md"
HAND = "card-draw-hand-management"
REVIEW = {
    "counter-attack-parry-melee": "Separate counter commitment from timed defense before merging.",
    "arena-fighter-combos": "Check arena movement and cancel conditions against attack chains.",
    "cover-based-positioning": "Check positioning independently from shooting.",
    "cover-based-shooting": "Check firing effects independently from cover selection.",
    "cover-shooter-mechanics": "Composite cover and shooting behavior requires decomposition.",
    "camera_lock_on": "Camera tracking alone does not establish attack targeting.",
    "lock_on_targeting": "Keep attack focus distinct from camera alignment.",
    "day_night_cycle": "Environmental progression need not schedule NPC actions.",
    "combo_multiplier": "A score multiplier does not establish attack cancellation.",
    "inventory_grid": "Slot layout alone does not determine overflow behavior.",
    "fog_of_war": "Check visibility persistence before linking to cell reveal.",
}


def lines(name):
    return (HERE / name).read_text(encoding="utf-8").splitlines()


def short_key(key):
    if key.startswith("gdi:mechanics/"):
        return "g:" + key.split("/")[-1]
    if key.startswith("ogm:data/"):
        return "o:" + Path(key).stem
    if key.startswith("glb:"):
        return "t:" + key.split("/")[0][4:]
    if key.startswith("a2z:gdds/"):
        return "a:" + Path(key).stem
    return key


def ref(name):
    return name + "@" + VERSION


def definitions(texts):
    result = {}
    for key, raw in texts.items():
        tag = short_key(key)
        if tag.startswith(("g:", "o:")):
            d = json.loads(raw)
            result[key] = dict(name=d["name"], summary=d.get("description") or d["summary"],
                               aliases=d.get("aliases", []), scope=d.get("category") or d["domain"],
                               original=d.get("id") or d["slug"], tags=d.get("tags", []))
    return result


class Graph:
    def __init__(self, docs, texts, sources, legacy):
        self.docs = docs
        self.texts = texts
        self.sources = sources
        self.legacy = legacy
        self.nodes = {}
        self.edges = []
        self.decisions = []
        self.caps = defaultdict(list)
        self.defs = definitions(texts)
        self.retain = {}
        for reason, slugs in json.loads((HERE / "materials.json").read_text(encoding="utf-8")).items():
            for slug in slugs:
                check(slug not in self.retain)
                self.retain[slug] = reason
        self.keys = {short_key(k): k for k in docs}
        check(len(self.keys) == len(docs))

    def add(self, name, level, parents, title, summary, scope, aliases=(), **extra):
        key = ref(name)
        check(key not in self.nodes)
        self.nodes[key] = dict(id=name, version=VERSION, level=level, parents=parents,
                               title=title, summary=summary, scope=scope,
                               aliases=list(dict.fromkeys(aliases)), **extra)
        return key

    def edge(self, start, end, kind, key, pointer, **extra):
        self.edges.append({"from": start, "to": end, "kind": kind, "key": key,
                           "pointer": pointer, **extra})

    def link(self, start, key, pointer, caps):
        row = self.nodes[start]
        terms = []
        for cap in dict.fromkeys(caps):
            n = self.nodes[cap]
            self.edge(start, cap, "supports", key, pointer, basis="editorial association")
            # A task-specific specialization is not an alias of its supporting definition.
            if len(n["parents"]) > 1 and n["entry"]["details"].get("task") and key != n["parents"][0]:
                continue
            row["aliases"].extend([n["title"], *n["aliases"]])
            terms.extend(n.get("translations", []))
        row["translations"] = list(dict.fromkeys(terms))
        row["aliases"] = list(dict.fromkeys(row["aliases"]))

    def historical(self):
        for key, original in self.legacy.items():
            if key not in self.docs:
                continue
            check(key == ref(original["id"]) and original["files"][self.docs[key]["locator"]]
                  == self.docs[key]["sha256"])
            n = self.add(original["id"], "L1", [key], original["title"], original["summary"],
                         original["details"]["scope"], original["aliases"], entry=original,
                         lifecycle=original["lifecycle"], origin="preserved")
            if key.startswith("inventory."):
                same = "reject" in key
                self.nodes[n]["comparisons"] = [
                    dict(statements=statements, relation="equivalent" if same == reject else "different_effect",
                         reason=original["details"]["difference"])
                    for reject, statements in ((True, ["\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305", "\u6ee1\u5305\u62d2\u6536", "\u80cc\u5305\u6ee1\u65f6\u62d2\u6536"]),
                                               (False, ["\u80cc\u5305\u6ee1\u65f6\u9500\u6bc1", "\u80cc\u5305\u6ee1\u65f6\u4e0d\u5165\u5305\u540e\u9500\u6bc1"]))]
                self.nodes[n]["aliases"].extend(["\u80cc\u5305\u5df2\u6ee1", "\u80cc\u5305\u6ee1"])
                self.nodes[n]["comparisons"].append(dict(
                    statements=["\u80cc\u5305\u5df2\u6ee1", "\u80cc\u5305\u6ee1", "\u5bb9\u91cf\u4e0d\u8db3", "\u80cc\u5305\u5bb9\u91cf\u5df2\u6ee1"],
                    relation="insufficient", reason="Capacity alone determines neither admission nor destination."))
                # Keep the historical L1 digest. Compare current statements at the variant layer.
                comparisons = [dict(item) for item in self.nodes[n]["comparisons"]]
                comparisons[0]["reason"] = (
                    "Both reject admission and leave the destination unknown." if same else
                    "The statement only rejects admission. This variant also destroys the item.")
                comparisons[1]["reason"] = (
                    "The statement destroys the item. This variant only rejects admission." if same else
                    "Both explicitly destroy the excess item when the inventory is full.")
                variant = self.add("variant." + original["id"], "L2", [key], original["title"],
                                   original["summary"], original["details"]["scope"],
                                   comparisons=comparisons)
                self.link(variant, key, "/", [n])
                rule = self.add("rule." + original["id"], "L3", [key], original["title"],
                                self.texts[key], original["details"]["scope"], pointer="/")
                self.edge(variant, rule, "detail", key, "/")

    def candidates(self, validator):
        for line in lines("terms.psv"):
            name, zh, en, tags, summary, synonyms = line.split("|")
            if not all(t in self.keys for t in tags.split()):
                continue
            parents = [self.keys[t] for t in tags.split()]
            source = self.docs[parents[0]]["source"]
            pin = self.sources[source]
            aliases = [en, *filter(None, synonyms.split(","))]
            scopes = []
            for key in parents:
                d = self.defs.get(key)
                if d:
                    aliases.extend([d["name"], *d["aliases"]])
                scopes.append(d["scope"] if d else short_key(key)[2:])
            scope = " / ".join(scopes)
            detail = dict(behavior=summary, suggested_term=zh, scope=scope, difference=summary,
                          relation="reference", public_reference=True, project_evidence=False)
            if source == "a2z":
                detail.update(task="bin_bit", design_question="How should timeout and input be ordered?")
            entry = dict(kind="capability", id=name, version=VERSION, ref=ref(name), title=zh,
                         aliases=list(dict.fromkeys(aliases)), lifecycle="candidate", details=detail,
                         facets=dict(relation="reference", coverage_scope=scope),
                         provenance=dict(source=pin["url"], url=pin["url"], revision=pin["revision"]))
            validator(entry)
            terms = [a for a in aliases if a.isascii()]
            target = self.add(name, "L1", parents, en, summary, scope, terms, origin="added",
                              translations=[zh, *[a for a in aliases if not a.isascii()]],
                              entry=entry, lifecycle="candidate")
            for key in parents:
                self.caps[key].append(target)

    def catalog(self):
        titles = defaultdict(list)
        for key, d in self.defs.items():
            if key.startswith("gdi:"):
                titles[d["name"]].append(short_key(key)[2:])
        for key, d in self.defs.items():
            slug = short_key(key)[2:]
            caps = self.caps[key]
            instance = self.add("definition." + short_key(key), "L2", [key], d["name"], d["summary"],
                                d["scope"], [slug, *d["aliases"]], original=d["original"], tags=d["tags"])
            self.link(instance, key, "/", caps)
            if slug == "inventory_limit":
                for row in (self.nodes[instance], self.nodes[ref("inventory.limit")]):
                    row["comparisons"] = [dict(statements=["\u80cc\u5305\u5df2\u6ee1", "Inventory full", "\u80cc\u5305\u6ee1"],
                                               relation="insufficient",
                                               reason="Capacity only. Item destination remains unknown.")]
            if key.startswith("gdi:"):
                original = json.loads(self.texts[key])
                for field in ("prerequisites", "synergies", "conflicts"):
                    for i, target in enumerate(original.get(field, [])):
                        if len(titles[target]) == 1:
                            target = titles[target][0]
                        if "g:" + target in self.keys:
                            self.edge(instance, ref("definition.g:" + target), field, key,
                                      "/" + field + "/" + str(i))
            detail = self.add("rule." + short_key(key), "L3", [key], d["name"], d["summary"],
                              d["scope"], [slug], pointer="/")
            self.edge(instance, detail, "detail", key, "/")
            decision = "pending" if slug in REVIEW else "material"
            check(int(bool(caps)) + int(slug in REVIEW) + int(slug in self.retain) == 1)
            reason = REVIEW.get(slug) or self.retain.get(slug)
            targets = {}
            for cap in caps:
                node = self.nodes[cap]
                parents = node["parents"]
                action = "added" if len(parents) == 1 else "merged"
                if key != parents[0] and node["entry"]["details"].get("task"):
                    action = "related"
                targets[cap] = dict(decision=action, parents=parents, reason=node["summary"])
            if targets:
                decision = "added" if any(t["decision"] == "added" for t in targets.values()) else "merged"
                reason = " ".join(t["reason"] for t in targets.values())
            self.decisions.append(dict(key=key, original=d["original"], instance=instance,
                                       capabilities=caps, targets=targets, decision=decision, reason=reason))

        self.variants()

    def variants(self):
        # Partial overlap is a navigable comparison, never an alias or a merge.
        for slug, other, reason in (
            ("directional-burst-movement", "dash", "Direction and control restrictions may differ."),
            ("time-charged-attack", "charged_attack", "Charge time need not imply the same release behavior."),
            ("permadeath-unit-loss", "permadeath", "Loss of a unit differs from ending an entire run."),
            ("permadeath-run-structure", "permadeath", "Check what persists after a run ends."),
            ("jump-cutoff", "variable_jump_height", "Release cutoff is one way of controlling jump height."),
            ("dialogue-choice-consequences", "dialogue_choice", "A choice widget does not prove consequences."),
            ("tech-tree-unlocks", "tech_tree", "Research prerequisites and unlock scope vary."),
            ("depletable-health-pool", "health", "Storage of health does not specify a depletion rule."),
            ("metaprogression", "meta_progression", "Compare which benefits persist across sessions."),
            ("counter-attack-parry-melee", "parry", "A counterattack may require a separate command."),
        ):
            key = "gdi:mechanics/" + slug
            if key in self.docs and "o:" + other in self.keys:
                self.edge(ref("definition.g:" + slug), ref("definition.o:" + other), "related",
                          key, "/summary", reason=reason, basis="editorial comparison")

    def maps(self):
        for key, raw in self.texts.items():
            if not key.startswith("gdi:data/source/maps/"):
                continue
            d = json.loads(raw)
            game = d["slug"]
            quality = d["metadata"]["quality_tier"]
            for i, item in enumerate(d["mechanics"]):
                slug = item["mechanic_slug"]
                source = self.keys["g:" + slug]
                ident = game + "/" + slug
                pointer = "/mechanics/" + str(i)
                facts = dict(quality=quality, map=game, map_type=d["map_type"], mechanic_slug=slug,
                             phase=item["phase"], role=item["role"], weight=item["weight"],
                             domain=item["domain"], pointer=pointer)
                name = self.defs[source]["name"]
                aliases = [slug, game, d["title"], name]
                instance = self.add("map." + ident, "L2", [key, source], name, item["expression"],
                                    game, aliases, **facts)
                detail = self.add("rule." + ident, "L3", [key], name, item["expression"],
                                  game, aliases, **facts)
                self.edge(instance, detail, "detail", key, pointer + "/expression")
                self.edge(instance, ref("definition.g:" + slug), "uses_definition", key,
                          pointer + "/mechanic_slug", quality=quality)
                self.link(instance, key, pointer, self.caps[source])
                for j, target in enumerate(item.get("depends_on", [])):
                    self.edge(instance, ref("map." + game + "/" + target), "depends_on", key,
                              pointer + "/depends_on/" + str(j), quality=quality, map=game)

    def materials(self, selected):
        for row in selected:
            key = row["key"]
            if row["kind"] == "material":
                self.add("source." + key, "material", [key], row["title"], row["summary"],
                         row["locator"], row["aliases"])

    def finish(self, metadata):
        for node in self.nodes.values():
            node["sha256"] = fingerprint(node)
        changes = {which: [r for r, n in self.nodes.items() if n.get("origin") == which]
                   for which in ("preserved", "added")}
        changes.update(retired=[], mappings=[])
        view = dict(schema=VIEW, documents=self.docs, sources=self.sources, nodes=self.nodes,
                    edges=self.edges, changes=changes, decisions=self.decisions, **metadata)
        view["snapshot_id"] = "kbc-" + fingerprint(view)[:24]
        validate(view)
        return view
