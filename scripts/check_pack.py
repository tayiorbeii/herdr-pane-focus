#!/usr/bin/env python3
"""Validate the herdr-pane-focus pack with the Python standard library."""

import argparse
from collections import defaultdict
import json
import math
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
from urllib.parse import unquote, urlsplit


LAYOUT = "layouts/herdr-pane-focus.json"
PREVIEW = "mods/pane-focus-tabs/preview.svg"
PACK_MODS = ("pane-focus-header", "pane-focus-tabs", "pane-focus-side", "pane-focus-popup")
CONTENT_MODS = {*PACK_MODS, "files", "changes"}
THEMES = ("herdr-pane-ink.json", "herdr-pane-paper.json")
NOTICES = ("NOTICE", "licenses/LICENSE-Lucide.txt")
OPTION_KEY = re.compile(r"[a-z_][a-z0-9_]*")
HEX_COLOR = re.compile(r"#[0-9a-fA-F]{6}")
F32_MAX = float.fromhex("0x1.fffffep+127")


def choice(default, values):
    return "choice", tuple(values.split()), default


def switch(default):
    return "switch", (True, False), default


MOD_OPTIONS = {
    "header_title": choice("stock", "stock name_folder name_branch agent_first title_first name_only"),
    "manual_label_first": switch(True),
    "header_focus_cue": choice("none", "none bar dot underline tint frame"),
    "header_accents": choice("off", "off labels status both"),
    "header_rule": choice("none", "none solid double dashed rounded"),
    "header_resting_text": choice("stock", "stock soft faint quiet"),
    "header_type": choice("stock", "stock small large bold light"),
    "active_tab": choice("sheet", "sheet accent raised contrast outline theme"),
    "spaces_padding": choice("stock", "stock none compact roomy wide"),
    "agents_padding": choice("stock", "stock none compact roomy wide"),
    "popup_corners": choice("herdr", "herdr square soft round"),
    "popup_border": choice("solid", "solid double dashed accent none"),
    "popup_size": choice("medium", "small medium large wide tall"),
    "popup_mode": choice("dialog", "dialog window"),
}
CONTRACT = {
    "pane_gaps": choice("off", "off 2 4 6 8 12"),
    "sidebar_button": choice("rail", "rail hide"),
    "space_marks": choice("color", "color letter"),
    "helpers": choice("show", "show folded"),
    "inactive_fade": choice("layout", "layout 0 15 35 55 75"),
    "pane_outline": choice("layout", "layout thin thick high_contrast focus_only off"),
    "pane_frame_background": choice("layout", "layout chrome raised"),
    "square_panes": switch(False),
    "highlight_single_pane": switch(False),
    "pane_header_height": choice("layout", "layout compact tall"),
    "plain_pane_header": switch(False),
    "pane_header_mode": choice("layout", "layout bottom hover bottom_hover"),
    "pane_terminal_padding": choice("layout", "layout none tight compact roomy wide"),
    **MOD_OPTIONS,
}

# Herdr Desktop 0.1.21, src/layout/option_sets.rs.
PATCH_FIELDS = {
    "": set("""
        hidden size min max background border radius corners shadow padding focus gap divider
        font font_size font_weight font_weight_bold terminal_line_height terminal_cell_width
        terminal_scroll_speed ui_font terminal_padding terminal_opacity
    """.split()),
    "content": set(),
    "content.pane": set("gap background shadow border focus focus_lone veil radius corners lone".split()),
    "content.pane.header": {"height", "position", "reveal", "program_background"},
}
NON_NULL_FIELDS = {"hidden", "lone", "program_background"}
NONNEGATIVE_FIELDS = {"min", "max", "radius", "gap", "height"}
TERMINAL_METRICS = {"terminal_line_height", "terminal_cell_width", "terminal_scroll_speed"}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def invalid_constant(token):
    raise ValueError(f"non-finite number {token}")


def finite_float(token):
    value = float(token)
    if not math.isfinite(value):
        invalid_constant(token)
    return value


def parse_json(source):
    return json.loads(
        source, object_pairs_hook=unique_object, parse_constant=invalid_constant, parse_float=finite_float
    )


def read_json(path, errors):
    try:
        return parse_json(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError) as error:
        errors.append(f"{path}: {error}")
        return None


