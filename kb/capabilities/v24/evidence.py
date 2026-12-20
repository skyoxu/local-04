"""Local event evidence and conservative two-line continuations. ADR-0044."""
import re
from dataclasses import dataclass

from senses import ACTOR, TARGET, ALLY, NEGATIVE


def rx(expression):
    return re.compile(expression, re.I)


NUMBER = r"(?:\d+(?:\.\d+)?|one|two|three|four|five|half (?:a|an)|[半两一二三四五六七八九十百]+)"
UNIT = r"(?:milliseconds?|ms|seconds?|secs?|s|minutes?|turns?|ticks?|frames?|rounds?|毫秒|秒钟?|分钟|回合|帧)"
INTERVAL = rx(rf"\b(?:every|each|per|once (?:a|an))\s+(?:{NUMBER}\s*)?{UNIT}\b|"
              rf"\b(?:at\s+)?{NUMBER}\s*{UNIT}\s+intervals?\b|/\s*(?:s|sec|turn)\b|"
              rf"每(?:隔)?\s*(?:{NUMBER}\s*)?{UNIT}|(?:间隔|隔)\s*{NUMBER}\s*{UNIT}")
DURATION = rx(rf"{NUMBER}\s*{UNIT}")
AMOUNT = rx(rf"{NUMBER}\s*(?:%|hp|hit points?|damage|点|滴|格|生命|血|体力|耐力)")
HEALTH = rx(r"\b(?:health|hp|hit points?|life points?|hearts?)\b|生命|血")
HURT = rx(r"\b(?:damage[ds]?|hurt[s]?|injur\w*|wounds?|harm[s]?|bleed\w*)\b|伤害|受伤|损伤|灼伤|扣血|掉血|失血|流血|伤及|误伤|打伤")
LOSS = rx(r"\b(?:drain\w*|loses?|losing|lost|deduct\w*|deplet\w*|subtract\w*|reduces?|costs?|eats? away|drop[s]?|falls?)\b|扣|损失|失去|消耗|流失|下降|减少|降低|掉|损耗")
CONTACT = rx(r"\b(?:contact|touch\w*|colli\w*|bump\w*|impact|strikes?|hits?(?! points?\b))\b|碰撞|碰到|触碰|接触|撞上|命中|撞击")
ONCE = rx(r"\b(?:one[- ]time|single|on impact|instant(?:ly)?|once(?! (?:an? |every |per )))\b|单次|一次性|仅一次|只(?:会)?扣一次|首次|立即")
STATUS = rx(r"\b(?:poison\w*|toxic|venom\w*|burn\w*|bleed\w*|corros\w*|acid|curse\w*|ailment|debuff|status|wound\w*|afflicted)\b|中毒|毒|灼烧|燃烧|流血|腐蚀|诅咒|异常状态|持续效果|伤口")
END = rx(r"\b(?:until|expires?|wears off|ends?|cleansed|extinguished|cured)\b|直到|结束|解除|熄灭|消退|解毒|到期")
CONDITION = rx(r"\b(?:unless|except|otherwise|instead|however|only if|outside|excluding|but|when in|during|if|while)\b|"
               r"除非|例外|但是|然而|改为|仅限|仅在|如果|之外|以外|期间|切换|反之|否则|不再|当.+时")
SCOPE = rx(r"\b(?:in|outside|during|within|after|before|at)\s+(?:the\s+)?(?:battle|combat|town|arena|level|stage|zone|menu|phase|round|mode|room|shop|camp|world|water|air|night|day)\b|"
           r"(?:战斗|城镇|房间|副本|地图|界面|阶段|模式|区域|场景|白天|夜间|水下|空中|关卡)(?:中|外|内|上|时|下|期间|结束后)?")
