"""Opt-in human review of fixed hybrid results. ADR-0058."""
import re

if __package__:
    from .hybrid import infer
else:
    from hybrid import infer

# Mask only unambiguous non-play phrases. Never remove an entire paragraph.
PATTERNS = (
    ("menu", re.compile(
        r"\bnavigate (?:through )?(?:the )?(?:(?:main|settings|options|pause) )?menus?\b"
        r"|(?:浏览|导航|切换)(?:设置|选项|主)?菜单", re.I)),
    ("controls", re.compile(
        r"\b(?:(?:up|down|left|right|directional) )?arrow (?:keys?|buttons?)\b"
        r"|(?:上下左右|方向|左|右|上|下)?箭头(?:键|按钮)", re.I)),
    ("build", re.compile(
        r"\b(?:run(?:ning)? (?:the |a )(?:(?:debug|release|test|local|project) )?builds?"
        r"|(?:run (?:and |& )?build|build (?:and |& )?run)(?: the)? (?:project|app|tests?|game)"
        r"|run (?:npm|dotnet|cmake|gradle|yarn|make)(?: to| run)? build"
        r"|(?:npm|yarn|pnpm) run build)\b"
        r"|运行(?:项目)?构建(?:脚本|命令|任务|工具)|构建并运行(?:项目|测试)", re.I)),
)
ART = re.compile(
    r"\b(?:decorative|ornamental|menu|navigation|ui) (?:arrows?|shooter|projectile|sword|weapon)\b"
    r"|\b(?:arrows?|shooter|projectile|sword|weapon) (?:icons?|buttons?|logos?|cursors?|banners?)\b"
    r"|\barrows?(?= points? (?:to|toward|towards|at) (?:the )?(?:options |settings )?menu\b)"
    r"|(?:菜单|导航|装饰|界面)(?:上的|的|用的)?(?:箭头|子弹|武器)"
    r"|(?:箭头|子弹|武器|射击)(?:图标|徽标|装饰|光标)", re.I)


def mask(text):
    spans = []
    for reason, pattern in (*PATTERNS, ("decoration", ART)):
        def blank(match):
            spans.append(dict(reason=reason, start=match.start(), end=match.end()))
            return " " * len(match[0])
        text = pattern.sub(blank, text)
    return text, sorted(spans, key=lambda s: s["start"])


def screen(data, text, expand=False, index=None):
    if data["inference_version"] != "1.4.0":
        raise ValueError("review requires inference edition 1.4.0")
    cleaned, spans = mask(text)
    out = infer(data, cleaned, index, "hybrid" if expand else "rules")
    out["presentation"] = dict(version="1.4.1", view="expanded" if expand else "rules",
                               masked=spans, confirmation_required=True)
    return out
