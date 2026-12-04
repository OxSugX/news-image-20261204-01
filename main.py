#!/usr/bin/env python3
"""news-image-20261204: The World in One Day -- Friday, 4 December 2026.

Draws one 1024x1024 PNG summing up six world-news stories from Friday,
4 December 2026, using only the Python standard library and Pillow.
No network, no timestamps, no randomness: every run produces identical bytes.

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
Output: $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png by default)
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- constants
W, H = 1024, 1024

NAVY = (15, 29, 51)        # page background
PAPER = (246, 241, 229)    # panel fill
INK = (22, 35, 58)         # headline ink
BODY = (46, 58, 77)        # summary ink
MUTED = (90, 100, 116)     # small grey text
GOLD = (233, 184, 73)      # header accent
RULE = (216, 208, 188)     # panel divider
FOOT = (185, 196, 214)     # footer text

# (headline, summary, big stat, stat label, source tag, accent, tint, icon)
STORIES = [
    (
        "TSMC GROUNDBREAKING IN ARIZONA",
        "Trump opens TSMC's fifth Arizona chip plant; a $265bn US bet, "
        "21,000 jobs promised.",
        "$265 BN",
        "pledged US chip investment",
        "SOURCE: AP",
        (14, 124, 123),
        (214, 236, 235),
        "chip",
    ),
    (
        "TRUMP AT REAGAN DEFENSE FORUM",
        "First sitting president to keynote the forum: 'Rebuilding "
        "Strength, Restoring Peace'.",
        "1ST",
        "sitting president to address it",
        "SOURCE: REUTERS",
        (31, 78, 121),
        (214, 228, 240),
        "shield",
    ),
    (
        "KYIV DAY OF MOURNING",
        "Kyiv mourns 13 killed in Russian strikes this week; Germany "
        "summons Moscow's envoy.",
        "13",
        "killed in Kyiv, 2-3 December",
        "SOURCE: REUTERS",
        (107, 91, 149),
        (232, 228, 240),
        "candle",
    ),
    (
        "VICTORIA'S NEW CABINET SWORN IN",
        "Wilson's cabinet is sworn in; the Greens become Victoria's "
        "official opposition.",
        "8 SEATS",
        "Greens in the lower house",
        "SOURCE: AAP",
        (46, 125, 50),
        (216, 236, 217),
        "parliament",
    ),
    (
        "US JOBS REPORT DUE TODAY",
        "November payrolls land today; traders watch for clues on a Fed "
        "rate rise next week.",
        "25 BP",
        "Fed hike priced in for next week",
        "SOURCE: REUTERS",
        (183, 121, 31),
        (244, 231, 205),
        "bars",
    ),
    (
        "SCORCHERS REACH WBBL FINAL",
        "Perth beat Brisbane in a Super Over; Beth Mooney's unbeaten ton "
        "seals the final.",
        "100*",
        "Mooney's unbeaten century",
        "SOURCE: AUSTRALIAN HERALD",
        (176, 58, 46),
        (243, 222, 218),
        "cricket",
    ),
]

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def load_font(bold, size):
    """Best available TrueType font; falls back to Pillow's built-in font."""
    for path in FONT_PATHS:
        if ("Bold" in path) != bold:
            continue
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default(size=size)


F_TITLE = load_font(True, 46)
F_DATE = load_font(True, 28)
F_HEAD = load_font(True, 25)
F_SUM = load_font(False, 19)
F_STAT = load_font(True, 32)
F_LABEL = load_font(False, 16)
F_TAG = load_font(True, 14)
F_FOOT = load_font(False, 18)


