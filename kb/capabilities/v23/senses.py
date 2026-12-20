"""Positive, clause-local behavior evidence. Only public concept IDs. ADR-0043."""
import re

# Each pattern describes a role in a behavior, not an input sentence. Alternatives
# permit different surface realizations of that role. A frame needs every role.
ACTOR = r"\b(?:player|avatar|hero|character|runner|unit|protagonist|survivor|agent|thief|rogue|warrior|scout|soldier|you|npc)s?\b|玩家|主角|角色|人物|英雄|单位|勇士|冒险者|小人|士兵|队员"
TARGET = r"\b(?:foe|target|monster|enemy|enemies|opponent|victim|creature|guard|host|robot|puppet|body|bodies|rival|beast|demon|npc)s?\b|敌人|敌方|目标|生物|对手|怪物|怪兽|宿主|守卫|守卫兵|机器人|傀儡|身体|怪|灵体"
RUN = r"\b(?:runs?|running|jogs?|jogging|sprints?|sprinting|dashes|gallops?)\b|奔跑|跑步|长跑|疾跑|快跑|奔行|跑动|向前跑|往前跑|小跑"
TRAVEL = r"\b(?:forward|backward|away|ground|ahead|terrain|direction|speed|foot|across|along|road|path|track|faster|onward|distance|downhill|pace|stride|left|right|towards?)\b|向前|往前|前进|移动|方向|地面|地形|速度|加速|路面|沿着|跑道|行进|穿过|前方|横穿|向左|向右"
HOLD = r"\b(?:continue[sd]?|keeps?|kept|continuously|sustained|constantly|holding|held|hold|pressing|maintains?|stick|joystick|movement)\b|持续|保持|不停|一直|不断|按住|长按|摇杆|移动键|维持"
LOSS = r"\b(?:damag(?:e|es|ed|ing)|hurts?|wounds?|bleeds?|drains?|depletes?|ticks? off|chips? away|burns?|los(?:e|es|ing)|deducts?|reduces?|subtracts?)\b|伤害|损伤|受伤|扣(?:掉|去|除)?\s*[0-9一二三四五六七八九十]*\s*点?(?:血|生命)|掉血|损血|流血|扣除|失去|损失|扣掉|灼伤|烧伤|扣减|流失"
VITAL = r"\b(?:damage|hit points?|health|hp|life|poison(?:ed)?|bleed(?:ing)?|burning|wounds?|venom|toxin|dot|curse|ailment|acid)\b|伤害|毒|血|灼烧|燃烧|生命|诅咒|流血|受伤|体力"
TICKS = r"\b(?:each|every|per|once a|once an)\s+(?:(?:\w+|\d+)\s+){0,2}(?:ticks?|rounds?|seconds?|secs?|turns?|intervals?|frames?|beats?|s)\b|\b(?:over time|repeatedly|periodic(?:ally)?|recurring|at intervals|successive ticks|multiple ticks|ticking|continuously|gradually|steadily|repeated ticks|ticks|per second)\b|\bevery\s+\d+s\b|每(?:隔)?[\d一二三四五六七八九十几半两\. ]*(?:秒|回合|帧|拍|次结算)|周期|持续|反复|不断|逐渐|逐回合|陆续|定时|间隔|一跳一跳"
HIDE = r"\b(?:hid(?:es?|ing|den)?|conceal\w*|takes? cover|crouch\w*|duck\w*|slips?|sneak\w*|hides? away|takes? refuge|tucks?|get into|enters?|climbs? into)\b|躲|藏|隐蔽|隐匿|潜伏|钻进|钻入|进入|蹲下|溜进|缩进|避开"
COVER = r"\b(?:closet|locker|wardrobe|bush|shadows?|cover|barrels?|crate|tall grass|behind|under|concealment|hiding spot|foliage|cupboard|out of sight)\b|衣柜|柜子|草丛|阴影|掩体|暗处|桌下|床底|背后|箱子|藏身|视野外"
DETECT = r"\b(?:guards?|monsters?|detection|seen|enemies|enemy|sight|patrols?|unseen|pursuer|spot(?:ted)?|predators?|search|visibility|discovery|hunter|detect\w*)\b|敌|巡逻|守卫|察觉|发现|追兵|侦测|探测|视线|怪物|搜索|看见|看不到|隐身|视野"
TAKE = r"\b(?:possess(?:es|ed|ion|ing)?|inhabit\w*|hijack\w*|takes? over|taking over|seizes? control|assumes? control|take control|takes? control|transfers? control|controls? directly|puppeteers?|commandeer\w*|mind control)\b|附身|附体|附到|寄宿|占据|夺舍|接管|夺取控制|操纵|操控|控制权转移|控制权交给"
DRIVE = r"\b(?:directly|control\w*|pilot\w*|steer\w*|command\w*|move\w*|inputs?|actions?|abilit\w*|temporarily|drives?)\b|操控|控制|操纵|指挥|移动|行动|技能|接管|支配|驱使|接手|代替|暂时"
CHOICE = r"\b(?:choos\w*|choices?|decisions?|dialogue|dialog|responses?|answers?|replies|reply|conversations?|options?|say|says|said|decides?)\b|选择|决定|选项|对话|回答|答复|对白|抉择|回应|回复|选中"
STORY = r"\b(?:story(?:line)?|narrative|plot|endings?|dialogue|dialog|conversations?|storylines|quests?|story paths?|chapters?|cutscenes?|outcomes?|storyline|scenes?)\b|剧情|故事|结局|叙事|对话|后续情节|走向|路线|支线|剧情线|分支|情节|过场"
CHANGE = r"\b(?:branch\w*|diverg\w*|chang\w*|affect\w*|different|alters?|determin\w*|shap\w*|leads? to|unlock\w*|split\w*|fork\w*|depend\w*|impact\w*|influenc\w*|decides?|redirects?)\b|不同|改变|影响|决定|分支|分岔|分叉|导向|通往|解锁|触发|走向|分流|进入|取决|左右"
FOLLOW = r"\b(?:pursu\w*|chas(?:e|ing|es)|hunt\w*|tracks? down|follows?|closes? in)\b|追击|追逐|追赶|追踪|紧追|追捕|追着"
ALLY = r"\b(?:ally|allies|teammates?|team mates?|friendly units?|own team|squadmates?|comrades?)\b|队友|友军|同伴|己方"
HIT = r"\b(?:shots?|projectiles?|attacks?|hits?|bullets?|fire|weapons?|blast|shoot\w*|can hurt|can harm|grenade|explosions?)\b|攻击|命中|子弹|枪击|开火|误伤|打中|炮弹|爆炸|射击"
HARM = r"\b(?:hurt\w*|harm\w*|deals? damage|causes? damage|wounds?|damages|kill\w*|injur\w*|lose health|damage to|can damage|takes? damage)\b|伤害到|受到伤害|扣血|误伤|受伤|损血|造成伤害|伤及|打伤"
GRAVITY = r"\b(?:gravit\w*|attraction)\b|引力|重力"
FALL = r"\b(?:accelera\w*|downward\w*|pull\w*|fall\w*|arcs?|orbit\w*|jumps?|trajectory)\b|加速|下落|坠落|落下|吸向|牵引|轨迹|跳跃|下坠|拉向"

