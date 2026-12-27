#!/usr/bin/env python3
"""Frame the real snk SVG without changing its contribution data or animation."""
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from build_profile_assets import OUT, MUTED, add_views, svg

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)

# Inherit the same five intensities in both snk and the static calendar.
# Keep the original cells and animation rules untouched in the nested SVG.
CALENDAR_STYLE = """<style>
@media(prefers-color-scheme:dark){
svg svg{--ce:#212A34;--c0:#212A34;--c1:#174E50;--c2:#187875;--c3:#33ABA2;--c4:#73E0C7;--cs:#87C7FF}
rect[fill="#EAF2F4"]{fill:#212A34}
rect[fill="#D4EDE7"]{fill:#174E50}
rect[fill="#ABDBCf"]{fill:#187875}
rect[fill="#75C4B3"]{fill:#33ABA2}
rect[fill="#3CA28E"]{fill:#73E0C7}
}
</style>"""


def parse_svg(source):
    if "<!DOCTYPE" in source.upper() or "<!ENTITY" in source.upper():
        raise ValueError("DTD and entity declarations are not supported")
    root = ET.fromstring(source)
    if root.tag != f"{{{NS}}}svg":
        raise ValueError("Expected an SVG root")
    for node in root.iter():
        name = node.tag.rsplit("}", 1)[-1]
        if name in {"script", "foreignObject"}:
            raise ValueError("Active HTML or scripts are not supported")
        for key, value in node.attrib.items():
            local = key.rsplit("}", 1)[-1]
            if local.lower().startswith("on") or (local in {"href", "src"} and not value.startswith("#")):
                raise ValueError("External resources or event handlers are not supported")
        if name == "style" and re.search(r"@import|url\(\s*['\"]?(?:https?:|//|data:)", node.text or "", re.I):
            raise ValueError("External CSS resources are not supported")
    viewbox = [float(v) for v in root.attrib["viewBox"].replace(",", " ").split()]
    if len(viewbox) != 4 or not all(math.isfinite(v) for v in viewbox) or min(viewbox[2:]) <= 0:
        raise ValueError("Invalid SVG dimensions")
    return root


def render(source, lang, mobile=False):
    root = parse_svg(source)
    viewbox = [float(v) for v in root.attrib["viewBox"].replace(",", " ").split()]
    width = 720 if mobile else 1200
    inner_height = round(width*viewbox[3]/viewbox[2])
    if inner_height > width:
        raise ValueError("Unexpected contribution graph aspect ratio")
    root.attrib.update(x="0", y="0", width=str(width), height=str(inner_height))
    root.attrib["aria-hidden"] = "true"
    title = "近一年贡献日历" if lang == "zh" else "Contribution calendar for the past year"
    return svg(ET.tostring(root, encoding="unicode"), inner_height, title, False, width, defs=CALENDAR_STYLE)


def render_static(calendar_source, layout_source, lang, mobile=False):
    """Reframe the real calendar, retaining every dated cell and its value."""
    calendar = parse_svg(calendar_source)
    layout = parse_svg(layout_source)
    left, top, width, height = map(float, layout.attrib["viewBox"].replace(",", " ").split())
    root = ET.Element(f"{{{NS}}}svg", {"viewBox": layout.attrib["viewBox"]})
    grid = ET.SubElement(root, f"{{{NS}}}svg", {
        "x": str(left), "y": str(top+height*.16), "width": str(width),
        "height": str(height*.72), "viewBox": "44 56 1113 126",
        "preserveAspectRatio": "xMidYMid meet",
    })
    for cell in calendar.iter(f"{{{NS}}}rect"):
        title = cell.find(f"{{{NS}}}title")
        if title is not None and re.fullmatch(r"\d{4}-\d{2}-\d{2}: \d+", title.text or ""):
            grid.append(cell)
    if not len(grid):
        label = ET.SubElement(root, f"{{{NS}}}text", {
            "x": str(left+width/2), "y": str(top+height/2),
            "text-anchor": "middle", "font-size": "24", "fill": MUTED,
        })
        label.text = "等待首次更新" if lang == "zh" else "Awaiting first update"
    return render(ET.tostring(root, encoding="unicode"), lang, mobile)


def main():
    source = (OUT / "contribution-snake.svg").read_text(encoding="utf-8")
    calendar = (OUT / "contributions-static.svg").read_text(encoding="utf-8")
    # Render every variant before writing, so invalid input never replaces good assets.
    rendered = {}
    for lang in ("zh", "en"):
        for mobile in (False, True):
            name = ("mobile-" if mobile else "") + lang
            stats = (OUT / f"stats-{name}.svg").read_text(encoding="utf-8")
            for suffix, graph in (("", render(source, lang, mobile)),
                                  ("-static", render_static(calendar, source, lang, mobile))):
                rendered[f"contribution-{name}{suffix}.svg"] = add_views(graph, {"stats": stats})
    for filename, content in rendered.items():
        (OUT / filename).write_text(content, encoding="utf-8", newline="\n")
    print("Framed eight bilingual animated/static contribution variants.")


if __name__ == "__main__":
    main()
