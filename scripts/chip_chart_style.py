"""本研究默认 C4 柱体样式：供 PNG、SVG 和交互图共用。"""
from math import ceil, exp, floor
from hashlib import sha256

from PIL import Image, ImageColor, ImageDraw

CHIP_PALETTE = {"A": "#416c9e", "B": "#24a994", "C": "#dca354", "D": "#6556ba"}
C4_STYLE = {"palette": CHIP_PALETTE, "referenceWidth": 1400 * .825 / 6.2 * .53,
            "spacing": 12, "lineWidth": .68, "offset": 1.1, "halo": .95,
            "radius": 7, "shadowAlpha": .15, "glowAlpha": .10, "lineAlpha": .43}


def chart_asset_url(image_dir, filename, image_root):
    """Version chart URLs by content, so a deployed redesign bypasses old cache."""
    version = sha256((image_root / filename).read_bytes()).hexdigest()[:12]
    return f"{image_dir}/{filename}?v={version}"


def c4_tint(color, white):
    return '#'+''.join(f'{round(v*(1-white)+255*white):02x}' for v in ImageColor.getrgb(color))


def svg_c4_bar(x, y, width, height, color, key, horizontal=False):
    """Style a quantitative bar, never gridlines; preserve the original box."""
    if width <= 0 or height <= 0:
        return ""
    thickness = min(width, height * 4) if horizontal else width
    ratio = thickness / C4_STYLE["referenceWidth"]
    radius = min(7*ratio, width/2, height/2)
    period, offset, halo = (C4_STYLE[k]*ratio for k in ("spacing", "offset", "halo"))
    line = C4_STYLE["lineWidth"]*ratio
    path = f'M0 {period}L{period} 0 M{-period} {period}L{period} {-period} M0 {2*period}L{2*period} 0'
    box = f'x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}"'
    dark = '#'+''.join(f'{round(v*.67):02x}' for v in ImageColor.getrgb(color))
    light = c4_tint(color, .8)
    return (f'<defs><clipPath id="{key}-clip"><rect {box}/></clipPath>'
            f'<linearGradient id="{key}-fill" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop stop-color="{c4_tint(color,.18)}"/><stop offset="1" stop-color="{c4_tint(color,.34)}"/></linearGradient>'
            f'<filter id="{key}-glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="{halo}"/></filter>'
            f'<pattern id="{key}-lines" x="{x}" y="{y}" width="{period}" height="{period}" patternUnits="userSpaceOnUse">'
            f'<path d="{path}" transform="translate(0,{-offset})" stroke="{dark}" stroke-opacity=".15" stroke-width="{line}"/>'
            f'<path d="{path}" stroke="{light}" stroke-opacity=".10" stroke-width="{line}" filter="url(#{key}-glow)"/>'
            f'<path d="{path}" stroke="{light}" stroke-opacity=".43" stroke-width="{line}"/></pattern></defs>'
            f'<g data-c4-bar="true" clip-path="url(#{key}-clip)"><rect {box} fill="url(#{key}-fill)"/>'
            f'<rect {box} fill="url(#{key}-lines)"/><rect {box} fill="none" stroke="{color}" stroke-opacity=".42" stroke-width="{.55*ratio}"/></g>')


def paint_chip_segment(image, box, color):
    """Keep exact segment bounds; draw rounded corners inside, without added gaps.

    C4's spacing, line widths and radius scale with bar width, matching the
    approved full-chart preview. Supersampling smooths short segments as well.
    """
    x0, y0, x1, y1 = box
    width, height = x1 - x0, y1 - y0
    if width <= 0 or height <= 0:
        return
    left, top, right, bottom = floor(x0), floor(y0), ceil(x1), ceil(y1)
    scale = 3
    sw, sh = (right - left) * scale, (bottom - top) * scale
    # Reference C4 bar width in its 100 dpi design coordinate system.
    ratio = width / C4_STYLE["referenceWidth"]
    spacing, line_width, offset, halo = (C4_STYLE[k] * ratio for k in ("spacing", "lineWidth", "offset", "halo"))
    base = tuple(v / 255 for v in ImageColor.getrgb(color))
    dark = tuple(v * .67 for v in base)
    light = tuple(v * .20 + .80 for v in base)
    pixels = bytearray(sw * sh * 3)
    for py in range(sh):
        dy = (py + .5) / scale + top - y0
        # Image y runs downward: the M1 bottom is lighter than the top.
        white = .18 + .16 * min(1, max(0, dy / height))
        fill = tuple(v * (1 - white) + white for v in base)
        for px in range(sw):
            dx = (px + .5) / scale + left - x0
            phase = height - dy - dx
            distance = abs((phase + spacing / 2) % spacing - spacing / 2)
            shadow_distance = abs((phase + offset + spacing / 2) % spacing - spacing / 2)
            # Coverage antialiasing uses the actual supersampled pixel width.
            coverage = min(1, max(0, (line_width / 2 + .5 / scale - distance) * scale))
            shadow = min(1, max(0, (line_width / 2 + .5 / scale - shadow_distance) * scale)) * .15
            glow = exp(-distance * distance / (2 * halo * halo)) * .10
            bright = coverage * .43
            index = (py * sw + px) * 3
            for channel in range(3):
                value = fill[channel] * (1 - shadow) + dark[channel] * shadow
                value = value * (1 - glow) + light[channel] * glow
                value = value * (1 - bright) + light[channel] * bright
                pixels[index + channel] = round(value * 255)
    texture = Image.frombytes("RGB", (sw, sh), bytes(pixels))
    mask = Image.new("L", (sw, sh), 0)
    bounds = ((x0-left)*scale, (y0-top)*scale, (x1-left)*scale-1, (y1-top)*scale-1)
    radius = min(7 * ratio, width / 2, height / 2) * scale
    ImageDraw.Draw(mask).rounded_rectangle(bounds, radius=radius, fill=255)
    # A subtle inset outline keeps the pale ends of the gradient defined.
    outline = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(outline).rounded_rectangle(bounds, radius=radius, outline=107, width=max(1, round(.55*ratio*scale)))
    texture.paste(color, mask=outline)
    size = (right-left, bottom-top)
    texture = texture.resize(size, Image.Resampling.LANCZOS)
    mask = mask.resize(size, Image.Resampling.LANCZOS)
    image.paste(texture, (left, top), mask)
