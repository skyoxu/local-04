"""Static Godot source checks for maintenance and template packing, ADR-0035 section 2."""
from hashlib import sha256
from pathlib import PurePosixPath
import re

from .contracts import require
from .paths import reject_link

SOURCE = {".gd", ".tscn", ".tres", ".cfg"}
STRINGS = re.compile(r'''(?P<quote>"""|\x27{3}|"|')(?P<value>(?:\\.|(?!(?P=quote)).)*)(?P=quote)''', re.S)
HOST = re.compile(r"\b(OS)\s*\.\s*(execute|shell_open|create_process|create_instance)\b"
                  r"|\b(ProjectSettings)\s*\.\s*(load_resource_pack)\b", re.I)
SMOKE = "8b8a497f079850d20b41db3ee0f1b5a9012f84bb428306f05cee954a7c436aaf"
SMOKE_FILE = "entries/engineering-template/local04.godot.windows-gdscript/0.1.1/src/qa/smoke.gd"
SEND = re.compile(r"\.\s*(request|request_raw|connect_to_host|connect_to_url)\s*\(")
NETWORK = re.compile(r"\b(HTTPRequest|HTTPClient|StreamPeerTCP|WebSocketPeer)\b")
RESOURCE = re.compile(r"\b(?:preload|load|load_threaded_request|load_interactive|"
                      r"change_scene_to_file|load_from_file|load_from_path|"
                      r"take_over_path|set_script_path)\s*\(\s*", re.I)
FILE = re.compile(r"\b(?:open|open_compressed|open_encrypted(?:_with_pass)?|save(?:_\w+)?|"
                  r"get_file_as_\w+|file_exists|dir_exists_absolute|remove_absolute|"
                  r"make_dir_recursive_absolute|create_from_file|"
                  r"(?:FileAccess|ResourceLoader|DirAccess)\s*\.\s*exists)\s*\(\s*", re.I)
FIELD = re.compile(r"\b(?:path|main_scene|script|log_path|export_path)\s*=\s*$", re.I)
SUFFIX = re.compile(r"\.(?:gd|gdextension|tres|tscn|res|scn|pck|godot|cfg|json|txt|dat|bin|"
                    r"exe|dll|png|webp|jpg|wav|ogg|ttf|otf|zip)$", re.I)


def fail(name, rule):
    raise ValueError(f"{name}: ADR-0035 {rule}")


def check_network(name, code):
    """Only recognize a statically auditable guard and literal HTTPS destination."""
    for block in re.split(r"(?m)^(?:static\s+)?func\s+", code):
        masked = STRINGS.sub(lambda m: " " * len(m[0]), block)
        use = NETWORK.search(masked) or SEND.search(masked)
        if not use:
            continue
        # Don't treat comments, loose names or checks in a different function as guards.
        guard = re.compile(
            r'(?m)^([ \t]+)if OS\.get_environment\("GD_OFFLINE_MODE"\) == "1":\s*return[ \t]*\n'
            r'\1if "([A-Za-z0-9.-]+)" not in OS\.get_environment\("ALLOWED_EXTERNAL_HOSTS"\)'
            r'\.split\(","\):\s*return[ \t]*\n'
            r'\1var (\w+) *:?= *HTTPRequest\.new\(\)[ \t]*\n'
            r'\1add_child\(\3\)[ \t]*\n'
            r'\1\3\.request\("https://\2/[^"\\\s]*"\)[ \t]*$')
        match = guard.search(block)
        if (not match or masked.count("HTTPRequest") != 1 or len(SEND.findall(masked)) != 1 or
                not match.start() <= use.start() < match.end() or
                NETWORK.search(masked[match.end():]) or
                re.search(rf"\b{match[3]}\b", block[match.end():])):
            fail(name, "unguarded " + use[1])


def path_literal(name, prefix, value):
    path = value.replace("\\", "/")
    leaf = PurePosixPath(name).name
    key = prefix.rsplit("\n", 1)[-1].strip()
    node = (re.search(r"\b(?:get_node|get_node_or_null|has_node|NodePath)\s*\(\s*$", prefix)
            or (leaf.lower().endswith(".tscn") and re.search(r"\b(?:parent|from|to|owner)\s*=\s*$", key)))
    if node and "://" not in path and not re.match(r"^[A-Za-z]:", path):
        return
    if ".." in path.split("/"):
        fail(name, "path traversal")
    if leaf.lower() == "project.godot":
        sections = re.findall(r"(?m)^[ \t]*\[([^\]\n]+)\]", prefix)
        if sections and sections[-1].strip().lower() == "autoload":
            path = path.removeprefix("*")
            if not path.startswith("res://"):
                fail(name, "external autoload")
    if re.search(r"\btype\s*=\s*$", key) and NETWORK.fullmatch(path):
        fail(name, "unguarded " + path)
    if leaf == "export_presets.cfg" and re.fullmatch(r"export_path\s*=", key):
        if path.startswith("/") or ":" in path:
            fail(name, "absolute export path")
        return
    # These are patterns, not output paths. Validate every glob, including later items.
    if leaf == "export_presets.cfg" and re.fullmatch(r"(?:exclude|include)_filter\s*=", key):
        for part in path.split(","):
            mask = part.strip().removeprefix("res://")
            if mask.startswith("/") or ":" in mask or ".." in mask.split("/") or (
                    "/" in mask and "*" not in mask and not part.strip().startswith("res://")):
                fail(name, "invalid export mask")
        return
    if re.search(r"\b(?:ProjectSettings\.get_setting)\s*\(\s*$",
                 prefix) and not path.startswith("/") and ":" not in path:
        return
    local = path.startswith(("res://", "user://"))
    if local and (path.split("://", 1)[1].startswith("/") or ":" in path.split("://", 1)[1]):
        fail(name, "invalid local path")
    if not leaf.lower().endswith(".gd") and re.search(r"\b(?:path|main_scene|script)\s*=\s*$", key, re.I):
        if not path.startswith("res://"):
            fail(name, "external resource")
    if not leaf.lower().endswith(".gd") and FIELD.search(prefix):
        if not local:
            fail(name, "external file access")
    if local or path.startswith("https://"):
        return
    if "/" in path or re.match(r"^[A-Za-z]:", path) or SUFFIX.search(path):
        fail(name, "external path")


