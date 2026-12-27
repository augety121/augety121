"""Shared SVG elements used by the linked parts of the studio background."""


def box(x, y, w, h, r, color, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}" {extra}/>'


def image(data, x, y, w, h, fit="none"):
    return (
        f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="{fit}" '
        f'xlink:href="data:image/jpeg;base64,{data}"/>'
    )


def jump(x, y, size, color="currentColor", stroke=1.8):
    return (
        f'<path transform="translate({x} {y}) scale({size/24:g})" d="M4 20 20 4M5 4H20V19" '
        f'stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    )


def thumbnail(data, cx, cy, mobile, height):
    tw, th = (67 if mobile else 52), height - 8
    # A tilted, clipped photograph replaces the old, separate icon system.
    body = f'<g transform="translate({cx} {cy}) rotate(15)"><clipPath id="crop">'
    body += box(-tw / 2, -th / 2, tw, th, tw / 2, "white")
    body += '</clipPath><g clip-path="url(#crop)"><g class="detail">'
    body += image(data, -tw / 2, -th / 2, tw, th, "xMidYMid slice")
    body += '</g></g></g>'
    return body