FREQUENCY = rx(r"\b(?:repeat\w*|tick\w*|periodic\w*|recurr\w*|at intervals|over time|continuously)\b|反复|持续|逐渐|周期|逐次|定期|多次|不断")
TARGET_WORD = rx(rf"{ACTOR}|{TARGET}|{ALLY}|\b(?:victim|caster|archer|boss|tank|cannon|weapon|turret|ship|vehicle|creature|spell|ability|skill|trap)s?\b|受害者|施法者|炮台|大炮|火炮|武器|技能|陷阱|炮塔|载具|飞船|首领")
ALLY_WORD = rx(ALLY + r"|\ballied (?:players?|units?|characters?)\b|友方|己方队员|同队")
FIRE = rx(r"\b(?:shoot\w*|shots?|bullet\w*|fir(?:e|es|ing)|attack\w*|grenades?|strikes?|explosions?|arrows?|projectiles?|weapons?|cast\w*|rockets?)\b|子弹|攻击|开火|发射|射击|施法|投射物|爆炸|箭|命中|炮火|炮弹|枪击|误伤")
PROTECT = rx(r"\b(?:reduc\w*(?!\w)(?!\s+(?:(?:their|an?|the|ally|target|teammate|player)\s+){0,2}(?:health|hp|hit points?))|mitigat\w*|absorb\w*|block\w*|resist\w*|prevent\w*|protect\w*|shield\w*|less|halve\w*)\b|减伤|护盾|保护|免除|吸收|减免|抵挡|伤害(?:减少|降低|减半)|抵消")
ENEMY_SOURCE = rx(r"\b(?:enemy|opponent|hostile|foe)(?:'s|s')?\s+(?:attack|shot|bullet|projectile|fire|damage|arrow|strike)|\b(?:from|by) (?:an? |the )?(?:enemy|enemies|opponent)\b|敌(?:方|人)(?:的|射出|发射|开火|攻击)")
MOTION = rx(r"\b(?:running|runs?|jog\w*|sprint\w*|strid\w*|dash\w*|racing|moving|travels?)\b|奔|跑|疾行|快步|冲刺|移动|行进")
PACE = rx(r"\b(?:speed|pace|velocity|faster|met(?:er|re)s? per second|m/s|distance|forward|along|stick|joystick|ground|on foot)\b|方向|地面|前进|摇杆|速度|加速|每秒.{0,4}米|向前|往前|朝前|沿着|左右")
LOOP = rx(r"\b(?:a|each|one|the|new|last|next|another|current|this|same)\s+run\b|\bruns?\s+(?:a|an|the|each|every)\b|一局|本局|开局|每局|局次")
VECTOR = rx(r"\b(?:accelerat\w*|gravit\w*|pull\w*|attract\w*|downward force|radial force|m/s(?:²|\^2|2))|引力|重力|吸力|牵引|拉力|加速|米每二次方秒")
BODY = rx(rf"{TARGET_WORD.pattern}|\b(?:objects?|bodies|body|ball|debris|projectiles?|items?|particles?)\b|物体|物件|小球|球体|弹丸|道具|粒子")
RADIAL = rx(r"\b(?:center|centre|core|surface|inward|downward|ground|planet|floor|sphere)\b|球心|中心|地心|向下|下坠|地面|表面|下落")
MAGNET = rx(r"\b(?:magnet\w*|polarity)\b|磁铁|磁场|磁力|磁性")
FORCE = rx(r"\b(?:pull\w*|draws?|attract\w*|repel\w*|push\w*)\b|吸附|吸引|吸向|吸力|排斥|拉向|推开|牵引")
STAMINA = rx(r"\b(?:stamina|endurance|exertion)\b|耐力|体力|精力")
RESTORE = rx(r"\b(?:refill\w*|regenerat\w*|recover\w*|restore\w*|replenish\w*|recharge\w*|heal\w*|regain\w*)\b|回满|补充|回复|恢复|回升|再生|补满|回血")
LOCK = rx(r"\b(?:cannot|can't|unable to|unavailable|must wait|locked|delay|waits?|disabled|ready again|usable again|before .*again|reuse)\b|冷却|等待|才能再次|才可再次|后可再|无法再次|不可用|不能再次|再次可用")
REUSE = rx(r"\b(?:again|reuse|recast|reusable|next (?:shot|cast|attack)|cooldown|ready|unavailable)\b|再次|再用|下一次|冷却|重新就绪|不可用")
EXCLUDE = rx(r"\b(?:except|unless|instead|not|never|immune|without|neither|hypothetical)\b|除非|例外|不会|并非|没有|未曾|不产生|不造成|不影响|不再|禁止|免疫|是否|可能|不触发|[?？]")
RATE_OTHER = rx(r"\b(?:blink\w*|display\w*|indicator|message|label|icon|flash\w*|refresh\w*|sound|score|coins?|points earned|rearm\w*|counter|text)\b|提示|刷新|图标|显示|闪烁|文字|音效|计分|积分|金币|标记|次数")
SAME = rx(r"^(?:the same |this |that |该|此|同一(?:名|个|位|只)?|上述)")
EFFECT = rx(r"^(?:this|that|the same) (?:effect|damage|loss|status|debuff|wound)\b|^(?:该|此|同一|上述)(?:效果|伤害|状态|减益)")
REPEAT = rx(r"\b(?:ticks?|repeats?|recurs?|triggers?|applies|inflicts?|suffers?|deals?|loses?)\b|触发|结算|受到|扣|损失|造成|生效|重复")
JOIN_BREAK = rx(r"[.!?。！？;；]\s*\S|^\s*(?:#|[-*]\s)|[：:]")
CLAUSE = rx(r"[\n;；。!！]|(?<!\d)\.|\.(?!\d)|\b(?:but|whereas|instead)\b|但是|然而|而是")


