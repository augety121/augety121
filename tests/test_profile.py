from base64 import b64decode
import re
from html.parser import HTMLParser
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_profile_assets as visuals
import update_profile_data as data
import frame_contribution_snake as snake_frame


class LayoutParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.details_depth = 0
        self.project_anchors = []
        self.invalid_details = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "details":
            self.details_depth += 1
            self.invalid_details |= "open" in attrs or self.details_depth > 1
        if tag == "a" and attrs.get("id", "").startswith("project-"):
            self.project_anchors.append((attrs["id"], self.details_depth))

    def handle_endtag(self, tag):
        if tag == "details":
            self.details_depth -= 1
            self.invalid_details |= self.details_depth < 0


class ProfileTests(unittest.TestCase):
    def test_progressive_layout_keeps_projects_visible(self):
        for filename in ("README.md", "README.en.md"):
            source = (ROOT / filename).read_text(encoding="utf-8")
            parser = LayoutParser()
            parser.feed(source)
            self.assertFalse(parser.invalid_details)
            self.assertEqual(parser.details_depth, 0)
            self.assertEqual(len(parser.project_anchors), 5)
            self.assertTrue(all(depth == 0 for _, depth in parser.project_anchors))
            before_projects = source.split('<a id="work">')[0]
            self.assertEqual(before_projects.count("<picture>"), 2)
            self.assertEqual(source.count("<details>"), 2)
            self.assertLess(source.index('id="project-resume"'), source.index('id="activity"'))
            self.assertLess(source.index('id="activity"'), source.index("<details>"))
            visible = source.split("<details>", 1)[0]
            self.assertEqual(visible.count("<picture>"), 10)
            self.assertNotIn('align="left"', visible)
            self.assertNotIn('href="#', visible)

    def test_anchors_and_language_actions(self):
        # All project links go directly to their repository. Keep the old fragment IDs too.
        for filename in ("README.md", "README.en.md"):
            source = (ROOT / filename).read_text(encoding="utf-8")
            for key in visuals.PROJECTS:
                after = source.split(f'<a id="project-{key}"></a>', 1)[1]
                self.assertRegex(after, r'^<a href="https://github.com/augety121/[^"]+"(?: title="[^"]+")?><picture>')
                row = after.split("</picture>", 1)[0]
                width = "100%" if key == "twin" else "50%"
                self.assertIn(f'width="{width}" align="top"', row)
                self.assertIn('alt="', row)
            start_link = "/blob/main/README.en.md#quick-start" if filename == "README.en.md" else "#快速开始"
            self.assertEqual(source.count("MCP-State-Twin" + start_link), 2)
            for anchor in ("work", "tools", "activity", "top", "about", "craft", "stack"):
                self.assertEqual(source.count(f'id="{anchor}"'), 1)

    def test_project_hierarchy_and_mobile_labels(self):
        ns = "{http://www.w3.org/2000/svg}"
        for lang in ("zh", "en"):
            for mobile in (False, True):
                details = set()
                for key, pair in visuals.PROJECTS.items():
                    root = ET.fromstring(visuals.project_card(key, lang, True, mobile))
                    name, description, _ = pair[lang == "en"]
                    self.assertIn(name, root.get("aria-label"))
                    self.assertIn(description, root.get("aria-label"))
                    labels = {e.get("aria-label"): e for e in root.iter(f"{ns}g") if e.get("aria-label")}
                    if key == "twin":
                        self.assertIn(name, labels)
                        self.assertEqual(len(labels), 3 if mobile else 2)
                        self.assertIsNotNone(root.find(f'.//{ns}g[@class="open"]'))
                    else:
                        visible = visuals.SHORT[key][lang == "en"] if mobile else name
                        self.assertIn(visible, labels)
                        size = "0.032" if mobile else "0.025"
                        self.assertIn(f"scale({size})", labels[visible].get("transform"))
                        image = root.find(f'.//{ns}g[@class="detail"]/{ns}image')
                        encoded = image.get("{http://www.w3.org/1999/xlink}href").split(",", 1)[1]
                        self.assertEqual(encoded, visuals.art_pack()["details"][key])
                        details.add(encoded)
                self.assertEqual(len(details), 4)

    def test_portable_type_and_colour_schemes(self):
        ns = "{http://www.w3.org/2000/svg}"
        for lang in ("en", "zh"):
            for mobile in (False, True):
                switch = visuals.intro(lang, mobile)
                self.assertIn("中文" if lang == "en" else "English", switch)
                root = ET.fromstring(visuals.hero(lang, True, mobile))
                self.assertIsNotNone(root.find(f'.//{ns}g[@aria-label="augety121"]'))
                self.assertIn(visuals.BIO[lang == "en"], root.get("aria-label"))
                self.assertEqual(root.get("width"), "720" if mobile else "1200")
                with self.assertRaisesRegex(ValueError, "slot"):
                    visuals.label("augety121", 0, 0, 80, face="display", max_width=14)

    def test_each_scene_link_has_both_local_themes(self):
        ns = "{http://www.w3.org/2000/svg}"
        for mobile in (False, True):
            for lang in ("en", "zh"):
                for animated in (False, True):
                    for key, part in visuals.studio(mobile)["parts"].items():
                        if key == "intro":
                            source = visuals.intro(lang, mobile)
                        elif key in visuals.PROJECTS:
                            source = visuals.project_card(key, lang, animated, mobile)
                        else:
                            source = getattr(visuals, key)(lang, animated, mobile)
                        self.assertIn("prefers-color-scheme:dark", source)
                        self.assertIn(".day{display:none}.night{display:inline}", source)
                        root = ET.fromstring(source)
                        self.assertEqual(root.get("preserveAspectRatio"), "none")
                        self.assertEqual(root.get("viewBox"), " ".join(str(part[k]) for k in ("x", "y", "w", "h")))
                        self.assertFalse(root.findall(f".//{ns}text"))
                        for theme, art in (("day", "design"), ("night", "motion")):
                            image = root.find(f'.//{ns}g[@class="{theme}"]/{ns}image')
                            uri = image.get("{http://www.w3.org/1999/xlink}href")
                            mime, encoded = uri.split(",", 1)
                            self.assertEqual(mime, "data:image/jpeg;base64")
                            self.assertTrue(b64decode(encoded, validate=True).startswith(b"\xff\xd8"))
                            self.assertEqual(encoded, part[art])
                        self.assertNotEqual(part["design"], part["motion"])

    def test_scene_coverage_and_touch_targets(self):
        for mobile in (False, True):
            layout = visuals.studio(mobile)
            top = 0
            for row in (("intro",), ("hero",), ("twin",), ("hashmm", "autumn"),
                        ("applykit", "resume"), ("footer",)):
                left = 0
                heights = set()
                for key in row:
                    part = layout["parts"][key]
                    self.assertEqual((part["x"], part["y"]), (left, top))
                    if mobile and key in visuals.PROJECTS:
                        self.assertGreaterEqual(part["h"] * 270 / layout["width"], 44)
                    heights.add(part["h"])
                    left += part["w"]
                self.assertEqual(left, layout["width"])
                self.assertEqual(len(heights), 1)
                top += heights.pop()
            self.assertEqual(top, layout["height"])

    def test_both_project_links_fit_on_one_line(self):
        for filename in ("README.md", "README.en.md"):
            visible = (ROOT / filename).read_text(encoding="utf8").split("<details>", 1)[0]
            pairs = [line for line in visible.splitlines() if 'width="50%"' in line]
            self.assertEqual(len(pairs), 2)
            for row in pairs:
                self.assertEqual(row.count('width="50%" align="top"'), 2)
                self.assertEqual(row.count('<a href="https://github.com/augety121/'), 2)
                self.assertNotRegex(row, r">\s+<")
                self.assertEqual(len(re.findall(r'alt="[^"]{1,12}"', row)), 2)
                self.assertEqual(len(re.findall(r'title="[^"]+ · [^"]+"', row)), 2)

    def test_reproducible_assets_and_static_dimensions(self):
        assets = dict(visuals.assets())
        self.assertEqual(len(assets), 92)
        for name, body in assets.items():
            with self.subTest(name=name):
                self.assertEqual((visuals.OUT / name).read_text(encoding="utf-8"), body)
                if name.endswith("-static.svg"):
                    moving = assets[name.replace("-static.svg", ".svg")]
                    self.assertEqual(ET.fromstring(body).get("viewBox"), ET.fromstring(moving).get("viewBox"))
                    self.assertNotIn("@keyframes", body)
                    self.assertIn("prefers-reduced-motion", moving)

    def test_public_project_showcase(self):
        projects = {"twin": "MCP-State-Twin", "hashmm": "HashMM-RAG-Agent", "applykit": "ApplyKit", "autumn": "autumn-jobs-crawler", "resume": "jianlitianxie"}
        self.assertEqual(set(projects), set(visuals.PROJECTS))
        for lang, filename in (("zh", "README.md"), ("en", "README.en.md")):
            readme = (ROOT / filename).read_text(encoding="utf-8")
            self.assertIn("https://github.com/augety121/MCP-State-Twin", readme)
            for key, repo in projects.items():
                self.assertIn(f'https://github.com/augety121/{repo}', readme)
                for mobile in (False, True):
                    for animated in (False, True):
                        variant = "-mobile" if mobile else ""
                        suffix = "" if animated else "-static"
                        base = "project" if key == "twin" else "project-" + key
                        asset = f"{base}{variant}-{lang}{suffix}.svg"
                        self.assertIn(f"hero-scene{variant}-{lang}{suffix}.svg#{key}", readme)
                        rendered = visuals.project_card(key, lang, animated, mobile)
                        self.assertEqual((ROOT / "assets/profile" / asset).read_text(encoding="utf-8"), rendered)
                        root = ET.fromstring(rendered)
                        width = 720 if mobile else 1200
                        self.assertEqual(int(root.get("width")), width if key == "twin" else width // 2)
                        self.assertEqual("@keyframes" in rendered, animated)
            self.assertIn("历史版本" if lang == "zh" else "historical edition", readme)

    def test_project_navigation_and_resume_boundaries(self):
        for lang, filename in (("zh", "README.md"), ("en", "README.en.md")):
            source = (ROOT / filename).read_text(encoding="utf-8")
            for key in ("hashmm", "twin", "resume", "applykit", "autumn"):
                self.assertEqual(source.count(f'id="project-{key}"></a><a href="https://github.com/'), 1)
                self.assertEqual(source.count(f'id="project-{key}"'), 1)
            self.assertIn("不自动提交申请" if lang == "zh" else "never submits applications automatically", source)
            for mobile in (False, True):
                rendered = visuals.project_card("resume", lang, True, mobile)
                self.assertIn("简历填写助手" if lang == "zh" else "Resume Fill Assistant", rendered)

    def test_svg_safety_and_animation(self):
        for path in (ROOT / "assets/profile").glob("*.svg"):
            with self.subTest(path=path.name):
                source = path.read_text(encoding="utf-8")
                root = ET.fromstring(source)
                self.assertIn("viewBox", root.attrib)
                self.assertNotIn("<script", source)
                self.assertNotIn("<foreignObject", source)
                self.assertNotRegex(source, r'(?:href|src)=[\"\']https?://')
        for renderer in (visuals.hero, visuals.hero_mobile, visuals.project, visuals.project_mobile, visuals.footer, visuals.footer_mobile, visuals.craft, visuals.craft_mobile, visuals.focus, visuals.focus_mobile, visuals.toolbox, visuals.toolbox_mobile):
            for lang in ("zh", "en"):
                self.assertIn("@keyframes", renderer(lang, True))
                self.assertIn("prefers-reduced-motion", renderer(lang, True))
                self.assertNotIn("@keyframes", renderer(lang, False))

    def test_hero_has_no_numbered_labels(self):
        for renderer in (visuals.hero, visuals.hero_mobile):
            for lang in ("zh", "en"):
                for animated in (True, False):
                    root = ET.fromstring(renderer(lang, animated))
                    labels = [e.text for e in root.findall(".//{http://www.w3.org/2000/svg}text")]
                    self.assertFalse(any(label in {"01", "02", "03", "04"} for label in labels))

    def test_craft_has_direction_indicators(self):
        for mobile in (False, True):
            root = ET.fromstring(visuals.craft("zh", True, mobile))
            arrows = [e for e in root.iter() if e.attrib.get("class") == "craft-arrow"]
            self.assertEqual(len(arrows), 4)

    def test_contribution_frame_preserves_animation(self):
        source = (ROOT / "assets/profile/contribution-snake.svg").read_text(encoding="utf-8")
        original = ET.fromstring(source)
        ns = {"s": "http://www.w3.org/2000/svg"}
        for lang in ("zh", "en"):
            for mobile in (False, True):
                rendered = ET.fromstring(snake_frame.render(source, lang, mobile))
                nested = rendered.find(".//s:svg", ns)
                self.assertEqual(original.attrib["viewBox"], nested.attrib["viewBox"])
                self.assertEqual([ET.tostring(e) for e in original], [ET.tostring(e) for e in nested])
                self.assertEqual(rendered.attrib["width"], "720" if mobile else "1200")

    def test_calendar_colours_match_across_theme_and_motion_variants(self):
        styles = snake_frame.CALENDAR_STYLE
        self.assertIn("prefers-color-scheme:dark", styles)
        colours = re.findall(r"--c[0-4]:(#[0-9A-F]{6})", styles)
        self.assertEqual(len(set(colours)), 5)
        self.assertIn("--ce:" + colours[0], styles)
        self.assertEqual(colours, re.findall(r"\{fill:(#[0-9A-F]{6})\}", styles))
        for suffix in ("zh", "zh-static", "mobile-en", "mobile-en-static"):
            self.assertIn(styles, (visuals.OUT / f"contribution-{suffix}.svg").read_text(encoding="utf-8"))

    def test_contribution_frame_rejects_unsafe_input(self):
        prefix = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 192">'
        for content in ('<script/>', '<image href="https://example.com/a.svg"/>', '<g onload="run()"/>', '<style>@import url(https://example.com/a.css)</style>'):
            with self.assertRaises(ValueError):
                snake_frame.render(prefix+content+'</svg>', "zh")

    def test_example_and_contribution_locales(self):
        for lang, filename in (("zh", "README.md"), ("en", "README.en.md")):
            source = (ROOT / filename).read_text(encoding="utf-8")
            for asset in (f"hero-scene-{lang}.svg#example", f"hero-scene-mobile-{lang}.svg#example",
                          f"contribution-{lang}.svg", f"contribution-mobile-{lang}.svg"):
                self.assertIn(asset, source)
            self.assertIn('id="top"', source)
            self.assertIn("statetwin diff", source)
            self.assertIn("/examples/issue-tracker/state.json", source)
            self.assertIn("/examples/issue-tracker/twin.yaml", source)
            for mobile in (False, True):
                example = visuals.shelf(lang, mobile)["example"]
                for term in ("create_issue", "close_issue", ">2</text>", ">0</text>"):
                    self.assertIn(term, example)

    def test_static_contribution_keeps_real_cells_and_frame(self):
        source = (ROOT / "assets/profile/contribution-snake.svg").read_text(encoding="utf-8")
        calendar = (ROOT / "assets/profile/contributions-static.svg").read_text(encoding="utf-8")
        ns = "{http://www.w3.org/2000/svg}"
        def dates(root):
            return [el.text for el in root.iter(f"{ns}title") if re.fullmatch(r"\d{4}-\d{2}-\d{2}: \d+", el.text or "")]
        original = dates(ET.fromstring(calendar))
        self.assertTrue(original)
        for lang in ("zh", "en"):
            for mobile in (False, True):
                rendered = snake_frame.render_static(calendar, source, lang, mobile)
                static = ET.fromstring(rendered)
                animated = ET.fromstring(snake_frame.render(source, lang, mobile))
                self.assertEqual(dates(static), original)
                self.assertEqual(static.attrib["viewBox"], animated.attrib["viewBox"])
                self.assertNotIn("@keyframes", rendered)
                variant = "mobile-" if mobile else ""
                saved = (visuals.OUT / f"contribution-{variant}{lang}-static.svg").read_text(encoding="utf-8")
                self.assertEqual(dates(ET.fromstring(saved)), original)
                self.assertNotIn("@keyframes", saved)

    def test_activity_views_keep_the_correct_statistics_and_calendar(self):
        ns = "{http://www.w3.org/2000/svg}"
        snake = (visuals.OUT / "contribution-snake.svg").read_text(encoding="utf-8")
        calendar = (visuals.OUT / "contributions-static.svg").read_text(encoding="utf-8")
        for lang in ("zh", "en"):
            for mobile in (False, True):
                name = ("mobile-" if mobile else "") + lang
                stats = (visuals.OUT / f"stats-{name}.svg").read_text(encoding="utf-8")
                for suffix, graph in (("", snake_frame.render(snake, lang, mobile)),
                                      ("-static", snake_frame.render_static(calendar, snake, lang, mobile))):
                    saved = (visuals.OUT / f"contribution-{name}{suffix}.svg").read_text(encoding="utf-8")
                    self.assertEqual(saved, visuals.add_views(graph, {"stats": stats}))
                    root = ET.fromstring(saved)
                    self.assertEqual(root.get("viewBox"), ET.fromstring(graph).get("viewBox"))
                    self.assertIsNone(root.get("width"))
                    self.assertIsNone(root.get("height"))
                    ids = [el.get("id") for el in root.iter() if el.get("id")]
                    self.assertEqual(len(ids), len(set(ids)))
                    view = root.find(f'{ns}view[@id="stats"]')
                    _, top, width, height = view.get("viewBox").split()
                    self.assertGreaterEqual(int(top), int(ET.fromstring(graph).get("height")))
                    self.assertEqual(f"0 0 {width} {height}", ET.fromstring(stats).get("viewBox"))
                    self.assertEqual(root.find(f'{ns}svg[@id="content-stats"]/{ns}title').text,
                                     ET.fromstring(stats).find(f"{ns}title").text)

    def test_mobile_lower_sections_have_readable_type(self):
        ns = "{http://www.w3.org/2000/svg}"
        for lang in ("zh", "en"):
            samples = [visuals.craft_mobile(lang, True), visuals.footer_mobile(lang, True), visuals.toolbox_mobile(lang, True), data.render_stats({}, lang, True)]
            for source in samples:
                root = ET.fromstring(source)
                self.assertEqual(root.attrib["width"], "720")
                labels = [e for e in root.iter(f"{ns}g") if e.get("aria-label")]
                sizes = [float(e.get("font-size")) for e in root.iter(f"{ns}text")]
                sizes += [float(re.search(r"scale\(([0-9.]+)\)", e.get("transform"))[1])*1000 for e in labels]
                self.assertTrue(sizes)
                self.assertGreaterEqual(min(sizes), 24)

    def test_scene_views_cover_the_same_link_targets(self):
        ns = "{http://www.w3.org/2000/svg}"
        for mobile in (False, True):
            layout = visuals.studio(mobile)
            bounds = {
                key: " ".join(str(part[k]) for k in ("x", "y", "w", "h"))
                for key, part in layout["parts"].items()
            }
            for lang in ("zh", "en"):
                for animated in (False, True):
                    root = ET.fromstring(visuals.scene(lang, animated, mobile))
                    self.assertIsNone(root.get("width"))
                    self.assertIsNone(root.get("height"))
                    ids = [el.get("id") for el in root.iter() if el.get("id")]
                    self.assertEqual(len(ids), len(set(ids)))
                    views = root.findall(f"{ns}view")
                    expected = dict(bounds)
                    y = layout["height"]
                    for section, raw in visuals.shelf(lang, mobile).items():
                        panel = ET.fromstring(raw)
                        y += 4
                        expected[section] = f'0 {y} {panel.get("width")} {panel.get("height")}'
                        y += int(panel.get("height"))
                    self.assertEqual({v.get("id"): v.get("viewBox") for v in views}, expected)
                    for view in views:
                        self.assertEqual(view.get("preserveAspectRatio"), "none")
                        self.assertIn("content-" + view.get("id"), ids)
                    for theme, art in (("day", "design"), ("night", "motion")):
                        image = root.find(f'.//{ns}g[@class="{theme}"]/{ns}image')
                        uri = image.get("{http://www.w3.org/1999/xlink}href")
                        self.assertEqual(b64decode(uri.split(",", 1)[1], validate=True),
                                         (visuals.ART / f"{art}.jpg").read_bytes())

    def test_responsive_motion_source_order(self):
        class Pictures(HTMLParser):
            def __init__(self):
                super().__init__()
                self.items, self.current = [], None
            def handle_starttag(self, tag, attrs):
                if tag == "picture":
                    self.current = []
                    self.items.append(self.current)
                elif tag == "source" and self.current is not None:
                    self.current.append(dict(attrs))
            def handle_endtag(self, tag):
                if tag == "picture":
                    self.current = None
        for lang, filename in (("zh", "README.md"), ("en", "README.en.md")):
            parser = Pictures()
            parser.feed((ROOT / filename).read_text(encoding="utf-8"))
            keys = ["intro", "hero", "twin", "hashmm", "autumn", "applykit", "resume",
                    "footer", "stats", "calendar", "library"]
            for key in visuals.PROJECTS:
                keys.extend(["action-" + key, "cover-" + key])
            keys.extend(["notebook", "example"])
            self.assertEqual(len(parser.items), len(keys))
            variants = (
                ("(max-width: 600px) and (prefers-reduced-motion: reduce)", "-mobile", "-static"),
                ("(prefers-reduced-motion: reduce)", "", "-static"),
                ("(max-width: 600px)", "-mobile", ""),
                ("(min-width: 0px)", "", ""),
            )
            for key, sources in zip(keys, parser.items):
                if key.startswith(("cover-", "action-")):
                    if key.startswith("cover-"):
                        limit, narrow = 389, "gutter"
                    else:
                        limit, narrow = 359, "download" if key == "action-applykit" else "go"
                    for item, suffix, extra in zip(sources, ["-static", ""], [" and (prefers-reduced-motion: reduce)", ""]):
                        self.assertEqual(item["media"], f"(max-width: {limit}px)" + extra)
                        self.assertEqual(item["srcset"], f"./assets/profile/hero-scene-mobile-{lang}{suffix}.svg#{narrow}")
                    sources = sources[2:]
                # The ordinary calendar is the default view of the activity file.
                self.assertEqual(len(sources), 3 if key == "calendar" else 4)
                base = "contribution" if key in ("stats", "calendar") else "hero-scene"
                fragment = "" if key == "calendar" else f"#{key}"
                for item, (media, size, motion) in zip(sources, variants):
                    self.assertEqual(item["media"], media)
                    path = f"./assets/profile/{base}{size}-{lang}{motion}.svg"
                    self.assertEqual(item["srcset"], path + fragment)

    def test_desktop_lower_sections_keep_full_width_and_readable_type(self):
        ns = "{http://www.w3.org/2000/svg}"
        snake = (ROOT / "assets/profile/contribution-snake.svg").read_text(encoding="utf-8")
        for lang in ("zh", "en"):
            for animated in (False, True):
                craft = ET.fromstring(visuals.craft(lang, animated))
                footer = ET.fromstring(visuals.footer(lang, animated))
                for root in (craft, footer):
                    self.assertEqual(root.attrib["width"], "1200")
                    self.assertTrue(all(float(el.attrib["font-size"]) >= 22 for el in root.iter(f"{ns}text")))
                self.assertEqual(craft.attrib["height"], "246")
                self.assertEqual(footer.attrib["height"], "108")
                self.assertIn("scale(0.023)", ET.tostring(footer, encoding="unicode"))
                steps = [e for e in craft.iter(f"{ns}circle") if e.attrib.get("class") == "craft-step"]
                self.assertEqual(len(steps), 4)
                self.assertEqual({e.attrib["cy"] for e in steps}, {"106"})
                self.assertEqual([int(e.attrib["cx"]) for e in steps], [165, 455, 745, 1035])
            contribution = ET.fromstring(snake_frame.render(snake, lang))
            self.assertEqual(contribution.find(f".//{ns}svg").get("width"), "1200")
            self.assertTrue(contribution.find(f"{ns}title").text)

    def test_toolbox_names_and_label_spacing(self):
        ns = "{http://www.w3.org/2000/svg}"
        expected = {"Python", "TypeScript", "Go", "Kotlin", "Docker", "PostgreSQL", "Redis", "Git", "GitHub Actions"}
        for lang in ("zh", "en"):
            for mobile in (False, True):
                root = ET.fromstring(visuals.toolbox(lang, True, mobile))
                labels = {e.text for e in root.iter(f"{ns}text")}
                self.assertTrue(expected.issubset(labels))
                rows = {}
                for el in root.iter(f"{ns}text"):
                    x, y = int(el.attrib["x"]), int(el.attrib["y"])
                    self.assertLess(y, int(root.attrib["height"]) - 20)
                    self.assertGreaterEqual(x, 30)
                    self.assertGreaterEqual(x - rows.get(y, -90), 80)
                    self.assertLessEqual(x + len(el.text) * 15, int(root.attrib["width"]) - 25)
                    rows[y] = x
                self.assertEqual(len(rows), 5 if mobile else 2)

    def test_native_disclosures_preserve_project_actions(self):
        for lang, filename in (("zh", "README.md"), ("en", "README.en.md")):
            source = (ROOT / filename).read_text(encoding="utf-8")
            top, library, notes = source.split("<details>")
            self.assertNotIn("#library", top)
            for section, key in ((library, "library"), (notes, "notebook")):
                summary = section.split("</summary>", 1)[0]
                self.assertIn("<summary>", summary)
                self.assertIn(f"hero-scene-{lang}.svg#{key}", summary)
                self.assertRegex(summary, r'alt="[^"]+"')
            self.assertEqual(library.count("<strong>"), 5)
            self.assertEqual(library.count('align="right"'), 5)
            self.assertEqual(library.count('align="left"'), 5)
            for link in ("#核心能力", "#系统架构", "COMMUNITY.md", "/SECURITY.md", "#下载与使用",
                         "ApplyKit/releases", "jianlitianxie#使用", "EVALUATION-PROJECTS.md", "IMPLEMENTATION-STATUS.md"):
                self.assertIn(link, library)
            for item in ("Go", "Python", "Kotlin", "Docker", "PostgreSQL", "Redis", "TypeScript", "GitHub Actions"):
                self.assertIn(item, notes.replace("&nbsp;", " "))
            for key in ("craft", "stack"):
                self.assertIn(f'id="{key}"', notes)
            for previous in ("focus-", "craft-", "toolbox-"):
                self.assertNotIn("assets/profile/" + previous, source)

    def test_local_links_and_languages(self):
        for lang, name in (("zh", "README.md"), ("en", "README.en.md")):
            source = (ROOT / name).read_text(encoding="utf-8")
            for target in re.findall(r'(?:src|srcset|href)="(\./[^"?#]+)(?:#[^"]+)?"', source):
                self.assertTrue((ROOT / target).is_file(), target)
            for anchor in re.findall(r'href="#([^"]+)"', source):
                self.assertIn(f'id="{anchor}"', source)
            self.assertIn(f'hero-{lang}.svg', source)
            self.assertIn(f'stats-{lang}.svg', source)
        self.assertIn('href="./README.en.md"', (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn('href="./README.md"', (ROOT / "README.en.md").read_text(encoding="utf-8"))

    def test_statistics_localization_and_placeholder(self):
        sample = dict(repositories=102, stars=1234, contributions=88, followers=5, updated="2026-09-08 08:15 UTC+8")
        self.assertIn("公开原创仓库", data.render_stats(sample, "zh"))
        self.assertIn("Public non-fork repos", data.render_stats(sample, "en"))
        self.assertIn("1,234", data.render_stats(sample, "zh"))
        self.assertIn("等待首次", data.render_stats({}, "zh"))
        self.assertIn("—", data.render_stats({}, "zh"))

    def test_activity_shows_three_project_metrics_without_repeating_the_sidebar(self):
        sample = dict(repositories=6, stars=52, contributions=2419, followers=4)
        for lang in ("zh", "en"):
            for mobile in (False, True):
                root = ET.fromstring(data.render_stats(sample, lang, mobile))
                labels = [g.get("aria-label") for g in root.iter("{http://www.w3.org/2000/svg}g") if g.get("aria-label")]
                self.assertEqual(labels[2::2], ["6", "52", "2,419"])
                self.assertNotIn("关注者" if lang == "zh" else "Followers", root.get("aria-label"))

    def test_repository_pagination(self):
        def page(stars, more, cursor):
            return {"repositories": {"totalCount": 102, "nodes": [{"stargazerCount": s} for s in stars], "pageInfo": {"hasNextPage": more, "endCursor": cursor}}, "contributionsCollection": {"contributionCalendar": {"totalContributions": 88, "weeks": []}}}
        with patch.object(data, "request_page", side_effect=[page([1] * 100, True, "next"), page([3, 4], False, None)]) as request:
            result = data.fetch_profile("test-token", "test-user")
        self.assertEqual(result["stars"], 107)
        self.assertEqual(result["repositories"], 102)
        self.assertEqual(request.call_args_list[1].args[2], "next")

    def test_api_failure_is_not_zero_data(self):
        with patch.object(data, "request_page", side_effect=RuntimeError("API unavailable")):
            with self.assertRaises(RuntimeError):
                data.fetch_profile("test-token", "test-user")

    def test_calendar_and_assets(self):
        sample = {"weeks": [{"contributionDays": [{"date": "2026-09-08", "weekday": 2, "contributionCount": 3}]}]}
        ET.fromstring(data.render_calendar(sample))
        self.assertIn("2026-09-08: 3", data.render_calendar(sample))
        with tempfile.TemporaryDirectory() as directory:
            data.write_assets(sample, Path(directory))
            self.assertEqual(len(list(Path(directory).glob("*.svg"))), 5)
            self.assertFalse((Path(directory) / "contribution-snake.svg").exists())


if __name__ == "__main__":
    unittest.main()
