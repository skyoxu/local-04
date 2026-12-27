"""Combine multi-step evidence and local constraints. ADR-0062."""
if __package__:
    from .gameplay_reader import Reader as Parsed
    from .chain_evidence import Sequences
else:
    from gameplay_reader import Reader as Parsed
    from chain_evidence import Sequences


class Reader(Parsed):
    def __init__(self,data):
        super().__init__(data)
        self.sequences = Sequences(data["chain_rules"])

    def refine(self,text,source,clean,hits,trace):
        found,review = self.sequences.scan(text,source,clean)
        trace["chains"] = dict(matches=found,review_only=review)
        for key,hit in found.items():
            if key not in hits or hit["score"]>=hits[key]["score"]:
                hits[key] = dict(hit)

    def finish(self,out):
        trace = out["document"]
        report = trace.get("chains",{})
        if report.get("review_only") and "grid_place" not in out["loops"]:
            query = out["retrieval"]
            query["needs_clarification"] = True
            query["questions"] = list(dict.fromkeys([*query["questions"],"confirm_site_choice"]))
        if out["gaps"] or out["ambiguous"] or trace["withheld"]:
            return
        weak = {k.partition("/")[2] for k in out.get("hybrid",{}).get("added",{})
                if k.startswith("guides/")}
        for key in out["loops"]:
            hit = report.get("matches",{}).get(key)
            if not hit:
                continue
            guide = hit["guide"]
            if guide not in out["guides"] and len(out["guides"])==3:
                replace = next((g for g in reversed(out["guides"]) if g in weak),None)
                if replace:
                    out["guides"].remove(replace)
                    report.setdefault("replaced_hints",[]).append(replace)
            if guide not in out["guides"] and len(out["guides"])<3:
                out["guides"].append(guide)
                trace["derived_guides"][guide] = key
            out["retrieval"]["needs_clarification"] = True
            if not out["retrieval"]["questions"]:
                out["retrieval"]["questions"] = ["confirm_mechanism"]