@dataclass(frozen=True)
class Evidence:
    name: str
    strength: str
    lines: tuple
    signals: tuple
    reason: str

    def proof(self):
        return dict(strength=self.strength, lines=list(self.lines), signals=list(self.signals),
                    reason=self.reason, candidate_only=True)


def facts(name, lines, reason, source, *roles, weak=False):
    signals = tuple(dict.fromkeys(hit.group() for role in roles if (hit := role.search(source))))
    return Evidence("definition." + (name if name.startswith("g:") else "o:" + name),
                    "reference" if weak else "strong", lines, signals, reason)


def injury(text):
    return HURT.search(text) or HEALTH.search(text) and LOSS.search(text)


def recurring(text):
    return (injury(text) and not RATE_OTHER.search(text) and not ONCE.search(text)
            and (INTERVAL.search(text) or FREQUENCY.search(text)))


SWITCH = rx(r"\b(?:and|then|while|whereas|but)\s+(?:the |a |an )?(?:player|enemy|target|victim|ally|caster|guard|hero|another|shield)\b|"
            r"(?:血|伤害|受伤|伤)\s*[,，]\s*(?:另一|怪物|目标|守卫|玩家|友军|对手|角色|英雄)|(?:而|同时)(?:敌人|队友|玩家|怪物|另一)")
REDIRECT = rx(r"\b(?:to|against|upon|for)\s+(?:the|an?|every|another|different|other)\b|"
              r"\b(?:new|another|different|other)\s+\w+|转移|另外|另一个|作用于|改为|切换|针对")
MIXED = rx(r"\b(?:heals?|regenerates?|restores?|recovers?|gains?|earns?)\b|回复|回血|治疗|恢复|获得|增加|补充")


def unsafe(tag, text):
    if tag == "periodic_loss":
        return bool(EXCLUDE.search(text) or PROTECT.search(text) or ONCE.search(text) or RATE_OTHER.search(text) or SWITCH.search(text) or MIXED.search(text) or
                    CONTACT.search(text) and not STATUS.search(text) and not FREQUENCY.search(text))
    if tag == "friendly":
        return bool(EXCLUDE.search(text) or PROTECT.search(text) or ENEMY_SOURCE.search(text))
    if tag == "locomotion":
        return bool(LOOP.search(text))
    if tag == "gravity":
        return bool(MAGNET.search(text) or RATE_OTHER.search(text))
    return False


