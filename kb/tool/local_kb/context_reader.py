"""Append corroborated operations to free slots without bypassing binding guards. ADR-0061."""
if __package__:
    from . import precision
    from .context_evidence import scan
    from .document import choose, rebuild, variant
else:
    import precision
    from context_evidence import scan
    from document import choose, rebuild, variant


def blocked(out):
    trace = out["document"]
    return (any(g!="unresolved_loop" for g in out["gaps"]) or out["ambiguous"] or
            trace["withheld"] or trace["local_alternatives"] or
            out.get("hybrid",{}).get("withheld"))


def append(data,out,clean,hits):
    trace = out["document"]
    report = trace["context"]
    roots = list(out["loops"])
    choices = dict(out["selected_variants"])
    variants = dict(out["variant_evidence"])
    base = choose(data,clean)
    for key,hit in hits.items():
        if len(roots)>=3:
            break
        if key in roots or data["items"][key]["role"]!="loop":
            continue
        matches = variant(data,key,clean,hit,base)
        existing = out["references"].get(key)
        if len(matches)>1 or (existing and matches and existing not in matches):
            trace["withheld"][key] = sorted(set(matches) | ({existing} if existing else set()))
            continue
        if matches:
            ref = next(iter(matches))
            if ref in data["variants"]:
                choices[key], variants[key] = ref,matches
        roots.append(key)
        report["added"][key] = hit
    if report["added"]:
        rebuild(data,out,roots,choices,variants,report["added"])
        # Only a newly resolved leading loop can supply extra genre hints.
        if not report["prior_loops"]:
            key = roots[0]
            guides = data["associations"].get(key) or [data["rules"]["terms"][key]["guide"]]
            for guide in guides:
                if guide not in out["guides"] and len(out["guides"])<3:
                    out["guides"].append(guide)
                    out["guide_refs"][guide] = data["guides"][guide]["ref"]
                    trace["derived_guides"][guide] = key
    if trace["withheld"]:
        out["retrieval"].update(needs_clarification=True,questions=["resolve_constraints"])


class Reader(precision.Reader):
    def read(self,text,expand=True):
        out = super().read(text,expand)
        out["presentation"]["version"] = "1.5.2"
        trace = out["document"]
        report = dict(prior_loops=list(out["loops"]),prior_guides=list(out["guides"]),added={})
        trace["context"] = report
        if blocked(out):
            report["reason"] = "constraints"
        elif len(out["loops"])==3:
            report["reason"] = "full"
        else:
            source,hits = scan(self.data,text,out["presentation"]["masked"])
            if hits:
                append(self.data,out,source,hits)
        return out