def number(value, minimum=0, maximum=F32_MAX):
    return type(value) in (int, float) and minimum <= value <= maximum


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def array_of(value, length, check):
    return isinstance(value, list) and len(value) == length and all(check(item) for item in value)


def string(value):
    return isinstance(value, str)


def literal_error(value, path):
    field = path.rsplit(".", 1)[-1]
    if value is None and field not in NON_NULL_FIELDS:
        return None
    if field in NONNEGATIVE_FIELDS:
        return None if number(value) else "must be a finite nonnegative number"
    if field in TERMINAL_METRICS:
        return None if number(value, -F32_MAX) else "must be a finite number"
    if field == "font_size":
        return None if number(value, 6, 72) else "must be a number from 6 to 72"
    if field in {"font_weight", "font_weight_bold"}:
        return None if type(value) is int and 100 <= value <= 900 else "must be an integer from 100 to 900"
    if field in {"terminal_opacity", "veil"}:
        return None if number(value, 0, 1) else "must be a number from 0 to 1"
    if field in NON_NULL_FIELDS or field == "focus_lone":
        return None if type(value) is bool else "must be a boolean"
    if field in {"font", "ui_font", "shadow"}:
        return None if string(value) else "must be a string"
    if field == "position":
        return None if value in ("top", "bottom") else "must be top or bottom"
    if field == "reveal":
        return None if value in ("always", "hover") else "must be always or hover"
    if field in {"padding", "terminal_padding"}:
        if array_of(value, 2, number) or (field == "padding" and number(value)):
            return None
        shape = "a number or a pair" if field == "padding" else "a pair"
        return f"must be {shape} of finite nonnegative numbers"
    if field == "background" and string(value):
        return None
    if not isinstance(value, dict):
        return "must be an object" if field != "background" else "must be a color string or an object"
    return object_literal_error(value, path, field)


def object_literal_error(value, path, field):
    keys = value.keys()
    if field == "size":
        # A weight that rounds to zero as an f32 cannot size a node.
        if keys == {"px"} and number(value["px"]):
            return None
        if keys == {"weight"} and number(value["weight"], -F32_MAX) and value["weight"] > 2 ** -150:
            return None
        return "must contain exactly one of nonnegative px or positive weight"
    if field == "corners":
        if keys == {"radii", "outside"} and array_of(value["radii"], 4, number) and string(value["outside"]):
            return None
        return "must contain four finite nonnegative radii and an outside color string"
    if field == "background":
        if "gradient" in value and keys <= {"gradient", "angle"}:
            if array_of(value["gradient"], 2, string) and number(value.get("angle", 180), -F32_MAX):
                return None
        if "image" in value and keys <= {"image", "fit"}:
            if string(value["image"]) and value.get("fit", "cover") in ("cover", "contain"):
                return None
        return "must contain a two-color gradient with an optional finite angle or an image with an optional fit"
    if path == "focus":
        if keys <= {"border", "background"} and (value.get("background") is None or string(value["background"])):
            return literal_error(value.get("border"), "border")
        return "must contain only a border or a background color string"
    allowed = {"width", "color"}
    if field == "divider":
        allowed.update(("hover", "active"))
    if keys <= allowed and number(value.get("width", 1)) and string(value.get("color", "border")):
        if all(value.get(key) is None or string(value[key]) for key in ("hover", "active")):
            return None
    return "must contain only a finite nonnegative width and color strings"


def check_literal(value, path, label, errors):
    error = literal_error(value, path)
    if error:
        errors.append(f"{label}: {error}")


def check_fields(data, fields, prefix, label, errors):
    for field in sorted(fields & data.keys()):
        check_literal(data[field], prefix + field, f"{label}.{field}", errors)


def object_at(parent, key, label, errors):
    value = parent.get(key)
    if not isinstance(value, dict):
        errors.append(f"{label}.{key}: must be an object")
        return {}
    return value


def check_mod_reference(name, label, errors, strict):
    if not nonblank(name):
        errors.append(f"{label}: expected a nonblank mod name")
    elif strict and name not in CONTENT_MODS:
        errors.append(f"{label}: {name!r} is not a pack mod or an allowed stock mod")


