"""Five small two-tone marks, drawn on one 120-unit grid."""

COLORS = {
    "sky": ("#86DEFF", "#178EFA", "#2659D2"),
    "blue": ("#5BBDFF", "#126DE0", "#2543AE"),
    "glass": ("#DBF8FF", "#96D7FF", "#59A5FA"),
    "apricot": ("#FFE09D", "#FF9D64", "#F15D35"),
    "sun": ("#FFF5B4", "#FFD775", "#FC9038"),
    "rose": ("#FFD0AD", "#FF806D", "#F14E40"),
    "mint": ("#A4F6EC", "#41D3C0", "#12969A"),
}


def paint(name):
    a, b, c = COLORS[name]
    return (
        f'<linearGradient id="{name}" x1="0.2" y1="0" x2=".83" y2="1">'
        f'<stop stop-color="{a}"/><stop offset=".56" stop-color="{b}"/>'
        f'<stop offset="1" stop-color="{c}"/></linearGradient>'
    )


def twin():
    # Two states of the same plane, separated vertically.
    layer = "M53 8Q60 4 67 8L108 31Q116 36 108 41L67 64Q60 68 53 64L12 41Q4 36 12 31Z"
    return f"""
    <g transform="translate(0 8)">
      <path d="{layer}" transform="translate(0 39)" fill="url(#blue)"/>
      <path d="{layer}" transform="translate(0 31)" fill="url(#sky)"/>
      <path d="M28 59L59 42L92 60L60 79Z" fill="#165FCC" opacity=".6"/>
      <path d="{layer}" transform="translate(0 7)" fill="url(#rose)"/>
      <path d="{layer}" fill="url(#apricot)" stroke="#F6975B" stroke-width="1.4"/>
      <path d="M12 37L54 60Q60 64 66 60L108 37" fill="none" stroke="#FFEBBC" stroke-width="2.4"/>
      <path d="M39 36L60 24L81 36L60 48Z" fill="#FFF9ED"/>
    </g>"""


def archive():
    return """
    <g transform="translate(0 2)">
      <path d="M9 32Q9 25 16 22L41 13Q48 11 48 18V88L16 101Q9 103 9 96Z" fill="url(#blue)"/>
      <path d="M21 34L36 28M21 44L36 38" fill="none" stroke="#DAF5FF" stroke-width="4" stroke-linecap="round"/>
      <path d="M37 27Q37 21 43 19L71 8Q78 6 78 13V89L44 104Q37 106 37 100Z" fill="url(#glass)"/>
      <path d="M49 32L68 25M49 43L68 36M49 54L61 49" stroke="#F5FDFF" stroke-width="4" stroke-linecap="round"/>
      <path d="M60 34Q60 28 66 26L99 14Q106 11 106 19V88Q106 94 100 96L67 108Q60 110 60 103Z" fill="url(#apricot)"/>
      <path d="M63 32V102" stroke="#FFE2AB" stroke-width="3" stroke-linecap="round"/>
      <path d="M85 40V67L92 58L99 61V35Z" fill="#FFF7D3"/>
    </g>"""


def autumn():
    return """
    <g transform="rotate(-6 60 60)">
      <rect x="20" y="21" width="89" height="82" rx="15" fill="url(#blue)"/>
      <rect x="12" y="14" width="90" height="82" rx="15" fill="url(#glass)"/>
      <rect x="10" y="17" width="90" height="81" rx="15" fill="url(#sun)"/>
      <path d="M10 33Q10 17 25 17H85Q100 17 100 33V44H10Z" fill="url(#apricot)"/>
      <path d="M33 11V28M77 11V28" stroke="#225ABF" stroke-width="9" stroke-linecap="round"/>
      <path d="M34 69L48 81L77 55" stroke="#FFFCED" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    </g>"""


def kit():
    return """
    <g transform="rotate(13 60 60)">
      <path d="M54 55H30A22 22 0 1 1 54 30Z" fill="url(#apricot)"/>
      <path d="M65 55V30A22 22 0 1 1 90 55Z" fill="url(#sky)"/>
      <path d="M54 65V90A22 22 0 1 1 30 65Z" fill="url(#blue)"/>
      <path d="M65 65H90A22 22 0 1 1 65 90Z" fill="url(#mint)"/>
    </g>"""


def resume():
    return """
    <g transform="rotate(-6 50 57)">
      <rect x="19" y="11" width="71" height="97" rx="13" fill="url(#blue)"/>
      <rect x="12" y="8" width="72" height="97" rx="13" fill="url(#sky)"/>
      <circle cx="34" cy="31" r="9" fill="#EDF9FF"/>
      <path d="M20 55Q20 43 34 43Q48 43 48 55Z" fill="#EDF9FF"/>
      <path d="M26 68H63M26 81H48" stroke="#EDF9FF" stroke-width="6" stroke-linecap="round"/>
    </g>
    <g transform="rotate(36 87 68)">
      <path d="M76 35Q76 29 83 29H91Q98 29 98 35V91L87 109L76 91Z" fill="url(#apricot)"/>
      <path d="M76 91H98L87 109Z" fill="#FFCF85"/>
      <path d="M82 101H92L87 109Z" fill="#213C82"/>
      <path d="M81 52V86" stroke="#FFE4B6" stroke-width="3.6" stroke-linecap="round"/>
      <path d="M76 45H98" stroke="#FFF7DE" stroke-width="5"/>
    </g>"""


def mark(key, x, y, size):
    drawings = {"twin": twin, "hashmm": archive, "autumn": autumn, "applykit": kit, "resume": resume}
    graphic = drawings[key]()
    gradients = "".join(paint(name) for name in COLORS if f"#{name})" in graphic)
    return gradients, f'<g transform="translate({x} {y}) scale({size/120:g})">{graphic}</g>'
