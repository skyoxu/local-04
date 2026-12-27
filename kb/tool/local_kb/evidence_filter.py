"""Veto incidental matches only when no local action supports them. ADR-0065."""
import re

if __package__:
    from .scope_relations import Actions
else:
    from scope_relations import Actions


TIMED = re.compile(r"(?i)\b(?:beatmaps?|rhythm game|on (?:the )?beat|in time with|timing window|"
                   r"hit notes|sync(?:hroni[sz]e)? (?:to|with) (?:the )?(?:beat|music|rhythm)|bpm|offbeat)\b|\u8282\u62cd\u5224\u5b9a|\u8e29\u70b9|\u6309\u8282\u594f|\u97f3\u7b26\u5224\u5b9a")
TURN = re.compile(r"(?i)\b(?:initiative|turn[ -]based|per turn|turn order|start of (?:each |the )?turn|"
                  r"end turn|action points?|alternating turns|take turns|player.s turn)\b|"
                  r"\u56de\u5408\u5236|\u884c\u52a8\u987a\u5e8f|\u5148\u653b|\u6bcf\u56de\u5408|\u56de\u5408\u7ed3\u675f|\u8f6e\u6d41")
VEHICLE = re.compile(r"(?i)\b(?:piloting|cockpit|airspeed|rudder|aircraft|steering|throttle|"
                     r"fly (?:a|your|the) (?:ship|plane)|flight controls?)\b|\u9a7e\u9a76|\u6cb9\u95e8|\u8f6c\u5411")
OUTPUT = re.compile(r"(?i)\b(?:(?:resources?|gold|coins?|income|credits?|ore) per (?:minute|hour|second)|offline (?:progress|income|reward|earnings)|"
                    r"passive income|generate[sd]? (?:resources|gold|coins)|idle production)\b|"
                    r"\u6bcf(?:\u5206\u949f|\u79d2|\u5c0f\u65f6)(?:\u81ea\u52a8)?(?:\u751f\u4ea7|\u4ea7\u51fa|\u83b7\u5f97|\u6536\u76ca)|\u79bb\u7ebf(?:\u6536\u76ca|\u4ea7\u51fa|\u7ed3\u7b97)|\u81ea\u52a8\u751f\u4ea7|\u88ab\u52a8\u6536\u76ca")
TONE = re.compile(r"(?i)\b(?:plays?|playing|background|original|ambient|looping|soundtrack)\b|\u80cc\u666f|\u64ad\u653e")
METAPHOR = re.compile(r"(?i)\b(?:multi[- ]plane|plane of (?:existence|reality)|control plane|"
                       r"plane of the|astral plane|material plane|plane geometry)\b|\u63a7\u5236\u5e73\u9762|\u4f4d\u9762")
PERFORMER = re.compile(r"(?i)\b(?:enem(?:y|ies)|enemy ship|npc|ai|boss|opponent)\s+(?:can |will |must |automatically )?"
                        r"(?:pilot|steer|driv|fly|flies|control|draw|trace)|"
                        r"(?:\u654c\u65b9|\u654c\u4eba|\u5bf9\u624b|\u7cfb\u7edf|\u602a\u7269)(?:\u81ea\u52a8|\u76f4\u63a5)?(?:\u9a7e\u9a76|\u753b\u7ebf|\u98de\u884c|\u64cd\u7eb5)")
NO_CONTROL = re.compile(r"(?i)\b(?:cutscenes?|trailers?|spectators?|cinematic|autopilot only|scripted sequence|demo video|"
                         r"background music|spectator mode|loading screen|flavor text)\b|"
                         r"\u8fc7\u573a|\u9884\u544a\u7247|\u5ba3\u4f20\u7247|\u6f14\u793a\u52a8\u753b|\u4ec5\u5c55\u793a|\u4ec5\u80cc\u666f|\u4e0d\u53ef\u64cd\u63a7")
MANUAL = re.compile(r"(?i)\b(?:manual(?:ly)? (?:move|movement|walking|steering)|"
                    r"(?:moves?|walks?|steers?) manually|(?:you|player) (?:move|walk|steer)s?|"
                    r"player[- ]controlled movement|WASD)\b|"
                    r"(?:\u624b\u52a8|\u73a9\u5bb6|\u6447\u6746|\u6309\u952e|\u81ea\u884c\u64cd\u63a7)(?:\u63a7\u5236|\u64cd\u7eb5|\u64cd\u4f5c)?(?:\u79fb\u52a8|\u8d70\u4f4d|\u884c\u8d70|\u95ea\u907f|\u65b9\u5411)")
SUPPORT = re.compile(r"(?i)\b(?:assist(?:s|ing)? in combat|summoned ally|combat disabled|noncombatant)\b|"
                     r"\u4e0d\u53c2\u4e0e(?:\u6218\u6597)?|\u72b6\u6001\u81ea\u52a8(?:\u8f6c\u6362|\u5207\u6362)|\u534f\u52a9\u6218\u6597|\u8f85\u52a9\u6218\u6597|\u53ec\u5524\u7269|\u652f\u63f4\u5355\u4f4d")
