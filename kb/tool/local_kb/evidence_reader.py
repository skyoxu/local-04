"""Reconcile control evidence with the existing ranking and proposal guards. ADR-0065."""
import re

if __package__:
    from . import document as base
    from .scope_reader import Reader as Scoped
    from .evidence_filter import Evidence, reason, FILTERED, DUEL
else:
    import document as base
    from scope_reader import Reader as Scoped
    from evidence_filter import Evidence, reason, FILTERED, DUEL


def original(text,clean,proof):
    # A compact prior may use folded case and offsets in a whitespace-compressed summary.
    result = []
    for e in proof:
        start,term = e["offset"],e["term"]
        if clean[start:start+len(term)].casefold()!=term.casefold():
            pattern = re.escape(term)
            if term.isascii():
                pattern = r"(?<![a-z0-9])"+pattern+r"(?![a-z0-9])"
            candidates = re.finditer(pattern,clean,re.I)
            first = next(candidates,None)
            if not first or (term.casefold() not in ("idle","\u6302\u673a","\u653e\u7f6e") and next(candidates,None)):
                return []
            start = first.start()
        raw = text[start:start+len(term)]
        if raw.casefold()!=term.casefold():
            return []
        result.append(dict(e,term=raw,offset=start,section="original"))
    return result


def prune(data,out,review,clean,text):
    # Discard a hybrid guide only when it repeats the exact same weak evidence.
    added = out.get("hybrid",{}).get("added",{})
    rejected = review["rejected"]
    def terms(items):
        return {(x["offset"],x["term"]) for x in items}
    trace = out["document"]
    mask = list(clean)
    for key,case in rejected.items():
        if key in trace["prior_loops"] and case["reason"]!="idle_genre_only":
            for a,t in terms(case["evidence"]):
                mask[a:a+len(t)] = " "*len(t)
    remaining = "".join(mask)
    if "turn_combat" in rejected and rejected["turn_combat"]["reason"]=="round_without_turn":
        remaining = re.sub(r"(?i)\b(?:rounds?|enem(?:y|ies)|opponents?)\b|\u654c\u4eba|\u654c\u65b9",
                           lambda m:" "*len(m[0]),remaining)
    if remaining!=clean:
        independent = base.infer(data,remaining,mode="rules")["guides"] if remaining.strip() else []
        original = out.get("hybrid",{}).get("original_guides",trace["prior_guides"])
        out["guides"] = [g for g in out["guides"] if g not in original or
                         g in independent or g==trace.get("declared_guide") or
                         g in trace["derived_guides"]]
    weak = [terms(x["evidence"]) for x in rejected.values()]
    for ref,item in list(added.items()):
        kind,_,key = ref.partition("/")
        if kind=="items" and key in rejected:
            del added[ref]
        elif kind=="guides" and item["evidence"] and any(terms(item["evidence"])<=w for w in weak):
            if key=="fighting" and "turn_combat" in rejected:
                at = item["evidence"][0]["offset"]
                move = DUEL.search(clean,max(0,at-140),at+140)
                if move:
                    a,b = move.span()
                    review.setdefault("guide_support",{})[key] = dict(offset=a,term=text[a:b])
                    continue
            if key in out["guides"] and key!=trace.get("declared_guide"):
                out["guides"].remove(key)
            del added[ref]


def reconcile(data,out,hits,clean,review,text):
    """Rebuild only from surviving references after variant and priority checks."""
    trace = out["document"]
    strong = set(review["supported"]) | ({"auto"} & trace["roles"]["matches"].keys())
    removed = review["rejected"]
    for key in sorted(set(out["loops"]+out["related"])):
        proof = out["evidence"].get(key,[])
        if key in FILTERED:
            proof = original(text,clean,proof)
        why = reason(key,proof,clean,strong)
        if why and key not in hits:
            removed[key] = dict(reason=why,evidence=proof)
        elif key in removed and proof and not why:
            # A different explicit prior can survive a weak passage.
            removed.pop(key)
    blocked = set(removed)
    if not blocked and not review["retained"]:
        return
    gaps = list(out["gaps"])
    guarded = gaps or out["ambiguous"] or trace["withheld"] or trace["local_alternatives"]
    # A pending variant prevents promotion, never the removal of a different weak item.
    inactive = blocked | set(out["ambiguous"])
    keep = [k for k in out["loops"] if k not in inactive]
    if blocked:
        prune(data,out,review,clean,text)
        out["related"] = [k for k in out["related"] if k not in inactive]
        base.rebuild(data,out,keep,out["selected_variants"],out["variant_evidence"],hits)
        trace["scores"] = {k:v for k,v in trace["scores"].items() if k in keep}
        trace["promoted"] = {k:v for k,v in trace["promoted"].items() if k in keep}
        for guide,key in list(trace["derived_guides"].items()):
            if key in blocked:
                trace["derived_guides"].pop(guide)
                if guide in out["guides"] and guide!=trace.get("declared_guide"):
                    out["guides"].remove(guide)
    if not guarded and hits and (review["retained"] or len(keep)<3 and any(k not in keep for k in hits)):
        base.rerank(data,out,clean,hits)
    if gaps or not out["loops"]:
        base.hold(out,gaps or ["unresolved_loop"])
        if not guarded:
            out["retrieval"]["questions"] = ["player_action","target_or_constraint","result_or_end_condition"]
    if guarded:
        out["retrieval"].update(needs_clarification=True,questions=["resolve_constraints"])
    trace["displaced"] = [k for k in trace["prior_loops"] if k not in out["loops"]]


class Reader(Scoped):
    def __init__(self,data):
        super().__init__(data)
        self.relations = Evidence(data)

    def refine(self,text,source,clean,hits,trace):
        super().refine(text,source,clean,hits,trace)
        supported = {k:v["chain"] for k,v in trace["roles"]["matches"].items()
                     if v["chain"] in self.relations.new}
        review = dict(supported=supported,rejected={},retained={})
        trace["precision"] = review
        clean = base.affirmed(clean)
        strong = set(supported) | ({"auto"} & trace["roles"]["matches"].keys())
        for key,hit in list(hits.items()):
            why = reason(key,hit["evidence"],clean,strong)
            if why:
                review["rejected"][key] = dict(reason=why,evidence=hits.pop(key)["evidence"])
        # Kept only for this call on the scoped reader's shallow copy.
        self.pending = hits,clean,text

    def finish(self,out):
        hits,clean,text = self.pending
        trace = out["document"]
        review = trace["precision"]
        supported = review["supported"]
        if out["gaps"] or out["ambiguous"] or trace["withheld"] or trace["local_alternatives"]:
            supported = {}
        for key,chain in supported.items():
            proof = hits.get(key)
            if not proof or proof.get("chain")!=chain:
                continue
            if proof["role"]=="detail" and proof["score"]<proof["weight"]:
                review["retained"][key] = dict(before=proof["score"],after=proof["weight"])
                proof["score"] = proof["weight"]
        reconcile(self.data,out,hits,clean,review,text)
        super().finish(out)
