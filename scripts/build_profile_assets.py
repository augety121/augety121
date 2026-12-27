#!/usr/bin/env python3
"""Build the bilingual GitHub profile from local artwork and portable type outlines."""
from base64 import b64encode
from dataclasses import dataclass
from functools import lru_cache
from html import escape
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from project_marks import box, image, jump, thumbnail
from reading import shelf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "profile"
ART = OUT / "art"
INK, MUTED, BLUE, TEAL = "#132433", "#526376", "#1069B5", "#097F7C"
PALETTE = {
    INK: ("ink", "#F0F6FC"),
    MUTED: ("muted", "#B6C5D3"),
    BLUE: ("link", "#79C3FF"),
    TEAL: ("teal", "#67DCC5"),
    "#E4EAF0": ("rule", "#2E3B47"),
    "#FFFFFF": ("paper", "#0D1117"),
}
DARK = (
    "@media(prefers-color-scheme:dark){"
    + "".join("." + cls + "{fill:" + dark + "}" for cls, dark in PALETTE.values())
    + ".arrow{stroke:#A7B6C7}}"
)


def fill(color):
    style = f' class="{PALETTE[color][0]}"' if color in PALETTE else ""
    return f'fill="{color}"{style}'


def text(x, y, value, size=24, color=INK, weight=400, extra=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" {fill(color)} '
        f'font-weight="{weight}" {extra}>{escape(str(value))}</text>'
    )


def svg(body, height, title, animated=False, width=1200, *, defs="", css="", background="#FFFFFF", radius=0):
    motion = css + "\n@media (prefers-reduced-motion:reduce){*{animation:none!important}}" if animated else ""
    title = escape(title, quote=True)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{title}">