SELF = re.compile(r"(?i)\b(?:you|player)\b[^.?!\n]{0,40}\b(?:seek|find|search|look)\b|"
                  r"(?:\u4f60|\u73a9\u5bb6)[^\u3002\uff01\uff1f\n]{0,20}(?:\u5bfb\u627e|\u641c\u5bfb|\u524d\u5f80|\u9009\u62e9|\u89c5\u98df)")
DUEL = re.compile(r"(?i)\b(?:super meter|special moves?|combo attacks?|normals? (?:and |& )?specials?|"
                  r"normals?, specials?|punches and kicks|uppercut|knockout)\b|\u5fc5\u6740\u6280|\u683c\u6597|\u62f3\u811a|\u8fde\u62db")
FILTERED = {"auto","turn_combat","beat_window","vehicle","production","draw_path"}
ROUND_LABELS = {"round","rounds","enemies","enemy","opponents","opponent","\u8f6e","\u654c\u4eba","\u654c\u65b9"}
TRACK_LABELS = {"play","plays","playing","soundtrack","music","audio","\u97f3\u4e50","\u64ad\u653e","\u80cc\u666f\u97f3\u4e50"}


# Only these two complete phrases neutralize a technical or negative token
# for segmentation. The unchanged clean text still provides every proof slot.
EXCEPTION = re.compile(r"(?i)\btrace(?= (?:a |the )?(?:line|path|stroke|curve)\b)"
                       r"|(?<=\u540c\u8272\u68cb\u5b50)\u65e0\u6cd5(?=\u79fb\u52a8)")
SENTENCE = re.compile(r"[.!?\u3002\uff01\uff1f\n]")


def phrase(body,proof):
    start = min(e["offset"] for e in proof)
    end = max(e["offset"]+len(e["term"]) for e in proof)
    left = max(body.rfind(c,max(0,start-160),start) for c in ".!?\u3002\uff01\uff1f\n")
    right = SENTENCE.search(body,end,end+160)
    return body[max(0,start-160,left+1):right.start() if right else end+160]


def reason(key,evidence,body,strong):
    """Consider the exact proof and its context, never a document-wide word count."""
    terms = {e["term"].casefold() for e in evidence}
    if not terms or key in strong or key not in FILTERED:
        return None
    local = phrase(body,evidence)
    a = min(e["offset"] for e in evidence)
    b = max(e["offset"]+len(e["term"]) for e in evidence)
    left = max(a-160,body.rfind("\n",max(0,a-160),a)+1)
    right = body.find("\n",b,b+160)
    passage = body[left:right if right>=0 else b+160]
    if key=="turn_combat" and terms<=ROUND_LABELS and not TURN.search(passage):
        return "round_without_turn"
    if key=="beat_window" and terms<=TRACK_LABELS and not TIMED.search(passage):
        if "soundtrack" in terms or TONE.search(local):
            return "playback_only"
    if key in ("vehicle","draw_path"):
        if NO_CONTROL.search(local):
            return "nonplay"
        if PERFORMER.search(local) and not re.search(r"(?i)\b(?:you|player)\b|\u73a9\u5bb6|\u4f60",local):
            return "other_actor"
    if key=="vehicle" and "plane" in terms and not VEHICLE.search(passage):
        at = next(e["offset"] for e in evidence if e["term"].casefold()=="plane")
        if METAPHOR.search(body[max(0,at-48):at+50]):
            return "non_vehicle_plane"
    if key=="auto" and (MANUAL.search(local) or SUPPORT.search(local)):
        return "manual_or_support"
    if key=="production" and terms<={"idle","\u6302\u673a","\u653e\u7f6e"} and "auto" in strong:
        if not OUTPUT.search(body):
            return "idle_genre_only"
    if key=="beat_window" and "melee" in strong and terms<={"press","tap","timing","rhythm","timed","\u8282\u594f","\u65f6\u673a","\u6309\u4e0b"}:
        at = min(e["offset"] for e in evidence)
        if not TIMED.search(passage) and re.search(r"(?i)combos?|\u8fde\u62db|\u8fde\u51fb",body[max(0,at-120):at+120]):
            return "attack_timing"
    return None


class Evidence(Actions):
    """Require explicit activity, without taking a scripted or enemy action for player input."""
    def __init__(self,data):
        self.new = set(data["evidence_rules"])
        super().__init__(data["role_rules"],[*data["scope_rules"],*self.new])

    def scan(self,text,source,clean):
        # Keep the play evidence itself unchanged, including source offsets.
        scoped = EXCEPTION.sub(lambda m:" "*len(m[0]),source)
        return super().scan(text,scoped,clean)

    def detect(self,rows,text):
        for rule,hit in super().detect(rows,text):
            if rule["id"] in self.new or rule["key"]=="auto":
                local = text[hit["start"]:hit["end"]]
                if rule["key"]=="auto" and (MANUAL.search(local) or SUPPORT.search(local)):
                    continue
                if rule["id"]=="seek_need" and SELF.search(local):
                    continue
                if NO_CONTROL.search(local):
                    continue
                if rule["agency"]=="player" and PERFORMER.search(local):
                    continue
            yield rule,hit
