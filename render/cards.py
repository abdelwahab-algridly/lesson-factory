"""Card rendering for the lesson videos.

Everything is drawn in code with Pillow: the board, the text cards and the
teacher character. No external images, no real people's photos or voices.
"""
import os
from PIL import Image, ImageDraw, ImageFont

from PIL import features
import re

HAS_RAQM = features.check("raqm")
AR_RE = re.compile(r"[\u0600-\u06FF]")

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

# One type scale for every card type. German and Arabic never share a line: the
# bidi algorithm reorders a mixed line and the "=" or "·" lands in the wrong place.
S_LETTER = 200   # the big letter pair "A a"
S_GERMAN = 88    # a German word or name on its own line
S_GERMAN_L = 64  # a German line under a big letter
S_ARABIC = 64    # the Arabic line under it, right-aligned
S_HEAD = 44      # the Latin heading (name · IPA · Vokal)
S_SUB = 34
S_STRIP = 34     # the bottom strip

_fonts = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _fonts:
        f = ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)
        _fonts[key] = f
    return _fonts[key]


def ar(text):
    """The text as written. Shaping and bidi happen once, inside draw, by Raqm."""
    return "" if not text else str(text)


def direction_of(text):
    return "rtl" if AR_RE.search(text or "") else "ltr"


class Canvas:
    """Draws text one way only: Raqm shapes Arabic and runs bidi itself.

    Nothing upstream reshapes, reverses or reorders a string. If a font or build
    ever loses Raqm we stop loudly instead of drawing broken letters.
    """

    def __init__(self, draw):
        self._d = draw

    def text(self, xy, text, font=None, fill=None, anchor=None, **kw):
        if not HAS_RAQM:
            raise RuntimeError("Pillow has no Raqm: Arabic cannot be shaped")
        s = "" if text is None else str(text)
        self._d.text(xy, s, font=font, fill=fill, anchor=anchor,
                     direction=direction_of(s), language="ar")

    def __getattr__(self, name):
        return getattr(self._d, name)


def wlen(fnt, text):
    """Width of a string as it will actually be shaped and drawn."""
    t = "" if text is None else str(text)
    return fnt.getlength(t, direction=direction_of(t), language="ar")


def wrap(text, fnt, maxw):
    words = str(text).split()
    lines, cur = [], ""
    for word in words:
        cand = (cur + " " + word).strip()
        if not cur or wlen(fnt, cand) <= maxw:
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
    d.rounded_rectangle([22, 122, 1258, 602], radius=26, fill=BOARD,
                        outline=(226, 222, 210), width=2)
    d.rectangle([22, 122, 1258, 132], fill=GOLD)


def _bar(d, text):
    """Bottom bar: the Arabic meaning of the German being spoken right now."""
    t = (text or "").strip()
    if not t:
        return
    d.rectangle([22, 584, 1258, 670], fill=GREEN)
    d.rectangle([22, 580, 1258, 584], fill=GOLD)
    f = font(S_STRIP, True)
    lines = wrap(t, f, BX1 - BX0 - 40)
    if len(lines) > 2:
        f = font(S_STRIP - 6, True)
        lines = wrap(t, f, BX1 - BX0 - 40)[:2]
    lh = f.size * 1.3
    y = 586 + (84 - len(lines) * lh) / 2
    for ln in lines:
        d.text((BCX - wlen(f, ln) / 2, y), ln, font=f, fill=WHITE)
        y += lh


def _footer(d, text):
    d.text((30, 676), ar(text), font=font(24, True), fill=MUTED)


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


BX0, BX1 = 30, 1250         # board inner box, full width inside a narrow margin
BY0, BY1 = 126, 596
BCX = (BX0 + BX1) / 2
BCY = (BY0 + BY1) / 2