<title>{title}</title>
<defs>
{defs}
<clipPath id="frame"><rect width="{width}" height="{height}" rx="{radius}"/></clipPath>
<style>text{{font-family:"Segoe UI","PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}}{DARK}{motion}</style>
</defs>
<g clip-path="url(#frame)"><rect width="{width}" height="{height}" {fill(background)}/>{body}</g>
</svg>\n"""


@lru_cache
def outlines():
    return json.loads((ART / "lettering.json").read_text(encoding="utf-8"))


def glyph(role, char):
    return outlines()[role][char]


def label(value, x, y, size, *, color=INK, bold=False, spacing=0, align="left", max_width=None, face=None):
    """Place local glyphs on a shared baseline and retain the actual text for readers."""
    role = face or ("bold" if bold else "regular")
    offset, items = 0, []
    for char in value:
        advance, path = glyph(role, char)
        if path:
            items.append(f'<path transform="translate({offset})" d="{path}"/>')
        offset += advance + spacing
    length = (offset - spacing) * size / 1000
    if max_width is not None and length > max_width:
        raise ValueError(f"{value!r} takes {length:.1f} units in a {max_width}-unit slot")
    if align == "right":
        x -= length
    elif align == "center":
        x -= length / 2
    return (
        f'<g role="img" aria-label="{escape(value)}" {fill(color)} '
        f'transform="translate({x:g} {y}) scale({size/1000:g})">{"".join(items)}</g>'
    )


# A single background is partitioned by GitHub link boundaries. All positions
# below are in the coordinate space of the entire scene, including half-width links.
def studio(mobile=False):
    data = art_pack()
    return data["mobile" if mobile else "desktop"]


@lru_cache
def art_pack():
    return json.loads((ART / "studio.json").read_text(encoding="utf-8"))


PROJECTS = {
    "twin": (
        ("MCP State Twin", "从同一份快照出发，对比两个Agent分别改了什么。", "开发预览"),
        ("MCP State Twin", "Compare two agents starting from the same snapshot.", "Preview"),
    ),
    "hashmm": (
        ("HashMM-RAG-Agent", "检索本地资料，核对回答的出处，继续上次的任务。", "历史版本"),
        ("HashMM-RAG-Agent", "Search local files, check sources and resume tasks.", "Archive"),
    ),
    "autumn": (
        ("秋招公告聚合", "把企业校招公告整理成Excel，保留原文链接。", ""),
        ("Autumn Jobs Crawler", "Collect campus job posts and source links in Excel.", ""),
    ),
    "applykit": (
        ("ApplyKit", "在Windows上裁图、转换PDF，按上传限制压缩文件。", ""),
        ("ApplyKit", "Crop photos, convert PDFs and shrink files on Windows.", ""),
    ),
    "resume": (
        ("简历填写助手", "核对本地简历，按需填写网申表单，提交由你决定。", ""),
        ("Resume Fill Assistant", "Review saved details and fill forms without submitting.", ""),
    ),
}

SHORT = {
    "hashmm": ("HashMM", "HashMM"),
    "autumn": ("秋招公告", "Job Posts"),
    "applykit": ("ApplyKit", "ApplyKit"),
    "resume": ("简历填写", "Resume Fill"),
}
BIO = ("我做AI Agent，也写求职小工具。", "I build AI agents and job search tools.")
STUDIO_CSS = """.night{display:none}.letter{color:#162D40}
@media(prefers-color-scheme:dark){.day{display:none}.night{display:inline}.letter{color:#fff}}"""


@dataclass(frozen=True)
class Part:
    key: str
    mobile: bool
    title: str
    body: str
    motion: str = ""


def intro(lang, mobile=False):
    return tile(_intro(lang, mobile))


def hero(lang, animated, mobile=False):
    return tile(_hero(lang, animated, mobile))


def project(lang, animated, mobile=False):
    return tile(_project(lang, animated, mobile))


def project_card(key, lang, animated, mobile=False):
    return tile(_project_card(key, lang, animated, mobile))


def footer(lang, animated, mobile=False):
    return tile(_footer(lang, animated, mobile))


def scene(lang, animated, mobile=False):
    """Share a single resource between the project links and both disclosures."""
    layout = studio(mobile)
    w, h = layout["width"], layout["height"]
    parts = [_intro(lang, mobile), _hero(lang, animated, mobile)]
    parts.extend(_project_card(key, lang, animated, mobile) for key in PROJECTS)
    parts.append(_footer(lang, animated, mobile))
    views, pieces, effects = [], [], []
    for item in parts:
        zone = layout["parts"][item.key]
        bounds = " ".join(str(zone[n]) for n in ("x", "y", "w", "h"))
        views.append(f'<view id="{item.key}" viewBox="{bounds}" preserveAspectRatio="none"/>')
        # The four detail clips and animation selectors share one SVG namespace.
        part = item.body.replace('id="crop"', f'id="crop-{item.key}"').replace('url(#crop)', f'url(#crop-{item.key})')
        pieces.append(f'<g id="content-{item.key}">{part}</g>')
        if item.motion:
            css = item.motion.replace(".detail{", f"#content-{item.key} .detail{{")
            if item.key == "footer":
                css = css.replace("hint", "footerHint")
            effects.append(css)
    title = escape("augety121 · " + BIO[lang == "en"])
    style = STUDIO_CSS
    if animated:
        style += "\n".join(dict.fromkeys("\n".join(effects).splitlines()))
        style += "\n@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
    backdrop = ""
    for theme, name, gradient in (("day", "design", "sky"), ("night", "motion", "tint")):
        data = b64encode((ART / f"{name}.jpg").read_bytes()).decode("ascii")
        layer = image(data, 0, 0, w, h, "xMidYMid slice")
        backdrop += f'<g class="{theme}">{layer}' + box(0, 0, w, h, 0, f"url(#{gradient})") + "</g>"
    # Do not set absolute width or height. Each view supplies its intrinsic ratio.
    artwork = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">
<title>{title}</title>
{"".join(views)}
<defs>{scene_defs(w, h, mobile)}<style>{style}</style></defs>
<g clip-path="url(#scene)">{backdrop}{"".join(pieces)}</g>
</svg>
"""
    return add_views(artwork, shelf(lang, mobile))


def add_views(document, panels):
    """Expose generated panels by fragment without changing the default view."""
    _, _, width, bottom = map(int, ET.fromstring(document).get("viewBox").split())
    opening, _, body = document.partition(">")
    opening = opening.replace(f' width="{width}" height="{bottom}"', "")
    layers = [opening + ">" + body.rsplit("</svg>", 1)[0]]
    for name, panel in panels.items():
        _, _, w, h = map(int, ET.fromstring(panel).get("viewBox").split())
        y = bottom + 4
        layers.append(f'<view id="{name}" viewBox="0 {y} {w} {h}" preserveAspectRatio="none"/>')
        # Nested SVGs share clip IDs with their parent document.
        panel = panel.replace('id="frame"', f'id="frame-{name}"').replace("url(#frame)", f"url(#frame-{name})")
        layers.append(panel.replace("<svg ", f'<svg id="content-{name}" y="{y}" ', 1))
        bottom = y + h
    return "".join(layers) + "</svg>\n"


def scene_defs(w, h, mobile):
    radius = 48 if mobile else 34
    return f"""<clipPath id="scene"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>
<linearGradient id="tint" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="0" y2="{h}">
<stop stop-color="#003E68" stop-opacity=".36"/><stop offset=".28" stop-color="#043756" stop-opacity=".43"/>
<stop offset=".54" stop-color="#527DA0" stop-opacity="0"/>
</linearGradient>
<linearGradient id="sky" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="0" y2="{h}">
<stop stop-color="#BFDEFF" stop-opacity=".22"/><stop offset=".28" stop-color="#C9EDFF" stop-opacity="0"/>
</linearGradient>
<filter id="soft" x="-40%" y="-75%" width="180%" height="250%" color-interpolation-filters="sRGB">
<feGaussianBlur stdDeviation="14"/></filter>"""


def tile(item):
    key, mobile = item.key, item.mobile
    title, body, motion = item.title, item.body, item.motion
    layout = studio(mobile)
    w, h = layout["width"], layout["height"]
    part = layout["parts"][key]
    x, y, width, height = (part[k] for k in ("x", "y", "w", "h"))
    title = escape(title, quote=True)
    css = STUDIO_CSS
    if motion:
        css += motion + "\n@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
    # The frame follows only the four outside corners. Intersecting it with
    # the SVG viewport leaves all edges between adjacent links perfectly flat.
    defs = scene_defs(w, h, mobile)
    art = ""
    for theme, name, gradient in (("day", "design", "sky"), ("night", "motion", "tint")):
        layer = image(part[name], x, y, width, height)
        art += f'<g class="{theme}">{layer}' + box(x, y, width, height, 0, f"url(#{gradient})") + "</g>"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="{x} {y} {width} {height}" preserveAspectRatio="none" role="img" aria-label="{title}">
<title>{title}</title>
<defs>{defs}<style>{css}</style></defs>
<g clip-path="url(#scene)">{art}{body}</g>
</svg>
"""


def _intro(lang, mobile=False):
    title = "中文" if lang == "en" else "English"
    x = studio(mobile)["width"] - (77 if mobile else 68)
    y = 74 if mobile else 56
    content = label(title, x, y, 31 if mobile else 22, color="currentColor", face="medium", align="right")
    content += jump(x + 9, y - (25 if mobile else 18), 30 if mobile else 22, stroke=1.95)
    return Part("intro", mobile, title, f'<g class="letter">{content}</g>')


def _hero(lang, animated, mobile=False):
    bio = BIO[lang == "en"]
    x, y = (360, 263) if mobile else (600, 150)
    body = '<g class="letter">'
    body += label("augety121", x, y, 108 if mobile else 98, face="display", color="currentColor", align="center", spacing=-14)
    body += label(bio, x, y + (76 if mobile else 66), 32 if mobile else 26,
                  color="currentColor", align="center", max_width=632 if mobile else 808)
    body += '</g>'
    # Keep the rays in the side margins, clear of the letterforms.
    if animated:
        body += f'<g transform="translate({70 if mobile else 175} {y-23})"><g class="gleam" opacity="0">'
        body += '<path d="M-60 13 Q-7 0 12 -3" stroke="#FFFFEB" fill="none" stroke-width="1.2"/>'
        body += '<circle cx="12" cy="-3" r="2" fill="#fff"/></g></g>'
    motion = """.gleam{animation:pass 12s cubic-bezier(.24,.72,.38,1) infinite}
@keyframes pass{0%,32%,100%{opacity:0;transform:translate(-120px,25px)}
7%{opacity:.8}26%{opacity:0;transform:translate(47px,-10px)}}"""
    return Part("hero", mobile, "augety121 · " + bio, body, motion if animated else "")


def hero_mobile(lang, animated):
    return hero(lang, animated, True)


def _project(lang, animated, mobile=False):
    en = lang == "en"
    name, description, status = PROJECTS["twin"][en]
    x, y, width, height, radius = (44, 417, 632, 225, 44) if mobile else (196, 270, 808, 153, 36)
    body = box(x, y + 9, width, height, radius, "#162F40", 'opacity=".15" filter="url(#soft)"')
    body += box(x, y, width, height, radius, "#FFFEFD")
    body += label(name, x + 36, y + (77 if mobile else 65), 44 if mobile else 39,
                  color="#15191E", face="medium", spacing=-26)
    if mobile:
        lines = (("Run agents from one snapshot.", "Compare what they change.") if en
                 else ("让两个Agent从同一起点出发，", "比较它们分别改了什么。"))
    else:
        lines = (description,)
    for i, line in enumerate(lines):
        body += label(line, x + 36, y + (144 + i * 46 if mobile else 116), 32 if mobile else 25,
                      color="#45494D", spacing=-5, max_width=width - (70 if mobile else 148))
    cx, cy = x + width - 73, y + (65 if mobile else height // 2)
    body += f'<circle cx="{cx}" cy="{cy}" r="34" fill="#191C1D"/>'
    body += '<g class="open">' + jump(cx - 17, cy - 17, 34, "white", 1.6) + '</g>'
    motion = """.open{animation:hint 12s ease-in-out infinite}
@keyframes hint{0%,22%,40%,100%{transform:none}29%{transform:translate(4px,-4px)}}"""
    return Part("twin", mobile, " · ".join((name, status, description)), body, motion if animated else "")


def project_mobile(lang, animated):
    return project(lang, animated, True)


def _project_card(key, lang, animated, mobile=False):
    if key == "twin":
        return _project(lang, animated, mobile)
    en = lang == "en"
    name, description, status = PROJECTS[key][en]
    part = studio(mobile)["parts"][key]
    x = part["x"] + ((9 if mobile else 8) if part["x"] else (44 if mobile else 196))
    row = int(key in ("applykit", "resume"))
    y = 674 + 125 * row if mobile else 449 + 99 * row
    width, height = (307, 107) if mobile else (396, 83)
    body = box(x + 2, y + 7, width - 4, height, height / 2, "#0F2D44", 'opacity=".15" filter="url(#soft)"')
    body += box(x, y, width, height, height / 2, "white")
    title = SHORT[key][en] if mobile else name
    body += label(title, x + (26 if mobile else 32), y + height // 2 + (12 if mobile else 9),
                  32 if mobile else 25, color="#15191E", spacing=-12, max_width=width - (116 if mobile else 110))
    cx, cy = x + width - (48 if mobile else 39), y + height / 2
    body += thumbnail(art_pack()["details"][key], cx, cy, mobile, height)
    delay = 4 + list(SHORT).index(key) * .7
    motion = f""".detail{{animation:breathe 12s ease-in-out {delay:g}s infinite}}
@keyframes breathe{{0%,30%,100%{{transform:none}}13%{{transform:scale(1.13)}}}}"""
    return Part(key, mobile, " · ".join(v for v in (name, status, description) if v), body, motion if animated else "")


def _footer(lang, animated, mobile=False):
    title = "全部仓库" if lang == "zh" else ("All repos" if mobile else "All repositories")
    width, height = (223 if lang == "en" else 211, 72) if mobile else (241 if lang == "en" else 169, 56)
    layout = studio(mobile)
    x = layout["width"] - (35 if mobile else 36) - width
    y = layout["height"] - (43 if mobile else 32) - height
    body = box(x, y, width, height, height / 2, "white", 'opacity=".86"')
    size = 30 if mobile else 23
    body += label(title, x + (26 if mobile else 23), y + height / 2 + (11 if mobile else 8),
                  size, color="#15191E", face="medium", max_width=width - (86 if mobile else 68))
    body += '<g class="jump">' + jump(x + width - size - 20, y + (height - size) / 2, size, "#15191E") + '</g>'
    motion = """.jump{animation:hint 12s ease-in-out 8s infinite}
@keyframes hint{0%,23%,100%{transform:none}11%{transform:translate(3px,-3px)}}"""
    return Part("footer", mobile, title, body, motion if animated else "")


def footer_mobile(lang, animated):
    return footer(lang, animated, True)


TRACE = """
.pulse{animation:run 8s linear infinite;stroke-dasharray:24 1200}
@keyframes run{to{stroke-dashoffset:-1224}}"""


def focus(lang, animated, mobile=False):
    """The two isolated runs from the public issue-tracker quickstart."""
    zh = lang == "zh"
    w, h = (720, 432) if mobile else (1200, 238)
    title = "同一快照的两次运行" if zh else "Two runs from one snapshot"
    body = text(36, 62 if mobile else 103, "起点" if zh else "Snapshot", 34 if mobile else 31, INK, 700)
    body += text(203 if mobile else 36, 62 if mobile else 151, "#1 open", 33 if mobile else 30, BLUE, 600)
    for n, (tool, summary, color) in enumerate(
        (("create_issue", "#1 open  +  #2 open", TEAL), ("close_issue", "#1 closed", "#AB4922"))
    ):
        y = 169 + n * 154 if mobile else 70 + n * 98
        path = f"M62 97V{y}H124" if mobile else f"M250 119H285Q311 119 311 {y}H358"
        body += (
            f'<path d="{path}" stroke="#94B5C8" stroke-width="5" fill="none"/>'
            f'<path class="pulse" d="{path}" stroke="{color}" stroke-width="5" fill="none"/>'
            f'<circle cx="{124 if mobile else 358}" cy="{y}" r="10" fill="{color}"/>'
        )
        body += text(
            155 if mobile else 394,
            y + 10,
            ("A" if n == 0 else "B") + "  /  " + tool,
            36 if mobile else 31,
            INK,
            650,
        )
        body += text(
            155 if mobile else 786, y + (64 if mobile else 10), summary, 34 if mobile else 31, color, 600
        )
    return svg(body, h, title, animated, w, css=TRACE)


def focus_mobile(lang, animated):
    return focus(lang, animated, True)


def craft(lang, animated, mobile=False):
    """The working loop, drawn as a line diagram with four stations."""
    zh = lang == "zh"
    title = "开发方式" if zh else "How I work"
    steps = (
        [
            ("复现问题", "保留出错的输入"),
            ("小步实现", "一次只改一处"),
            ("对照结果", "用同一份输入重跑"),
            ("补上测试", "留下这个失败案例"),
        ]
        if zh
        else [
            ("Reproduce", "Keep the failing input"),
            ("Build", "Change one thing"),
            ("Compare", "Replay the same input"),
            ("Test", "Save a regression case"),
        ]
    )
    w, h = (720, 522) if mobile else (1200, 246)
    path = (
        "M70 64V442H27V64H70"
        if mobile
        else "M165 106H1144Q1170 106 1170 132V186Q1170 212 1144 212H56Q30 212 30 186V132Q30 106 56 106Z"
    )
    body = (
        f'<path d="{path}" stroke="#BBD8E1" stroke-width="6" fill="none" stroke-linejoin="round"/>'
        f'<path class="pulse" d="{path}" stroke="#178578" stroke-width="6" fill="none"/>'
    )
    for i, (label, note) in enumerate(steps):
        x, y = (70, 64 + i * 126) if mobile else (165 + i * 290, 106)
        color = BLUE if i < 2 else TEAL
        body += (
            f'<circle class="craft-step" cx="{x}" cy="{y}" r="17" fill="#FFF" stroke="{color}" stroke-width="7"/>'
            f'<circle cx="{x}" cy="{y}" r="6" fill="{color}"/>'
        )
        if mobile:
            body += text(127, y - 1, label, 38, INK, 700) + text(127, y + 45, note, 32, MUTED)
            arrow = f"M61 {y+52}l9 11 9-11" if i < 3 else "M18 260l9-11 9 11"
        else:
            body += text(x, 62, label, 34, INK, 700, 'text-anchor="middle"')
            body += text(x, 172, note, 25 if zh else 23, MUTED, 400, 'text-anchor="middle"')
            arrow = f"M{x+138} 97l11 9-11 9" if i < 3 else "M608 203l-11 9 11 9"
        body += (
            f'<path class="craft-arrow" d="{arrow}" stroke="{color}" stroke-width="5" '
            'stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
        )
    return svg(body, h, title, animated, w, css=TRACE, background="#FFFFFF")


def craft_mobile(lang, animated):
    return craft(lang, animated, True)


def toolbox(lang, animated, mobile=False):
    zh = lang == "zh"
    w, h = (720, 352) if mobile else (1200, 180)
    title = "技术栈" if zh else "Toolbox"
    body = ""
    groups = [
        ("编程语言" if zh else "Languages", ["Python", "TypeScript", "Go", "Kotlin"], BLUE),
        ("工程工具" if zh else "Tools", ["Docker", "PostgreSQL", "Redis", "Git", "GitHub Actions"], TEAL),
    ]
    for i, (name, values, color) in enumerate(groups):
        y = 53 + i * 143 if mobile else 62 + i * 82
        body += text(38, y, name, 33 if mobile else 27, color, 700)
        x = 38 if mobile else 264
        if mobile:
            y += 57
        for j, value in enumerate(values):
            if mobile and i == 1 and j == 3:
                y += 54
                x = 38
            if x != (38 if mobile else 264):
                body += f'<circle cx="{x-25}" cy="{y-9}" r="4" fill="{color}"/>'
            body += text(x, y, value, 32 if mobile else 26, INK, 600)
            x += {
                "Python": 107,
                "TypeScript": 160,
                "Go": 49,
                "Kotlin": 100,
                "Docker": 106,
                "PostgreSQL": 176,
                "Redis": 80,
                "Git": 44,
                "GitHub Actions": 230,
            }[value] + 50
    y = 141 if mobile else 90
    body += (
        f'<path d="M38 {y}H{w-38}" stroke="#CBDDE5" stroke-width="2"/>'
        f'<path class="pulse" d="M38 {y}H{w-38}" stroke="{TEAL}" stroke-width="3"/>'
    )
    return svg(body, h, title, animated, w, css=TRACE)


def toolbox_mobile(lang, animated):
    return toolbox(lang, animated, True)


def assets():
    renderers = {"hero-scene": scene, "hero": hero, "focus": focus, "craft": craft, "toolbox": toolbox, "footer": footer}
    for lang in ("zh", "en"):
        for mobile in (False, True):
            variant = "-mobile" if mobile else ""
            yield f"intro{variant}-{lang}.svg", intro(lang, mobile)
            for animated in (False, True):
                suffix = f'{variant}-{lang}{"" if animated else "-static"}.svg'
                for name, renderer in renderers.items():
                    yield name + suffix, renderer(lang, animated, mobile)
                for key in PROJECTS:
                    base = "project" if key == "twin" else "project-" + key
                    yield base + suffix, project_card(key, lang, animated, mobile)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    generated = dict(assets())
    for name, content in generated.items():
        (OUT / name).write_text(content, encoding="utf-8", newline="\n")
    print(f"Generated {len(generated)} bilingual desktop/mobile profile assets.")


if __name__ == "__main__":
    main()
