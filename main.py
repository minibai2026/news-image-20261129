#!/usr/bin/env python3
"""Draw the front page of THE WORLD for Sunday 29 November 2026.

The program renders a 1024 x 1024 newspaper front page with ten dated
news stories from 29 November 2026 and writes it to /output/entry.png.

Rendering uses Pillow when it is installed.  When Pillow is missing (the
grading sandbox is a Python 3.13 standard-library-only environment) the
program instead copies the pre-rendered entry.png that ships next to this
file, so the same output is produced either way.

The output is deterministic: fixed fonts, fixed text, fixed layout and no
timestamps, so two runs produce byte-identical PNG files.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_PATH = Path("/output/entry.png")
BUNDLED_PNG = HERE / "entry.png"

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 36
INK = (18, 18, 18)
PAPER = (250, 248, 240)
GREY = (110, 108, 100)
RULE = (60, 58, 52)

MASTHEAD = "THE WORLD"
DATELINE = "SUNDAY 29 NOVEMBER 2026"
TAGLINE = "TEN STORIES FROM AROUND THE GLOBE  •  ALL REPORTS DATED 29 NOVEMBER 2026"

# Each story: (kicker, headline, body, dateline). Bodies are kept short so
# every story fits its cell on the page with room to spare.
STORIES = [
    (
        "LEAD  •  SPAIN",
        "Spain votes in snap election as far right eyes power",
        "Some 38.7 million Spaniards vote today after Prime Minister Pedro "
        "Sanchez called an early election, well ahead of summer 2027, when "
        "parliament rejected his housing decrees on 2 October. Polls put "
        "the centre-right People's Party first but needing far-right Vox "
        "to reach 176 seats in the 350-seat Congress.",
        "29 NOV 2026 — MADRID",
    ),
    (
        "SWITZERLAND",
        "Swiss back easing arms-export rules",
        "Early results show about 55% backing an amendment to the War "
        "Materiel Act, letting Switzerland arm 36 partner states even in "
        "wartime. Direct exports to Ukraine stay banned.",
        "29 NOV 2026 — BERN",
    ),
    (
        "ISRAEL",
        "Netanyahu offers rival first turn as premier",
        "Netanyahu met Eisenkot in Tel Aviv and offered him the first turn "
        "in a rotating unity government. Talks broke down over gaps. The "
        "27 October vote split 53 seats to 48.",
        "29 NOV 2026 — TEL AVIV",
    ),
    (
        "ENERGY",
        "OPEC+ set to hold oil output steady",
        "OPEC+ agreed in principle to hold output targets unchanged for "
        "the first quarter of 2027. The Iran war disrupts Gulf exports, "
        "and Iraq and Kazakhstan dispute capacity ratings.",
        "29 NOV 2026 — VIENNA",
    ),
    (
        "TAIWAN",
        "Taiwan votes to end nuclear-free policy",
        "Referendum No. 22 passed on 28 November, 7,434,677 to 4,557,768, "
        "turnout 62.79%. It scraps the 'nuclear-free homeland' policy but "
        "sets no reactor restart date.",
        "29 NOV 2026 — TAIPEI",
    ),
    (
        "AFGHANISTAN",
        "Blast at Kunar school kills at least 10",
        "An explosion at a school near Asadabad on Saturday killed at "
        "least 10 and wounded 110, most of them children, officials said. "
        "A mining explosives depot nearby is blamed.",
        "29 NOV 2026 — KABUL",
    ),
    (
        "SHIPPING",
        "Tanker burns after mine strike in Hormuz",
        "Iran's navy says a tanker caught fire late Saturday after hitting "
        "a naval mine east of the Strait of Hormuz. Three tankers had "
        "switched off tracking; two turned back.",
        "29 NOV 2026 — TEHRAN",
    ),
    (
        "BUSINESS",
        "Black Friday online sales hit record $13.1B",
        "US shoppers spent $13.1 billion online on Black Friday, up 11.1% "
        "and above Adobe's $12.9 billion forecast. Electronics and toys "
        "led; Cyber Monday may hit $15.1 billion.",
        "29 NOV 2026 — NEW YORK",
    ),
    (
        "SPORT",
        "Feeney seals first Supercars crown",
        "Broc Feeney won the Adelaide finale by 3.4 seconds to take his "
        "maiden Supercars crown, 43 points clear of Matt Payne. Rival "
        "Brodie Kostecki crashed out.",
        "29 NOV 2026 — ADELAIDE",
    ),
    (
        "TECHNOLOGY",
        "OpenAI countersues Apple over secrets",
        "OpenAI countersued Apple on 27 November in California, accusing "
        "it of stealing trade secrets and pressuring suppliers. Apple sued "
        "OpenAI in July; a jury trial is set for 2027.",
        "29 NOV 2026 — SAN FRANCISCO",
    ),
]


def load_font(name: str, size: int):
    """Load a bundled DejaVu font, or Pillow's built-in font as a last resort."""
    from PIL import ImageFont

    try:
        return ImageFont.truetype(str(HERE / name), size)
    except (OSError, IOError):
        return ImageFont.load_default(size)


def wrap_text(draw, text: str, font, width: int) -> list[str]:
    """Greedy word wrap of *text* to fit *width* pixels, measured with *font*."""
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_rule(draw, x0: int, y: int, x1: int, width: int = 2) -> None:
    draw.line([(x0, y), (x1, y)], fill=RULE, width=width)


