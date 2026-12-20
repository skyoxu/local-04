"""Reader for the refined view, sharing the v2 wire contract. ADR-0044."""
import argparse
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
if not (ROOT / "reader.py").exists():
    sys.path.insert(0, str(ROOT.parent / "v23"))
sys.path.insert(0, str(ROOT))
from reader import CODES, RESULT, Reader, canonical, check, digest, norm, parse


def turret_context(text, profile):
    q = norm(text)
    en = re.search(r"\bturrets?\b", q) and re.search(r"\b(?:cooldown|cool down|recovers?|recovery)\b", q)
    zh = profile == "D" and re.search(r"\u70ae\u5854|\u70ae\u53f0", q) and re.search(r"\u51b7\u5374|\u6062\u590d", q)
    if not (en or zh):
        return None
    # Do not interpret an unreviewed exception, negation, timing claim or question as established.
    if re.search(r"\d|\u662f\u5426|\u9664\u975e|\u53ef\u80fd|\u5982\u679c|[?\uff1f]|\b(?:unless|maybe|could|if|might)\b", text.casefold()):
        return "insufficient"
    if zh:
        independent = re.fullmatch(r"(?:\u6bcf\u5ea7|\u6bcf\u4e2a|\u5404\u4e2a|\u5404\u5ea7)?(?:\u70ae\u5854|\u70ae\u53f0)(?:\u5404\u81ea|\u72ec\u7acb|\u5206\u522b)(?:\u51b7\u5374|\u6062\u590d)", q)
        separate = re.fullmatch(r"(?:\u5355\u5ea7|\u4e00\u4e2a|\u4e00\u5ea7)(?:\u70ae\u5854|\u70ae\u53f0)(?:\u5f00\u706b|\u5c04\u51fb)\u4e0d(?:\u5f71\u54cd|\u4f1a\u5f71\u54cd)\u5176\u4ed6(?:\u70ae\u5854|\u70ae\u53f0)\u7684\u51b7\u5374", q)
        shared = re.fullmatch(r"(?:\u4efb\u4e00|\u4e00\u5ea7|\u4efb\u610f\u4e00\u5ea7)(?:\u70ae\u5854|\u70ae\u53f0)(?:\u5f00\u706b|\u5c04\u51fb)(?:\u4f1a)?\u4f7f(?:\u6240\u6709|\u5168\u90e8)(?:\u70ae\u5854|\u70ae\u53f0)(?:\u8fdb\u5165)?\u51b7\u5374", q)
        shared = shared or re.fullmatch(r"(?:\u6240\u6709|\u5168\u90e8)?(?:\u70ae\u5854|\u70ae\u53f0)(?:\u5171\u4eab|\u5171\u7528|\u5168\u4f53)\u51b7\u5374", q)
    else:
        independent = re.fullmatch(r"(?:each|every) turret (?:recovers independently|has (?:its own|an independent) cooldown)", q)
        separate = re.fullmatch(r"firing (?:one|a) turret does not (?:put the others on cooldown|affect other turrets)", q)
        shared = re.fullmatch(r"(?:all )?turrets share (?:a |one )?cooldown|firing one turret puts all turrets on cooldown", q)
    if independent or separate:
        return "equivalent"
    return "different_effect" if shared else "insufficient"


class ScopedReader(Reader):
    def query(self, item, limit):
        # Reuse all request validation, visibility checks and the existing ranker.
        reply = super().query(item, limit)
        if reply["level"] not in ("L2", "L3") or reply["source"] not in ("all", "glb"):
            return reply
        if re.match(r"^(?:work|作品|mechanism|机制)\s*[:：]", reply["text"], re.I):
            return reply
        verdict = turret_context(reply["text"], reply["profile"])
        if not verdict:
            return reply
        rule = "claim.atom_attack_cooldown.recovery@0.2.0"
        mechanism = "task.atom_attack_cooldown@0.2.0"
        if rule not in self.associated.get(mechanism, []):
            return reply
        # Only the reviewed rule speaks to the recovery scope, never the shared bank.
        ref = rule if reply["level"] == "L3" else mechanism
        node = self.describe(ref)
        reasons = {
            "equivalent": "The firing turret alone recovers. This compares recovery scope only.",
            "different_effect": "All turrets would be locked. The source delays only the firing turret.",
            "insufficient": "The statement does not settle individual versus shared recovery within the reviewed scope.",
        }
        proof = self.nodes[rule]
        comparison = dict(basis="scope", strength="reviewed", relation=verdict, reason=reasons[verdict], evidence=rule,
                          pointer=proof["pointer"], quote=proof["quote"])
        result = dict(node=node, comparison=comparison, matched="Per-turret recovery")
        reply.update(matches=[result], status="hit", total=1, comparison=verdict,
                     unresolved="unknown" if verdict == "insufficient" else "review")
        return reply


def execute(root, mode, expected, data):
    try:
        raw = (root / "view.json").read_bytes()
    except FileNotFoundError:
        return dict(schema=RESULT, status="no_catalog")
    except OSError:
        return dict(schema=RESULT, status="unavailable")
    try:
        view = parse(raw)
        if mode != view["mode"] or not view.get("filter_sha256"):
            return dict(schema=RESULT, status="isolation_failed")
        check(digest(raw) == expected and view["catalog_version"] == "2026.12.5")
        reader = ScopedReader(view, root)
    except (KeyError, TypeError, ValueError, RecursionError):
        return dict(schema=RESULT, status="snapshot_corrupt")
    try:
        check(len(data) <= 1024 * 1024)
        return reader.run(parse(data))
    except (ValueError, RecursionError):
        return dict(schema=RESULT, status="invalid_request")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["author", "evaluation"], required=True)
    parser.add_argument("--view-sha256", required=True)
    args = parser.parse_args()
    try:
        response = execute(ROOT, args.mode, args.view_sha256, sys.stdin.buffer.read(1024 * 1024 + 1))
    except Exception:
        response = dict(schema=RESULT, status="reader_error")
    sys.stdout.buffer.write(canonical(response) + b"\n")
    sys.exit(CODES[response["status"]])