def check_header(header, label, errors, strict):
    check_fields(header, PATCH_FIELDS["content.pane.header"], "", label, errors)
    content = header.get("content")
    if isinstance(content, dict) and "mod" in content:
        check_mod_reference(content["mod"], f"{label}.content.mod", errors, strict)
    elif not nonblank(content):
        errors.append(f"{label}.content: expected a built-in header or a mod declaration")


def check_content(content, label, errors, strict):
    if "mod" in content:
        check_mod_reference(content["mod"], f"{label}.mod", errors, strict)
    if not any(nonblank(content.get(key)) for key in ("mod", "tab", "context", "terminal", "agent")):
        errors.append(f"{label}: expected a mod, tab, terminal, or agent declaration")
    if content.get("pane") is not None:
        pane = object_at(content, "pane", label, errors)
        pane_label = f"{label}.pane"
        check_fields(pane, PATCH_FIELDS["content.pane"], "content.pane.", pane_label, errors)
        if pane.get("header") is not None:
            header = object_at(pane, "header", pane_label, errors)
            check_header(header, f"{pane_label}.header", errors, strict)


def walk_nodes(node, label, nodes, errors, strict):
    if not isinstance(node, dict):
        errors.append(f"{label}: node must be an object")
        return
    node_id = node.get("id", "")
    if not string(node_id):
        errors.append(f"{label}.id: must be a string")
    elif node_id:
        nodes[node_id].append(node)
    check_fields(node, PATCH_FIELDS[""], "", label, errors)
    colors = node.get("colors")
    if colors is not None and (not isinstance(colors, dict) or not all(map(string, colors.values()))):
        errors.append(f"{label}.colors: must map roles to color strings")

    kind = node.get("type")
    if kind == "block":
        if node.get("corners") is not None:
            errors.append(f"{label}.corners: requires a row, column, or stack")
        check_content(object_at(node, "content", label, errors), f"{label}.content", errors, strict)
    elif kind in ("row", "column", "stack"):
        children = node.get("children")
        if not isinstance(children, list):
            errors.append(f"{label}.children: must be an array")
        else:
            for index, child in enumerate(children):
                child_label = f"{label}.children[{index}]"
                if isinstance(child, dict) and child.get("options") is not None:
                    errors.append(f"{child_label}.options: only the root may declare options")
                walk_nodes(child, child_label, nodes, errors, strict)
        if kind == "stack" and node.get("header") is not None:
            check_header(object_at(node, "header", label, errors), f"{label}.header", errors, strict)
    else:
        errors.append(f"{label}.type: expected block, row, column, or stack")

    floating = node.get("floating", [])
    if not isinstance(floating, list):
        errors.append(f"{label}.floating: must be an array")
        return
    for index, block in enumerate(floating):
        block_label = f"{label}.floating[{index}]"
        if not isinstance(block, dict):
            errors.append(f"{block_label}: must be an object")
            continue
        check_content(object_at(block, "content", block_label, errors), f"{block_label}.content", errors, strict)


def check_patch(patch, target, parent, label, errors):
    if not isinstance(patch, dict):
        errors.append(f"{label}: must be an object")
        return
    for field, value in patch.items():
        path = f"{parent}.{field}" if parent else field
        field_label = f"{label}.{field}"
        if path in PATCH_FIELDS:
            if not isinstance(value, dict) or not value:
                errors.append(f"{field_label}: must be a nonempty object")
                continue
            child = target.get(field)
            if path == "content" and target.get("type") != "block":
                child = None
            if path == "content.pane" and not (
                nonblank(target.get("tab")) or nonblank(target.get("context"))
            ):
                child = None
            if path != "content" and not isinstance(child, dict):
                errors.append(f"{field_label}: target must already have {path}")
            check_patch(value, child if isinstance(child, dict) else {}, path, field_label, errors)
        elif field not in PATCH_FIELDS[parent]:
            errors.append(f"{field_label}: field {path} cannot be set")
        else:
            check_literal(value, path, field_label, errors)
            if path == "corners" and value is not None and target.get("type") == "block":
                errors.append(f"{field_label}: requires a row, column, or stack")


