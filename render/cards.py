"""Card rendering for the lesson videos.

Everything is drawn in code with Pillow: the board, the text cards and the
teacher character. No external images, no real people's photos or voices.
"""
import os
from PIL import Image, ImageDraw, ImageFont

import arabic_reshaper
from bidi.algorithm import get_display

W, H = 1280, 720
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_REG = os.path.join(HERE, "..", "fonts", "Cairo-400.ttf")
FONT_BOLD = os.path.join(HERE, "..", "fonts", "Cairo-700.ttf")

GREEN = (12, 62, 47)
CREAM_TOP = (247, 244, 236)
CREAM_BOT = (231, 227, 216)
BOARD = (255, 255, 255)
INK = (26, 32, 30)
MUTED = (108, 118, 114)
GOLD = (226, 168, 62)
SKIN = (240, 201, 170)
SKIN_DK = (222, 176, 142)
SCARF = (39, 122, 106)
SCARF_DK = (28, 94, 82)
TUNIC = (24, 92, 80)
HAIR = (44, 34, 32)
MOUTH = (140, 52, 58)
WHITE = (255, 255, 255)

_fonts = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _fonts:
        f = ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)
        _fonts[key] = f
    return _fonts[key]


def ar(text):
    """Shape + bidi a mixed Arabic/Latin string so Pillow draws it correctly."""
    if not text:
        return ""
    return get_display(arabic_reshaper.reshape(str(text)))


