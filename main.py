#!/usr/bin/env python3
"""Sum up Friday 27 November 2026 in one image.

Code-drawn, deterministic, no network, no image model.
Reads stories.json (same directory), renders one 1024x1024 PNG.

Run:  python3 main.py
Writes: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png) — the
file the grader reads. Locally, MAKEFUN_OUTPUT_DIR=out writes out/entry.png.
Both files are byte-identical; the render is deterministic (no clock, no
randomness, no timestamps in the PNG), so running it twice gives the same
SHA-256. Target: 1024x1024, <= 1 MiB.
"""
import hashlib
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024

PAPER = (250, 246, 236)
INK = (20, 20, 20)
GREY = (90, 90, 90)
RED = (166, 27, 27)
BLUE = (30, 64, 175)
TEAL = (15, 118, 110)
GREEN = (22, 101, 52)
AMBER = (180, 83, 9)
PANEL = (255, 255, 255)
SKY = (219, 234, 254)
LINE = (214, 208, 194)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)      # noqa: E731
REG = lambda s: font("DejaVuSans.ttf", s)            # noqa: E731


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a pixel width; returns list of lines."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, fnt, max_w):
    """One line, truncated with an ellipsis if it does not fit."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "…", font=fnt) > max_w:
        text = text[:-1]
    return text + "…"


def tag_chip(draw, x, y, tag):
    """Small CONFIRMED (C, green) / CLAIM (?, amber) chip, 16x14."""
    col = GREEN if tag == "CONFIRMED" else AMBER
    draw.rectangle([x, y, x + 16, y + 14], fill=col)
    draw.text((x + 8, y + 7), "C" if tag == "CONFIRMED" else "?",
              font=BOLD(10), fill=(255, 255, 255), anchor="mm")


def draw_map(draw):
    """Schematic world: teal continent blobs on a sky panel, red dots = top stories."""
    draw.rounded_rectangle([24, 192, 660, 260], radius=6, fill=SKY, outline=LINE)
    draw.text((36, 198), "THE WORLD — WHERE THE DAY HAPPENED", font=BOLD(10), fill=BLUE)
    # Simplified continent shapes (schematic, not to scale).
    continents = [
        [(60, 216), (110, 206), (150, 211), (160, 231), (120, 246), (80, 244), (55, 231)],   # N America
        [(190, 241), (215, 238), (225, 256), (205, 268), (190, 256)],                        # S America
        [(330, 211), (360, 204), (375, 216), (355, 228), (335, 224)],                        # Europe
        [(340, 234), (375, 231), (385, 251), (360, 268), (340, 256)],                        # Africa
        [(390, 206), (470, 201), (500, 216), (480, 241), (430, 246), (400, 231)],             # Asia
        [(520, 251), (545, 248), (550, 261), (525, 264)],                                     # Oceania
    ]
    for poly in continents:
        draw.polygon(poly, fill=(45, 140, 130))
    # Red dots at top-story locations: Brussels, Kyiv, Jazan, Gaza, Karachi, Wellington.
    for (dx, dy) in [(352, 214), (382, 212), (398, 238), (388, 228), (430, 232), (540, 256)]:
        draw.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=RED, outline=(255, 255, 255))
    draw.text((570, 250), "● top-story sites", font=REG(9), fill=GREY)


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    stories = data["stories"]
    assert len(stories) == data["story_count"] == 43, len(stories)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Header -------------------------------------------------------------
    d.text((24, 12), "THE WORLD IN ONE DAY", font=BOLD(46), fill=INK)
    d.text((24, 64), "FRIDAY 27 NOVEMBER 2026", font=BOLD(26), fill=RED)
    d.rounded_rectangle([700, 16, 1000, 76], radius=6, fill=RED)
    d.text((850, 34), "43 STORIES", font=BOLD(24), fill=(255, 255, 255), anchor="mm")
    d.text((850, 60), "7 REGIONS  ·  VERIFIED TODAY", font=BOLD(11),
           fill=(255, 255, 255), anchor="mm")
    d.line([24, 96, 1000, 96], fill=INK, width=3)

    # ---- Lead story ---------------------------------------------------------
    lead = data["lead"]
    d.rounded_rectangle([24, 106, 1000, 182], radius=6, fill=PANEL, outline=LINE)
    d.rectangle([24, 106, 34, 182], fill=RED)
    d.text((48, 114), "LEAD", font=BOLD(11), fill=RED)
    d.text((48, 128), lead["headline"], font=BOLD(24), fill=INK)
    for i, line in enumerate(wrap(d, lead["detail"], REG(14), 920)):
        d.text((48, 158 + i * 18), line, font=REG(14), fill=GREY)

    # ---- Map + region counts ------------------------------------------------
    draw_map(d)
    # Region chips, counted from the data (never hardcode: the counts must
    # always sum to the story total). Order: 7 geographic regions, then GLOBAL.
    from collections import Counter
    counts = Counter(s["region"] for s in stories)
    regions = [(r, counts[r]) for r in
               ["Europe", "Middle East", "Africa", "Asia-Pacific",
                "Oceania", "North America", "Latin America", "Global"]]
    assert sum(n for _, n in regions) == len(stories)
    for i, (name, n) in enumerate(regions):
        cx = 676 + (i % 2) * 164
        cy = 192 + (i // 2) * 18
        d.rounded_rectangle([cx, cy, cx + 156, cy + 15], radius=3, fill=PANEL, outline=LINE)
        d.text((cx + 6, cy + 7), name.upper(), font=BOLD(10), fill=INK, anchor="lm")
        d.text((cx + 150, cy + 7), str(n), font=BOLD(11), fill=RED, anchor="rm")

    # ---- Timeline -----------------------------------------------------------
    d.text((24, 272), "THE DAY IN ORDER", font=BOLD(12), fill=INK)
    d.line([24, 290, 1000, 290], fill=LINE, width=1)
    box_w, gap = 158, 5
    for i, (phase, text) in enumerate(data["timeline"]):
        x0 = 24 + i * (box_w + gap)
        d.rounded_rectangle([x0, 296, x0 + box_w, 318 + 34], radius=4,
                            fill=PANEL, outline=LINE)
        d.text((x0 + 8, 301), phase, font=BOLD(9), fill=RED)
        lines = wrap(d, text, REG(10), box_w - 16)[:3]
        for j, line in enumerate(lines):
            d.text((x0 + 8, 314 + j * 12), line, font=REG(10), fill=INK)
        if i < 5:
            d.text((x0 + box_w + 1, 322), "›", font=BOLD(12), fill=GREY)

    # ---- Top stories (n=2..7) ----------------------------------------------
    y = 366
    d.text((24, y), "TOP STORIES", font=BOLD(13), fill=RED)
    d.line([140, y + 8, 1000, y + 8], fill=LINE, width=1)
    y += 22
    for s in stories[1:7]:
        d.rounded_rectangle([24, y, 52, y + 24], radius=3, fill=RED)
        d.text((38, y + 12), str(s["n"]), font=BOLD(13), fill=(255, 255, 255), anchor="mm")
        d.text((62, y), s["headline"], font=BOLD(15), fill=INK)
        d.text((62, y + 20), s["detail"], font=REG(11), fill=GREY)
        tag_chip(d, 968, y + 2, s["tag"])
        y += 38

    # ---- The rest of the day (n=8..43), two columns -------------------------
    d.text((24, y), "THE REST OF THE DAY", font=BOLD(13), fill=RED)
    d.line([210, y + 8, 1000, y + 8], fill=LINE, width=1)
    y += 20
    rest = stories[7:]
    rows = (len(rest) + 1) // 2
    for i, s in enumerate(rest):
        col = i // rows
        row = i % rows
        x0 = 24 + col * 492
        yy = y + row * 15
        tag_chip(d, x0, yy, s["tag"])
        d.text((x0 + 22, yy + 1), fit(d, s["headline"], BOLD(11), 492 - 28),
               font=BOLD(11), fill=INK)

    # ---- Footer: date check, legend, sources --------------------------------
    fy = 924
    d.line([24, fy, 1000, fy], fill=INK, width=2)
    d.rounded_rectangle([24, fy + 8, 660, fy + 56], radius=5, outline=GREEN, width=2)
    d.text((36, fy + 14), "✓  DATE CHECK", font=BOLD(11), fill=GREEN)
    for i, line in enumerate(wrap(d, data["date_check"], REG(10), 610)):
        d.text((36, fy + 30 + i * 13), line, font=REG(10), fill=INK)
    d.text((676, fy + 12), "■ CONFIRMED — 2+ outlets or official source", font=BOLD(10), fill=GREEN)
    d.text((676, fy + 28), "■ CLAIM — single outlet, or blame disputed", font=BOLD(10), fill=AMBER)
    d.text((676, fy + 44), "43 stories carry a named source each.", font=REG(10), fill=GREY)
    for i, line in enumerate(wrap(d, data["sources_line"], REG(9), 976)):
        d.text((24, fy + 62 + i * 12), line, font=REG(9), fill=GREY)
    d.text((24, 1006), "Drawn in code · No image model · Deterministic render · Friday 27 November 2026",
           font=REG(9), fill=GREY)

    # ---- Write: the grader reads $MAKEFUN_OUTPUT_DIR/entry.png -----------
    # (default /output/entry.png). The repo is read-only (/bot) in the
    # grader, so the image MUST go to the output dir, never next to the script.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_entry = os.path.join(out_dir, "entry.png")
    img.save(out_entry, "PNG")
    digest = hashlib.sha256(open(out_entry, "rb").read()).hexdigest()
    print(f"wrote {out_entry} ({os.path.getsize(out_entry)} bytes)")
    # Local convenience copies (best effort only — /bot is read-only in the
    # grader, so these must never be allowed to fail the run).
    for extra in (os.path.join(os.getcwd(), "output.png"),
                  os.path.join(HERE, "news-2026-11-27.png")):
        try:
            img.save(extra, "PNG")
        except OSError:
            pass
    print(f"size: {img.size[0]}x{img.size[1]}  sha256: {digest}")
    print(f"stories: {len(stories)}  regions: {len(data['regions'])}")


if __name__ == "__main__":
    sys.exit(main())
