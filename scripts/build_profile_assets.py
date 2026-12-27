#!/usr/bin/env python3
"""Build bilingual responsive artwork from the checked-in JPEGs and outlined lettering."""
from base64 import b64encode
from functools import lru_cache
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "profile"
ART = OUT / "art"
INK, MUTED, BLUE, TEAL = "#102E47", "#38526A", "#075D9A", "#006973"


def text(x, y, value, size=24, color=INK, weight=400, extra=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'font-weight="{weight}" {extra}>{escape(str(value))}</text>'
    )


def svg(body, height, title, animated=False, width=1200, *, defs="", css="", background="#F0F7FC", radius=22):
    motion = css + "\n@media (prefers-reduced-motion:reduce){*{animation:none!important}}" if animated else ""
    title = escape(title, quote=True)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{title}">
<title>{title}</title>
<defs>
{defs}
<clipPath id="frame"><rect width="{width}" height="{height}" rx="{radius}"/></clipPath>
<style>text{{font-family:"Segoe UI","PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}}{motion}</style>
</defs>
<g clip-path="url(#frame)"><rect width="{width}" height="{height}" fill="{background}"/>{body}</g>
</svg>\n"""


@lru_cache
def jpeg(name):
    return b64encode((ART / f"{name}.jpg").read_bytes()).decode("ascii")


def painting(name, x, y, w, h, cls=""):
    return (
        f'<image x="{x}" y="{y}" width="{w}" height="{h}" class="{cls}" '
        f'preserveAspectRatio="xMidYMid slice" xlink:href="data:image/jpeg;base64,{jpeg(name)}"/>'
    )


@lru_cache
def lettering():
    return json.loads((ART / "lettering.json").read_text(encoding="utf-8"))


def display(label, x, baseline, size, color=INK, center=False):
    """Fixed outlines for the three short titles, independent of installed fonts."""
    face = lettering()[label]
    if center:
        x -= face["width"] * size / 2000
    return (
        f'<path aria-label="{escape(label)}" transform="translate({x:g} {baseline}) scale({size/1000:g})" '
        f'fill="{color}" d="{face["path"]}"/>'
    )


def hero(lang, animated, mobile=False):
    w, h = (720, 490) if mobile else (1200, 510)
    title = "augety121 · " + ("Agent开发者" if lang == "zh" else "Agent developer")
    body = painting("motion", 0, 0, w, h)
    if animated:
        body += painting("design", 0, 0, w, h, "alternate")
    defs = """<linearGradient id="shade" x2="0" y2="1">
<stop stop-color="#03345B" stop-opacity=".47"/>
<stop offset=".22" stop-color="#03345B" stop-opacity=".42"/>
<stop offset=".42" stop-color="#034579" stop-opacity="0"/>
</linearGradient>"""
    body += f'<rect width="{w}" height="{h}" fill="url(#shade)"/>'
    body += display("augety121", w / 2, 110 if mobile else 111, 114 if mobile else 106, "#FFFCF5", True)
    css = """
.alternate{opacity:0;animation:exposure 18s ease-in-out infinite}
@keyframes exposure{0%,25%,100%{opacity:0}46%,78%{opacity:1}}"""
    return svg(body, h, title, animated, w, defs=defs, css=css, background="#157FBC", radius=25)


def hero_mobile(lang, animated):
    return hero(lang, animated, True)


FEATURES = {
    "twin": (
        "MCP State Twin",
        ("从同一份快照出发，", "对比两次运行的结果。", "Go  ·  MCP  ·  开发预览"),
        ("Start from one snapshot.", "Compare the final states.", "Go  ·  MCP  ·  Dev preview"),
    ),
    "hashmm": (
        "HashMM-RAG-Agent",
        ("查本地资料，核对出处，", "还能继续上次的任务。", "Python  ·  RAG  ·  历史版本"),
        ("Search files, cite sources", "and resume past tasks.", "Python  ·  RAG  ·  Archive"),
    ),
}


def feature(key, lang, animated, mobile):
    title, zh, en = FEATURES[key]
    line1, line2, status = zh if lang == "zh" else en
    twin = key == "twin"
    color = BLUE if twin else "#904023"
    background = "#E9F5FC" if twin else "#FFF1E4"
    w, h = (720, 320) if mobile else (1200, 260)
    x = 33 if mobile else 44
    # Reuse two close-ups. Keep the mountain and the brushstroke clear of the text.
    left, right = (375, 533) if mobile else (600, 790)
    if twin:
        crop = (295, -139, 960, 480) if mobile else (528, -176, 1370, 584)
    else:
        crop = (259, -58, 827, 395) if mobile else (560, -89, 934, 398)
    defs = f"""<linearGradient id="veil" gradientUnits="userSpaceOnUse" x1="{left}" x2="{right}">
<stop stop-color="{background}"/><stop offset="1" stop-color="{background}" stop-opacity="0"/>
</linearGradient>"""
    body = painting("motion" if twin else "design", *crop, "art")
    body += f'<rect width="{w}" height="{h}" fill="url(#veil)"/>'
    size = (60 if twin else 48) if mobile else (76 if twin else 70)
    body += display(title, x, 78 if mobile else 92, size)
    if mobile:
        body += text(x, 146, line1, 32 if lang == "zh" else 29)
        body += text(x, 192, line2, 32 if lang == "zh" else 29)
    else:
        body += text(x, 148, line1 + ("" if lang == "zh" else " ") + line2, 27 if lang == "zh" else 25)
    body += text(x, 267 if mobile else 211, status, 28 if mobile else 24, color, 600)
    css = """
.art{animation:focus 13s ease-in-out infinite alternate;transform-origin:79% 50%}
@keyframes focus{to{transform:scale(1.045)}}"""
    return svg(body, h, title + " · " + status, animated, w, defs=defs, css=css, background=background)


def project(lang, animated, mobile=False):
    return feature("twin", lang, animated, mobile)


def project_mobile(lang, animated):
    return project(lang, animated, True)


PROJECT_CARDS = {
    "hashmm": ("HashMM-RAG-Agent", "HashMM-RAG-Agent"),
    "resume": ("简历填写助手", "Resume Fill Assistant"),
    "applykit": ("ApplyKit", "ApplyKit"),
    "autumn": ("秋招公告聚合", "Autumn Jobs Crawler"),
}


def project_card(key, lang, animated, mobile=False):
    if key == "hashmm":
        return feature(key, lang, animated, mobile)
    title = PROJECT_CARDS[key][lang == "en"]
    # Compact, wordless cover art beside selectable descriptions and links.
    glyphs = {
        "autumn": "M14 11h36v42H14z M22 7v9 M42 7v9 M14 23h36 M22 32h5 M36 32h5 M22 41h5",
        "applykit": "M17 9v38h38 M9 17h38v38 M25 37l6-7 5 6 4-5 M26 25h.2",
        "resume": "M39 45v9H11V10h28v9 M19 21h10 M19 30h6 M28 44l2-9 19-19 7 7-19 19z M44 21l7 7",
    }
    size = 720 if mobile else 1200
    fill = {"autumn": "#E2F1FD", "applykit": "#FFE8D6", "resume": "#E4F5F5"}[key]
    color = {"autumn": "#116498", "applykit": "#AD4827", "resume": "#116874"}[key]
    body = (
        f'<g transform="scale({size/64})"><path class="icon" fill="none" stroke="{color}" stroke-width="3.8" '
        f'stroke-linecap="round" stroke-linejoin="round" d="{glyphs[key]}"/></g>'
    )
    css = ".icon{animation:ink 8s ease-in-out infinite}@keyframes ink{50%{stroke:#092844}}"
    return svg(body, size, title, animated, size, background=fill, radius=size // 5, css=css)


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
    return svg(body, h, title, animated, w, css=TRACE, background="#EAF6FC")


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
    w, h = (720, 195) if mobile else (1200, 164)
    label = "欢迎交流" if lang == "zh" else "Let’s talk"
    body = painting("design", -18, -19, w + 36, h + 38, "brush")
    body += f'<rect width="{w}" height="{h}" fill="#FFFFFC" opacity=".30"/>'
    body += text(
        w / 2, h // 2 + 16, label, 50 if mobile else 46, INK, 650, 'text-anchor="middle" letter-spacing="2"'
    )
    css = ".brush{animation:pan 12s ease-in-out infinite alternate}@keyframes pan{to{transform:translate(15px,-5px)}}"
    return svg(body, h, label, animated, w, css=css, background="#FFDED0")


def footer_mobile(lang, animated):
    return footer(lang, animated, True)


def assets():
    renderers = {
        "hero": hero,
        "project": project,
        "focus": focus,
        "toolbox": toolbox,
        "craft": craft,
        "footer": footer,
    }
    for lang in ("zh", "en"):
        for mobile in (False, True):
            for animated in (False, True):
                suffix = f'{"-mobile" if mobile else ""}-{lang}{"" if animated else "-static"}.svg'
                for name, renderer in renderers.items():
                    yield name + suffix, renderer(lang, animated, mobile)
                for key in PROJECT_CARDS:
                    yield "project-" + key + suffix, project_card(key, lang, animated, mobile)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    count = 0
    for name, content in assets():
        (OUT / name).write_text(content, encoding="utf-8", newline="\n")
        count += 1
    print(f"Generated {count} bilingual desktop/mobile profile assets.")


if __name__ == "__main__":
    main()
