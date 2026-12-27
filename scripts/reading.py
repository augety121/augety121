"""Small illustrated dividers and book covers for the two README disclosures."""

from functools import lru_cache
from html import escape
import json
from pathlib import Path

from project_marks import box, image, jump


@lru_cache
def reading_art():
    path = Path(__file__).resolve().parents[1] / "assets/profile/art/reading.json"
    return json.loads(path.read_text(encoding="utf-8"))


def panel(width, height, title, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        f"<title>{escape(title)}</title>{body}</svg>\n"
    )


def cover(key, mobile):
    """A real photograph on a compact bound volume, with the gutter inside the image."""
    photo = reading_art()["books"][key]
    body = f"""<defs>
<clipPath id="book-{key}"><rect x="4" y="7" width="81" height="96" rx="6"/></clipPath>
<linearGradient id="spine-{key}" x1="0" x2="1">
<stop stop-opacity=".24"/><stop offset=".06" stop-color="white" stop-opacity=".28"/>
<stop offset=".12" stop-opacity=".12"/><stop offset=".15" stop-opacity=".38"/>
<stop offset=".17" stop-color="white" stop-opacity=".34"/>
<stop offset=".21" stop-color="white" stop-opacity="0"/>
<stop offset=".97" stop-color="white" stop-opacity="0"/>
<stop offset="1" stop-opacity=".15"/></linearGradient></defs>
<rect x="5" y="10" width="82" height="99" rx="8" fill="#101A2A" opacity=".12"/>
<rect x="4" y="8" width="81" height="98" rx="7" fill="#254459"/>
<rect x="9" y="16" width="74" height="88" rx="4" fill="#F9F5ED"/>
<g clip-path="url(#book-{key})">{image(photo,4,5,81,97,'xMidYMid slice')}
<rect x="4" y="6" width="81" height="94" fill="url(#spine-{key})"/>
<path d="M7 100H82" stroke="white" opacity=".55"/></g>"""
    return panel(87 if mobile else 103, 114, key, body)


def divider(key, lang, mobile):
    zh = lang == "zh"
    label, day, night = {
        "library": ("项目文档与下载" if zh else "Docs & downloads", "hills", "arcade"),
        "notebook": ("开发笔记与技术栈" if zh else "Notes & tools", "walk", "water"),
    }[key]
    artwork = reading_art()["panoramas"]
    w, h = (672, 152) if mobile else (1160, 139)
    title_width = (315 if key == "library" else 354) if mobile else (246 if key == "library" else 280)
    if not zh:
        title_width = (392 if key == "library" else 289) if mobile else (308 if key == "library" else 235)
    x = (title_width + 35) if mobile else 502
    y = 21 if mobile else 9
    rh = h - 2 * y
    radius = rh / 2
    body = f'<clipPath id="window-{key}">' + box(x, y, w - x, rh, radius, "white") + "</clipPath>"
    if not mobile:
        body += f'<path d="M{title_width+40} {h/2} H{x-30}" stroke="#8995a3" stroke-opacity=".36" stroke-width="1.7"/>'
    body += f'<g clip-path="url(#window-{key})">'
    for theme, ref in (("day", day), ("night", night)):
        fit = "xMidYMax slice" if ref == "hills" else "xMidYMid slice"
        body += f'<g class="{theme}">' + image(artwork[ref], x, y, w - x, rh, fit) + "</g>"
    body += "</g>"
    size = 43 if mobile else 34
    body += f'<text x="9" y="{h/2+size*.34:g}" class="letter" fill="currentColor" font-family="Segoe UI,Microsoft YaHei,sans-serif" font-size="{size}" font-weight="650">{escape(label)}</text>'
    return panel(w, h, label, body)