def wrap(text, fnt, maxw):
    words = str(text).split()
    lines, cur = [], ""
    for word in words:
        cand = (cur + " " + word).strip()
        if not cur or fnt.getlength(ar(cand)) <= maxw:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def _gradient():
    im = Image.new("RGB", (W, H), CREAM_TOP)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(CREAM_TOP[i] * (1 - t) + CREAM_BOT[i] * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return im


def _header(d, lesson, lang, index, total):
    d.rectangle([0, 0, W, 96], fill=GREEN)
    d.rectangle([0, 96, W, 101], fill=GOLD)
    # brand mark
    d.ellipse([28, 24, 76, 72], fill=GOLD)
    d.polygon([(44, 38), (44, 58), (62, 48)], fill=GREEN)
    d.text((92, 22), ar(lang.get("name_ar", "")), font=font(32, True), fill=WHITE)
    d.text((94, 64), "%s · %s" % (lang.get("name_native", ""), lang.get("level", "")),
           font=font(18), fill=(178, 204, 194))
    # right side: lesson counter
    right = "%s / %s" % (index, total)
    d.text((W - 32 - font(20).getlength(right), 38), right, font=font(20), fill=(190, 214, 204))
    lid = lesson.get("id", "")
    d.text((W - 32 - font(18).getlength(lid), 66), lid, font=font(18), fill=(150, 180, 168))


def _board(d):
    d.rounded_rectangle([44, 128, 884, 664], radius=26, fill=BOARD,
                        outline=(226, 222, 210), width=2)
    d.rectangle([44, 128, 884, 138], fill=GOLD)


def _footer(d, text):
    d.text((64, 678), ar(text), font=font(17), fill=MUTED)


def teacher_layers():
    """Draw the teacher once, at full canvas size.

    Returns (base, mouth_open, eyes_closed) as RGBA images the size of the frame,
    so the encoder can overlay the mouth and blink without any repositioning.
    """
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    cx = 1064
    # --- shadow under the figure
    d.ellipse([cx - 120, 690, cx + 120, 716], fill=(0, 0, 0, 26))
    # --- lower body (long skirt)
    d.rounded_rectangle([cx - 74, 520, cx + 74, 700], radius=28, fill=SCARF_DK)
    # --- tunic
    d.rounded_rectangle([cx - 84, 330, cx + 84, 560], radius=34, fill=TUNIC)
    # --- shoulders
    d.ellipse([cx - 96, 322, cx - 30, 400], fill=TUNIC)
    d.ellipse([cx + 30, 322, cx + 96, 400], fill=TUNIC)
    # --- collar
    d.polygon([(cx - 26, 330), (cx + 26, 330), (cx, 372)], fill=(236, 238, 234))
    # --- left arm down
    d.rounded_rectangle([cx - 104, 350, cx - 70, 520], radius=18, fill=TUNIC)
    d.ellipse([cx - 106, 508, cx - 68, 544], fill=SKIN)
    # --- right arm raised, holding a pointer
    d.rounded_rectangle([cx + 62, 330, cx + 96, 430], radius=18, fill=TUNIC)
    d.rounded_rectangle([cx + 88, 372, cx + 150, 400], radius=16, fill=TUNIC)
    d.ellipse([cx + 140, 366, cx + 174, 402], fill=SKIN)
    d.line([(cx + 168, 384), (cx + 196, 300)], fill=(150, 106, 62), width=7)
    # --- neck
    d.rounded_rectangle([cx - 22, 292, cx + 22, 340], radius=12, fill=SKIN_DK)
    # --- scarf back
    d.ellipse([cx - 92, 148, cx + 92, 348], fill=SCARF)
    d.polygon([(cx - 92, 250), (cx - 108, 470), (cx - 40, 470), (cx - 56, 250)], fill=SCARF)
    d.polygon([(cx + 92, 250), (cx + 108, 470), (cx + 40, 470), (cx + 56, 250)], fill=SCARF)
    # --- face
    d.ellipse([cx - 62, 174, cx + 62, 322], fill=SKIN)
    # --- scarf front band
    d.ellipse([cx - 70, 158, cx + 70, 232], fill=SCARF)
    d.rectangle([cx - 70, 196, cx + 70, 232], fill=SCARF)
    d.ellipse([cx - 66, 150, cx + 66, 214], fill=SCARF)
    # --- brows
    d.line([(cx - 44, 236), (cx - 18, 232)], fill=HAIR, width=5)
    d.line([(cx + 18, 232), (cx + 44, 236)], fill=HAIR, width=5)
    # --- eyes
    for ex in (cx - 30, cx + 30):
        d.ellipse([ex - 11, 246, ex + 11, 268], fill=WHITE)
        d.ellipse([ex - 6, 250, ex + 6, 264], fill=(58, 44, 40))
        d.ellipse([ex - 2, 251, ex + 3, 256], fill=WHITE)
    # --- nose
    d.arc([cx - 8, 262, cx + 8, 282], start=20, end=160, fill=SKIN_DK, width=3)
    # --- blush
    d.ellipse([cx - 56, 276, cx - 34, 292], fill=(232, 168, 150, 120))
    d.ellipse([cx + 34, 276, cx + 56, 292], fill=(232, 168, 150, 120))
    # --- closed mouth
    d.arc([cx - 16, 276, cx + 16, 300], start=10, end=170, fill=(150, 74, 74), width=4)

    mouth = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dm = ImageDraw.Draw(mouth)
    dm.ellipse([cx - 15, 282, cx + 15, 302], fill=MOUTH)
    dm.ellipse([cx - 9, 292, cx + 9, 301], fill=(196, 96, 100))

    eyes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    de = ImageDraw.Draw(eyes)
    for ex in (cx - 30, cx + 30):
        de.ellipse([ex - 12, 244, ex + 12, 270], fill=SKIN)
        de.line([(ex - 11, 258), (ex + 11, 258)], fill=(70, 50, 46), width=4)
    return base, mouth, eyes


_LAYERS = None


def render_assets():
    global _LAYERS
    if _LAYERS is None:
        _LAYERS = teacher_layers()
    return _LAYERS


def render_card(block, lesson, lang, index, total):
    """Return an RGB card image for one block."""
    im = _gradient()
    d = ImageDraw.Draw(im)
    _header(d, lesson, lang, index, total)
    _board(d)
    kind = block.get("card", "board")
    onscreen = block.get("onscreen") or ""
    heading = block.get("heading") or ""
    bx0, bx1 = 84, 844          # board inner width
    maxw = bx1 - bx0

    if kind == "title":
        f_t = font(62, True)
        lines = wrap(onscreen, f_t, maxw)
        lh = 84
        block_h = len(lines) * lh + (70 if block.get("sub") else 0)
        y = 396 - block_h / 2
        for ln in lines:
            t = ar(ln)
            d.text(((44 + 884) / 2 - f_t.getlength(t) / 2, y), t, font=f_t, fill=GREEN)
            y += lh
        sub = block.get("sub") or ""
        if sub:
            s = ar(sub)
            d.text(((44 + 884) / 2 - font(30).getlength(s) / 2, y - 6), s,
                   font=font(30), fill=MUTED)
            y += 44
        d.rectangle([(44 + 884) / 2 - 70, y + 6, (44 + 884) / 2 + 70, y + 13], fill=GOLD)

    elif kind == "letter":
        big = block.get("big") or onscreen
        f_big = font(140, True)
        t = big
        d.text(((44 + 884) / 2 - f_big.getlength(t) / 2, 150), t, font=f_big, fill=GREEN)
        y = 372
        if heading:
            h = ar(heading)
            d.text(((44 + 884) / 2 - font(34, True).getlength(h) / 2, y), h,
                   font=font(34, True), fill=INK)
            y += 56
        for ln in wrap(onscreen, font(30), maxw)[:4]:
            t2 = ar(ln)
            d.text(((44 + 884) / 2 - font(30).getlength(t2) / 2, y), t2, font=font(30), fill=INK)
            y += 44

    elif kind == "wordlist":
        if heading:
            d.text((bx0, 150), ar(heading), font=font(34, True), fill=GREEN)
        rows = block.get("rows") or []
        y = 214
        for i, row in enumerate(rows[:6]):
            if i % 2 == 0:
                d.rounded_rectangle([bx0 - 12, y - 8, bx1 + 8, y + 62], radius=14,
                                    fill=(246, 249, 246))
            word = row.get("word", "")
            tr = ar(row.get("tr", ""))
            d.text((bx0 + 8, y + 2), word, font=font(34, True), fill=GREEN)
            d.text((bx1 - 22 - font(28).getlength(tr), y + 8), tr, font=font(28), fill=INK)
            y += 78

    elif kind == "quiz":
        d.text((bx0, 150), ar(heading or "سؤال"), font=font(32, True), fill=GOLD)
        y = 206
        for ln in wrap(onscreen, font(34, True), maxw)[:3]:
            d.text((bx0, y), ar(ln), font=font(34, True), fill=INK)
            y += 52
        y += 10
        for i, opt in enumerate((block.get("options") or [])[:4]):
            d.rounded_rectangle([bx0, y, bx1 - 40, y + 58], radius=14,
                                fill=(240, 245, 241), outline=(206, 216, 210), width=2)
            d.text((bx0 + 16, y + 10), ["أ", "ب", "ج", "د"][i] + ")", font=font(24, True), fill=GOLD)
            d.text((bx1 - 60 - font(26).getlength(ar(opt)), y + 12), ar(opt),
                   font=font(26), fill=INK)
            y += 70

    else:  # board
        if heading:
            d.text((bx0, 152), ar(heading), font=font(36, True), fill=GREEN)
        y = 216
        lines = wrap(onscreen, font(33), maxw)
        for ln in lines[:11]:
            d.text((bx0, y), ar(ln), font=font(33), fill=INK)
            y += 44

    base, _mouth, _eyes = render_assets()
    im = im.convert("RGBA")
    im.alpha_composite(base)
    _footer(d, "")
    return im.convert("RGB")