# Location/action and actor/state alternatives are separate to avoid treating
# an unrelated noun anywhere in a paragraph as a witness.
FRAMES = {
    "locomotion": [(RUN, ACTOR, TRAVEL), (RUN, ACTOR, r"\b(?:is|are|starts?|begins?) running\b|开始奔跑|正在跑步"), (RUN, HOLD, TRAVEL), (RUN, HOLD, ACTOR)],
    "periodic_loss": [(LOSS, TICKS, VITAL),
                      (r"\bdot\b", r"\b(?:appl\w*|inflict\w*|deal\w*|cause\w*|receiv\w*|takes?)\b",
                       r"\b(?:seconds?|turns?|poison|bleeding|burning|target|enemy|stacks?|ticks?)\b")],
    "recharge": [(r"\b(?:cooldowns?|recharge\w*)\b|冷却|恢复时间",
                  r"\b(?:shots?|fir\w*|powers?|attacks?|cast\w*|abilities|ability|skills?|reuse|activation|uses?|spells?|weapons?)\b|射击|开火|使用|技能|武器|施法|再用|释放|发射|攻击")],
    "concealment": [(HIDE, ACTOR, COVER), (HIDE, COVER, DETECT), (HIDE, ACTOR, DETECT)],
    "possession": [(TAKE, TARGET, DRIVE), (TAKE, TARGET, ACTOR)],
    "branch": [(CHOICE, STORY, CHANGE)],
    "pursuit": [(FOLLOW, ACTOR, TARGET)],
    "friendly": [(HIT, ALLY, HARM)],
    "gravity": [(GRAVITY, FALL)],
    "shake": [(r"\b(?:camera|view|screen)\b|镜头|画面|屏幕",
               r"\b(?:shake\w*|trembl\w*|jolt\w*|vibrat\w*|shudders?)\b|震动|晃动|抖动|震颤")],
}
ROUTES = {
    "recharge": ("definition.o:cooldown_time", "time.cooldown"),
    "locomotion": ("definition.o:run", "motion.body"),
    "periodic_loss": ("definition.o:damage_over_time", "combat.status"),
    "concealment": ("definition.o:hiding", "actor.hide"),
    "possession": ("definition.g:companion-possession-control", "actor.possess"),
    "branch": ("definition.o:branching_dialogue", "definition.g:dialogue-choice-consequences", "story.branch"),
    "pursuit": ("definition.o:chase", "ai.pursue"),
    "friendly": ("definition.o:friendly_fire", "combat.friendly"),
    "gravity": ("definition.o:gravity", "motion.gravity"),
    "shake": ("definition.o:screen_shake",),
}
# Only names that point to the same public definition require this context.
TERMS = {
    "recharge": ("cooldown", "冷却", "冷却时间"),
    "locomotion": ("run", "running", "跑步", "跑动", "奔跑", "疾跑"),
    "periodic_loss": ("dot", "damage over time", "periodic damage", "持续伤害", "持续性伤害", "周期伤害"),
    "concealment": ("hiding", "hide", "躲藏", "藏匿", "隐蔽"),
    "possession": ("possession", "possess", "附身", "附体"),
    "branch": ("branch", "branching", "story branch", "story branching", "narrative branching", "branching dialogue", "剧情分支", "对话分支"),
    "pursuit": ("chase", "pursuit", "追击", "追逐"),
    "friendly": ("friendly fire", "team damage", "ally damage", "friendly damage", "友军伤害", "友军影响"),
    "gravity": ("gravity", "重力", "引力"),
    "shake": ("screen shake", "camera shake", "屏幕震动", "镜头震动"),
}
GUARDS = {term: tag for tag, terms in TERMS.items() for term in terms}
WEAK = {"locomotion", "concealment", "possession", "pursuit", "gravity"}
NEGATIVE = re.compile(r"\b(?:no|never|neither|nor|not|cannot|without|unable|doesn['’]t|don['’]t|can['’]t|won['’]t|isn['’]t|"
                      r"disabled|prevents?(?! detection| discovery)|avoid(?:s|ing)? damage|immune|unaffected|removed|forbid\w*|"
                      r"non[- ]damaging|hypothetical|might|maybe|whether|could|unless)\b|"
                      r"没有|并非|无法|不会|不能|不再|未能|并不|不受|不造成|不改变|不影响|不允许|不可|禁止|取消|免疫|是否|可能|并未|无需|未发生|不(?:跑|躲|藏|附|扣|掉|分|追|受伤|触发|产生|进入|进行|起作用)|[?？]", re.I)
