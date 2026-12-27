#!/usr/bin/env python3
"""Build the bilingual GitHub profile from local artwork and portable type outlines."""
from base64 import b64encode
from functools import lru_cache
from html import escape
import json
from pathlib import Path

from project_marks import mark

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
def jpeg(name):
    return b64encode((ART / f"{name}.jpg").read_bytes()).decode("ascii")


def painting(name, w, h, cls=""):
    return (
        f'<image width="{w}" height="{h}" class="{cls}" '
        f'preserveAspectRatio="xMidYMid slice" xlink:href="data:image/jpeg;base64,{jpeg(name)}"/>'
    )


@lru_cache
def outlines():
    return json.loads((ART / "lettering.json").read_text(encoding="utf-8"))


def glyph(role, char):
    return outlines()[role][char]


def label(value, x, y, size, *, color=INK, bold=False, spacing=0, align="left", max_width=None):
    """Place local glyphs on a shared baseline and retain the actual text for readers."""
    role = "bold" if bold else "regular"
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


def arrow(x, y, size):
    return (
        f'<path class="arrow" transform="translate({x} {y}) scale({size/24:g})" '
        'd="M3 21L21 3M4 3H21V20" stroke="#63809A" fill="none" stroke-linecap="round" '
        'stroke-linejoin="round" stroke-width="2"/>'
    )


def rule(width, y):
    return f'<rect x="20" width="{width-40}" y="{y}" height="1.6" {fill("#E4EAF0")}/>'


def hero(lang, animated, mobile=False):
    zh = lang == "zh"
    w, h = (720, 415) if mobile else (1200, 510)
    title = "augety121 · " + ("Agent开发者" if zh else "Agent developer")
    body = painting("design", w, h)
    if animated:
        body += painting("motion", w, h, "alternate")
    css = """.alternate{opacity:0;animation:exposure 20s ease-in-out infinite}
@keyframes exposure{0%,31%,100%{opacity:0}49%,81%{opacity:1}}"""
    return svg(body, h, title, animated, w, css=css, background="#80C5F2", radius=24)


def hero_mobile(lang, animated):
    return hero(lang, animated, True)


def intro(lang, mobile=False):
    zh = lang == "zh"
    w, h = (720, 240) if mobile else (1200, 214)
    x = 20
    size = 76 if mobile else 82
    title = "augety121"
    body = label(title, x, 94 if mobile else 105, size, bold=True, spacing=-49)
    # A small pressed sun shares its colour with the brushwork in the cover.
    offset = sum(glyph("bold", c)[0] - 49 for c in title) + 49
    cx = x + offset * size / 1000 + (20 if mobile else 19)
    body += f'<circle cx="{cx:.2f}" cy="{79 if mobile else 90}" r="11" fill="#FF7747"/>'
    switch = "English" if zh else "中文"
    body += label(
        switch, w - 72, 84 if mobile else 94, 33 if mobile else 26, color=BLUE, bold=True, align="right"
    )
    body += arrow(w - 55, 58 if mobile else 72, 30 if mobile else 25)
    if mobile:
        lines = (
            ("我做AI Agent，也写一些", "让求职更轻松的小工具。")
            if zh
            else ("I build AI agents and small tools", "for job applications.")
        )
        for n, line in enumerate(lines):
            body += label(line, x, 164 + 47 * n, 35 if zh else 34, color=MUTED, max_width=w - 40)
    else:
        line = (
            "我做AI Agent，也写一些让求职更轻松的小工具。"
            if zh
            else "I build AI agents and small tools for job applications."
        )
        body += label(line, x, 171, 31, color=MUTED, max_width=w - 40)
    return svg(body, h, "augety121 · " + switch, False, w)


# Each project has a dedicated hit target, with the same spacing in both languages.
PROJECTS = {
    "twin": (
        ("MCP State Twin", "从同一份快照出发，比较Agent改了哪些数据。", "开发预览"),
        ("MCP State Twin", "Compare what agents change from the same snapshot.", "Preview"),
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
    "twin": ("对比Agent执行前后的数据", "Compare agent runs"),
    "hashmm": ("查本地资料，核对回答出处", "Search files and verify sources"),
    "autumn": ("收集校招公告，导出Excel", "Export job postings to Excel"),
    "applykit": ("裁图、转换PDF和压缩文件", "Crop, convert and compress"),
    "resume": ("按需填写，保留手动提交", "Fill forms with manual review"),
}


def project_card(key, lang, animated, mobile=False):
    en = lang == "en"
    name, description, status = PROJECTS[key][en]
    w, h = (720, 183) if mobile else (1200, 180)
    x = 155 if mobile else 194
    size = 110 if mobile else 126
    defs, graphic = mark(key, 24 if mobile else 30, 36 if mobile else 27, size)
    body = rule(w, 0)
    body += f'<g class="object">{graphic}</g>'
    body += label(
        name,
        x,
        77 if mobile else 74,
        42 if mobile else 44,
        bold=True,
        spacing=-20,
        max_width=495 if mobile else 720,
    )
    short = SHORT[key][en] if mobile else description
    body += label(
        short, x, 135 if mobile else 131, 32 if mobile else 28, color=MUTED, max_width=520 if mobile else 960
    )
    if status and not mobile:
        body += label(status, w - 106, 70, 23, color=MUTED, align="right")
    body += arrow(w - 66, 74 if mobile else 72, 36)
    css = """.object{animation:drift 8s ease-in-out infinite}
@keyframes drift{50%{transform:translateY(-5px)}}"""
    return svg(
        body, h, " · ".join(v for v in (name, description, status) if v), animated, w, defs=defs, css=css
    )


def project(lang, animated, mobile=False):
    return project_card("twin", lang, animated, mobile)


def project_mobile(lang, animated):
    return project(lang, animated, True)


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


def footer(lang, animated, mobile=False):
    zh = lang == "zh"
    w, h = (720, 102) if mobile else (1200, 106)
    title = "查看全部仓库" if zh else "All repositories"
    body = rule(w, 0) + label(title, w - 71, 66, 32 if mobile else 27, bold=True, color=BLUE, align="right")
    body += '<g class="jump">' + arrow(w - 54, 43, 27) + "</g>"
    css = ".jump{animation:hint 9s ease-in-out infinite}@keyframes hint{60%,90%{transform:none}75%{transform:translate(4px,-4px)}}"
    return svg(body, h, title, animated, w, css=css)


def footer_mobile(lang, animated):
    return footer(lang, animated, True)


def assets():
    renderers = {"hero": hero, "focus": focus, "craft": craft, "toolbox": toolbox, "footer": footer}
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
