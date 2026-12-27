"""Versioned control-aware reader. ADR-0063."""
if __package__:
    from .chain_reader import Reader as Chains
    from .role_evidence import Relations, redact, DIRECT, ActionIndex
else:
    from chain_reader import Reader as Chains
    from role_evidence import Relations, redact, DIRECT, ActionIndex


class Reader(Chains):
    def __init__(self,data):
        super().__init__(data)
        self.index = ActionIndex(self.index)
        self.relations = Relations(data["role_rules"])

    def read(self,text,expand=True):
        if not text.strip() or "\x00" in text or len(text.encode())>2_000_000:
            raise ValueError("invalid GDD")
        shaped,spans = redact(text,self.data["online_terms"])
        out = super().read(shaped if shaped.strip() else text,expand)
        report = out["document"].setdefault("roles",dict(matches={},review_only={}))
        report["masked"] = spans
        shown = out["presentation"]
        shown["masked"] = sorted(shown["masked"]+spans,key=lambda row:row["start"])
        return out

    def refine(self,text,source,clean,hits,trace):
        super().refine(text,source,clean,hits,trace)
        found,review = self.relations.scan(text,source,clean)
        report = dict(matches=found,review_only=review)
        trace["roles"] = report
        if "auto" in found and "orders" in hits and not DIRECT.search(clean):
            signals = {x["term"].casefold() for x in hits["orders"]["evidence"]}
            if signals <= {"runs","run","select","selects","battle","fights","fight",
                           "选择","战斗","配置","观察","攻击"}:
                report["incidental"] = {"orders":hits.pop("orders")}
        for key,hit in found.items():
            if key not in hits or hit["score"]>=hits[key]["score"]:
                hits[key] = dict(hit)
                trace["chains"]["matches"][key] = hit

    def finish(self,out):
        trace = out["document"]
        report = trace["roles"]
        # An existing catalog guide already explains this action. Preserve other hints.
        for key,hit in report["matches"].items():
            current = trace["chains"]["matches"].get(key)
            canonical = self.data["rules"]["terms"][key]["guide"]
            if (current==hit and len(out["guides"])==3 and canonical in out["guides"]
                    and hit["guide"] not in out["guides"]):
                trace["chains"]["matches"][key] = dict(hit,guide=canonical)
                report.setdefault("covered_guides",{})[key] = canonical
        super().finish(out)
        for case in report["review_only"].values():
            if case["chain"]=="fixed_site" and "grid_place" in out["loops"]:
                continue
            query = out["retrieval"]
            query["needs_clarification"] = True
            query["questions"] = list(dict.fromkeys([*query["questions"],case["question"]]))