SPLIT = re.compile(r"[;\n。!；]|(?<!\d)\.|\b(?:but|whereas|instead)\b|但是|然而|而是", re.I)
COMPILED = {tag: [tuple(re.compile(rx, re.I) for rx in group) for group in groups]
            for tag, groups in FRAMES.items()}


def clauses(text, cross):
    for part in SPLIT.split(text):
        if not cross:
            part = re.sub(r"[\u3400-\u9fff]+", " ", part)
        # An effect in a second clause can have its own polarity.
        for segment in re.split(r"[,，]\s*(?=(?:so\b|making\b|guards?\b|enemies\b|the guard|使|从而|敌人|守卫))", part, flags=re.I):
            if segment.strip() and not NEGATIVE.search(segment):
                yield segment.casefold()


OBJECT = re.compile(r"^\s*(?:(?:of|over|into|a|an|the|another|nearby|hostile|one|any|other|enemy|opposing|each|target)\s+){0,4}(?:" + TARGET + r")")
HOST = re.compile(r"^(?:到|在|了|一个|一只|到一个|在一个|附近的|对方的|到附近的|并)*?(?:" + TARGET + r")")


def directed(clause, match):
    # An animate subject elsewhere in a sentence does not establish the object
    # of the transfer. Require an adjacent host or a host named in a passive.
    right = clause[match.end():].lstrip()
    if OBJECT.match(right) or HOST.match(right):
        return True
    return bool(re.search(r"(?:" + TARGET + r")\s*(?:is|was|gets|被|遭到)\s*$", clause[:match.start()]))