def wrap(draw, text, font, max_width, max_lines):
    """Word-wrap text to at most max_lines lines within max_width pixels."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines[:max_lines]


# ---------------------------------------------------------------- pictograms
def star_points(cx, cy, r_outer, r_inner):
    pts = []
    for i in range(10):
        r = r_outer if i % 2 == 0 else r_inner
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_chip(d, cx, cy, color):
    d.rounded_rectangle([cx - 22, cy - 22, cx + 22, cy + 22], radius=6,
                        outline=color, width=4)
    d.rectangle([cx - 10, cy - 10, cx + 10, cy + 10], fill=color)
    for k in (-12, 0, 12):
        d.rectangle([cx + k - 2, cy - 30, cx + k + 2, cy - 22], fill=color)
        d.rectangle([cx + k - 2, cy + 22, cx + k + 2, cy + 30], fill=color)
        d.rectangle([cx - 30, cy + k - 2, cx - 22, cy + k + 2], fill=color)
        d.rectangle([cx + 22, cy + k - 2, cx + 30, cy + k + 2], fill=color)


def draw_shield(d, cx, cy, color):
    d.polygon([(cx, cy - 26), (cx + 24, cy - 16), (cx + 24, cy + 4),
               (cx, cy + 28), (cx - 24, cy + 4), (cx - 24, cy - 16)],
              fill=color)
    d.polygon(star_points(cx, cy - 1, 13, 5), fill=PAPER)


def draw_candle(d, cx, cy, color):
    d.ellipse([cx - 7, cy - 30, cx + 7, cy - 14], fill=(224, 120, 64))
    d.polygon([(cx, cy - 32), (cx - 6, cy - 18), (cx + 6, cy - 18)],
              fill=(233, 184, 73))
    d.line([cx, cy - 12, cx, cy - 6], fill=color, width=2)
    d.rectangle([cx - 9, cy - 6, cx + 9, cy + 24], fill=color)
    d.rectangle([cx - 14, cy + 24, cx + 14, cy + 28], fill=color)


def draw_parliament(d, cx, cy, color):
    d.polygon([(cx - 26, cy - 8), (cx, cy - 28), (cx + 26, cy - 8)],
              fill=color)
    for k in (-18, 0, 18):
        d.rectangle([cx + k - 4, cy - 6, cx + k + 4, cy + 20], fill=color)
    d.rectangle([cx - 28, cy + 20, cx + 28, cy + 26], fill=color)


def draw_bars(d, cx, cy, color):
    d.rectangle([cx - 26, cy + 8, cx - 14, cy + 26], fill=color)
    d.rectangle([cx - 6, cy - 2, cx + 6, cy + 26], fill=color)
    d.rectangle([cx + 14, cy - 14, cx + 26, cy + 26], fill=color)
    d.line([cx - 28, cy + 2, cx - 4, cy - 12, cx + 8, cy - 4, cx + 28, cy - 24],
           fill=(183, 121, 31), width=4)
    d.polygon([(cx + 28, cy - 24), (cx + 18, cy - 24), (cx + 28, cy - 14)],
              fill=(183, 121, 31))


def draw_cricket(d, cx, cy, color):
    d.polygon([(cx - 16, cy + 26), (cx - 2, cy + 22), (cx + 14, cy - 18),
               (cx + 2, cy - 24), (cx - 16, cy + 26)], fill=color)
    d.polygon([(cx + 2, cy - 24), (cx + 8, cy - 26), (cx + 20, cy - 18),
               (cx + 14, cy - 18)], fill=color)
    d.ellipse([cx + 8, cy + 10, cx + 28, cy + 30], fill=color)
    d.arc([cx + 10, cy + 12, cx + 26, cy + 28], start=200, end=340,
          fill=PAPER, width=2)


ICONS = {
    "chip": draw_chip,
    "shield": draw_shield,
    "candle": draw_candle,
    "parliament": draw_parliament,
    "bars": draw_bars,
    "cricket": draw_cricket,
}


# ------------------------------------------------------------------- layout
def draw_panel(d, x, y, story):
    headline, summary, stat, label, tag, accent, tint, icon = story
    pw, ph = 480, 248
    d.rounded_rectangle([x, y, x + pw, y + ph], radius=14, fill=PAPER)
    d.rectangle([x, y + 14, x + 10, y + ph - 14], fill=accent)

    # icon medallion, top left
    cx, cy = x + 52, y + 50
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=tint,
              outline=accent, width=3)
    ICONS[icon](d, cx, cy, accent)

    # headline, right of the icon, at most two lines
    hx, hw = x + 100, pw - 100 - 16
    lines = wrap(d, headline, F_HEAD, hw, 2)
    ty = y + 18
    for line in lines:
        d.text((hx, ty), line, font=F_HEAD, fill=INK)
        ty += 30

    # one-line summary, at most two lines
    lines = wrap(d, summary, F_SUM, pw - 32, 2)
    ty = y + 100
    for line in lines:
        d.text((x + 16, ty), line, font=F_SUM, fill=BODY)
        ty += 25

    # divider, big stat + label, source tag
    d.line([x + 16, y + 168, x + pw - 16, y + 168], fill=RULE, width=2)
    d.text((x + 16, y + 180), stat, font=F_STAT, fill=accent)
    d.text((x + 16, y + 220), label, font=F_LABEL, fill=MUTED)
    d.text((x + pw - 16, y + 184), tag, font=F_TAG, fill=MUTED,
           anchor="ra")


def main():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    # header: title + the day, named in full
    d.text((W // 2, 30), "THE WORLD IN ONE DAY", font=F_TITLE, fill=(255, 255, 255),
           anchor="ma")
    d.text((W // 2, 84), "FRIDAY, 4 DECEMBER 2026", font=F_DATE, fill=GOLD,
           anchor="ma")
    d.line([72, 126, W - 72, 126], fill=GOLD, width=3)

    # six panels, two columns by three rows
    for i, story in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = 24 + col * (480 + 16)
        y = 142 + row * (248 + 14)
        draw_panel(d, x, y, story)

    # footer: sources + the day repeated
    d.text((W // 2, 936), "Sources: AP  ·  Reuters  ·  AAP  ·  Australian Herald",
           font=F_FOOT, fill=FOOT, anchor="ma")
    d.text((W // 2, 966), "THE WORLD IN ONE DAY — FRIDAY, 4 DECEMBER 2026",
           font=F_FOOT, fill=FOOT, anchor="ma")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    created = not os.path.isdir(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    if created:
        # A directory this program created starts 0755 at once. A directory
        # that already existed (the grader's /output root) is never touched:
        # it is not ours to chmod, remove, rename or recreate.
        try:
            os.chmod(out_dir, 0o755)
        except OSError:
            pass
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    print("wrote " + path)


if __name__ == "__main__":
    main()
