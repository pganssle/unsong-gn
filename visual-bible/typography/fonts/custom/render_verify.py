#!/usr/bin/env python3
"""Render v3 verification specimen for UnsongComic-Regular.ttf and UnsongComic-BoldItalic.ttf at 3x supersampling."""
import os
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
FONT_REG = str(BASE_DIR / "UnsongComic-Regular.ttf")
FONT_BI = str(BASE_DIR / "UnsongComic-BoldItalic.ttf")
SPECIMEN_OUT = str(BASE_DIR / "unsong-comic-specimen.png")


def _find_caption_font() -> str:
    override = os.environ.get("UNSONG_FONT_CAPTION")
    if override:
        return str(Path(override).expanduser())
    fallback: str | None = None
    for pattern in (
        "Futura Std:style=Book",
        "Futura:style=Book",
        "Futura:style=Regular",
        "Jost:style=Regular",
        "Liberation Sans:style=Regular",
        "DejaVu Sans:style=Book",
    ):
        proc = subprocess.run(
            ["fc-match", "--format=%{family}\t%{file}", pattern],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0 or "\t" not in proc.stdout:
            continue
        matched_families, _, matched_file = proc.stdout.strip().partition("\t")
        if not Path(matched_file).is_file():
            continue
        fallback = matched_file
        requested = pattern.split(":", 1)[0].strip().casefold()
        resolved = {name.strip().casefold() for name in matched_families.split(",") if name.strip()}
        if requested in resolved:
            return matched_file
    if fallback is not None:
        return fallback
    raise FileNotFoundError("No caption font found via fc-match or UNSONG_FONT_CAPTION")


FUTURA_BOOK = _find_caption_font()

INK = (34, 28, 22)
SS = 3


def draw_inline_runs(d, x, y, runs):
    """Draw inline (text, font) runs sequentially on one baseline."""
    cx = x
    for txt, fnt in runs:
        d.text((cx, y), txt, fill=INK, font=fnt)
        cx += fnt.getlength(txt)


def render_specimen():
    W, H = 1440, 1340
    im = Image.new("RGB", (W * SS, H * SS), (250, 246, 238))
    d = ImageDraw.Draw(im)

    f_title = ImageFont.truetype(FONT_REG, 46 * SS)
    f_sub = ImageFont.truetype(FUTURA_BOOK, 16 * SS)
    f_lg = ImageFont.truetype(FONT_REG, 36 * SS)
    f_md = ImageFont.truetype(FONT_REG, 26 * SS)
    f_md_bi = ImageFont.truetype(FONT_BI, 26 * SS)
    f_label = ImageFont.truetype(FUTURA_BOOK, 13 * SS)

    x0 = 60 * SS
    y = 42 * SS

    d.text((x0, y), "UNSONG COMiC v6  —  REGULAR & ", fill=INK, font=f_title)
    tw = f_title.getlength("UNSONG COMiC v6  —  REGULAR & ")
    d.text((x0 + tw, y), "BOLD iTALiC", fill=INK, font=ImageFont.truetype(FONT_BI, 46 * SS))
    y += 56 * SS
    d.text((x0, y), "v6 Full-Novel Release  •  @ ^ _ = + * #  •  Á É Í Ó Ú Ñ Ë Ï  •  Auto Crossbar-I (calt)  •  Loosened TT / TY", fill=(110, 96, 82), font=f_sub)
    y += 32 * SS
    d.line([(x0, y), ((W - 60) * SS, y)], fill=(205, 192, 175), width=2 * SS)
    y += 26 * SS

    # 1. Full Alphabet & Baseline / Overshoot Guide
    d.text((x0, y), "REGULAR v5 — BASELINE & OPTICAL OVERSHOOT GUIDE (H vs C, G, O, Q, S & PUNCTUATION DOTS)", fill=(130, 112, 96), font=f_label)
    y += 22 * SS
    # Draw subtle baseline & cap-height hairlines behind H O C G S Q . , ! ? : ; …
    guide_text = "H O C G S Q H . , ! ? : ; …   A B D E F I J K L M"
    bbox_h = f_lg.getbbox("H")
    d.line([(x0, y + bbox_h[1]), ((W - 60) * SS, y + bbox_h[1])], fill=(212, 186, 176), width=1 * SS)
    d.line([(x0, y + bbox_h[3]), ((W - 60) * SS, y + bbox_h[3])], fill=(212, 186, 176), width=1 * SS)
    d.text((x0, y), guide_text, fill=INK, font=f_lg)
    y += 48 * SS
    d.text((x0, y), "N P R T U V W X Y Z   I   i   0 1 2 3 4 5 6 7 8 9", fill=INK, font=f_lg)
    y += 54 * SS

    # 2. Numerals, Punctuation, Symbols & Accented Latin
    d.text((x0, y), "NUMERALS, PUNCTUATION, SYMBOLS & ACCENTED LATIN (Á É Í Ó Ú Ñ Ë Ï)", fill=(130, 112, 96), font=f_label)
    y += 22 * SS
    d.text((x0, y), "0123456789  .,!?:;'’\"“”—-()[]…/&$%  @ ^ _ = + * #   Á É Í Ó Ú Ñ Ë Ï", fill=INK, font=f_md)
    y += 48 * SS

    # 3. Auto Crossbar-I (calt) & Kerning Test Words (ALL-CAPS INPUT + TT / TY)
    d.text((x0, y), "AUTO CROSSBAR-I (calt) & KERNING — TT / TY (BETTER, CITY, PRETTY, MATTER) + ACCENTS", fill=(130, 112, 96), font=f_label)
    y += 22 * SS
    d.text((x0, y), "IT IS IN ISRAEL, I’M SURE!   BETTER   CITY   PRETTY   MATTER   CAFÉ   NAÏVE   SEÑOR", fill=INK, font=f_md)
    y += 38 * SS
    d.text((x0, y), "AVATAR   TOWER   KABBALISTIC   PALO ALTO   WOULDN'T   I'M   I'LL   I'VE   [EXPLETIVE DELETED]", fill=INK, font=f_md)
    y += 50 * SS

    # 4. Bold Italic Emphasis Sample (inline + standalone)
    d.text((x0, y), "BOLD ITALIC EMPHASIS CUT (~11° SLANT, +18% WEIGHT) — INLINE & FULL EMPHASIS", fill=(130, 112, 96), font=f_label)
    y += 22 * SS
    draw_inline_runs(d, x0, y, [
        ("Aaron! I was ", f_md),
        ("really ", f_md_bi),
        ("worried you wouldn’t make it! ", f_md),
        ("Ten minutes ", f_md_bi),
        ("for ", f_md),
        ("kabbalistic ", f_md_bi),
        ("reasons?!", f_md),
    ])
    y += 40 * SS
    d.text((x0, y), "BETTER CITY PRETTY MATTER  @ ^ _ = + * #  ÁÉÍÓÚÑËÏ  [EXPLETIVE DELETED]", fill=INK, font=ImageFont.truetype(FONT_BI, 24 * SS))
    y += 50 * SS

    # 5. Speech Balloon Packing & Rhythm Preview (clean 5-line phrasing, ZERO orphan!)
    d.text((x0, y), "SPEECH BALLOON PACKING & RHYTHM PREVIEW (NO ORPHANS)", fill=(130, 112, 96), font=f_label)
    y += 26 * SS

    # Left oval balloon
    bx0, by0, bx1, by1 = 60 * SS, y, 540 * SS, y + 250 * SS
    d.ellipse([bx0, by0, bx1, by1], fill=(255, 254, 250), outline=INK, width=3 * SS)
    lines1 = ["Aaron! I was", "worried you", "wouldn’t make it!"]
    lh = 34 * SS
    tot = len(lines1) * lh
    sy = (by0 + by1 - tot) / 2
    for i, ln in enumerate(lines1):
        lw = f_md.getlength(ln)
        d.text(((bx0 + bx1 - lw) / 2, sy + i * lh), ln, fill=INK, font=f_md)

    # Right larger oval balloon — clean 5-line phrasing with ZERO orphan!
    rx0, ry0, rx1, ry1 = 590 * SS, y - 10 * SS, 1380 * SS, y + 270 * SS
    d.ellipse([rx0, ry0, rx1, ry1], fill=(255, 254, 250), outline=INK, width=3 * SS)
    lines2 = [
        "Stuff happened at work",
        "today. Also, the Caltrain",
        "was delayed in Palo Alto",
        "for like ten minutes,",
        "for kabbalistic reasons.",
    ]
    f_bal = ImageFont.truetype(FONT_REG, 22 * SS)
    lh2 = 29 * SS
    tot2 = len(lines2) * lh2
    sy2 = (ry0 + ry1 - tot2) / 2
    for i, ln in enumerate(lines2):
        lw = f_bal.getlength(ln)
        d.text(((rx0 + rx1 - lw) / 2, sy2 + i * lh2), ln, fill=INK, font=f_bal)

    # 6. Small-size legibility check (11pt / 12pt / 14pt / 18pt, Regular + Bold Italic)
    y_bot = ry1 + 34 * SS
    d.text((x0, y_bot), "SMALL-SIZE LEGIBILITY CHECK (11pt / 12pt / 14pt / 18pt — REGULAR + BOLD ITALIC):", fill=(130, 112, 96), font=f_label)
    y_bot += 24 * SS
    for pts in (11, 12, 14, 18):
        fp = ImageFont.truetype(FONT_REG, pts * SS)
        fp_bi = ImageFont.truetype(FONT_BI, pts * SS)
        draw_inline_runs(d, x0, y_bot, [
            (f"{pts}pt — Stuff happened at work today. I’m delayed in Palo Alto for ", fp),
            ("kabbalistic reasons!", fp_bi),
        ])
        y_bot += int(pts * 1.48 * SS)

    out = im.resize((W, H), Image.LANCZOS)
    out.save(SPECIMEN_OUT, "PNG")
    print("Saved", SPECIMEN_OUT)


if __name__ == "__main__":
    render_specimen()