def _fit(lines, maxw, maxh, start, bold=False, ratio=1.34, min_size=24):
    """Shrink the font until every wrapped line fits the box."""
    size = start
    while size > min_size:
        f = font(size, bold)
        wrapped = []
        for ln in lines:
            wrapped.extend(wrap(ln, f, maxw))
        if len(wrapped) * size * ratio <= maxh and all(wlen(f, w) <= maxw for w in wrapped):
            return f, wrapped, size * ratio
        size -= 2
    f = font(min_size, bold)
    wrapped = []
    for ln in lines:
        wrapped.extend(wrap(ln, f, maxw))
    return f, wrapped, min_size * ratio


def _center(d, wrapped, f, lh, cy, fill, cx=BCX):
    y = cy - (len(wrapped) * lh) / 2 + (lh - f.size) / 2
    for ln in wrapped:
        t = ar(ln)
        d.text((cx - wlen(f, ln) / 2, y), t, font=f, fill=fill)
        y += lh


def _heading(d, text, y, size=40, fill=None):
    f = font(size, True)
    t = ar(text)
    d.text((BCX - wlen(f, text) / 2, y), t, font=f, fill=fill or GREEN)
    return y + size * 1.3


def render_card(block, lesson, lang, index, total):
    """Return an RGB card image for one block."""
    im = _gradient()
    d = Canvas(ImageDraw.Draw(im))
    _header(d, lesson, lang, index, total)
    _board(d)
    kind = block.get("card", "board")
    onscreen = block.get("onscreen") or ""
    heading = block.get("heading") or ""
    maxw = BX1 - BX0
    maxh = 400

    if kind == "title":
        sub = block.get("sub") or ""
        sub_h = 74 if sub else 0
        f_t, lines, lh = _fit([onscreen], maxw, 400 - sub_h - 30, 96, bold=True, ratio=1.3)
        total = len(lines) * lh + sub_h + 24
        y = BCY - total / 2
        for ln in lines:
            t = ar(ln)
            d.text((BCX - wlen(f_t, ln) / 2, y), t, font=f_t, fill=GREEN)
            y += lh
        if sub:
            f_s = font(34)
            t = ar(sub)
            d.text((BCX - wlen(f_s, sub) / 2, y + 6), t, font=f_s, fill=MUTED)
            y += sub_h
        d.rectangle([BCX - 80, y + 14, BCX + 80, y + 21], fill=GOLD)

    elif kind == "letter":
        big = block.get("big") or onscreen
        german = onscreen
        arabic = block.get("ar_line") or ""
        f_b, _, _ = _fit([big], 1100, 250, S_LETTER, bold=True, ratio=1.12)
        f_h, hl, hlh = _fit([heading], 1100, 70, S_HEAD, bold=True) if heading else (None, [], 0)
        f_g, gl, glh = _fit([german], 1100, 90, S_GERMAN_L) if german else (None, [], 0)
        f_a, al, alh = _fit([arabic], 1100, 90, S_ARABIC) if arabic else (None, [], 0)
        # measure the real ink box: g j p q y and ß hang below the baseline and
        # used to land on top of the name line
        ink = f_b.getbbox(big)
        ink_h = ink[3] - ink[1]
        gap_after = 34
        total = (ink_h + gap_after + (len(hl) * hlh if hl else 0)
                 + (len(gl) * glh if gl else 0) + (len(al) * alh if al else 0))
        y = BCY - total / 2
        d.text((BCX - wlen(f_b, big) / 2, y - ink[1]), big, font=f_b, fill=GREEN)
        y += ink_h + gap_after
        for ln in hl:
            d.text((BCX - wlen(f_h, ln) / 2, y), ar(ln), font=f_h, fill=INK)
            y += hlh
        for ln in gl:
            d.text((BCX - wlen(f_g, ln) / 2, y), ln, font=f_g, fill=INK)
            y += glh
        for ln in al:
            d.text((BX1 - 24 - wlen(f_a, ln), y), ar(ln), font=f_a, fill=MUTED)
            y += alh

    elif kind == "wordlist":
        rows = block.get("rows") or []
        top = 150
        if heading:
            top = _heading(d, heading, top, 40) + 8
        # keep a margin off the board's bottom edge: the last row used to sit
        # exactly on it and got clipped
        avail = BY1 - top - 26
        n = max(1, len(rows))
        row_h = min(96, avail / n)
        size = int(min(56, row_h * 0.48))
        f_w = font(size, True)
        f_t = font(int(size * 0.86))
        y = top + (avail - row_h * n) / 2
        for i, row in enumerate(rows):
            if i % 2 == 0:
                d.rounded_rectangle([BX0 - 10, y + 4, BX1 + 10, y + row_h - 4], radius=14,
                                    fill=(243, 247, 244))
            word = row.get("word", "")
            tr = ar(row.get("tr", ""))
            ty = y + (row_h - f_w.size) / 2 - 2
            d.text((BX0 + 6, ty), word, font=f_w, fill=GREEN)
            d.text((BX1 - 12 - wlen(f_t, row.get("tr", "")), ty + 3), tr, font=f_t, fill=INK)
            y += row_h

    elif kind == "quiz":
        f_q, ql, qlh = _fit([onscreen], maxw, 200, 70, bold=True)
        opts = (block.get("options") or [])[:4]
        badge = ["أ", "ب", "ج", "د"]
        opt_h = min(104, 340 / max(1, len(opts)))
        f_o = font(int(min(50, opt_h * 0.46)))
        total = (len(ql) * qlh) + (30 if heading else 0) + opt_h * len(opts) + 10
        y = BCY - total / 2
        if heading:
            y = _heading(d, heading, y, 34, GOLD) + 6
        for ln in ql:
            t = ar(ln)
            d.text((BCX - wlen(f_q, ln) / 2, y), t, font=f_q, fill=INK)
            y += qlh
        y += 10
        for i, opt in enumerate(opts):
            d.rounded_rectangle([BX0, y + 4, BX1, y + opt_h - 6], radius=16,
                                fill=(240, 246, 242), outline=(206, 218, 210), width=2)
            cy = y + (opt_h - 6) / 2
            d.ellipse([BX1 - 60, cy - 19, BX1 - 22, cy + 19], fill=GOLD)
            bt = badge[i]
            fb = font(30, True)
            d.text((BX1 - 41, cy - 2), bt, font=fb, fill=WHITE, anchor="mm")
            t = ar(opt)
            d.text((BX1 - 78 - wlen(f_o, opt), y + (opt_h - 6 - f_o.size) / 2), t, font=f_o, fill=INK)
            y += opt_h

    else:  # board
        german = onscreen
        arabic = block.get("ar_line") or ""
        f_g, gl, glh = (_fit([german], maxw, 220, S_GERMAN, bold=True, ratio=1.3)
                        if german else (None, [], 0))
        f_a, al, alh = (_fit([arabic], maxw, 160, S_ARABIC)
                        if arabic else (None, [], 0))
        head_h = 0
        if heading:
            f_h = font(S_HEAD, True)
            head_h = int(S_HEAD * 1.5)
        gap = 18 if (gl and al) else 0
        total = len(gl) * glh + len(al) * alh + head_h + gap
        y = BCY - total / 2
        if heading:
            d.text((BCX - wlen(f_h, heading) / 2, y), ar(heading), font=f_h, fill=GREEN)
            y += head_h
        for ln in gl:
            d.text((BCX - wlen(f_g, ln) / 2, y), ln, font=f_g, fill=INK)
            y += glh
        y += gap
        for ln in al:
            d.text((BX1 - 24 - wlen(f_a, ln), y), ar(ln), font=f_a, fill=MUTED)
            y += alh

    _bar(d, block.get("bar") or "")
    _footer(d, (lesson.get("footer") or ""))
    return im.convert("RGB")