def check_sets(sets, values, nodes, label, errors):
    if not isinstance(sets, dict):
        errors.append(f"{label}: must be an object")
        return
    for value, patches in sets.items():
        value_label = f"{label}.{value}"
        if value not in values:
            errors.append(f"{value_label}: unknown set value {value!r}")
        if not isinstance(patches, dict):
            errors.append(f"{value_label}: must map node ids to fields")
            continue
        for node_id, patch in patches.items():
            targets = nodes.get(node_id, [])
            patch_label = f"{value_label}.{node_id}"
            if len(targets) != 1:
                errors.append(f"{patch_label}: expected one target node, found {len(targets)}")
                continue
            check_patch(patch, targets[0], "", patch_label, errors)


def check_option(option, label, errors):
    if not isinstance(option, dict):
        errors.append(f"{label}: must be an object")
        return None
    if not nonblank(option.get("label")):
        errors.append(f"{label}.label: must be a nonblank string")
    if option.get("description") is not None and not string(option["description"]):
        errors.append(f"{label}.description: must be a string")
    kind, default = option.get("kind"), option.get("default")
    if kind == "switch":
        if type(default) is not bool:
            errors.append(f"{label}.default: a switch requires a boolean default")
            return None
        return switch(default)
    if kind != "choice":
        errors.append(f"{label}.kind: must be choice or switch")
        return None
    choices = option.get("choices")
    if not isinstance(choices, list) or not 2 <= len(choices) <= 6:
        errors.append(f"{label}.choices: expected two to six choices")
        return None
    values = []
    for index, item in enumerate(choices):
        if not isinstance(item, dict) or not nonblank(item.get("value")) or not nonblank(item.get("label")):
            errors.append(f"{label}.choices[{index}]: expected a nonblank string value and label")
            continue
        values.append(item["value"])
    if len(set(values)) != len(values):
        errors.append(f"{label}.choices: choice values must be unique")
    if not string(default) or default not in values:
        errors.append(f"{label}.default: must be a declared choice value")
    return kind, tuple(values), default


def check_layout(layout, errors, strict):
    if not isinstance(layout, dict):
        errors.append(f"{LAYOUT}: must be an object")
        return {}
    if layout.get("preview") != PREVIEW:
        errors.append(f"{LAYOUT}.preview: expected {PREVIEW}")

    nodes = defaultdict(list)
    walk_nodes(layout, LAYOUT, nodes, errors, strict)
    main = nodes["main"]
    header = main[0] if len(main) == 1 else None
    for key in ("content", "pane", "header", "content", "mod"):
        header = header.get(key) if isinstance(header, dict) else None
    if header != "pane-focus-header":
        errors.append(f"{LAYOUT}: main.content.pane.header.content.mod must be pane-focus-header")

    raw = object_at(layout, "options", LAYOUT, errors)
    for key in sorted(CONTRACT.keys() - raw.keys()):
        errors.append(f"{LAYOUT}.options: missing declared option {key!r}")
    options = {}
    for key, option in raw.items():
        label = f"{LAYOUT}.options.{key}"
        if not OPTION_KEY.fullmatch(key) or key == "__proto__":
            errors.append(f"{label}: invalid option key")
        if key not in CONTRACT:
            errors.append(f"{label}: option is outside the pack contract")
        spec = check_option(option, label, errors)
        if spec is None:
            continue
        options[key] = spec
        kind, values, _ = spec
        if key in CONTRACT and spec != CONTRACT[key]:
            errors.append(f"{label}: expected kind, values and default {CONTRACT[key]!r}, got {spec!r}")
        if "set" in option:
            if key in MOD_OPTIONS:
                errors.append(f"{label}.set: mod-read options may not have patches")
            check_sets(option["set"], ("off", "on") if kind == "switch" else values, nodes, f"{label}.set", errors)
    return options


OPTIONS_BLOCK = re.compile(
    r"\bexport\s+const\s+OPTIONS\s*=\s*/\* options:begin \*/(.*?)/\* options:end \*/", re.DOTALL
)
DERIVED_NOTICE = re.compile(
    r"// Derived from Herdr Desktop v0\.1\.21 defaults/mods/[\w-]+/[\w.-]+\.js \(Apache-2\.0\)\.\n"
    r"// Modified for herdr-pane-focus: [^\n]+"
)
NEW_NOTICE = "// herdr-pane-focus (Apache-2.0)."
ASSET_LITERAL = re.compile(r"""(?P<quote>["'`])(?P<path>mods/[^"'`\r\n]*)(?P=quote)""")
OPTIONS_CALL = r"\blayoutOptions\s*\(\s*\)"
OPTION_ACCESS = re.compile(
    rf"""(?:{OPTIONS_CALL}|\b(?:opts|options))\s*(?:\.\s*([\w$]+)|\[\s*["']([^"']+)["']\s*\])"""
)
OPT_CALL = re.compile(r"""\bopt\s*\(\s*["']([^"']+)["']""")


