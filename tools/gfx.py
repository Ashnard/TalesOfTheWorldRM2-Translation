"""Redraw the Japanese textures from the survey (docs/re/graphics.md).

    python -X utf8 tools/gfx.py generate     write gfx/*.png from the original disc
    python -X utf8 tools/gfx.py generate --lang es-419     write locales/es-419/gfx/*.png

The PNGs are the source of truth; tools/build.py encodes them into each .ppt copy in the disc."""
import mmap
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import disc
import formats
import ppt

ROOT = Path(__file__).resolve().parents[1]
GFX = ROOT / "gfx"
FONTS = ROOT / "fonts"
F_BODY = "LiberationSans-Regular.ttf"
F_BOLD = "LiberationSans-Bold.ttf"
F_NARROW = "BarlowCondensed-Bold.ttf"
F_COMIC = "Bangers-Regular.ttf"
WHITE = (248, 246, 234, 255)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def fit_size(name, text, max_w, max_h, start=30, low=5):
    """Largest integer size whose rendered width and height fit the box."""
    for size in range(start, low - 1, -1):
        b = font(name, size).getbbox(text)
        if b[2] - b[0] <= max_w and b[3] - b[1] <= max_h:
            return size
    return low


def paste_text(img, text, box, name, size, fill=WHITE):
    f = font(name, size)
    b = f.getbbox(text)
    w, h = b[2] - b[0], b[3] - b[1]
    x0, y0, x1, y1 = box
    max_w = x1 - x0
    layer = Image.new("RGBA", (max(w, max_w) + 8, h + 8), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.text((4 - b[0], 4 - b[1]), text, font=f, fill=fill)
    if w > max_w:
        layer = layer.resize((max_w + 4, h + 8), Image.LANCZOS)
        w = max_w
    x = x0 + (max_w - w) // 2 - 2
    y = y0 + (y1 - y0 - h) // 2 - 4
    img.alpha_composite(layer, (x, y))


def inpaint(a, mask, iters=120):
    """Fill masked pixels by diffusing the colours of their unmasked neighbours."""
    a = a.astype(np.float32)
    m = mask.copy()
    for _ in range(iters):
        if not m.any():
            break
        S = np.zeros_like(a)
        C = np.zeros(m.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            shift = np.roll(a, (dy, dx), (0, 1))
            known = np.roll(~m, (dy, dx), (0, 1))
            S += shift * known[..., None]
            C += known
        fill = m & (C > 0)
        if not fill.any():
            break
        a[fill] = S[fill] / C[fill][:, None]
        m[fill] = False
    return a.clip(0, 255).astype(np.uint8)


def dilate(mask):
    out = mask.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out |= np.roll(mask, (dy, dx), (0, 1))
    return out


# --- source files -----------------------------------------------------------

def iso_bytes(path):
    iso, _ = disc.original()
    with open(iso, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        for p, lba, size, _ in disc.listing(m):
            if p.lower() == path.lower():
                return bytes(m[lba * disc.SECTOR:lba * disc.SECTOR + size])
    raise FileNotFoundError(path)


def member_bytes(arc, suffix):
    for p, g in formats.walk(iso_bytes(arc), arc):
        if p.endswith(suffix):
            return g
    raise FileNotFoundError((arc, suffix))


def boot_member(name):
    b = iso_bytes("/PSP_GAME/SYSDIR/BOOT.BIN")
    _, members = formats.parse_ezbind(b[0x332874:])
    for n, d in members:
        if n.decode("latin1") == name:
            return formats.gunzip(d)
    raise FileNotFoundError(name)


# --- redraws ----------------------------------------------------------------

def redraw_telop(orig, text="— Meanwhile —"):
    img = orig.copy()
    a = np.asarray(img).copy()
    bg = tuple(int(v) for v in a[2, 2])
    d = ImageDraw.Draw(img)
    d.rectangle((180, 122, 300, 150), fill=bg)
    size = fit_size(F_BODY, text, 200, 18, 20, 8)
    paste_text(img, text, (120, 122, 360, 150), F_BODY, size, WHITE)
    return img


def redraw_gv(orig, region, boxes, subtitle="Golden Victory"):
    img = orig.convert("RGBA")
    a = np.asarray(img).copy()
    x0, y0, x1, y1 = region
    R, G, B = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    m = (R > 130) & (R - G > 55) & (R - B > 55)
    mask = np.zeros(m.shape, bool)
    mask[y0:y1, x0:x1] = m[y0:y1, x0:x1]
    mask = dilate(mask)
    # keep the mask inside the region so stars and logo outside are untouched
    keep = np.zeros(m.shape, bool)
    keep[y0:y1, x0:x1] = True
    mask &= keep
    a = inpaint(a, mask)
    img = Image.fromarray(a, "RGBA")
    # sample the text red
    red = (210, 34, 24, 255)
    for text, box in zip(("Tales of", subtitle), boxes):
        size = fit_size(F_COMIC, text, box[2] - box[0], box[3] - box[1], 34, 8)
        paste_text(img, text, box, F_COMIC, size, red)
    return img


def redraw_merc(orig, subtitle="Golden Victory"):
    img = orig.convert("RGBA")
    a = np.asarray(img).copy()
    R, G, B = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    m = (R > 130) & (R - G > 45) & (R - B > 45)
    mask = np.zeros(m.shape, bool)
    # two lines of sign text over the little banner (no logo, star or trim)
    for x0, y0, x1, y1 in ((34, 38, 115, 58), (34, 58, 115, 80)):
        mask[y0:y1, x0:x1] = m[y0:y1, x0:x1]
    mask = dilate(mask)
    a = inpaint(a, mask)
    img = Image.fromarray(a, "RGBA")
    red = (210, 34, 24, 255)
    for text, box in (("Tales of", (35, 40, 114, 58)), (subtitle, (35, 60, 114, 79))):
        size = fit_size(F_COMIC, text, box[2] - box[0], box[3] - box[1], 20, 5)
        paste_text(img, text, box, F_COMIC, size, red)
    return img


def redraw_common(orig, es=False):
    img = orig.convert("RGBA")
    a = np.asarray(img).copy()
    labels = [
        # text, cx, cy, max width, target size, original text rect to clean
        ("Monster Book", 132, 85, 54, 11, (104, 77, 160, 94)),
        ("Smithing", 186, 85, 37, 11, (168, 75, 206, 95)),
        ("Status", 59, 117, 54, 12, (31, 106, 88, 126)),
        ("Tailoring", 116, 117, 51, 12, (97, 107, 137, 127)),
        ("Tactics", 172, 117, 52, 12, (145, 108, 200, 126)),
        ("Artes", 29, 149, 48, 13, (6, 139, 52, 160)),
        ("Tools", 83, 149, 48, 13, (64, 139, 102, 160)),
        ("Cooking", 140, 149, 48, 13, (121, 139, 160, 160)),
        ("Equipment", 195, 149, 50, 13, (176, 140, 214, 161)),
        ("Synopsis", 27, 183, 48, 12, (6, 175, 49, 190)),
        ("Options", 83, 183, 52, 12, (54, 175, 112, 191)),
        ("Items", 139, 183, 52, 12, (116, 175, 162, 190)),
        ("Quests", 196, 183, 52, 12, (174, 175, 218, 191)),
        ("Guidebook", 139, 225, 52, 12, (111, 214, 168, 237)),
    ]
    if es:
        names = ("Bestiario", "Herrería", "Estado", "Armaduras", "Tácticas", "Artes",
                 "Insumos", "Cocina", "Equipo", "Resumen", "Opciones", "Objetos", "Misiones", "Guía")
        labels = [(name, *row[1:]) for name, row in zip(names, labels, strict=True)]
    for text, cx, cy, maxw, size, (x0, y0, x1, y1) in labels:
        sub = a[y0:y1, x0:x1].astype(int)
        m = (sub[..., 0] > 110) & (sub[..., 1] > 80) & (sub[..., 2] > 55)
        mask = np.zeros(a.shape[:2], bool)
        mask[y0:y1, x0:x1] = m
        mask = dilate(mask)
        keep = np.zeros(a.shape[:2], bool)
        keep[y0:y1, x0:x1] = True
        mask &= keep
        a = inpaint(a, mask)
    img = Image.fromarray(a, "RGBA")
    for text, cx, cy, maxw, size, _ in labels:
        paste_text(img, text, (cx - maxw // 2, cy - 8, cx + maxw // 2, cy + 8), F_NARROW, size, WHITE)
    return img


def redraw_hex(orig, which, es=False):
    img = orig.convert("RGBA")
    a = np.asarray(img).copy()
    # clear the right panel body and header with their flat colours
    body = a[80:240, 229:459].reshape(-1, 4)
    # exclude white text pixels when taking the median background
    dark = body[body[:, :3].max(1) < 110]
    body_col = tuple(int(v) for v in np.median(dark, 0))
    head = a[60:77, 230:455].reshape(-1, 4)
    head_dark = head[(head[:, 0] > 80) & (head[:, 1] < 70)]
    head_col = tuple(int(v) for v in np.median(head_dark, 0)) if len(head_dark) else (120, 26, 26, 255)
    img = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(img)
    d.rectangle((232, 61, 456, 77), fill=head_col)
    d.rectangle((229, 79, 459, 235), fill=body_col)
    title = "How to Play (1/2)" if which == 0 else "How to Play (2/2)"
    if es:
        title = f"Cómo jugar ({which + 1}/2)"
    paste_text(img, title, (233, 61, 420, 78), F_BODY, 12, WHITE)
    if which == 0:
        lines = [
            "This puzzle puts scrambled picture",
            "pieces back where they belong: it's a",
            "picture-matching puzzle.",
            "Move the Cursor left or right to",
            "turn it, and press the circle button",
            "on a piece to shift it in the",
            "direction of the cursor's arrow.",
        ]
        # labels in the brown bubbles on the diagram
        for text, rect, box in (
            ("Cursor", (50, 51, 101, 67), (48, 51, 103, 67)),
            ("Pieza" if es else "Piece", (78, 221, 127, 237), (76, 221, 129, 237)),
        ):
            # sample brown fill from inside the bubble, away from white text
            sub = np.asarray(img)[rect[1]:rect[3], rect[0]:rect[2]].astype(int)
            tmask = sub[..., :3].min(-1) > 90
            if tmask.any():
                fill = tuple(int(v) for v in np.median(sub[~tmask][:, :3], 0)) + (255,)
                d.rectangle(rect, fill=fill)
            paste_text(img, text, box, F_NARROW, 12, WHITE)
    else:
        lines = [
            "Combine cursor movement and shifts",
            "to restore the picture to its original",
            "state and clear the puzzle.",
        ]
        # green Complete! band over the solved diagram: keep the art and band, replace only the lettering
        a2 = np.asarray(img).copy()
        sub = a2[141:160, 90:172].astype(int)
        m = sub.min(-1) > 140
        mask = np.zeros(a2.shape[:2], bool)
        mask[141:160, 90:172] = m
        mask = dilate(mask)
        keep = np.zeros(a2.shape[:2], bool)
        keep[140:161, 90:172] = True
        a2 = inpaint(a2, mask & keep)
        img = Image.fromarray(a2, "RGBA")
        paste_text(img, "¡Listo!" if es else "Complete!", (100, 142, 166, 159), F_NARROW, 11, WHITE)
    if es:
        lines = [
            "Ordena las piezas para reconstruir",
            "la imagen original.",
            "",
            "Gira el cursor hacia la izquierda",
            "o la derecha. Colócalo sobre una",
            "pieza y pulsa el botón Círculo para",
            "moverla en la dirección de la flecha.",
        ] if which == 0 else [
            "Gira el cursor y mueve las piezas",
            "hasta reconstruir la imagen original.",
            "¡Así resolverás el rompecabezas!",
        ]
    y = 94
    for line in lines:
        paste_text(img, line, (230, y, 460, y + 14), F_BODY, 12, WHITE)
        y += 16
    return img


# --- build hooks ------------------------------------------------------------

TARGETS = [
    ("/PSP_GAME/USRDIR/facechat/ev0807.arc/telop1.ppt", "telop1.png"),
    ("/PSP_GAME/USRDIR/facechat/ev1112_1.arc/telop1.ppt", "telop1.png"),
    ("/PSP_GAME/USRDIR/facechat/ev1709.arc/telop1.ppt", "telop1.png"),
    ("/PSP_GAME/USRDIR/facechat/ev2011.arc/telop1.ppt", "telop1.png"),
    ("/PSP_GAME/USRDIR/facechat/ev2108_1.arc/telop1.ppt", "telop1.png"),
    ("/PSP_GAME/USRDIR/facechat/gv0102.arc/gv1.ppt", "gv1.png"),
    ("/PSP_GAME/USRDIR/facechat/gv0206.arc/gv1.ppt", "gv1.png"),
    ("/PSP_GAME/USRDIR/facechat/gv0306.arc/gv1.ppt", "gv1.png"),
    ("/PSP_GAME/USRDIR/facechat/gv0507.arc/gv1.ppt", "gv1.png"),
    ("/PSP_GAME/USRDIR/facechat/gv0502.arc/gv2.ppt", "gv2.png"),
    ("/PSP_GAME/USRDIR/common/network.arc/mercenary_bg14.ppt", "mercenary_bg14.png"),
    ("/PSP_GAME/USRDIR/puzzle/hex_help.arc/hex_help_0.ppt.gz", "hex_help_0.png"),
    ("/PSP_GAME/USRDIR/puzzle/hex_help.arc/hex_help_1.ppt.gz", "hex_help_1.png"),
]
MEMBERS = {p.lower(): png for p, png in TARGETS}


def has_archive(path):
    p = path.lower() + "/"
    return any(k.startswith(p) for k in MEMBERS)


def visit(path, g):
    """disc.rebuild edit hook: encode a redrawn PNG over a .ppt member, or None."""
    png = MEMBERS.get(path.replace("\\", "/").lower())
    if not png or g[:4] != b"ppt\0":
        return None
    img = Image.open(GFX / png).convert("RGBA")
    return ppt.encode(img, g)


def patch_boot(elf):
    """Replace common.ppt inside BOOT.BIN's embedded EZBIND at 0x332874, keeping the ELF's file size."""
    at = 0x332874
    align, members = formats.parse_ezbind(elf[at:])
    orig_len = len(formats.build_ezbind(align, members))
    new_members = []
    for n, d in members:
        raw = formats.gunzip(d)
        if n == b"common.ppt":
            raw = ppt.encode(Image.open(GFX / "common.png").convert("RGBA"), raw)
        level = 6 if n == b"menuback.ppt" and GFX.parent.name == "es-419" else 8
        new_members.append((n, disc.regzip(d, raw, mem_level=level) if d[:3] == b"\x1f\x8b\x08" else raw))
    new = formats.build_ezbind(align, new_members)
    assert len(new) <= orig_len, (len(new), orig_len)
    new = new.ljust(orig_len, b"\0")
    return elf[:at] + new + elf[at + orig_len:]
# --- targets ----------------------------------------------------------------


def generate(es=False):
    dest = ROOT / "locales/es-419/gfx" if es else GFX
    dest.mkdir(parents=True, exist_ok=True)
    subtitle = "Victoria Dorada" if es else "Golden Victory"
    # telop
    src = member_bytes("/PSP_GAME/USRDIR/facechat/ev0807.arc", "/telop1.ppt")
    title = "— Mientras tanto —" if es else "— Meanwhile —"
    redraw_telop(ppt.decode(src), title).save(dest / "telop1.png")
    # gv1 and gv2 (same layout, different underlying art)
    for arc, member, name in (("facechat/gv0102.arc", "/gv1.ppt", "gv1.png"),
                              ("facechat/gv0502.arc", "/gv2.ppt", "gv2.png")):
        src = member_bytes("/PSP_GAME/USRDIR/" + arc, member)
        # In the skits, the portraits leave only x=188..290 visible.
        boxes = ([(191, 48, 288, 79), (191, 83, 288, 122)] if es else
                 [(172, 48, 298, 79), (168, 83, 309, 122)])
        img = redraw_gv(ppt.decode(src), (166, 43, 313, 123), boxes, subtitle)
        img.save(dest / name)
    # mercenary card
    src = member_bytes("/PSP_GAME/USRDIR/common/network.arc", "/mercenary_bg14.ppt")
    redraw_merc(ppt.decode(src), subtitle).save(dest / "mercenary_bg14.png")
    # common.ppt inside BOOT.BIN's embedded EZBIND
    redraw_common(ppt.decode(boot_member("common.ppt")), es).save(dest / "common.png")
    # hex help pages
    for which, member in ((0, "/hex_help_0.ppt.gz"), (1, "/hex_help_1.ppt.gz")):
        src = member_bytes("/PSP_GAME/USRDIR/puzzle/hex_help.arc", member)
        redraw_hex(ppt.decode(src), which, es).save(dest / f"hex_help_{which}.png")
    print("wrote", len(list(dest.glob("*.png"))), "PNGs in", dest)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "generate":
        import argparse
        parser = argparse.ArgumentParser()
        parser.add_argument("--lang", choices=["en", "es-419"], default="en")
        generate(es=parser.parse_args(sys.argv[2:]).lang == "es-419")
    else:
        print(__doc__)
