#!/usr/bin/env python3
"""Build full-storyboard SVG art-direction pass for ch006 page 008 (home dinner table continuity + voiceover box + show-don't-tell)."""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "chapters/ch006/storyboards"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 2048, 3072
P1 = (108, 108, 1940, 889)    # 28%
P2 = (0, 925, 2048, 2035)     # 40% full-bleed
P3 = (108, 2071, 1940, 2960)  # 32%


def build_svg(with_text: bool) -> str:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<defs>',
        '  <linearGradient id="homeWall" x1="0" y1="0" x2="0" y2="1">',
        '    <stop offset="0%" stop-color="#E7D8B9"/>',
        '    <stop offset="100%" stop-color="#D4BE96"/>',
        '  </linearGradient>',
        '  <linearGradient id="hallBg" x1="0" y1="0" x2="1" y2="1">',
        '    <stop offset="0%" stop-color="#1E202E"/>',
        '    <stop offset="55%" stop-color="#2E273A"/>',
        '    <stop offset="100%" stop-color="#4A2738"/>',
        '  </linearGradient>',
        f'  <clipPath id="clipP1"><rect x="{P1[0]}" y="{P1[1]}" width="{P1[2]-P1[0]}" height="{P1[3]-P1[1]}"/></clipPath>',
        f'  <clipPath id="clipP2"><rect x="{P2[0]}" y="{P2[1]}" width="{P2[2]-P2[0]}" height="{P2[3]-P2[1]}"/></clipPath>',
        f'  <clipPath id="clipP3"><rect x="{P3[0]}" y="{P3[1]}" width="{P3[2]-P3[0]}" height="{P3[3]-P3[1]}"/></clipPath>',
        '</defs>',
        f'<rect width="{W}" height="{H}" fill="#F6F1E6"/>',
    ]

    # ================= PANEL 1: ANA AT HOME DINNER TABLE =================
    parts.append('<g clip-path="url(#clipP1)">')
    parts.append(f'  <rect x="{P1[0]}" y="{P1[1]}" width="{P1[2]-P1[0]}" height="{P1[3]-P1[1]}" fill="url(#homeWall)"/>')
    # Cozy home kitchen cabinets/window hints on far right, quiet cream wall on left
    parts.append('  <rect x="1690" y="130" width="220" height="420" fill="#B5956E" stroke="#5A432C" stroke-width="4" opacity="0.55"/>')
    parts.append('  <line x1="108" y1="670" x2="1940" y2="670" stroke="#A68B66" stroke-width="4" opacity="0.45"/>')
    # Long wooden home dinner table across bottom (with white dinner plates, wine glass, pillar candle!)
    parts.append('  <polygon points="108,735 1940,715 1940,889 108,889" fill="#9E7148" stroke="#362415" stroke-width="5"/>')
    parts.append('  <ellipse cx="460" cy="820" rx="130" ry="34" fill="#F4EFE4" stroke="#554B3F" stroke-width="3.5"/>')
    parts.append('  <rect x="965" y="655" width="38" height="115" rx="6" fill="#F6ECD5" stroke="#55422B" stroke-width="3.5"/>')
    parts.append('  <ellipse cx="984" cy="632" rx="11" ry="22" fill="#FFE793" stroke="#D98B2B" stroke-width="2.5"/>')
    parts.append('  <ellipse cx="835" cy="695" rx="30" ry="42" fill="#8C2633" fill-opacity="0.72" stroke="#443832" stroke-width="3"/>')
    parts.append('  <line x1="835" y1="737" x2="835" y2="795" stroke="#443832" stroke-width="4"/>')
    # ANA leaning forward intensely on right-of-center, BOTH palms planted firmly on wooden dinner table
    parts.append('  <path d="M1125,770 C1145,555 1230,445 1390,432 C1545,445 1645,555 1690,765 Z" fill="#D9C7AE" stroke="#261F1B" stroke-width="5.5"/>')
    parts.append('  <path d="M1310,450 L1395,640 L1485,450 Z" fill="#744D5A" stroke="#261F1B" stroke-width="4"/>')
    parts.append('  <circle cx="1510" cy="308" r="54" fill="#E9D69B" stroke="#261F1B" stroke-width="5"/>')
    parts.append('  <ellipse cx="1400" cy="285" rx="100" ry="120" fill="#F2E2AD" stroke="#261F1B" stroke-width="5"/>')
    parts.append('  <path d="M1318,268 C1315,365 1358,420 1405,424 C1452,420 1488,365 1486,272 C1470,230 1338,226 1318,268 Z" fill="#F5DEC9" stroke="#261F1B" stroke-width="5"/>')
    # Burning pale blue eyes + intense brows
    parts.append('  <path d="M1340,295 L1382,305 M1418,305 L1462,293" stroke="#6B5A3E" stroke-width="5" stroke-linecap="round"/>')
    parts.append('  <circle cx="1362" cy="316" r="8" fill="#7DA8C9" stroke="#261F1B" stroke-width="2.5"/>')
    parts.append('  <circle cx="1438" cy="316" r="8" fill="#7DA8C9" stroke="#261F1B" stroke-width="2.5"/>')
    parts.append('  <path d="M1374,380 Q1402,370 1430,382 Q1402,398 1374,380 Z" fill="#A85C5C" stroke="#261F1B" stroke-width="3.5"/>')
    # Planted palms on table
    parts.append('  <path d="M1115,765 C1110,740 1152,728 1192,735 C1232,742 1240,775 1220,788 L1130,790 Z" fill="#F2D7C2" stroke="#261F1B" stroke-width="4.5"/>')
    parts.append('  <path d="M1565,758 C1560,735 1602,725 1642,732 C1682,740 1690,772 1665,785 L1580,786 Z" fill="#F2D7C2" stroke="#261F1B" stroke-width="4.5"/>')
    parts.append('</g>')
    parts.append(f'<rect x="{P1[0]}" y="{P1[1]}" width="{P1[2]-P1[0]}" height="{P1[3]-P1[1]}" fill="none" stroke="#181614" stroke-width="6"/>')

    # ================= PANEL 2: ANTHEM OF HELL (FULL-BLEED) =================
    parts.append('<g clip-path="url(#clipP2)">')
    parts.append(f'  <rect x="{P2[0]}" y="{P2[1]}" width="{P2[2]-P2[0]}" height="{P2[3]-P2[1]}" fill="url(#hallBg)"/>')
    for col_x in (1160, 1420, 1680, 1930):
        parts.append(f'  <rect x="{col_x}" y="925" width="64" height="710" fill="#2A2638" stroke="#171420" stroke-width="4"/>')
        parts.append(f'  <path d="M{col_x+64},1145 Q{col_x+160},985 {col_x+256},1145 L{col_x+256},1500 L{col_x+64},1500 Z" fill="#4E4A68" opacity="0.45" stroke="#1E1A2B" stroke-width="3"/>')
    parts.append('  <path d="M120,2035 Q960,1470 2048,1565 L2048,2035 Z" fill="#3B2E33" stroke="#1A1317" stroke-width="5"/>')
    musicians = [
        (540, 1865, -18, "violin"), (680, 1800, 15, "violin"), (830, 1745, -22, "violin"),
        (980, 1705, 18, "cello"), (1140, 1685, -15, "cello"), (1310, 1680, 22, "brass"),
        (1480, 1690, -20, "brass"), (1660, 1705, 16, "brass"), (1840, 1735, -18, "brass"),
        (760, 1920, 20, "violin"), (950, 1885, -16, "violin"), (1150, 1855, 19, "cello"),
        (1360, 1845, -22, "brass"), (1580, 1855, 17, "brass"), (1790, 1880, -15, "brass"),
    ]
    for mx, my, tilt, inst in musicians:
        parts.append(f'  <g transform="translate({mx},{my}) rotate({tilt})">')
        parts.append('    <circle cx="0" cy="-40" r="18" fill="#1E1B24" stroke="#0D0B10" stroke-width="3"/>')
        parts.append('    <path d="M-26,42 L-20,-16 L20,-16 L28,42 Z" fill="#1A1722" stroke="#0D0B10" stroke-width="3"/>')
        if inst == "violin":
            parts.append('    <line x1="-10" y1="-14" x2="46" y2="-42" stroke="#B68049" stroke-width="7"/>')
        elif inst == "cello":
            parts.append('    <ellipse cx="14" cy="10" rx="20" ry="34" fill="#8C5332" stroke="#22140D" stroke-width="3"/>')
        else:
            parts.append('    <path d="M10,-20 L52,-36 L58,-16 L10,-10 Z" fill="#D4A64A" stroke="#3A280C" stroke-width="3"/>')
        parts.append('  </g>')
    # Jagged crimson-and-violet fractured musical staves tearing diagonally across hall
    for dy, col in ((0, "#D92B4B"), (18, "#B8295E"), (36, "#8E348C"), (54, "#D92B4B"), (72, "#712F8E")):
        parts.append(
            f'  <polyline points="260,{1810+dy} 560,{1635+dy} 780,{1690+dy} 1120,{1395+dy} '
            f'1340,{1465+dy} 1710,{1175+dy} 2048,{1085+dy}" fill="none" stroke="{col}" stroke-width="5.5"/>'
        )
    parts.append('</g>')
    parts.append(f'<line x1="0" y1="{P2[1]}" x2="{W}" y2="{P2[1]}" stroke="#181614" stroke-width="6"/>')
    parts.append(f'<line x1="0" y1="{P2[3]}" x2="{W}" y2="{P2[3]}" stroke="#181614" stroke-width="6"/>')

    # ================= PANEL 3: SHARED HOME DINNER TABLE — EVERYONE LAUGHS EXCEPT ANA! =================
    parts.append('<g clip-path="url(#clipP3)">')
    parts.append(f'  <rect x="{P3[0]}" y="{P3[1]}" width="{P3[2]-P3[0]}" height="{P3[3]-P3[1]}" fill="url(#homeWall)"/>')
    # Warm framed picture & window on back cream wall (kept low-contrast so top-left & top-right are clean!)
    parts.append('  <rect x="870" y="2140" width="170" height="190" fill="#C9B28B" stroke="#7A5F3D" stroke-width="4" opacity="0.45"/>')
    # ONE LONG SHARED HOME WOODEN DINNER TABLE spanning the ENTIRE width of Panel 3!
    parts.append('  <polygon points="108,2740 1940,2740 1940,2960 108,2960" fill="#9E7148" stroke="#362415" stroke-width="5"/>')
    # Shared plates, wine glasses & pillar candles along the ONE table
    for cx in (320, 620, 960, 1280, 1620):
        parts.append(f'  <ellipse cx="{cx}" cy="2835" rx="95" ry="26" fill="#F4EFE4" stroke="#554B3F" stroke-width="3"/>')
    for cx in (475, 1135, 1465):
        parts.append(f'  <rect x="{cx}" y="2690" width="26" height="72" rx="4" fill="#F6ECD5" stroke="#55422B" stroke-width="3"/>')
        parts.append(f'  <ellipse cx="{cx+13}" cy="2674" rx="8" ry="15" fill="#FFE793" stroke="#D98B2B" stroke-width="2"/>')

    # 1) ELIOT (far left, maroon cardigan, laughing heartily!)
    parts.append('  <path d="M150,2745 C165,2600 220,2540 295,2535 C370,2540 420,2600 435,2745 Z" fill="#823842" stroke="#261F1B" stroke-width="4.5"/>')
    parts.append('  <circle cx="295" cy="2465" r="64" fill="#7D5238" stroke="#261F1B" stroke-width="4.5"/>')
    parts.append('  <path d="M265,2482 Q295,2512 325,2482 Z" fill="#FFFFFF" stroke="#261F1B" stroke-width="3"/>')  # big open laugh

    # 2) BILL DODD (left-center, red plaid flannel, head tilted back laughing!)
    parts.append('  <path d="M445,2745 C460,2595 515,2535 595,2530 C675,2535 725,2595 740,2745 Z" fill="#A64638" stroke="#261F1B" stroke-width="4.5"/>')
    parts.append('  <circle cx="595" cy="2455" r="66" fill="#E8C2A4" stroke="#261F1B" stroke-width="4.5"/>')
    parts.append('  <path d="M565,2474 Q595,2506 625,2474 Z" fill="#FFFFFF" stroke="#261F1B" stroke-width="3"/>')  # laughing mouth

    # 3) ZOE FARR (center, pink T-shirt, wavy brown hair, grinning/laughing!)
    parts.append('  <path d="M750,2745 C765,2610 815,2555 885,2550 C955,2555 1000,2610 1015,2745 Z" fill="#D98A9E" stroke="#261F1B" stroke-width="4.5"/>')
    parts.append('  <ellipse cx="885" cy="2470" rx="76" ry="86" fill="#6B442E" stroke="#261F1B" stroke-width="4"/>')
    parts.append('  <circle cx="885" cy="2472" r="56" fill="#F0CEB4" stroke="#261F1B" stroke-width="4"/>')
    parts.append('  <path d="M860,2490 Q885,2514 910,2490 Z" fill="#FFFFFF" stroke="#261F1B" stroke-width="3"/>')  # laughing mouth

    # 4) ANA THURMOND (center-right foreground, blonde bun, cream cable-knit cardigan — DEAD SERIOUS, NOT LAUGHING, leaning toward Aaron!)
    parts.append('  <path d="M1040,2755 C1060,2590 1125,2525 1225,2518 C1325,2525 1390,2590 1405,2755 Z" fill="#D9C7AE" stroke="#261F1B" stroke-width="5"/>')
    parts.append('  <circle cx="1145" cy="2430" r="44" fill="#E9D69B" stroke="#261F1B" stroke-width="4.5"/>')
    parts.append('  <ellipse cx="1228" cy="2425" rx="78" ry="88" fill="#F2E2AD" stroke="#261F1B" stroke-width="4.5"/>')
    parts.append('  <path d="M1175,2398 C1175,2475 1212,2520 1255,2518 C1292,2510 1308,2465 1304,2405 C1280,2375 1200,2375 1175,2398 Z" fill="#F5DEC9" stroke="#261F1B" stroke-width="4.5"/>')
    parts.append('  <circle cx="1276" cy="2442" r="7" fill="#7DA8C9" stroke="#261F1B" stroke-width="2.5"/>')  # locked on Aaron
    parts.append('  <line x1="1256" y1="2488" x2="1286" y2="2486" stroke="#261F1B" stroke-width="3.5"/>')  # dead serious mouth

    # 5) AARON SMITH-TELLER (right, grey hoodie, GLASSES ON, wry half-chuckle locking eyes with Ana!)
    parts.append('  <path d="M1480,2755 C1500,2585 1570,2518 1675,2512 C1780,2518 1845,2585 1865,2755 Z" fill="#5A6673" stroke="#261F1B" stroke-width="5"/>')
    parts.append('  <ellipse cx="1665" cy="2412" rx="84" ry="92" fill="#5A3F2E" stroke="#261F1B" stroke-width="4.5"/>')
    parts.append('  <path d="M1582,2402 C1578,2475 1612,2522 1660,2522 C1704,2518 1728,2475 1724,2405 C1698,2378 1605,2378 1582,2402 Z" fill="#ECCCB5" stroke="#261F1B" stroke-width="4.5"/>')
    parts.append('  <rect x="1584" y="2428" width="40" height="25" rx="5" fill="#FFFFFF" fill-opacity="0.35" stroke="#1E1A18" stroke-width="4"/>')
    parts.append('  <line x1="1624" y1="2440" x2="1670" y2="2436" stroke="#1E1A18" stroke-width="3.5"/>')
    parts.append('  <circle cx="1602" cy="2440" r="5.5" fill="#2A2018"/>')
    parts.append('  <path d="M1596,2488 Q1616,2498 1632,2486" fill="none" stroke="#261F1B" stroke-width="3.5"/>')  # wry chuckle
    parts.append('</g>')
    parts.append(f'<rect x="{P3[0]}" y="{P3[1]}" width="{P3[2]-P3[0]}" height="{P3[3]-P3[1]}" fill="none" stroke="#181614" stroke-width="6"/>')

    # ================= TEXT LAYER (WITH-TEXT ONLY) =================
    if with_text:
        # Panel 1 Ana balloon
        parts.append('<polygon points="730,360 1280,340 725,410" fill="#FFFDF7" stroke="#221E1A" stroke-width="5"/>')
        parts.append('<rect x="148" y="144" width="600" height="332" rx="75" ry="70" fill="#FFFDF7" stroke="#221E1A" stroke-width="5"/>')
        parts.append('<text x="448" y="318" text-anchor="middle" font-family="sans-serif" font-weight="700" font-size="24" fill="#181614">ANA: NO! THAT’S NOT RIGHT... (600×332)</text>')
        # Panel 2 Voiceover Dialogue Box (RECTANGULAR, NO TAIL, pale cool ice-white tint!)
        parts.append('<rect x="64" y="965" width="675" height="368" fill="#F2F7FB" stroke="#221E1A" stroke-width="4.5"/>')
        parts.append('<text x="401" y="1155" text-anchor="middle" font-family="sans-serif" font-weight="700" font-size="24" fill="#181614">VOICEOVER BOX (NO TAIL): I REMEMBER SEEING...</text>')
        # Panel 3 Ana1 (top-left), Aaron ("UNSONG.", top-right), Ana2 ("YES. UNSONG.", bottom-center-right) — NO CAPTION!
        parts.append('<polygon points="560,2275 1140,2420 535,2315" fill="#FFFDF7" stroke="#221E1A" stroke-width="5"/>')
        parts.append('<rect x="148" y="2108" width="460" height="248" rx="68" ry="60" fill="#FFFDF7" stroke="#221E1A" stroke-width="5"/>')
        parts.append('<text x="378" y="2240" text-anchor="middle" font-family="sans-serif" font-weight="700" font-size="22" fill="#181614">ANA: NO. THERE’S GOOD MUSIC...</text>')
        parts.append('<polygon points="1750,2210 1665,2335 1800,2210" fill="#FFFDF7" stroke="#221E1A" stroke-width="5"/>')
        parts.append('<rect x="1675" y="2118" width="220" height="96" rx="45" ry="45" fill="#FFFDF7" stroke="#221E1A" stroke-width="5"/>')
        parts.append('<text x="1785" y="2176" text-anchor="middle" font-family="sans-serif" font-weight="700" font-size="26" fill="#181614">UNSONG.</text>')
        parts.append('<polygon points="1220,2825 1248,2560 1275,2825" fill="#FFFDF7" stroke="#221E1A" stroke-width="5"/>')
        parts.append('<rect x="1115" y="2815" width="270" height="98" rx="45" ry="45" fill="#FFFDF7" stroke="#221E1A" stroke-width="5"/>')
        parts.append('<text x="1250" y="2872" text-anchor="middle" font-family="sans-serif" font-weight="700" font-size="26" fill="#181614">YES. UNSONG.</text>')

    parts.append("</svg>")
    return "\n".join(parts)


for name, flag in (("page-008-storyboard-with-text", True), ("page-008-storyboard-wordless", False)):
    svg_path = OUT / f"{name}.svg"
    png_path = OUT / f"{name}.png"
    svg_path.write_text(build_svg(flag))
    subprocess.run(
        ["rsvg-convert", "-w", "1024", "-h", "1536", str(svg_path), "-o", str(png_path)],
        check=True,
    )
    print(f"Wrote {png_path}")
