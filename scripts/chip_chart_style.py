"""C4 芯片柱体：P5 柔雾渐变、独立四角圆角与微弱柔光明暗斜线。"""
from math import ceil, exp, floor

from PIL import Image, ImageColor, ImageDraw

CHIP_PALETTE = {"A": "#416c9e", "B": "#24a994", "C": "#dca354", "D": "#6556ba"}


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
    ratio = width / (1400 * .825 / 6.2 * .53)
    spacing, line_width, offset, halo = (v * ratio for v in (12, .68, 1.1, .95))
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
