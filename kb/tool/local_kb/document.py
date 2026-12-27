"""Rank full-manuscript actions and reassemble versioned proposals. ADR-0059."""
import re

if __package__:
    from .adaptation import choose, conditions, policy_route, project
    from .document_passages import Actions, collect
    from .hybrid import Index, infer
    from .mechanic_review import mask
    from .pairing import proposal
    from .screening import assemble, find
    from .semantic import affirmed
else:
    from adaptation import choose, conditions, policy_route, project
    from document_passages import Actions, collect
    from hybrid import Index, infer
    from mechanic_review import mask
    from pairing import proposal
    from screening import assemble, find
    from semantic import affirmed


def missing(data, source):
    body = affirmed(source).casefold()
    return [k for k, terms in data["rules"]["missing"].items() if any(find(body,t) for t in terms)]


def hold(out, gaps):
    out["gaps"] = list(dict.fromkeys(out["gaps"] + gaps))
    out["status"] = "partial" if out["suggestions"] else "unresolved"
    out["pairings"] = []
    for item in out["suggestions"]:
        item.update(status="partial", settlement=[], initialize=[], destroy=[])
    out["retrieval"].update(needs_clarification=True, questions=["resolve_constraints"])


SUMMARY = re.compile(r"(?im)^#{1,4}\s*(?:\d+\.?\s*)?(?:(?:game |product )?overview|product definition|high[ -]concept|"
                     r"game summary|游戏概述|核心概念|游戏概览|一句话定位)")
GENRE = re.compile(r"(?i)^(?:[ #|>*_-]*(?:genre|game genre|游戏类型|类型|玩法类型)[ *:：|/])|"
                   r"\b(?:is |an? |the )[^.\n]{0,90}\bgame\b")


def direct_genre(out, data, text):
    """A declared genre in the pitch need not occur in gameplay paragraphs."""
    for line in text[:1500].splitlines():
        if not GENRE.search(line) or len(line)>320:
            continue
        src = affirmed(line).casefold()
        for key,guide in data["guides"].items():
            for name in guide["terms"]:
                if len(name)<2 or not find(src,re.escape(name.casefold())):
                    continue
                if (re.match(r"(?i)^an? .*\bgame\b",src) and key in out["guides"] and
                        not SUMMARY.search(text[:1800])):
                    out["guides"].remove(key)
                    out["guides"].insert(0,key)
                elif key not in out["guides"]:
                    out["guides"] = out["guides"][:2]+[key]
                out["document"]["declared_guide"] = key
                return


def rank(data, out, hits, text):
    # A supported prior remains competitive. A lone keyword cannot reserve a slot.
    scores = {}
    summary = SUMMARY.search(text[:1800])
    for i,key in enumerate(out["loops"]):
        support = len({e["term"] for e in out["evidence"].get(key, [])})
        scores[key] = 5 + int(i == 0) + min(2,max(0,support-1))
        if key in out.get("priority_evidence",{}).get("loops",{}):
            scores[key] += 6
        if summary and support:
            terms = out["evidence"][key]
            specific = support >= 2 or any(" " in e["term"] or len(e["term"])>=9 for e in terms)
            linked = any(s["root"] == out["references"].get(key) and len(s["members"])>1
                         for s in out["suggestions"])
            if min(e["offset"] for e in terms)<1100:
                scores[key] += 2 + 2*int(i == 0) + 3*int(specific) + 2*int(linked)
    for key,item in hits.items():
        scores[key] = max(scores.get(key,0),item["score"]) + int(key in scores)
    def order(key):
        old = out["loops"]
        return (-scores[key],old.index(key) if key in old else 3,-hits.get(key,{}).get("lines",0),
                hits.get(key,{}).get("start",0),key)
    # A single incidental mention in unclassified prose should not outrank
    # a repeated action under explicit control or rule headings.
    if any(h["weight"]>=8 and h["lines"]>=3 for h in hits.values()):
        for key,hit in hits.items():
            guide = data["rules"]["terms"][key]["guide"]
            if hit["weight"]==6 and hit["lines"]==1 and guide not in out["guides"]:
                scores[key] = min(scores[key],9)
    return sorted(scores,key=order), scores


def variant(data, key, text, entry, base):
    """Use the initial version signal and local evidence around the promoted action."""
    hits = base[2].get(key,{}).copy()
    if entry:
        start = max(0,entry["start"]-500)
        local = choose(data,text[start:entry["end"]+500])[2].get(key,{})
        for ref,match in local.items():
            hits.setdefault(ref,dict(match, window_start=start))
    return hits


def draft(data, root, related):
    selected, skipped = [root], []
    for key in related:
        if key == root or key not in data["rules"]["companions"].get(root,[]):
            continue
        attempt = assemble(data,selected+[key])
        if attempt["status"] == "blocked":
            skipped.append(dict(key=key, conflicts=attempt["conflicts"], gaps=attempt["gaps"]))
        else:
            selected.append(key)
    result = assemble(data,selected)
    result["skipped"] = skipped
    policy_route(data,result)
    return result


