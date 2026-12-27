"""Rule-first retrieval with explicit bilingual concept evidence. ADR-0057."""
if __package__:
    from .adaptation import choose, conditions, project
    from .concept_index import Index
    from .pairing import proposal
    from .screening import assemble
    from .semantic import infer as prior, affirmed
else:
    from adaptation import choose, conditions, project
    from concept_index import Index
    from pairing import proposal
    from screening import assemble
    from semantic import infer as prior, affirmed


def add_item(data, out, key, score, variants):
    item = data["items"][key]
    if item["role"] == "support" or len(out["loops"]) >= 3 or key in out["loops"]:
        return False
    choices, uncertain, evidence = variants
    if key in uncertain:
        out["hybrid"]["withheld"][key] = uncertain[key]
        return False
    actual = data
    if key in choices:
        selected = choices[key]
        actual = project(data, {key: selected})
        out["selected_variants"][key] = selected
        out["variant_evidence"][key] = evidence[key]
        out["conditions"].update(conditions(data, [selected]))
    draft = assemble(actual, [key])
    if draft["status"] != "review":
        return False
    draft["skipped"] = []
    out["suggestions"].append(draft)
    out["loops"].append(key)
    out["references"][key] = draft["root"]
    if key not in out["related"] and len(out["related"]) < 6:
        out["related"].append(key)
    out["evidence"].setdefault(key, []).extend(score["evidence"])
    return True


def fuse(data, out, text, matches):
    trace = out["hybrid"]
    variants = choose(data, affirmed(text[:4500]))
    for ref, match in matches:
        domain, key = ref.split("/")
        match["evidence"] = [dict(term=text[a:b], offset=a, section="original") for a,b in match["spans"]]
        if domain == "guides":
            if key in out["guides"] or len(out["guides"]) >= 3:
                continue
            out["guides"].append(key)
        elif not add_item(data, out, key, match, variants):
            continue
        trace["added"][ref] = match
        if len(out["loops"]) == len(out["guides"]) == 3:
            break
    if out["loops"] and out["gaps"] == ["unresolved_loop"]:
        out.update(gaps=[], status="review")
        out["retrieval"].update(questions=[], needs_clarification=False)
    if trace["withheld"] or any(k.startswith("items/") for k in trace["added"]):
        out["retrieval"]["needs_clarification"] = True
        if not out["retrieval"]["questions"]:
            out["retrieval"]["questions"] = ["confirm_mechanism"]
    seen = {p["policy"] for p in out["pairings"]}
    for root in out["loops"]:
        for other in out["related"]:
            key = root+"+"+other
            if key in data["pairs"] and key not in seen:
                refs = [out["references"][n] for n in (root, other)]
                out["pairings"].append(proposal(data, dict(members=refs, policy=key)))


def infer(data, text, index=None, mode="hybrid"):
    if mode not in ("hybrid", "lexical", "rules"):
        raise ValueError("unknown retrieval mode")
    out = prior(data, text)
    if "prototypes" not in data or mode == "rules":
        return out
    out["hybrid"] = dict(mode=mode, original_loops=list(out["loops"]),
                         original_guides=list(out["guides"]), added={}, withheld={},
                         confirmation_required=True)
    if any(gap != "unresolved_loop" for gap in out["gaps"]) or out["status"] == "partial":
        out["hybrid"]["reason"] = "existing_gap"
        return out
    if len(out["guides"]) == len(out["loops"]) == 3:
        out["hybrid"]["reason"] = "no_vacancy"
        return out
    matches = (index or Index(data)).search(text, mode == "hybrid")
    fuse(data, out, text, matches)
    return out