def action(key, lang, mobile):
    labels = {
        "twin": ("快速开始", "入门", "Quick start", "Start"),
        "hashmm": ("核心能力", "功能", "Features", "About"),
        "autumn": ("使用说明", "说明", "User guide", "Guide"),
        "applykit": ("下载Windows版", "下载", "Get for Windows", "Get"),
        "resume": ("填写指南", "指南", "Filling guide", "Guide"),
    }
    label = labels[key][(lang == "en") * 2 + mobile]
    width = 116 if mobile else 348
    w = width - 6
    size = (31 if lang == "zh" else 27) if mobile else 30
    body = """<style>.control{fill:#EDF2F6}.control-label{color:#172634}
@media(prefers-color-scheme:dark){.control{fill:#222E3B}.control-label{color:#ECF6FF}}</style>"""
    body += f'<rect class="control" x="3" y="14" width="{w}" height="76" rx="38"/>'
    tx = width / 2 if mobile else width / 2 - 16
    body += f'<g class="control-label"><text x="{tx}" y="62" fill="currentColor" font-weight="600" font-size="{size}" text-anchor="middle">{escape(label)}</text>'
    if not mobile:
        body += jump(width - 52, 39, 25, stroke=2)
    body += "</g>"
    return panel(width, 104, label, body)


def experiment(lang, mobile):
    """The quick start forks a single open issue before modifying either copy."""
    zh = lang == "zh"
    width, height = (720, 278) if mobile else (1200, 214)
    half = width // 2
    body = f"""<style>
.case-a{{stop-color:#E2F2FF}} .case-b{{stop-color:#FFEEE3}}
.resultA{{fill:#135C95}} .resultB{{fill:#984420}}
.caption{{fill:#48576A}} .call{{fill:#132A3D}}
@media(prefers-color-scheme:dark){{
.case-a{{stop-color:#102B43}} .case-b{{stop-color:#38251F}}
.resultA{{fill:#94D1FF}} .resultB{{fill:#FFBC95}}
.caption{{fill:#C1CCDA}} .call{{fill:#F0F6FC}}
}}</style>
<defs><linearGradient id="run-outcomes">
<stop class="case-a"/><stop offset="1" class="case-b"/>
</linearGradient></defs>
<rect width="{width}" height="{height}" rx="28" fill="url(#run-outcomes)"/>
<path d="M{half} 32 V{height-32}" stroke="#8997A3" stroke-opacity=".42" stroke-width="2"/>"""
    for i, (method, count) in enumerate((("create_issue", 2), ("close_issue", 0))):
        tone = "resultB" if i else "resultA"
        title = (("A 新建Issue", "B 关闭原Issue") if zh else ("A Create issue", "B Close issue"))[i]
        note = "条未关闭" if zh else "open"
        body += f'<g transform="translate({i * half} 0)">'
        first, second = (62, 110) if mobile else (90, 140)
        x = 29 if mobile else 54
        body += f'<text class="call" x="{x}" y="{first}" font-weight="650" font-size="34">{title}</text>'
        body += f'<text class="caption" x="{x}" y="{second}" font-size="{31 if mobile else 27}" font-family="monospace">{method}</text>'
        x, y, tx, ty = (27, 238, 122, 233) if mobile else (454, 128, 454, 173)
        anchor = "start" if mobile else "middle"
        body += f'<text class="{tone}" x="{x}" y="{y}" text-anchor="{anchor}" font-family="Georgia,serif" font-size="121" font-weight="600">{count}</text>'
        body += f'<text class="{tone}" x="{tx}" y="{ty}" text-anchor="{anchor}" font-size="{33 if mobile else 25}">{note}</text></g>'
    return panel(width, height, "Issue tracker", body)


def shelf(lang, mobile):
    panels = {k: divider(k, lang, mobile) for k in ("library", "notebook")}
    for key in ("twin", "hashmm", "autumn", "applykit", "resume"):
        panels["cover-" + key] = cover(key, mobile)
        panels["action-" + key] = action(key, lang, mobile)
    if mobile:
        # GitHub adds 20 px inside each floated image. Let the text take priority.
        panels["gutter"] = panel(2, 114, "", "")
        panels["go"] = panel(50, 104, "Open", '<g class="letter">' + jump(5, 32, 40) + "</g>")
        panels["download"] = panel(
            50, 104, "Download",
            '<path class="letter" d="M25 31V59M12 46L25 59 38 46M7 60V70H43V60" '
            'fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
        )
    panels["example"] = experiment(lang, mobile)
    return panels