def source_suffix(name):
    """Match the same file types for loose files and packaged sources, including .gd."""
    leaf = PurePosixPath(name).name.lower()
    return leaf[leaf.rindex("."):] if "." in leaf else ""


def source_code(name, text):
    """Remove only unquoted comments, then join continued source lines."""
    comment = r";[^\n]*" if name.lower().endswith((".tscn", ".tres")) else r"#[^\n]*"
    token = re.compile(STRINGS.pattern + "|(?P<comment>" + comment + ")", re.S)
    active = token.sub(lambda m: "" if m["comment"] else m[0], text)
    return re.sub(r"\\\r?\n", "", active)


def check_source_text(name, text):
    if name.lower().endswith(".gdextension") or re.search(r"\.gdextension\b", text, re.I):
        fail(name, "gdextension")
    if re.search(r"http://", text, re.I):
        fail(name, "http://")
    code = source_code(name, text)
    masked = STRINGS.sub(lambda m: " " * len(m[0]), code)
    host = HOST.search(masked)
    if host:
        fail(name, "OS." + host[2] if host[1] else "ProjectSettings.load_resource_pack")
    if NETWORK.search(masked) or SEND.search(masked):
        check_network(name, code)
    for literal in STRINGS.finditer(code):
        path_literal(name, code[:literal.start()], literal["value"])
    check_calls(name, code, masked, text)


def config_load(prefix, call):
    if not call.startswith("load"):
        return False
    if re.search(r"\bConfigFile(?:\.new\(\))?\s*\.\s*$", prefix):
        return True
    match = re.search(r"\b(\w+)\s*\.\s*$", prefix)
    if not match:
        return False
    scope = re.split(r"(?m)^(?:static\s+)?func\s+", prefix)[-1]
    return bool(re.search(rf"\bvar\s+{match[1]}\s*(?::\s*ConfigFile)?\s*:?=\s*ConfigFile\.new\(\)",
                          scope))


def check_calls(name, code, masked, text):
    for pattern in (RESOURCE, FILE):
        for call in pattern.finditer(masked):
            tail = code[call.start():]
            start = pattern.match(tail).end()
            if pattern is RESOURCE and name in ("qa/smoke.gd", SMOKE_FILE) and (
                    sha256(text.encode("utf-8")).hexdigest() == SMOKE):
                # Its immutable project.godot and source are also pinned by ADR-0036.
                continue
            if re.search(r"\bResourceSaver\s*\.\s*$", masked[:call.start()]):
                arg = re.match(r"[\w.]+\s*,\s*", tail[start:])
                if arg:
                    start += arg.end()
            literal = STRINGS.match(tail, start)
            res = pattern is RESOURCE and not config_load(masked[:call.start()], tail)
            roots = ("res://",) if res else ("res://", "user://")
            if literal and literal["value"].startswith(roots) and re.match(
                    r"\s*[,)]", tail[literal.end():]):
                continue
            fail(name, "resource load outside verified res:// paths" if res else "external file access")


def scan_tree(root):
    """Separate walk: catalog inventory omits nested fixture roots and build artifacts."""
    reject_link(root)
    pending = [root / sub for sub in ("entries", "fixtures") if (root / sub).is_dir()]
    while pending:
        folder = pending.pop()
        reject_link(folder)
        for path in sorted(folder.iterdir()):
            reject_link(path)
            rel = path.relative_to(root)
            if path.is_dir():
                if len(rel.parts) == 3 and rel.parts[0] == "fixtures" and rel.parts[2] == "negative":
                    continue
                pending.append(path)
            elif source_suffix(path) in SOURCE | {".gdextension"} or path.name.lower() == "project.godot":
                require(path.is_file(), f"{rel}: expected regular file")
                try:
                    check_source_text(rel.as_posix(), path.read_text(encoding="utf-8"))
                except UnicodeError as error:
                    raise ValueError(f"{rel.as_posix()}: ADR-0035 expected UTF-8") from error