def rebuild(data, out, roots, choices, variants, hits):
    adjusted = project(data,choices)
    related = list(out["related"])
    for name in roots:
        if name not in related and len(related) < 6:
            related.append(name)
    active = sorted(set(related + roots))
    refs = {k:adjusted["items"][k]["ref"] for k in active}
    proposals = [draft(adjusted,k,related) for k in roots]
    if any(p["status"] != "review" for p in proposals):
        raise ValueError("invalid document proposal")
    pairs = []
    for root in roots:
        for other in related:
            key = root+"+"+other
            if key in data["pairs"]:
                pairs.append(proposal(data,dict(policy=key,members=[refs[root],refs[other]])))
    evidence = {k:v for k,v in out["evidence"].items() if k in active}
    for k in roots:
        if k in hits:
            evidence[k] = hits[k]["evidence"]
    selected = {k:choices[k] for k in active if k in choices}
    out.update(loops=roots, related=related, suggestions=proposals, pairings=pairs,
               conditions=conditions(data,selected.values()), references=refs,
               selected_variants=selected, variant_evidence={k:v for k,v in variants.items() if k in active},
               gaps=[], status="review", evidence=evidence,
               conflicts=[e for p in proposals for skip in p["skipped"] for e in skip["conflicts"]])
    out["retrieval"].update(needs_clarification=True, questions=["confirm_mechanism"])


def rerank(data, out, text, hits):
    trace = out["document"]
    order, scores = rank(data,out,hits,text)
    base = choose(data,text)
    choices, variants = dict(out["selected_variants"]),dict(out["variant_evidence"])
    roots = []
    for key in order:
        info = variant(data,key,text,hits.get(key),base)
        if len(info)>1:
            trace["withheld"][key] = sorted(info)
            if key in out["references"]:
                out["ambiguous"][key] = sorted(info)
                del out["references"][key]
                out["selected_variants"].pop(key,None)
                out["conditions"] = conditions(data,out["selected_variants"].values())
                hold(out,["variant:"+key])
                return
            continue
        if info and key in out["loops"] and key not in base[2]:
            entry = hits[key]
            local = choose(data,text[entry["start"]:entry["end"]])[2]
            if key not in local:
                trace["local_alternatives"][key] = sorted(info)
                info = {}
        if info:
            ref = next(iter(info))
            if ref in data["variants"]:
                choices[key], variants[key] = ref,info
        roots.append(key)
        if len(roots)==3:
            break
    if trace["withheld"]:
        out["retrieval"].update(needs_clarification=True, questions=["resolve_constraints"])
    if not roots:
        return
    trace["scores"] = {k:scores[k] for k in roots}
    trace["promoted"] = {k:hits[k] for k in roots if k in hits}
    trace["displaced"] = [k for k in out["loops"] if k not in roots]
    changed = roots != out["loops"] or choices != out["selected_variants"]
    if changed:
        rebuild(data,out,roots,choices,variants,hits)
    if trace["withheld"] or trace["local_alternatives"]:
        out["retrieval"].update(needs_clarification=True, questions=["resolve_constraints"])
    for key in roots:
        if key not in hits or key in trace["prior_loops"]:
            continue
        guide = data["rules"]["terms"][key]["guide"]
        if guide not in out["guides"] and len(out["guides"]) < 3:
            out["guides"].append(guide)
            trace["derived_guides"][guide] = key


class Reader:
    def __init__(self,data):
        self.data = data
        self.index = Index(data)
        self.actions = Actions(data)

    def read(self,text,expand=True):
        if not text.strip() or "\x00" in text or len(text.encode())>2_000_000:
            raise ValueError("invalid GDD")
        masked, spans = mask(text)
        clean, hits, trace = collect(self.actions,text,masked,expand)
        out = infer(self.data,clean,self.index,"hybrid" if expand else "rules")
        trace.update(prior_loops=out["loops"][:], prior_guides=out["guides"][:],
                     promoted={}, withheld={}, derived_guides={}, local_alternatives={}, displaced=[], scores={})
        out["document"] = trace
        out["presentation"] = dict(version="1.5.0", view="expanded" if expand else "rules",
                                   masked=spans, confirmation_required=True)
        gaps = missing(self.data,masked)
        if gaps or any(g != "unresolved_loop" for g in out["gaps"]):
            trace["reason"] = "existing_gap"
            hold(out,gaps)
        elif hits:
            rerank(self.data,out,clean,hits)
        if not out["gaps"]:
            direct_genre(out,self.data,clean)
        if "hybrid" in out:
            out["hybrid"]["stage"] = "prior"
        if trace["prior_loops"] != out["loops"] or trace["prior_guides"] != out["guides"]:
            out["retrieval"]["needs_clarification"] = True
            if not out["retrieval"]["questions"]:
                out["retrieval"]["questions"] = ["confirm_mechanism"]
        out["guide_refs"] = {k:self.data["guides"][k]["ref"] for k in out["guides"]}
        return out