def check_mod_options(source, label, options, errors):
    block = OPTIONS_BLOCK.search(source)
    if not block or source.count("/* options:begin */") != 1 or source.count("/* options:end */") != 1:
        errors.append(f"{label}: expected one exported, marker-delimited JSON OPTIONS object")
        return {}
    try:
        entries = parse_json(block[1])
    except (ValueError, RecursionError) as error:
        errors.append(f"{label}: invalid OPTIONS JSON: {error}")
        return {}
    if not isinstance(entries, dict):
        errors.append(f"{label}: OPTIONS must be an object")
        return {}
    for key, entry in entries.items():
        entry_label = f"{label}.OPTIONS.{key}"
        if key not in options:
            errors.append(f"{entry_label}: option is missing from the layout")
            continue
        kind, expected_values, expected_default = options[key]
        if not isinstance(entry, dict) or entry.keys() != {"values", "default"}:
            errors.append(f"{entry_label}: expected values and default")
            continue
        values, default = entry["values"], entry["default"]
        if kind == "switch":
            values_match = array_of(values, 2, lambda value: type(value) is bool) and values == [True, False]
        else:
            values_match = array_of(values, len(expected_values), string) and set(values) == set(expected_values)
        if not values_match or type(default) is not type(expected_default) or default != expected_default:
            errors.append(f"{entry_label}: values and default must match the layout declaration")
    return entries


def check_js(source, label, mod, assets, options, entries, errors):
    if source.split("\n", 1)[0] != NEW_NOTICE and not DERIVED_NOTICE.match(source):
        errors.append(f"{label}: missing Apache-2.0 source notice")
    for match in ASSET_LITERAL.finditer(source):
        path = match["path"]
        if not path.startswith(f"mods/{mod}/"):
            errors.append(f"{label}: asset {path!r} is outside this mod's folder")
        elif not (match["quote"] == "`" and "${" in path) and path not in assets:
            errors.append(f"{label}: asset {path!r} is missing from assets.json")

    # This scan covers literal opt("key") calls, direct layoutOptions() access,
    # and the conventional opts/options aliases in files calling layoutOptions().
    # Template asset paths are checked by folder; assets.json lists concrete files.
    for key in sorted(set(OPT_CALL.findall(source))):
        if key not in options:
            errors.append(f"{label}: option {key!r} is missing from the layout")
        elif key not in entries:
            errors.append(f"{label}: option {key!r} is missing from this mod's OPTIONS")
    calls = re.findall(OPTIONS_CALL, source)
    if label.endswith("/options.js"):
        if len(calls) != 1:
            errors.append(f"{label}: expected one layoutOptions() read in the option helper")
    elif calls:
        errors.append(f"{label}: read layoutOptions() through options.js")
    if calls:
        for key in sorted({dot or bracket for dot, bracket in OPTION_ACCESS.findall(source)}):
            if key not in options:
                errors.append(f"{label}: option {key!r} is missing from the layout")


def asset_inventory(mod_dir, errors):
    label = str(mod_dir / "assets.json")
    raw = read_json(mod_dir / "assets.json", errors)
    if not isinstance(raw, list):
        errors.append(f"{label}: must be an array of asset paths")
        return set()
    assets = set()
    mod = mod_dir.name
    for index, entry in enumerate(raw):
        entry_label = f"{label}[{index}]"
        if not nonblank(entry):
            errors.append(f"{entry_label}: expected a nonblank asset path")
            continue
        path = PurePosixPath(entry)
        in_icons = path.parts[:3] == ("mods", mod, "icons") and len(path.parts) > 3
        if entry != path.as_posix() or ".." in path.parts or ("\\" in entry) or not (
            in_icons or (mod == "pane-focus-tabs" and entry == PREVIEW)
        ):
            errors.append(f"{entry_label}: asset must be in this mod's icons folder or be the tabs preview")
            continue
        if entry in assets:
            errors.append(f"{entry_label}: duplicate asset {entry!r}")
        assets.add(entry)
        file = Path(entry)
        if not file.is_file() or mod_dir.resolve() not in file.resolve().parents:
            errors.append(f"{entry_label}: missing asset file {entry!r} inside {mod_dir}")
    return assets


