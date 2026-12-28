"""Local Chinese event frames for the v2 capability reader. ADR-0043/0044.

Only narrow retrieval to a related example. No evidence of equivalence,
project parameters, or applicability of other facets of that example.
"""
import re

_NUMBER = r"(?:[一二两三四五六七八九十百]+|\d+(?:\.\d+)?)"
# Each alternative requires all roles within one assertion. No lookups by
# project, entity names, file paths, line numbers or item identifiers.
_RULES = (
    ("rhythm.judge", "definition.o:rhythm_timing", (
        (r"节拍|节奏|拍点|音符|鼓点", r"击打|按键|点击|输入|敲击", r"偏差|偏移|早晚|判定|得分"),
        (r"按下|按键|短按|敲击|点击|输入", r"毫秒|ms", r"偏差|偏移|[±＋+]", r"判定|成功|得分|有效|命中"),
        (r"击打|按键|空敲|敲击", r"提前|过早|早按", r"偏晚|过晚|迟按", r"反馈|判定|提示"),
    )),
    ("input.buffer", "definition.o:jump_buffering", (
        (r"提前|预先|预按|缓存|缓冲", r"按下|按键|输入|跳跃键", r"落地|着地|触地", r"起跳|触发|执行|生效|跳起|跳跃"),
    )),
    ("combat.target", "task.atom_target_selection", (
        (r"锁定|瞄准|攻击|选中|索敌|射向|开火|选取", r"最近|最靠近|距离最短|威胁最高|血量最低",
         rf"敌|对手|怪物|目标|对方|{_NUMBER}\s*(?:米|格|码)内"),
    )),
    ("loot.collect", "definition.g:loot-based-economy", (
        (r"靠近|接近|走近|触碰|碰到|接触|范围内", r"自动拾取|自动捡起|收集到|收入背包|收入囊中|拾取到"),
        (rf"{_NUMBER}\s*(?:米|格|码)内|进入范围", r"拾取|掉落物|物品|道具", r"收入(?!额|增加)|收下|收集|入包|获得"),
    )),
    ("run.pick", "definition.o:pick_one_upgrade_choice", (
        (r"强化|增益|成长|奖励|升级|天赋", rf"{_NUMBER}\s*(?:项|种|张|个|选)|候选|备选",
         r"选(?:出|择|取)?(?:其中)?\s*[一1](?:项|张|种|个)?(?![零一二三四五六七八九十\d])"),
    )),
    ("puzzle.infer", "definition.g:document-inspection-stamping", (
        (r"证件|护照|凭证|单据|凭单|通行证|文书|盖章|签章", r"核查|检查|查验|核对|审查|审核|补件",
         r"准入|拒绝|放行|驳回|退回|准许|拒签"),
    )),
    ("puzzle.infer", "definition.g:evidence-deduction-puzzle", (
        (r"对照|交叉|对比|比对|检验|核对|综合", r"证据|线索|证词|推理", r"推断|推导|排除|判断|推理|确定|解开"),
    )),
    ("world.build", "definition.o:base_building", (
        (r"建造|修建|搭建|建起|建成|建设", r"空(?:地|位|格|台)|地块|建筑|设施|堡垒|炮塔|防御塔|城墙|基地|据点",
         r"消耗|花费|耗费|支付|才能|方可|放置|部署|升级"),
    )),
    ("wave.spawn", "definition.o:wave_generation", (
        (r"敌|怪物|来袭者|怪群|对手", rf"(?:第|每|同|分|各|下一|{_NUMBER})\s*(?:一|[0-9]+)?波(?!浪)|波次",
         r"入场|出场|出现|生成|刷新|间隔|涌入|来袭|进场|到达|进攻|刷出"),
    )),
    ("strategy.grid", "definition.g:tactics-grid-movement", (
        (r"行走|移动|可走|行进|前进", rf"{_NUMBER}\s*格|格子|方格|地格",
         r"相邻|邻接|连通|正交|横竖|斜向|四向|可通行|不可穿越|步数|移动力"),
    )),
    ("strategy.turn", "task.combo_tactics_turn", (
        (r"每轮|每回合|每个回合|本回合|一回合|一轮", r"单位|角色|每台|每名|棋子|小队|士兵|我方|玩家",
         r"移动|行走|走位", r"技能|攻击|施法|出手|行动点", rf"{_NUMBER}\s*次|行动点"),
    )),
    ("progress.catalog", "definition.o:codex_journal", (
        (r"日志|笔记|图鉴|手册|档案|日记", r"记下|记录|记入|收录|登记|写入",
         r"发现|看见|观察|见到|线索|符号|地点|条目|见闻|图案|解锁|复查|回看"),
    )),
    ("story.branch", "definition.o:branching_dialogue", (
        (r"对话|消息|台词|剧情|故事|人物|交谈|答复|选项|选择|决定",
         r"改变|影响|决定|导向|导致|触发|解锁|取决于", r"结局|剧情走向|故事走向|剧情分支|人物关系|后续剧情"),
    )),
    ("economy.supply", "definition.g:resource-chain-logistics", (
        (r"传送带|输送带|输送格|传送格|输送线|物流线|管线|输送步|生产线", r"物品|货物|货品|物料|原料|矿|零件|工件|制品|成品|材料|资源|货箱|坯|配件",
         r"投放|送入|运往|运送|输送到|送到|入料|出料|出货|流入|送出|移入|传递|交接|转运"),
    )),
)
_COMPILED = tuple((tag, ref, tuple(tuple(re.compile(word) for word in roles) for roles in choices))
                  for tag, ref, choices in _RULES)