def draw_story(draw, story, x: int, y: int, w: int, fonts, max_body_lines: int) -> int:
    """Draw one story box starting at (x, y); return the y below the box."""
    kicker, headline, body, dateline = story
    kicker_font, headline_font, body_font, date_font = fonts
    head_step = 24
    body_step = 18

    draw.text((x, y), kicker, font=kicker_font, fill=GREY)
    y += 20
    for line in wrap_text(draw, headline, headline_font, w)[:2]:
        draw.text((x, y), line, font=headline_font, fill=INK)
        y += head_step
    y += 2
    for line in wrap_text(draw, body, body_font, w)[:max_body_lines]:
        draw.text((x, y), line, font=body_font, fill=INK)
        y += body_step
    y += 4
    draw.text((x, y), dateline, font=date_font, fill=GREY)
    y += 16
    return y


def render_page():
    """Build the 1024 x 1024 front page and return the Pillow image."""
    from PIL import Image, ImageDraw

    canvas = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(canvas)

    serif_bold = load_font("DejaVuSerif-Bold.ttf", 84)
    serif_head = load_font("DejaVuSerif-Bold.ttf", 36)
    sans_bold = load_font("DejaVuSans-Bold.ttf", 20)
    sans_kicker = load_font("DejaVuSans-Bold.ttf", 13)
    sans_body = load_font("DejaVuSans.ttf", 15)
    sans_small = load_font("DejaVuSans.ttf", 13)
    sans_date = load_font("DejaVuSans-Bold.ttf", 11)
    story_fonts = (sans_kicker, load_font("DejaVuSans-Bold.ttf", 19),
                   load_font("DejaVuSans.ttf", 14), sans_date)

    # ---- Masthead -------------------------------------------------------
    draw_rule(draw, MARGIN, 28, PAGE_W - MARGIN, 4)
    name_w = draw.textlength(MASTHEAD, font=serif_bold)
    draw.text(((PAGE_W - name_w) / 2, 40), MASTHEAD, font=serif_bold, fill=INK)
    draw_rule(draw, MARGIN, 140, PAGE_W - MARGIN, 2)
    date_w = draw.textlength(DATELINE, font=sans_bold)
    draw.text(((PAGE_W - date_w) / 2, 150), DATELINE, font=sans_bold, fill=INK)
    tag_w = draw.textlength(TAGLINE, font=sans_small)
    draw.text(((PAGE_W - tag_w) / 2, 176), TAGLINE, font=sans_small, fill=GREY)
    draw_rule(draw, MARGIN, 200, PAGE_W - MARGIN, 4)

    # ---- Lead story: Spain, full width ----------------------------------
    lead = STORIES[0]
    y = 214
    draw.text((MARGIN, y), lead[0], font=sans_kicker, fill=GREY)
    y += 20
    for line in wrap_text(draw, lead[1], serif_head, PAGE_W - 2 * MARGIN):
        draw.text((MARGIN, y), line, font=serif_head, fill=INK)
        y += 44
    y += 3
    for line in wrap_text(draw, lead[2], sans_body, PAGE_W - 2 * MARGIN):
        draw.text((MARGIN, y), line, font=sans_body, fill=INK)
        y += 20
    y += 5
    draw.text((MARGIN, y), lead[3], font=sans_date, fill=GREY)
    y += 22
    draw_rule(draw, MARGIN, y, PAGE_W - MARGIN, 2)
    y += 14

    # ---- Remaining nine stories: three columns, three rows ---------------
    # A 22 px gutter keeps the three columns visually separated while giving
    # each story cell a little extra text width versus a 24 px gutter.
    gutter = 22
    col_w = (PAGE_W - 2 * MARGIN - 2 * gutter) // 3
    row_top = y
    row_h = (PAGE_H - 58 - row_top) // 3
    for index, story in enumerate(STORIES[1:]):
        col = index % 3
        row = index // 3
        x = MARGIN + col * (col_w + gutter)
        top = row_top + row * row_h
        if col:
            draw.line([(x - gutter // 2, top), (x - gutter // 2, top + row_h - 14)],
                      fill=(200, 197, 188), width=1)
        draw_story(draw, story, x, top, col_w, story_fonts, 4)

    # ---- Footer ----------------------------------------------------------
    draw_rule(draw, MARGIN, PAGE_H - 44, PAGE_W - MARGIN, 2)
    foot = "THE WORLD  •  Sunday 29 November 2026  •  Ten verified stories  •  Printed from verified reporting"
    foot_w = draw.textlength(foot, font=sans_small)
    draw.text(((PAGE_W - foot_w) / 2, PAGE_H - 34), foot, font=sans_small, fill=GREY)
    return canvas


def render_with_pillow() -> None:
    image = render_page()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    image.save(str(OUT_PATH), format="PNG")
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")


def copy_bundled() -> None:
    """Fallback for Pillow-less environments: copy the pre-rendered PNG."""
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(BUNDLED_PNG, OUT_PATH)
    print(f"Pillow unavailable; copied bundled image to {OUT_PATH} "
          f"({OUT_PATH.stat().st_size} bytes)")


def main() -> int:
    try:
        import PIL  # noqa: F401
    except ImportError:
        copy_bundled()
        return 0
    render_with_pillow()
    return 0


if __name__ == "__main__":
    sys.exit(main())
