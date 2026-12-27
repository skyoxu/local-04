"""Separate local evidence from unresolved active requirements. ADR-0064."""
from copy import copy
import re

if __package__:
    from . import document
    from .scope_relations import Actions
    from .role_reader import Reader as Roles
    from .scope_evidence import partition, vocabulary
else:
    import document
    from scope_relations import Actions
    from role_reader import Reader as Roles
    from scope_evidence import partition, vocabulary


def constrain(out,gaps,expand):
    document.hold(out,gaps)
    trace = out["document"]
    if expand:
        out["hybrid"] = dict(mode="hybrid",stage="prior",original_loops=trace["prior_loops"],
            original_guides=trace["prior_guides"],added={},withheld={},
            confirmation_required=True,reason="existing_gap")
    out["presentation"]["view"] = "expanded" if expand else "rules"


class Reader(Roles):
    def __init__(self,data):
        super().__init__(data)
        self.matcher = vocabulary(data)
        self.relations = Actions(data["role_rules"],data["scope_rules"])

    constraints = ()

    def refine(self,text,source,clean,hits,trace):
        super().refine(text,source,clean,hits,trace)
        # An explicit core genre beats incidental scoring and generic puzzle language.
        if "cascade" not in trace["prior_loops"]:
            return
        heading = re.search(r"(?im)^#{1,6}[ \t]+(?:(core)(?: gameplay)? (match[- ](?:3|three))\b|"
                            r"(\u6838\u5fc3)(\u4e09\u6d88)|(\u4e09\u6d88)(\u6838\u5fc3))",clean)
        if not heading:
            return
        weak = {"constraints":{"solving","solve","puzzle","puzzles","\u89e3\u8c1c","\u8c1c\u9898"},
                "match":{"scoring","score","matches","match","\u8ba1\u5206","\u5f97\u5206"}}
        for key,terms in weak.items():
            if key in hits and {e["term"].casefold() for e in hits[key]["evidence"]}<=terms:
                trace.setdefault("incidental",{})[key] = hits.pop(key)
        if trace.get("incidental") and "cascade" not in hits:
            proof = [dict(offset=a,term=text[a:b],section="original")
                     for a,b in heading.regs[1:] if a>=0]
            hits["cascade"] = dict(start=heading.start(),end=heading.end(),lines=1,
                linked=False,weight=15,score=15,evidence=proof)

    def finish(self,out):
        super().finish(out)
        if self.constraints:
            document.hold(out,self.constraints)

    def read(self,text,expand=True):
        if not text.strip() or "\x00" in text or len(text.encode())>2_000_000:
            raise ValueError("invalid GDD")
        raw,_ = document.mask(text)
        shaped,scope = partition(text,raw,self.matcher)
        if not shaped.strip():
            shaped = "."+shaped[1:]
        active = scope["current"]
        current = copy(self)
        current.constraints = active
        out = Roles.read(current,shaped,expand and not active)
        if active:
            constrain(out,active,expand)
        out["document"]["scope"] = scope
        masked = out["presentation"]["masked"]
        masked.extend(scope["masked"])
        masked.sort(key=lambda item:item["start"])
        query = out["retrieval"]
        if scope["view"]=="offline":
            query["questions"].append("confirm_offline_scope")
        if any(r["kind"]=="optional" for r in scope["requirements"]):
            query["needs_clarification"] = True
            query["questions"].append("confirm_optional_requirements")
        return out
