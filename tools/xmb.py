"""Render the language and release version on the original PSP XMB icon."""
import io
import re

from PIL import Image, ImageDraw, ImageFont

import disc

ICON = "/PSP_GAME/ICON0.PNG"
LANGUAGES = {"en": ("EN", "#005aa1"), "es-419": ("ES", "#ac283e")}


def labeled_icon(raw, lang, version):
    """Render at the icon's native size so the lettering stays sharp."""
    if not re.fullmatch(r"[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:-[A-Za-z0-9]+(?:\.[A-Za-z0-9]+)*)?", version):
        raise ValueError("Expected a patch version such as 1.1.1 or 1.2-rc.1")
    code, accent = LANGUAGES[lang]
    icon = Image.open(io.BytesIO(raw))
    if icon.size != (144, 80) or icon.mode != "RGB":
        raise ValueError("Unexpected ICON0 format")
    draw = ImageDraw.Draw(icon)
    font = ImageFont.truetype(str(disc.ROOT / "fonts/BarlowCondensed-Bold.ttf"), 16)
    width = round(font.getlength(version)) + 10
    if width > 106:
        raise ValueError("Version too long for the icon")
    right, bottom = 140, 76
    split = right - width
    left, top = split - 24, bottom - 18
    draw.rounded_rectangle((left, top, right, bottom), radius=4, fill="#0c1934",
                           outline="#ffffff")
    draw.rounded_rectangle((left+1, top+1, split, bottom-1), radius=3, fill=accent)
    draw.rectangle((split-3, top+1, split, bottom-1), fill=accent)
    for label, x in ((code, (left+split+1)//2), (version, (split+right)//2)):
        draw.text((x, bottom-4), label, font=font, anchor="ms", fill="white")
    buf = io.BytesIO()
    icon.save(buf, format="PNG", optimize=True)
    return buf.getvalue()
