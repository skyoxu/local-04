"""Scoped presets and source-local passages. No scoring files (ADR-0040)."""
import json
import re

from derive import BIN, SPIRE, HAND, lines, ref, short_key
from reader import check

CASES = {
    "atom_attack_cooldown": (
        "The rules the arbiter enforces",
        "A grant debits the shared bank immediately. Only that turret enters recovery.",
        ["With one shot left, a second request in the same frame cannot reuse that charge.",
         "One turret recovering does not block another ready turret with sufficient charge."]),
    "atom_active_frames": (
        "Attack sequence",
        "Windup cannot hit. Check moving target range in active frames, then recover.",
        ["A target in range on input but outside throughout the active window is not hit."]),
    "combo_boss": (
        "Goal",
        "Track threat with switch tolerance, navigate around walls, respect strike range and recovery.",
        ["An in-range target does not authorize a strike while the weapon is cooling down.",
         "A small threat fluctuation alone does not require switching."]),
}


def passages(raw):
    content = raw.splitlines()
    starts = [0] + [i for i, line in enumerate(content) if i and re.match(r"^#{2,4}\s+", line)]
    for start, end in zip(starts, starts[1:] + [len(content)]):
        text = "\n".join(content[start:end])
        if text.strip():
            yield "L%d-L%d" % (start + 1, end), content[start].lstrip("# ").strip(), text


GROUP = re.compile(r"\b(loops?|mechanics?|gameplay|rules?|card:|controls?|core flow|"
                   r"state-transition puzzle|puzzle switches|lamps\b|move limit\b)", re.I)


def documents(g):
    tasks = {k: values for k, *values in (line.split() for line in lines("tasks.txt"))}
    for key, raw in g.texts.items():
        tag = short_key(key)
        if not tag.startswith(("a:", "t:")):
            continue
        name = tag[2:]
        task = tag.startswith("t:")
        case = CASES.get(name)
        parents = [key]
        if task:
            check(key == "glb:" + name + "/game/README.md")
            caps = [ref(c) for c in tasks[name] if ref(c) in g.nodes]
        else:
            caps = list(g.caps[key])
            if key == BIN:
                caps.append(ref("input.sort_side"))
        sections = list(passages(raw))
        initial = " ".join(raw.split())[:520]
        summary = case[1] if case else initial
        instance = g.add(("task." if task else "gdd.") + name, "L2", parents, sections[0][1],
                         summary, name, [name], category=name.split("_")[0] if task else "gdd",
                         coverage="related" if caps else "No reviewed L1 association")
        evidence = "/"
        for pointer, title, text in sections:
            detail = g.add("passage." + tag + "." + pointer, "L3", parents, title, text,
                           name, [name], pointer=pointer)
            section = instance
            if case and title == case[0]:
                g.nodes[detail]["review_notes"] = case[2]
                g.nodes[instance].update(review_notes=case[2], pointer=pointer)
                evidence = pointer
            if not task and GROUP.search(title):
                section = g.add("group." + name + "." + pointer, "L2", parents, title,
                                text[:520], name, [name], pointer=pointer, category="source section")
                g.edge(instance, section, "contains", key, pointer)
                if name == "bin_bit" and title == "Core Loop":
                    g.link(section, key, pointer, caps)
            g.edge(section, detail, "detail", key, pointer)
        check(not case or evidence != "/")
        g.link(instance, key, evidence, caps)


def presets(g):
    for key, raw in g.texts.items():
        if g.docs[key]["source"] != "genres" or not key.startswith("genres:"):
            continue
        data = json.loads(raw)
        name = data["slug"]
        g.add("genre." + name, "L0", [key], name.replace("-", " "), data["family"],
              "genre", [name, *data["examples"]], metadata=data, basis="source_metadata",
              dimension="genre", parameters="unknown")

    def suggest(name, title, dimension, scope, value, key, genre, pointer, linked, basis):
        parents = [key, "genres:/en/generos/" + genre + "/"]
        if not all(k in g.docs for k in parents):
            return
        target = g.add("preset." + name, "L0", parents, title, value, scope,
                       [dimension, genre], dimension=dimension, basis=basis, pointer=pointer)
        g.edge(ref(linked), target, "preset", key, pointer)

    suggest("combat_turn", "Turn-based combat", "time", "scene:card_battle",
            "Turn-based card battles. No timing outside combat is implied.", SPIRE,
            "roguelike-deckbuilder", "/gdd_outline/core_loop", "map.slay-the-spire/" + HAND, "source")
    suggest("route", "Branching map", "space", "phase:route_selection",
            "Choose a branch between encounters.", SPIRE, "roguelike-deckbuilder",
            "/mechanics/1", "map.slay-the-spire/roguelike-map-routing", "editorial")
    if "o:gravity" in g.keys:
        suggest("gravity", "Platform gravity", "motion", "object:platform_scene/character",
                "Apply gravity to this character only. Vector and magnitude remain unresolved.",
                g.keys["o:gravity"], "platformer", "/description", "definition.o:gravity", "editorial")
    if "o:top_down_camera" in g.keys:
        suggest("camera", "Top down view", "camera", "scene:tactics",
                "Consider an overhead view for a tactical scene.", g.keys["o:top_down_camera"],
                "turn-based-strategy", "/description", "definition.o:top_down_camera", "editorial")
    if BIN in g.docs:
        for dimension, name, title, value, scope, pointer in (
            ("input", "direction", "Directional classification", "Left or right",
             "phase:active_icon", "L3-L7"),
            ("loop", "resolve", "Classification loop", "Resolve, show feedback, advance or finish",
             "phase:classification", "L46-L56"),
            ("integration", "fixed_update", "Fixed update", "2D engine with a 60 Hz fixed update",
             "project:bin_bit", "L14-L16"),
        ):
            key = g.add("preset." + name, "L0", [BIN], title, value, scope,
                        ["bin_bit", dimension], dimension=dimension, basis="source", pointer=pointer)
            g.edge(ref("gdd.bin_bit"), key, "preset", BIN, pointer)
