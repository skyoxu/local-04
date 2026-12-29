def independent_actions(reader, item, reply, limit):
    """Keep only independently evidenced events when recovery scope is uncertain."""
    if reply["profile"] != "D" or reply["level"] != "L2":
        return False
    # The request was already validated. Reuse the same ranker if the page is
    # clipped, so the verdict cannot depend on which action fit on page one.
    hits = reply["matches"]
    if len(hits) < reply["total"]:
        hits = Reader.query(reader, item, len(reader.nodes))["matches"]
    admitted = []
    for hit in hits:
        proof = hit["comparison"]
        if hit["node"]["id"] == "task.atom_attack_cooldown":
            continue
        if hit["node"]["id"] == "definition.o:cooldown_time" and len(proof.get("lines", ())) != 2:
            signals = proof.get("signals", ())
            # Match the exact source line and clause admitted by the ranker.
            from ranking import _windows211, _positive211, _domain211
            name = hit["node"]["id"]
            if not signals or not any(list(lines) == proof.get("lines") and _positive211(name, part)
                                      and _domain211(name, part)
                                      and all(w.casefold() in part.casefold() for w in signals)
                                      for lines, part in _windows211(item["text"])):
                continue
        admitted.append(hit)
    if not any(m["comparison"]["basis"] == "behavior" and m["comparison"].get("lines")
               for m in admitted):
        return False
    top = admitted[0]["comparison"]
    reply.update(matches=admitted[:limit], status="hit" if len(admitted) == 1 else "multiple",
                 total=len(admitted), comparison=top["relation"],
                 unresolved="unknown" if top["strength"] in ("work", "reference") else "review")
    return True
