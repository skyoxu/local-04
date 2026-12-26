"""Deterministic offline screening of design text, ADR-0053."""
import re
import sys
import json
from collections import Counter


def sections(text):
    norm = re.sub(r"(?m)^# .*?$", "", text)
    blocks = re.split(r"(?m)^## +", norm)
    focus = [b for b in blocks[1:] if re.search(
        r"(?i)core loop|high concept|overview|game concept|core gameplay|game summary|gameplay loop",
        b.split("\n", 1)[0])]
    selected = "\n".join(b[:2400] for b in (focus[:3] or blocks[:3]))
    return re.sub(r"\s+", " ", selected.replace("*", " ").casefold())


def literal(text, term):
    word = term.casefold()
    if len(word) < 2:
        return False
    if word.isascii():
        return re.search(r"(?<![a-z0-9])" + re.escape(word) + r"(?![a-z0-9])", text) is not None
    return word in text


def baseline(data, text):
    """Proxy using only v4 names, approved aliases and unqualified candidate links."""
    intro = sections(text)
    hits = {}
    for key, guide in data["guides"].items():
        terms = [s for s in guide["terms"] if literal(intro, s)]
        if terms:
            hits[key] = max(map(len, terms))
    guides = sorted(hits, key=lambda key: (-hits[key], key))[:3]
    pool = Counter(s for g, s in data["links"] if g in guides)
    loops = [s for s, _ in pool.most_common() if data["items"][s]["role"] == "loop"][:3]
    return dict(guides=guides, loops=loops, related=[s for s, _ in pool.most_common(6)],
                gaps=[], conflicts=[], h2_eligible=False)


def find(text, term):
    pattern = (r"(?<![a-z0-9])" if term.isascii() else "") + "(?:" + term + ")"
    if term.isascii() and len(term) <= 4:
        pattern += r"(?![a-z])"
    for match in re.finditer(pattern, text):
        start = match.start()
        before = re.split(r"[.!?;\n。！？]|(?:\bbut\b)", text[max(0, start-55):start])[-1]
        if re.search(r"\b(no|non|not|never|without|exclude[sd]?|disabled|doesn't)\b"
                     r"|不含|不使用|禁止|没有|不支持|不需要|无需|不用|排除", before):
            continue
        return dict(term=match.group(), offset=start)
    return None


def recognize(data, text):
    rules = data["rules"]
    intro = sections(re.sub(r"(?im)^## +(high.concept|game essentials|game summary|概要|玩法|核心循环|概述)", "## Overview ", text))[:4500]
    if not intro or not re.search(r"(?i)^## .*(overview|concept|essentials|summary|概要|概述)", text, re.M):
        intro = " ".join((text[:1200].casefold(), intro))[:4500]
    intro = re.sub(r"\s+", " ", intro)
    scores, guides, evidence = Counter(), Counter(), {}
    for key, guide in data["guides"].items():
        if any(find(intro, re.escape(term.casefold())) for term in guide["terms"] if len(term) >= 2):
            guides[key] = 7
    for key, rule in rules["terms"].items():
        signals = [m for t in rule["terms"] if (m := find(intro, t))]
        if not signals:
            continue
        first = min(s["offset"] for s in signals)
        score = 2 + min(3, len(signals)) + (4 if first < 400 else 2 if first < 1100 else 0)
        if any(len(s["term"]) >= 9 for s in signals):
            score += 1
        scores[key] = score
        evidence[key] = signals
        guides[rule["guide"]] = max(guides[rule["guide"]], score)
    for key, terms in rules["genres"].items():
        hits = [m for term in terms if (m := find(intro, term))]
        if hits:
            guides[key] = max(guides[key], 12 if min(m["offset"] for m in hits)<800 else 8)
    gaps = [key for key, terms in rules["missing"].items() if any(find(intro, t) for t in terms)]
    # Long-form evidence outside the overview may propose a secondary, never a root.
    if len(text) > 2500:
        detail = re.sub(r"\s+", " ", text.casefold())
        options = [key for key in rules["terms"] if key not in scores and
                   data["items"][key]["role"] == "support"]
        for key in options:
            for pattern in rules["secondary"].get(key, []):
                match = find(detail, pattern)
                if match:
                    scores[key] = 1
                    evidence[key] = [dict(match, section="body")]
                    break
    rank = sorted(scores, key=lambda k: (-scores[k], min(m["offset"] for m in evidence[k]), k))
    loops = [k for k in rank if data["items"][k]["role"] == "loop" and scores[k] >= 5][:3]
    if not loops:
        gaps.append("unresolved_loop")
    related = rank[:6]
    return dict(guides=[k for k, _ in guides.most_common(3)], loops=loops, related=related,
                evidence={k: evidence[k] for k in set(loops + related)}, gaps=gaps,
                h2_eligible=False)