_DENY = re.compile(r"并非|未能|没有|不曾|不再|禁止|不可|不会|不能|不得|无需|尚未|不允许|取消|不支持|并未|"
                   r"(?:不|未)(?:会|可|应|是|能|许|用|得|准|予|需|作|要|允许|使用|存在|实现|影响|改变|发生|进行|触发|"
                   r"移动|攻击|选择|提供|启用|开启|开镜|瞄准|消耗|建造|修建|入场|拾取|收集|投放|记录|生效|支持)|"
                   r"假设|如果|能否|是否|可能|也许|拟定|计划中|待定|未实现|不实现|[?？]|调试|测试数据|仅作示例|例如|反例")
_SPLIT = re.compile(r"[。!！;；|]|(?<!\d)\.|\.(?!\d)|但是|然而|而是|否则|改为")
_REJECT_DOMAIN = {
    "strategy.grid": re.compile(r"摄像|镜头|相机|滚动|滚轮|光标|鼠标|窗口|界面|菜单"),
    "combat.target": re.compile(r"摄像|镜头|相机|导航|光标|地图|存档|队友|治疗|友军|盟友"),
    "rhythm.judge": re.compile(r"音频采样|采样率|延迟测试|网络|测速"),
    "story.branch": re.compile(r"结局画面|显示结局|结局列表|字体|字幕|美术|片尾曲|结局动画"),
}


def admit(text):
    for line_no, line in enumerate(text.splitlines(), 1):
        for sentence in _SPLIT.split(line):
            if not sentence or _DENY.search(sentence):
                continue
            for tag, name, alternatives in _COMPILED:
                if tag in _REJECT_DOMAIN and _REJECT_DOMAIN[tag].search(sentence):
                    continue
                for roles in alternatives:
                    matches = [role.search(sentence) for role in roles]
                    if not all(matches):
                        continue
                    start = min(m.start() for m in matches)
                    end = max(m.end() for m in matches)
                    if end - start > 52 or re.search(r"[,，](?:然后)?(?:另一|另外|其他|相机|镜头|界面|玩家|敌方)", sentence[start:end]):
                        continue
                    signals = tuple(dict.fromkeys(m.group() for m in matches))
                    if len(signals) < 2:
                        continue
                    yield tag, name, line_no, signals
                    break


# Generic short Chinese translations are not assertions of the precise sense.
_SENSES = {
    "辅助": re.compile(r"辅助模式|无障碍|辅助功能|辅助选项|辅助设定|辅助设置|辅助难度"),
    "瞄准": re.compile(r"开镜|瞄准镜|瞄具|准星收缩|视野缩小|缩窄视野|机瞄|精瞄"),
    "状态结算": re.compile(r"战斗(?!外)|中毒|灼烧|冰冻|眩晕|流血|异常状态|减益|增益|负面状态|持续伤害|伤害效果|敌方|敌人"),
}


def allowed(label, clause):
    if label not in _SENSES and label not in ("辅助模式", "开镜瞄准"):
        return True
    for part in re.split(r"[,，、。；;！!？?\n\r\u2028\u2029]", clause):
        if label in part and not _DENY.search(clause) and not re.search(r"不(?:开镜|瞄准|启用|开启)|未(?:开镜|启用|开启)", part):
            if label not in _SENSES or _SENSES[label].search(part):
                return True
    return False


def extend(parent):
    from evidence import Evidence, INTERVAL, STATUS, HURT, LOSS, HEALTH
    from reader import norm

    class ContextIndex(parent):
        def names(self, clause, q, kind, cross, active):
            for row in super().names(clause, q, kind, cross, active):
                if kind != "body" or row[3] == "identifier" or allowed(row[2], clause):
                    yield row

        def scoped(self, text, profile, level):
            kind, body, works = self.intent(text)
            enabled = level == "L2" and profile == "D" and kind == "body" and not works and norm(body) not in self.works
            seen = set()
            for row in super().scoped(text, profile, level):
                if enabled and row[3] == "behavior" and row[0].startswith("definition.o:damage_over_time@"):
                    if not valid_loss(body, INTERVAL, STATUS, HURT, LOSS, HEALTH):
                        continue
                seen.add(row[0])
                yield row
            if not enabled:
                return
            offset = text.count("\n") - body.count("\n") if text.endswith(body) else 0
            for tag, name, number, words in admit(body):
                ref = self.ids.get(name)
                if not ref or ref in seen:
                    continue
                seen.add(ref)
                why = f"Related {tag} behavior only. The example's parameters and other effects are not implied."
                proof = Evidence(name, "strong", (number + offset,), words, why)
                yield ref, 126, self.reader.nodes[ref]["title"], "behavior", list(words), None, proof
    return ContextIndex


def valid_loss(body, interval, status, hurt, loss, health):
    # A movement rate next to a health pool and an unrelated debit is not damage.
    speed = re.compile(r"速度|移速|车速|移动|每秒\s*[\d.]+\s*(?:格|米|公里)")
    if not speed.search(body):
        return True
    for part in re.split(r"[,，。；;\n\u2028\u2029]", body):
        if (interval.search(part) or status.search(part)) and (hurt.search(part) or loss.search(part) and health.search(part)):
            if not speed.search(part) or re.search(r"每(?:隔)?[^，。]{0,6}秒\s*(?:造成|损失|扣|受到|掉)", part):
                return True
    return False
