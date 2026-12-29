"""Offline graph bindings and ordered state transitions. ADR-0043, ADR-0044."""
# A schema has one discriminating definition per capability. Neighboring
# definitions sharing the same parent do not inherit its behavior.
_SCHEMAS212 = (
    ("gear.repair", "Repair Cost", "repair debit coin|repair coin debit|debit coin repair"),
    ("resource.exert", "Stamina Movement", "exert debit stamina|exert stamina down|stamina down exert"),
    ("resource.spend", "Fuel", "drive debit fuel|drive fuel down|fuel down drive"),
    ("time.cooldown", "Cooldown Time", "cast wait interval|wait interval cast again|cast interval again|interval wait cast|interval cast again"),
    ("combat.reflect", "Projectile Reflection", "deflect missile|missile deflect"),
    ("combat.block", "Shield", "shield absorb count hurt|shield absorb hurt count"),
    ("ai.pursue", "Chase", "enemy pursue prey"),
    ("ai.escape", "Flee", "enemy flee prey"),
    ("ai.cover", "Cover Seeking", "enemy seek cover"),
    ("ai.search", "Last Known Position Search", "seek last location|last location seek"),
    ("ai.utility", "Utility Scoring", "choose highest score candidate|choose candidate highest score|highest score candidate choose"),
    ("boss.phase", "Boss Phase Transition", "boss switch phase|boss health limit phase|boss limit health phase"),
    ("run.pick", "Pick-One Upgrade Choice", "options upgrades choose one|choose one options upgrades|upgrades options choose one"),
    ("world.generate", "Procedural Level Rooms", "random generate rooms|rooms random generate|random rooms generate|generate random rooms"),
    ("world.seed", "Seeded Generation", "map generate seed|seed generate map|generate map seed"),
    ("world.crop", "Farming Crop Cycle", "plant crop grow|crop plant grow"),
    ("progress.catalog", "Codex Journal", "save discover journal|journal save discover|discover save journal|discover journal save"),
    ("save.restore", "Mid-Level Checkpoint", "restore checkpoint|checkpoint restore"),
    ("time.rewind", "Time Rewind", "rewind time|time rewind"),
    ("time.freeze", "Time Freeze", "freeze time interval|time freeze interval"),
    ("time.scale", "Slow Motion", "slow time|time slow"),
    ("time.deadline", "Timed Challenge", "timer expiry lose|lose timer expiry|interval deadline|deadline interval"),
    ("strategy.command", "Real-Time Unit Command", "order unit task|unit order task"),
    ("social.affinity", "Social Relationship Gifts", "gift credit bond|gift bond credit|credit bond gift"),
    ("input.remap", "Accessibility Remap Controls", "remap control|control remap"),
    ("economy.price", "Dynamic Pricing", "price change supply|supply price change|supply change price"),
    ("progress.gate", "Boss-Gated Progression", "defeat boss unlock stage|unlock stage defeat boss"),
    ("session.revive", "Revive Teammate", "revive ally|ally revive"),
)
_WORDS212 = {name: re.compile(expr, re.I) for name, expr in _LEXICON212.items()}


def _bind212(view):
    """Resolve unique endpoints from this view, never from a union of modes."""
    nodes = view["nodes"]
    choices = defaultdict(set)
    for edge in view["edges"]:
        if edge["kind"] != "supports" or not edge["from"].startswith("definition."):
            continue
        left, right = nodes.get(edge["from"]), nodes.get(edge["to"])
        if not left or not right or left["level"] != "L2" or not left["parents"]:
            continue
        if (edge["from"] != left["id"] + "@" + left["version"] or
                edge["to"] != right["id"] + "@" + right["version"]):
            continue
        choices[right["id"], left["title"]].add(edge["from"])
    compiled = defaultdict(list)
    for ability, title, variants in _SCHEMAS212:
        endpoints = choices[ability, title]
        if len(endpoints) != 1:
            continue
        ref, = endpoints
        for variant in variants.split("|"):
            first, *rest = variant.split()
            compiled[first].append((ref, ability, tuple(rest)))
    return compiled


def _ordered212(occurrences, first, rest):
    """For each start, earliest compatible successors minimize the span."""
    from bisect import bisect_left
    for start, end in occurrences[first]:
        spans = [(start, end)]
        for role in rest:
            offsets = occurrences[role]
            pos = bisect_left(offsets, (end,))
            if pos == len(offsets):
                break
            begin, end = offsets[pos]
            if end - start > 96:
                break
            spans.append((begin, end))
        else:
            yield tuple(spans)