MOTION_COMPLEMENT = re.compile(
    r"^(?:$|[.,!?]|(?:in|into|on|with|across|past|along|over|through|away|forward|backwards?|ahead|"
    r"towards?|to|up|down|right|left|faster|quickly|continuously|steadily|around|while|when|until|at|"
    r"from|and|without|for|as|by|behind|out|straight|constantly|fast|again|under|off|inside|outside|"
    r"downhill|uphill|during|between|near|beyond|among)\b)")
HIDE_COMPLEMENT = re.compile(
    r"^(?:$|[.,!?]|(?:away|at|in|inside|behind|among|on|from|under|within|between|beneath|to|until|"
    r"while|when|and|near|themselves|herself|himself|yourself|out|by|so|there|for|during)\b)")


def aligned(tag, clause, hits):
    action = hits[0]
    after = clause[action.end():].lstrip()
    if tag == "possession":
        return directed(clause, action)
    if tag == "friendly":
        return hits[1].start() > min(action.start(), hits[2].start()) or bool(
            re.search(r"(?:teammates?|allies|friendly units?) (?:take|are hit|lose|can be)|队友被|友军被", clause))
    if tag == "locomotion" and action.group().isascii():
        if re.search(r"\b(?:a|the|each|another|this|their|one|every)\s+run\b", clause):
            return False
        return bool(MOTION_COMPLEMENT.match(after) or re.search(r"\bon foot\b", clause))
    if tag == "concealment" and action.group().startswith("hid"):
        return bool(HIDE_COMPLEMENT.match(after))
    return True


def frames(clause):
    for tag, patterns in COMPILED.items():
        for group in patterns:
            hits = [rx.search(clause) for rx in group]
            if not all(hits):
                continue
            words = [m.group() for m in hits]
            if len(set(words)) < 2 or max(m.start() for m in hits) - min(m.start() for m in hits) > 110:
                continue
            if tag == "branch" and len(set(words)) < 3:
                distinct = [m.group() for m in group[1].finditer(clause) if m.group() not in (words[0], words[2])]
                if not distinct:
                    continue
                words[1] = distinct[0]
            if not aligned(tag, clause, hits):
                continue
            yield tag, words
            break