OXYGEN = rx(r"\b(?:oxygen|breath|air supply)\b|氧气|氧量|呼吸值")
WATER = rx(r"\b(?:submerged|underwater|div\w*|submers\w*|vacuum|surface|swim\w*)\b|水中|水下|潜水|浮出|真空")
AMMO = rx(r"\b(?:ammo|ammunition|rounds?|bullets?|cartridges?)\b|子弹|弹药|弹丸")
MAGAZINE = rx(r"\b(?:clip|magazine|chamber|cylinder)\b|弹匣|弹夹|枪膛")
TRANSFER = rx(r"\b(?:transfer\w*|insert\w*|load\w*|reload\w*|refill\w*|replenish\w*)\b|装入|压入|装填|上膛|填满|补充")
CONDITION_METER = rx(r"\b(?:durability|item condition|wear)\b|耐久|磨损")
USE = rx(r"\b(?:swing\w*|use[ds]?|hits?|repairs?|breaks?|strikes?|impacts?)\b|挥动|使用|击中|敲击|破损|损坏|维修")
EQUIPMENT = rx(r"\b(?:armor|armour|tool|pickaxe|weapon|sword|shield|equipment|gear|axe)\b|工具|武器|装备|盔甲|护甲|刀剑|盾牌")
FUEL = rx(r"\b(?:fuel|gasoline|petrol)\b|燃料|油量|汽油")
DRIVE = rx(r"\b(?:driv\w*|engine|vehicle|car|accelerat\w*|boost\w*)\b|开车|引擎|发动机|车辆|行驶|加速")
DISPLACE = rx(r"\b(?:push\w*|launch\w*|shov\w*|knock\w*|throw\w*|sent)\b|推开|击飞|击退|震退|弹开|后退")
AWAY = rx(r"\b(?:back|backward\w*|away|outward\w*|met(?:er|re)s?|tiles?)\b|向后|远离|后退|格|米")


def resources(text, lines):
    if RATE_OTHER.search(text):
        return
    for name, description, roles in (
        ("oxygen", "Breath depletes in an unsafe environment.", (OXYGEN, WATER, LOSS)),
        ("reload", "Transfer ammunition into a weapon.", (AMMO, MAGAZINE, TRANSFER)),
        ("durability", "Equipment condition decreases with use.", (CONDITION_METER, EQUIPMENT, USE, LOSS)),
        ("fuel", "Vehicle operation consumes fuel.", (FUEL, DRIVE, LOSS)),
        ("knockback", "Impact displaces a body away from its origin.", (FIRE, BODY, DISPLACE, AWAY)),
    ):
        if all(role.search(text) for role in roles):
            yield facts(name, lines, description, text, *roles, AMOUNT, INTERVAL)


def single(text, line):
    lines = (line,)
    if EXCLUDE.search(text) or SAME.match(text):
        return
    if (FIRE.search(text) and LOCK.search(text) and DURATION.search(text) and REUSE.search(text)
            and not RATE_OTHER.search(text) and not CONDITION.search(text)):
        yield facts("cooldown_time", lines, "Action has a timed reuse restriction.", text, FIRE, LOCK, DURATION, REUSE)
    if NEGATIVE.search(text):
        return
    yield from resources(text, lines)
    if recurring(text) and not unsafe("periodic_loss", text):
        yield facts("damage_over_time", lines, "Repeated loss has an explicit cadence or ongoing effect.",
                    text, STATUS, HURT, LOSS, HEALTH, INTERVAL, FREQUENCY, AMOUNT, END)
    elif CONTACT.search(text) and HEALTH.search(text) and LOSS.search(text) and not RATE_OTHER.search(text):
        yield facts("health", lines, "Contact reduces health. No periodic effect established.",
                    text, CONTACT, LOSS, HEALTH, AMOUNT, weak=True)
    if ALLY_WORD.search(text) and FIRE.search(text) and injury(text) and not unsafe("friendly", text):
        ally = ALLY_WORD.search(text)
        if (ally.start() >= min(FIRE.search(text).start(), injury(text).start())
                or re.search(r"被|受到|\b(?:are hit|take damage|are wounded)\b", text)):
            yield facts("friendly_fire", lines, "Friendly recipient and harmful action are stated.",
                        text, FIRE, ALLY_WORD, HURT, HEALTH, LOSS)
    if BODY.search(text) and MAGNET.search(text) and FORCE.search(text):
        yield facts("g:magnetic-field-combat", lines, "Magnetic motion only. Combat effects are unspecified.",
                    text, MAGNET, BODY, FORCE, weak=True)
    elif BODY.search(text) and RADIAL.search(text) and VECTOR.search(text) and not RATE_OTHER.search(text):
        specific = re.search(r"gravit\w*|m/s(?:²|\^2|2)|重力|引力|米每二次方秒", text)
        if specific or FORCE.search(text):
            yield facts("gravity", lines, "Directed acceleration." if specific else
                        "Attraction toward a surface or center. Gravity is not established.",
                        text, BODY, VECTOR, RADIAL, FORCE, weak=not specific)
    if (STAMINA.search(text) and LOSS.search(text) and (MOTION.search(text) or RESTORE.search(text))
            and not RATE_OTHER.search(text)):
        yield facts("stamina", lines, "Exertion consumes a tracked reserve. Check the recovery rule.",
                    text, STAMINA, LOSS, MOTION, AMOUNT, INTERVAL, RESTORE, weak=not bool(RESTORE.search(text)))
    if re.search(r"跑|奔|疾行|快步", text) and PACE.search(text) and BODY.search(text) and not LOOP.search(text):
        yield facts("run", lines, "An actor moves at a running pace in a direction.",
                    text, BODY, MOTION, PACE)