def check_mods(options, errors):
    if not Path(PREVIEW).is_file():
        errors.append(f"{LAYOUT}.preview: missing file {PREVIEW}")
    for path in sorted(Path("mods").glob("pane-focus-*")):
        if path.name not in PACK_MODS:
            errors.append(f"{path}: unknown pack mod")
    for mod in PACK_MODS:
        mod_dir = Path("mods", mod)
        if not mod_dir.is_dir():
            errors.append(f"{mod_dir}: required mod folder is missing")
            continue
        for filename in ("main.js", "mod.json", "options.js", "assets.json"):
            if not (mod_dir / filename).is_file():
                errors.append(f"{mod_dir / filename}: required file is missing")
        manifest = mod_dir / "mod.json"
        if manifest.is_file():
            data = read_json(manifest, errors)
            if not isinstance(data, dict) or data.get("place") != "none":
                errors.append(f'{manifest}: expected "place": "none"')
        assets = asset_inventory(mod_dir, errors) if (mod_dir / "assets.json").is_file() else set()
        sources = {path.as_posix(): read_text(path, errors) for path in sorted(mod_dir.rglob("*.js"))}
        source = sources.get((mod_dir / "options.js").as_posix())
        entries = {}
        if source is not None:
            entries = check_mod_options(source, str(mod_dir / "options.js"), options, errors)
            if mod == "pane-focus-header" and "pane_header_mode" not in entries:
                errors.append(f"{mod_dir}/options.js: OPTIONS must include pane_header_mode")
        for label, source in sources.items():
            if source is not None:
                check_js(source, label, mod, assets, options, entries, errors)


def check_theme(path, errors):
    theme = read_json(path, errors)
    if not isinstance(theme, dict):
        errors.append(f"{path}: expected a theme object")
        return

    def color(value):
        return string(value) and HEX_COLOR.fullmatch(value) is not None

    allowed = {"background", "foreground", "selection", "cursor", "ansi", "colors"}
    for key in sorted(theme.keys() - allowed):
        errors.append(f"{path}.{key}: unknown theme field")
    for key in ("background", "foreground", "selection", "cursor"):
        if key == "cursor" and theme.get(key) is None:
            continue
        if not color(theme.get(key)):
            errors.append(f"{path}.{key}: expected a #rrggbb color")
    if not array_of(theme.get("ansi"), 16, color):
        errors.append(f"{path}.ansi: expected 16 #rrggbb colors")
    colors = theme.get("colors", {})
    if not isinstance(colors, dict) or not all(map(color, colors.values())):
        errors.append(f"{path}.colors: expected a mapping of roles to #rrggbb colors")


def read_text(path, errors):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        errors.append(f"{path}: {error}")
        return None


INLINE_LINK = re.compile(r"(!?)\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)]+))")
REFERENCE_LINK = re.compile(r"(?m)^\s{0,3}\[[^\]\n]+\]:\s*(?:<([^>\n]+)>|(\S+))")
IMAGE_SUFFIXES = {".avif", ".bmp", ".gif", ".ico", ".jpeg", ".jpg", ".png", ".svg", ".webp"}


def check_markdown(path, errors, strict):
    source = read_text(path, errors)
    if source is None:
        return
    links = [(bool(image), angle or bare) for image, angle, bare in INLINE_LINK.findall(source)]
    links.extend((False, angle or bare) for angle, bare in REFERENCE_LINK.findall(source))
    for image, destination in links:
        try:
            url = urlsplit(destination)
        except ValueError:
            errors.append(f"{path}: invalid link {destination!r}")
            continue
        if url.scheme or url.netloc or not url.path:
            continue
        local = Path(unquote(url.path))
        if not image and local.suffix.lower() not in IMAGE_SUFFIXES:
            continue
        target = Path(posixpath.normpath(path.parent / local))
        if not strict and target.parts[:1] == ("mods",):
            continue
        if target.is_absolute() or target.parts[:1] == ("..",) or not target.is_file():
            errors.append(f"{path}: local image {destination!r} does not resolve")


