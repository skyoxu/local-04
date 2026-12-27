"""Versioned whole-document ranking and shared technical mask. ADR-0060."""
if __package__:
    from . import document as base
    from .precision_context import technical, prioritize
else:
    import document as base
    from precision_context import technical, prioritize


class Reader(base.Reader):
    def read(self,text,expand=True):
        if not text.strip() or "\x00" in text or len(text.encode())>2_000_000:
            raise ValueError("invalid GDD")
        raw, masked = base.mask(text)
        source, extra = technical(raw)
        # The legacy prior and full scan must see the same filtered text.
        clean, hits, trace = base.collect(self.actions,text,source,expand)
        out = base.infer(self.data,clean,self.index,"hybrid" if expand else "rules")
        trace.update(prior_loops=out["loops"][:], prior_guides=out["guides"][:],
                     promoted={}, withheld={}, derived_guides={}, local_alternatives={},
                     displaced=[], scores={}, weighting={})
        out["document"] = trace
        out["presentation"] = dict(version="1.5.1", view="expanded" if expand else "rules",
                                   masked=sorted(masked+extra,key=lambda s:s["start"]),
                                   confirmation_required=True)
        # Never hide an explicit integration constraint just because it appears in code.
        gaps = base.missing(self.data,raw)
        if gaps or any(g != "unresolved_loop" for g in out["gaps"]):
            trace["reason"] = "existing_gap"
            base.hold(out,gaps)
        elif hits:
            trace["weighting"] = prioritize(source,hits,out["loops"])
            base.rerank(self.data,out,clean,hits)
        if not out["gaps"]:
            base.direct_genre(out,self.data,clean)
        if "hybrid" in out:
            out["hybrid"]["stage"] = "prior"
        if trace["prior_loops"] != out["loops"] or trace["prior_guides"] != out["guides"]:
            out["retrieval"]["needs_clarification"] = True
            if not out["retrieval"]["questions"]:
                out["retrieval"]["questions"] = ["confirm_mechanism"]
        out["guide_refs"] = {k:self.data["guides"][k]["ref"] for k in out["guides"]}
        return out
