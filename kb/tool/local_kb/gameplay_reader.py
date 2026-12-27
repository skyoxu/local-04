"""Versioned document interpretation using the existing proposal pipeline. ADR-0062."""
if __package__:
    from . import document as base, context_reader as guard
    from .context_evidence import clauses, scrub, support
    from .passage_layout import normalize, scoped, GuardedIndex
    from .precision_context import prioritize
else:
    import document as base, context_reader as guard
    from context_evidence import clauses, scrub, support
    from passage_layout import normalize, scoped, GuardedIndex
    from precision_context import prioritize


def corroborate(data,out,text,clean):
    trace = out["document"]
    report = dict(prior_loops=list(out["loops"]),prior_guides=list(out["guides"]),added={})
    trace["context"] = report
    if guard.blocked(out):
        report["reason"] = "constraints"
    elif len(out["loops"])==3:
        report["reason"] = "full"
    else:
        _,markers = scrub(text,out["presentation"]["masked"])
        hits = {}
        for clause in clauses(clean,markers):
            for rule in data["context_rules"]:
                match = support(text,rule,clause)
                if match:
                    hits.setdefault(rule["key"],match)
        if hits:
            guard.append(data,out,clean,hits)


class Reader(base.Reader):
    def refine(self,text,source,clean,hits,trace):
        return

    def finish(self,out):
        return

    def read(self,text,expand=True):
        if not text.strip() or "\x00" in text or len(text.encode())>2_000_000:
            raise ValueError("invalid GDD")
        raw, masks = base.mask(text)
        shaped,tech,layout = normalize(raw)
        source,side = scoped(shaped)
        clean,hits,trace = base.collect(self.actions,text,source,expand)
        # A requirement in a suppressed section still constrains the entire draft.
        gaps = base.missing(self.data,raw)
        mode = "hybrid" if expand and not gaps else "rules"
        out = base.infer(self.data,clean,GuardedIndex(self.index),mode)
        if gaps and expand:
            out["hybrid"] = dict(mode="hybrid",original_loops=list(out["loops"]),
                original_guides=list(out["guides"]),added={},withheld={},
                confirmation_required=True,reason="existing_gap")
        trace.update(prior_loops=out["loops"][:],prior_guides=out["guides"][:],promoted={},
                     withheld={},derived_guides={},local_alternatives={},displaced=[],scores={},
                     weighting={},layout=layout+side)
        out["document"] = trace
        out["presentation"] = dict(version=self.data["inference_version"],
                view="expanded" if expand else "rules",confirmation_required=True,
                masked=sorted(masks+tech+layout+side,key=lambda s:s["start"]))
        if gaps or any(g!="unresolved_loop" for g in out["gaps"]):
            trace["reason"] = "existing_gap"
            base.hold(out,gaps)
        else:
            self.refine(text,source,clean,hits,trace)
            if hits:
                trace["weighting"] = prioritize(source,hits,out["loops"])
                base.rerank(self.data,out,clean,hits)
            if not out["gaps"]:
                base.direct_genre(out,self.data,clean)
            self.finish(out)
        if "hybrid" in out:
            out["hybrid"]["stage"] = "prior"
        if trace["prior_loops"]!=out["loops"] or trace["prior_guides"]!=out["guides"]:
            out["retrieval"]["needs_clarification"] = True
            if not out["retrieval"]["questions"]:
                out["retrieval"]["questions"] = ["confirm_mechanism"]
        out["guide_refs"] = {k:self.data["guides"][k]["ref"] for k in out["guides"]}
        corroborate(self.data,out,text,clean)
        return out