PERSONAL_PATH = re.compile(r"/(?:Users|home)/")
EMAIL = re.compile(r"[\w.!#$%&'*+/=?^`{|}~-]+@(?:[\w-]+\.)+[a-zA-Z]{2,}")


def check_personal_data(errors, strict):
    for directory, dirs, filenames in os.walk("."):
        dirs[:] = sorted(
            name for name in dirs
            if name not in {".git", "__pycache__"}
            and (strict or directory != "." or name != "mods")
        )
        for filename in sorted(filenames):
            path = Path(directory, filename)
            if filename == ".git" or path.suffix.lower() in IMAGE_SUFFIXES - {".svg"}:
                continue
            try:
                source = path.read_text(encoding="utf-8")
            except UnicodeError:
                continue  # Binary assets have no source text.
            except OSError as error:
                errors.append(f"{path}: {error}")
                continue
            for index, line in enumerate(source.splitlines(), 1):
                if PERSONAL_PATH.search(line):
                    errors.append(f"{path}:{index}: personal home path")
                if any(match[0].split("@", 1)[0].lower() != "noreply" for match in EMAIL.finditer(line)):
                    errors.append(f"{path}:{index}: personal email address")


def check_pack(strict):
    errors = []
    options = check_layout(read_json(Path(LAYOUT), errors), errors, strict)
    themes = set(Path("themes").glob("*.json"))
    for path in sorted(themes | {Path("themes", theme) for theme in THEMES}):
        check_theme(path, errors)
    for notice in NOTICES:
        if not Path(notice).is_file():
            errors.append(f"{notice}: required license notice is missing")
    for filename in ("README.md", "SCREENSHOTS.md"):
        check_markdown(Path(filename), errors, strict)
    if strict:
        check_mods(options, errors)
    check_personal_data(errors, strict)
    return errors


def self_test():
    from copy import deepcopy

    options = {}
    for key, (kind, values, default) in CONTRACT.items():
        option = {"kind": kind, "label": key, "default": default}
        if kind == "choice":
            option["choices"] = [{"value": value, "label": value} for value in values]
        options[key] = option
    header = {"content": {"mod": "pane-focus-header"}}
    layout = {
        "id": "main", "type": "block", "preview": PREVIEW, "options": options,
        "content": {"tab": "active", "pane": {"header": header}},
    }
    errors = []
    check_layout(layout, errors, strict=True)
    if errors:
        return [f"self-test valid layout: {error}" for error in errors]

    bad_type = deepcopy(layout)
    bad_type["options"]["manual_label_first"]["default"] = 1
    bad_patch = deepcopy(layout)
    bad_patch["options"]["pane_header_mode"]["set"] = {
        "bottom": {"main": {"content": {"pane": {"header": "bottom"}}}}
    }
    missing_header = deepcopy(layout)
    del missing_header["content"]["pane"]["header"]["content"]["mod"]
    unknown_set = deepcopy(layout)
    unknown_set["options"]["pane_gaps"]["set"] = {"5": {"main": {"gap": 5}}}
    cases = [
        ("bad option type", bad_type, "requires a boolean default"),
        ("bad patch shape", bad_patch, ".header: must be a nonempty object"),
        ("missing header mod", missing_header, "must be pane-focus-header"),
        ("unknown set value", unknown_set, "unknown set value"),
    ]
    failures = []
    for name, data, expected in cases:
        errors = []
        check_layout(data, errors, strict=True)
        if not any(expected in error for error in errors):
            failures.append(f"self-test did not detect {name}")

    errors = []
    source = NEW_NOTICE + '\nconst icon = "mods/pane-focus-header/icons/close.svg";\n'
    check_js(source, "mods/pane-focus-header/main.js", "pane-focus-header", set(), CONTRACT, {}, errors)
    if not any("missing from assets.json" in error for error in errors):
        failures.append("self-test did not detect missing asset entry")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--layout-only", action="store_true", help="validate without checking mod files")
    modes.add_argument("--self-test", action="store_true", help="run in-memory validation cases")
    args = parser.parse_args()
    if args.self_test:
        errors = self_test()
        success = "Self-test passed (valid layout and five negative cases)."
    else:
        errors = check_pack(strict=not args.layout_only)
        success = "Layout-only checks passed." if args.layout_only else "Strict pack checks passed."
    for error in errors:
        print(error)
    if errors:
        return 1
    print(success)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
