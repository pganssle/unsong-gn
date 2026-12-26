#!/usr/bin/env python3
"""Build full-storyboard SVG art-direction pass for ch003 page 007 using Claude's resized panels."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "chapters/ch003/storyboards"
OUT.mkdir(parents=True, exist_ok=True)

PLAN = json.loads((ROOT / "visual-bible/typography/lettering/plans/ch003-p07.json").read_text())
W, H = 2048, 3072
P = {int(k): tuple(v) for k, v in PLAN["panels"].items()}


def uriel_figure(cx, top_y, scale=1.0, raised_left=False, raised_right=False, wings=True):
    s = scale
    out = [f'<g transform="translate({cx},{top_y}) scale({s:.3f})">']
    if wings:
        out.append('  <path d="M-45,110 C-210,-40 -310,60 -280,380 C-210,330 -120,300 -55,260 Z" fill="#D4AF5A" stroke="#4D3914" stroke-width="5"/>')
        out.append('  <path d="M45,110 C210,-40 310,60 280,380 C210,330 120,300 55,260 Z" fill="#D4AF5A" stroke="#4D3914" stroke-width="5"/>')
    # Robe torso waist-deep in sea
    out.append('  <path d="M-95,120 L-135,430 L135,430 L95,120 Z" fill="#F2ECE0" stroke="#3A342B" stroke-width="5"/>')
    out.append('  <rect x="-108" y="335" width="216" height="44" fill="#D4AF5A" stroke="#4D3914" stroke-width="4"/>')
    out.append('  <circle cx="0" cy="357" r="28" fill="#E6C775" stroke="#4D3914" stroke-width="4"/>')
    # Flowing alabaster hair & head + laurel wreath + glowing golden eyes
    out.append('  <ellipse cx="0" cy="60" rx="76" ry="86" fill="#E6E2DA" stroke="#3A342B" stroke-width="4.5"/>')
    out.append('  <ellipse cx="0" cy="65" rx="52" ry="66" fill="#F2EFEA" stroke="#3A342B" stroke-width="4.5"/>')
    out.append('  <path d="M-54,32 Q0,8 54,32" fill="none" stroke="#C79F3D" stroke-width="8"/>')
    out.append('  <ellipse cx="-20" cy="56" rx="11" ry="6" fill="#FFF3A8" stroke="#A6822E" stroke-width="2"/>')
    out.append('  <ellipse cx="20" cy="56" rx="11" ry="6" fill="#FFF3A8" stroke="#A6822E" stroke-width="2"/>')
    if raised_left:
        out.append('  <path d="M-95,155 L-240,255 L-220,295 L-85,220 Z" fill="#F2ECE0" stroke="#3A342B" stroke-width="4.5"/>')
    if raised_right:
        out.append('  <path d="M95,155 L215,205 L200,245 L85,215 Z" fill="#F2ECE0" stroke="#3A342B" stroke-width="4.5"/>')
    out.append('</g>')
    return "\n".join(out)


def sohu_kayak(cx, cy, scale=1.0, paddle_on_lap=False):
    s = scale
    out = [f'<g transform="translate({cx},{cy}) scale({s:.3f})">']
    out.append('  <path d="M-125,18 Q0,52 125,18 Q95,-10 -95,-10 Z" fill="#3B8D99" stroke="#1E3F47" stroke-width="4.5"/>')
    # Sohu torso (orange life jacket) & head (two black braids)
    out.append('  <rect x="-28" y="-58" width="56" height="58" rx="10" fill="#E67A35" stroke="#3D200E" stroke-width="4"/>')
    out.append('  <circle cx="0" cy="-84" r="24" fill="#D9A882" stroke="#2D1E14" stroke-width="4"/>')
    out.append('  <path d="M-24,-88 Q0,-116 24,-88" fill="#1F1916"/>')
    if paddle_on_lap:
        out.append('  <line x1="-115" y1="-2" x2="115" y2="-2" stroke="#D9A83B" stroke-width="7"/>')
    else:
        out.append('  <line x1="-95" y1="25" x2="95" y2="-45" stroke="#D9A83B" stroke-width="7"/>')
    out.append('</g>')
    return "\n".join(out)


def build_svg(with_text: bool) -> str:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<defs>',
        '  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">',
        '    <stop offset="0%" stop-color="#8FA4B5"/>',
        '    <stop offset="100%" stop-color="#C8D4DB"/>',
        '  </linearGradient>',
        '  <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">',
        '    <stop offset="0%" stop-color="#4A727A"/>',
        '    <stop offset="100%" stop-color="#2D4F59"/>',
        '  </linearGradient>',
    ]
    for k, (x0, y0, x1, y1) in P.items():
        parts.append(f'  <clipPath id="clipP{k}"><rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}"/></clipPath>')
    parts.append('</defs>')
    parts.append(f'<rect width="{W}" height="{H}" fill="#F6F1E6"/>')

    # ================= PANEL 1: WIDE TWO-SHOT =================
    x0, y0, x1, y1 = P[1]
    parts.append('<g clip-path="url(#clipP1)">')
    parts.append(f'  <rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="url(#sky)"/>')
    parts.append(f'  <rect x="{x0}" y="580" width="{x1-x0}" height="250" fill="url(#sea)"/>')
    parts.append(uriel_figure(1330, 210, scale=1.25, raised_left=True))
    parts.append(sohu_kayak(960, 505, scale=1.25))
    parts.append('</g>')
    parts.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="none" stroke="#181614" stroke-width="6"/>')

    # ================= PANEL 2: THIN SILENT FULL-BLEED STRIP =================
    x0, y0, x1, y1 = P[2]
    parts.append('<g clip-path="url(#clipP2)">')
    parts.append(f'  <rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="url(#sky)"/>')
    parts.append(f'  <rect x="{x0}" y="1095" width="{x1-x0}" height="120" fill="url(#sea)"/>')
    parts.append(uriel_figure(1420, 895, scale=0.62, raised_left=True))
    parts.append(sohu_kayak(1220, 1055, scale=0.65))
    parts.append('</g>')
    parts.append(f'<line x1="0" y1="{y0}" x2="{W}" y2="{y0}" stroke="#181614" stroke-width="6"/>')
    parts.append(f'<line x1="0" y1="{y1}" x2="{W}" y2="{y1}" stroke="#181614" stroke-width="6"/>')

    # ================= PANEL 3: SMALL LEFT PANEL =================
    x0, y0, x1, y1 = P[3]
    parts.append('<g clip-path="url(#clipP3)">')
    parts.append(f'  <rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="url(#sky)"/>')
    parts.append(f'  <rect x="{x0}" y="1910" width="{x1-x0}" height="260" fill="url(#sea)"/>')
    # Uriel face on right half, Sohu low-center so top-left & bottom-left stay completely open!
    parts.append(uriel_figure(745, 1465, scale=1.55, wings=False))
    parts.append(sohu_kayak(385, 1875, scale=1.1))
    parts.append('</g>')
    parts.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="none" stroke="#181614" stroke-width="6"/>')

    # ================= PANEL 4: WIDE RIGHT RANT PANEL =================
    x0, y0, x1, y1 = P[4]
    parts.append('<g clip-path="url(#clipP4)">')
    parts.append(f'  <rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="url(#sky)"/>')
    parts.append(f'  <rect x="{x0}" y="1950" width="{x1-x0}" height="220" fill="url(#sea)"/>')
    # Uriel center-right gesturing with golden ribbon, NZ island + glaring goat in bottom-left!
    parts.append(uriel_figure(1555, 1345, scale=1.18, raised_left=True, raised_right=False))
    parts.append('  <path d="M1060,1740 L1115,1695 L1145,1750 L1085,1800 Z" fill="#E6C775" stroke="#8C6B23" stroke-width="4"/>')  # NZ North
    parts.append('  <path d="M1010,1830 L1070,1790 L1095,1850 L1025,1890 Z" fill="#E6C775" stroke="#8C6B23" stroke-width="4"/>')  # NZ South
    parts.append('  <path d="M900,1920 Q1240,1760 1560,1640" fill="none" stroke="#FFE78A" stroke-width="14" opacity="0.8"/>')
    # Small glaring goat in bottom-left corner
    parts.append('  <ellipse cx="955" cy="2045" rx="68" ry="44" fill="#D4C7B2" stroke="#3D342B" stroke-width="4"/>')
    parts.append('  <circle cx="1015" cy="2000" r="28" fill="#D4C7B2" stroke="#3D342B" stroke-width="4"/>')
    parts.append('</g>')
    parts.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="none" stroke="#181614" stroke-width="6"/>')

    # ================= PANEL 5: WIDE QUIET BOTTOM PANEL (FLOATING KAYAK — ZERO DISEMBODIED HAND!) =================
    x0, y0, x1, y1 = P[5]
    parts.append('<g clip-path="url(#clipP5)">')
    parts.append(f'  <rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="url(#sky)"/>')
    parts.append(f'  <rect x="{x0}" y="2640" width="{x1-x0}" height="340" fill="url(#sea)"/>')
    # Uriel waist-deep at center (shifted slightly left so upper-right ~35%w x 60%h is 100% plain sky!)
    # Only ONE raised right hand gesturing at the glowing ribbon; left arm resting naturally at side!
    parts.append(uriel_figure(985, 2285, scale=1.22, raised_left=True, raised_right=False))
    # Glowing golden Hebrew-letter ribbon curling between Uriel's raised hand and Sohu!
    parts.append('  <path d="M460,2475 C590,2365 730,2560 880,2465 C960,2415 1030,2505 1105,2480" fill="none" stroke="#FFE78A" stroke-width="20" opacity="0.85"/>')
    # Sohu's kayak FLOATING ON THE SEA SURFACE in lower-left foreground (paddle flat across her lap, hands off!)
    parts.append(sohu_kayak(445, 2755, scale=1.65, paddle_on_lap=True))
    parts.append('</g>')
    parts.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="none" stroke="#181614" stroke-width="6"/>')

    # ================= TEXT LAYER (WITH-TEXT ONLY, FROM CLAUDE'S EXACT MEASURED GUIDE) =================
    if with_text:
        guide_boxes = [
            (130, 132, 650, 290, "URIEL P1: UM. THAT IS NOT REALLY..."),
            (170, 680, 320, 120, "SOHU: FATHER SAID..."),
            (1560, 680, 355, 120, "URIEL: I AM BUSY."),
            (128, 1254, 210, 95, "SOHU: PLEASE?"),
            (128, 1378, 410, 355, "URIEL: I AM BUSY. FIX CONTINENTAL DRIFT."),
            (128, 2005, 330, 125, "SOHU: DIDN'T KNOW..."),
            (855, 1254, 635, 395, "URIEL: BROKEN FIVE WEEKS... NEW ZEALAND"),
            (1365, 1825, 550, 305, "URIEL: BOILED A GOAT..."),
            (1215, 2210, 700, 350, "URIEL: IF YOU TRIED TO TOUCH THE EMANATIONS..."),
        ]
        for bx, by, bw, bh, lbl in guide_boxes:
            parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#FFFDF7" fill-opacity="0.92" stroke="#B68B30" stroke-width="4"/>')
            parts.append(f'<text x="{bx+bw/2:.0f}" y="{by+bh/2:.0f}" text-anchor="middle" font-family="sans-serif" font-weight="700" font-size="20" fill="#181614">{lbl}</text>')

    parts.append("</svg>")
    return "\n".join(parts)


for name, flag in (("page-007-storyboard-with-text", True), ("page-007-storyboard-wordless", False)):
    svg_path = OUT / f"{name}.svg"
    png_path = OUT / f"{name}.png"
    svg_path.write_text(build_svg(flag))
    subprocess.run(
        ["rsvg-convert", "-w", "1024", "-h", "1536", str(svg_path), "-o", str(png_path)],
        check=True,
    )
    print(f"Wrote {png_path}")