def subjects(text):
    return [m.group().casefold() for m in TARGET_WORD.finditer(re.sub(r"(?<=[a-z])(?=\d)", " ", text))]


IDENTITY = rx(r"^(?:the )?((?:guard|unit|hero|actor|target|turret|cannon|player|enemy|角色|单位|守卫|炮塔|敌人|玩家|目标)[ -]?#?\d+)(?!\d)")
MOVED = rx(r"\b(?:versus|against|transfers?|redirects?|changes? target|switch\w*)\b|换成|更换|移到|转为|转给|切至")


def continuation(first, second, line):
    if not first or not second or len(first) > 220 or len(second) > 180:
        return
    if any(any(p.search(s) for p in (NEGATIVE, EXCLUDE, CONDITION, SCOPE, JOIN_BREAK, RATE_OTHER))
           for s in (first, second)):
        return
    targets = subjects(first)
    if (len(targets) != 1 or ONCE.search(first) or REDIRECT.search(second) or MOVED.search(second)
            or SWITCH.search(second) or SWITCH.search(first)):
        return
    later = subjects(second)
    effect = EFFECT.match(second) and not later
    same = SAME.match(second)
    named = IDENTITY.match(first)
    next_name = IDENTITY.match(second)
    repeated = later == targets and (
        (same and TARGET_WORD.match(second[same.end():]) and not IDENTITY.match(second[same.end():]))
        or (named and next_name and named[1] == next_name[1]))
    if not (effect or repeated) or (effect and re.search(r"\b(?:to|at|on|against)\s+(?!a time|each tick)", second)):
        return
    lines = (line, line + 1)
    both = first + " " + second
    loss_link = effect or re.search(r"\b(?:this|same|that) (?:damage|loss|effect|status|wound)\b|"
                                    r"结算|扣血|再次受伤|该伤害|此伤害|该效果", second)
    if (loss_link and injury(first) and (STATUS.search(first) or effect) and not INTERVAL.search(first)
            and INTERVAL.search(second) and REPEAT.search(second) and not MIXED.search(second) and not RESTORE.search(second)
            and not (CONTACT.search(first) and not STATUS.search(first))):
        yield facts("damage_over_time", lines, "Explicit continuation qualifies the same loss with a cadence.",
                    both, STATUS, HURT, HEALTH, LOSS, AMOUNT, REPEAT, INTERVAL, END)
    if repeated and FIRE.search(first) and LOCK.search(second) and DURATION.search(second) and REUSE.search(second):
        yield facts("cooldown_time", lines, "Same action source, timed wait before reuse.",
                    both, FIRE, TARGET_WORD, DURATION, REUSE)
    if (repeated and STAMINA.search(first) and LOSS.search(first) and STAMINA.search(second)
            and RESTORE.search(second)):
        yield facts("stamina", lines, "Same actor and reserve, expenditure followed by restoration.",
                    both, STAMINA, LOSS, RESTORE, TARGET_WORD)


def observations(body, cross):
    lines = [s.strip().casefold() for s in body.splitlines()]
    if not cross:
        lines = [re.sub(r"[\u3400-\u9fff]+", " ", s).strip() for s in lines]
    for number, text in enumerate(lines, 1):
        for part in CLAUSE.split(text):
            if part.strip():
                yield from single(part.strip(), number)
        if number < len(lines):
            yield from continuation(text, lines[number], number)