def conflicts(data, members, phases, overrides):
    items, rules = data["items"], data["rules"]
    errors = []
    owned = {}

    def claim(phase, kind, key, owner):
        incumbent = owned.setdefault((phase, kind, key), owner)
        if incumbent != owner:
            errors.append([kind, key, incumbent, owner])

    for name in members:
        profile = items[name]["profile"]
        phase = phases.get(name, "play")
        host, clock = profile["integration"], profile["time"]
        changes = overrides.get(name, {})
        for action in host["actions"]:
            claim(phase, "input", changes.get("inputs", {}).get(action, action), name)
        for field in host["state"]:
            local = field["name"]
            claim("*", "state", changes.get("state", {}).get(local, name+"."+local), name)
        for slot in host["slots"]:
            local = slot["name"]
            if slot["required"]:
                claim(phase, "slot", changes.get("slots", {}).get(local, name+"."+local), name)
        if profile["camera"]["mode"] in ("follow", "focus"):
            claim(phase, "camera", "view", name)
        if clock["scheduler"] == "fixed":
            claim(phase, "fixed_hz", "tick", str(clock["fixed_hz"]))
        if clock["mode"] != "event":
            claim(phase, "clock", "mode", clock["mode"])
    for a, b in rules["excludes"]:
        if {a,b} <= set(members) and phases.get(a,"play") == phases.get(b,"play"):
            errors.append(["exclusive", "scope", a, b])
    return errors


def validate_options(items, selected, phases, bindings):
    if not isinstance(phases, dict) or not isinstance(bindings, dict):
        raise ValueError("invalid controls")
    if (phases.keys() | bindings.keys()) - set(selected):
        raise ValueError("unknown member override")
    def valid(s):
        return isinstance(s, str) and re.fullmatch(r"[a-z][a-z0-9_.-]{0,95}", s)
    if not all(valid(s) for s in phases.values()):
        raise ValueError("invalid phase")
    for name, override in bindings.items():
        host = items[name]["profile"]["integration"]
        fields = dict(inputs=set(host["actions"]), state={s["name"] for s in host["state"]},
                      slots={s["name"] for s in host["slots"]})
        if not isinstance(override, dict) or override.keys() - fields.keys():
            raise ValueError("unknown binding")
        for key, mapping in override.items():
            if (not isinstance(mapping, dict) or mapping.keys() - fields[key] or
                    not all(valid(v) for v in mapping.values())):
                raise ValueError("unbound port")
            ports = [mapping.get(n, n if key == "inputs" else name+"."+n) for n in fields[key]]
            if len(ports) != len(set(ports)):
                raise ValueError("duplicate port")


def assemble(data, selected, phases=None, bindings=None):
    items, rules = data["items"], data["rules"]
    if phases is not None and not isinstance(phases, dict):
        raise ValueError("invalid phase mapping")
    phases = {} if phases is None else dict(phases)
    bindings = {} if bindings is None else bindings
    if (not selected or len(set(selected)) != len(selected) or not set(selected) <= items.keys()
            or items[selected[0]]["role"] != "loop"):
        raise ValueError("invalid or missing loop")
    order, required, gaps, routes = [], [], [], []
    for name in selected:
        choices = rules["requires"].get(name, [])
        if choices:
            available = [a for a in choices if a in selected and
                         phases.get(a, "play") == phases.get(name, "play")]
            if not available and len(choices) == 1 and choices[0] not in selected:
                available = choices[:]
                required.append(choices[0])
                phases[choices[0]] = phases.get(name, "play")
            if len(available) != 1:
                gaps.append("provider:" + name + ":" + "|".join(choices))
            else:
                parent = available[0]
                if parent not in order:
                    order.append(parent)
                signal = items[parent]["profile"]["integration"]["events"][0]
                routes.append(dict(source=items[parent]["ref"], target=items[name]["ref"],
                                   signal=signal, adapter="host_review_required"))
        if name not in order:
            order.append(name)
    validate_options(items, order, phases, bindings)
    errors = conflicts(data, order, phases, bindings)
    refs = [items[n]["ref"] for n in order]
    wired = {e["target"] for e in routes}
    pending = [ref for ref in refs if ref != refs[0] and ref not in wired]
    lifecycle = {items[n]["ref"]: {field: items[n]["profile"]["integration"][field]
                                  for field in ("order", "teardown", "events", "state", "slots", "actions")}
                 for n in order}
    return dict(root=items[selected[0]]["ref"], members=refs, added=required, conflicts=errors,
                lifecycle=lifecycle, settlement=[] if errors or gaps else refs,
                phases={n: phases.get(n, "play") for n in order}, bindings=bindings,
                gaps=gaps, routes=routes, needs_adapter=pending, driver="host",
                initialize=[] if errors or gaps else refs, destroy=[] if errors or gaps else refs[::-1],
                status="blocked" if errors or gaps else "review", h2_eligible=False)


def infer(data, text):
    out = recognize(data, text)
    items = data["items"]
    suggestions = []
    for root in out["loops"]:
        selected = [root]
        skipped = []
        proposed = data["rules"]["companions"].get(root, [])
        for key in out["related"]:
            if key == root or key not in proposed:
                continue
            trial = assemble(data, selected + [key])
            if trial["status"] == "blocked":
                skipped.append(dict(key=key, conflicts=trial["conflicts"], gaps=trial["gaps"]))
            else:
                selected.append(key)
        attempt = assemble(data, selected)
        attempt["skipped"] = skipped
        if out["gaps"]:
            attempt["status"] = "partial"
            attempt["settlement"] = []
            attempt["initialize"] = []
            attempt["destroy"] = []
        suggestions.append(attempt)
    out["suggestions"] = suggestions
    out["conflicts"] = [e for s in suggestions for skip in s["skipped"] for e in skip["conflicts"]]
    out["status"] = "unresolved" if not suggestions else "partial" if out["gaps"] else "review"
    return out

if __name__ == "__main__":
    payload = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    run = {"baseline": baseline, "infer": infer}[payload["mode"]]
    result = [run(payload["data"], text) for text in payload["texts"]]
    sys.stdout.buffer.write(json.dumps(result, sort_keys=True, allow_nan=False).encode())
