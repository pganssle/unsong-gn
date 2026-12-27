#!/usr/bin/env python3
"""
Build UnsongComic-Regular.ttf (v3) and UnsongComic-BoldItalic.ttf — an original
hand-lettered comic dialogue family inspired by Rus Wooton (Monstress) and
Guarnido (Blacksad), tailored for the Unsong graphic novel.

v3 upgrades (from Comic Typography Researcher diagnostic audit):
- Regular v3: +21% ink mass (NIB_MAJOR=58.0, NIB_MINOR=45.0), X_SCALE=1.18
- Clean, open counters on B, D, O, R, S, 6, 8, 9, % at heavier stroke weight
- Tightened kerning on PA, LA, N'T, I'M, I'LL, I'VE; loosened BB (+15u)
- Matched BoldItalic emphasis cut (~11° forward slant, ~18% heavier nib weight)
- Industry-standard Crossbar-I convention (uppercase 'I' crossbarred, lowercase 'i' barless)
- Dual optical kerning: TrueType 'kern' (format 0) + OpenType 'GPOS' kern feature
"""

import math
import os
from dataclasses import dataclass
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0
from fontTools.ttLib import newTable
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString


UPM = 1000
ASCENDER = 820
DESCENDER = -200
CAP_H = 700


@dataclass(frozen=True)
class StyleConfig:
    style_name: str
    ps_name: str
    full_name: str
    unique_id: str
    slant_deg: float
    nib_angle_deg: float
    nib_major: float
    nib_minor: float
    x_scale: float
    weight_class: int
    fs_selection: int
    mac_style: int
    extra_adv: int = 0
    counter_weight_mult: float = 1.0  # slight weight moderation for dense loops (B, 8, %) in BoldItalic


REGULAR_V3 = StyleConfig(
    style_name="Regular",
    ps_name="UnsongComic-Regular",
    full_name="Unsong Comic Regular",
    unique_id="UnsongComic-Regular-6.0",
    slant_deg=3.6,
    nib_angle_deg=32.0,
    nib_major=58.0,
    nib_minor=45.0,
    x_scale=1.18,
    weight_class=400,
    fs_selection=0x0040,  # REGULAR
    mac_style=0x0000,
    extra_adv=0,
    counter_weight_mult=1.0,
)

BOLD_ITALIC_V3 = StyleConfig(
    style_name="Bold Italic",
    ps_name="UnsongComic-BoldItalic",
    full_name="Unsong Comic Bold Italic",
    unique_id="UnsongComic-BoldItalic-6.0",
    slant_deg=11.0,
    nib_angle_deg=34.0,
    nib_major=68.5,   # ~18% heavier than Regular v3
    nib_minor=53.0,   # ~18% heavier than Regular v3
    x_scale=1.23,     # slight horizontal room so 18% heavier strokes keep open counters
    weight_class=700,
    fs_selection=0x0021,  # BOLD | ITALIC
    mac_style=0x0003,     # BOLD | ITALIC
    extra_adv=10,
    counter_weight_mult=0.95,
)


def eval_cubic(p0, p1, p2, p3, t):
    u = 1.0 - t
    x = u*u*u*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t*t*t*p3[0]
    y = u*u*u*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t*t*t*p3[1]
    return (x, y)


def sample_cubic_chain(segments, samples_per_seg=18):
    pts = []
    for idx, (p0, p1, p2, p3) in enumerate(segments):
        start = 0 if idx == 0 else 1
        for i in range(start, samples_per_seg + 1):
            t = i / samples_per_seg
            pts.append(eval_cubic(p0, p1, p2, p3, t))
    return pts


def bowed_seg(p0, p1, bow=0.0):
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length, dx / length
    c1 = (x0 + dx / 3.0 + nx * bow, y0 + dy / 3.0 + ny * bow)
    c2 = (x0 + 2.0 * dx / 3.0 + nx * bow, y0 + 2.0 * dy / 3.0 + ny * bow)
    return (p0, c1, c2, p1)


def signed_area(pts):
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return 0.5 * a


def ensure_winding(pts, clockwise=True):
    area = signed_area(pts)
    if clockwise and area > 0:
        return list(reversed(pts))
    if (not clockwise) and area < 0:
        return list(reversed(pts))
    return pts


class CalligraphicEngine:
    def __init__(self, cfg: StyleConfig):
        self.cfg = cfg
        self.slant_tan = math.tan(math.radians(cfg.slant_deg))
        self.nib_angle = math.radians(cfg.nib_angle_deg)

    def slant_pt(self, x, y):
        return (x + y * self.slant_tan, y)

    def sp(self, pt):
        return (pt[0] * self.cfg.x_scale, pt[1])

    def adv(self, w):
        return int(round(w * self.cfg.x_scale)) + self.cfg.extra_adv

    def nib_half_width(self, dx, dy, scale=1.0):
        theta = math.atan2(dy, dx)
        s = math.sin(theta - self.nib_angle)
        c = math.cos(theta - self.nib_angle)
        w = math.sqrt((self.cfg.nib_major * s) ** 2 + (self.cfg.nib_minor * c) ** 2)
        return w * scale

    def expand_open_stroke(self, center_pts, weight=1.0, start_scale=1.03, end_scale=1.03, cap_steps=5):
        n = len(center_pts)
        if n < 2:
            return []
        left_pts, right_pts, tangents = [], [], []
        for i in range(n):
            if i == 0:
                dx = center_pts[1][0] - center_pts[0][0]
                dy = center_pts[1][1] - center_pts[0][1]
            elif i == n - 1:
                dx = center_pts[-1][0] - center_pts[-2][0]
                dy = center_pts[-1][1] - center_pts[-2][1]
            else:
                dx = center_pts[i + 1][0] - center_pts[i - 1][0]
                dy = center_pts[i + 1][1] - center_pts[i - 1][1]
            length = math.hypot(dx, dy) or 1.0
            tx, ty = dx / length, dy / length
            tangents.append((tx, ty))
            nx, ny = -ty, tx

            u = i / (n - 1)
            if u < 0.22:
                k = u / 0.22
                pscale = start_scale * (1 - k) + 1.0 * k
            elif u > 0.78:
                k = (u - 0.78) / 0.22
                pscale = 1.0 * (1 - k) + end_scale * k
            else:
                pscale = 1.0

            hw = self.nib_half_width(tx, ty, scale=weight * pscale)
            px, py = center_pts[i]
            left_pts.append((px + nx * hw, py + ny * hw))
            right_pts.append((px - nx * hw, py - ny * hw))

        end_cap = []
        tx, ty = tangents[-1]
        nx, ny = -ty, tx
        hw_end = self.nib_half_width(tx, ty, scale=weight * end_scale)
        ex, ey = center_pts[-1]
        for s in range(1, cap_steps):
            ang = math.pi * s / cap_steps
            ca, sa = math.cos(ang), math.sin(ang)
            end_cap.append((ex + (nx * ca + tx * sa) * hw_end,
                            ey + (ny * ca + ty * sa) * hw_end))

        start_cap = []
        tx0, ty0 = tangents[0]
        nx0, ny0 = -ty0, tx0
        hw_start = self.nib_half_width(tx0, ty0, scale=weight * start_scale)
        sx0, sy0 = center_pts[0]
        for s in range(1, cap_steps):
            ang = math.pi * s / cap_steps
            ca, sa = math.cos(ang), math.sin(ang)
            start_cap.append((sx0 + (-nx0 * ca - tx0 * sa) * hw_start,
                              sy0 + (-ny0 * ca - ty0 * sa) * hw_start))

        contour = left_pts + end_cap + list(reversed(right_pts)) + start_cap
        contour = [self.slant_pt(x, y) for (x, y) in contour]
        return ensure_winding(contour, clockwise=True)

    def expand_closed_loop(self, center_pts, weight=1.0):
        pts = ensure_winding(center_pts, clockwise=True)
        n = len(pts)
        outer, inner = [], []
        for i in range(n):
            p_prev = pts[(i - 1) % n]
            p_next = pts[(i + 1) % n]
            dx = p_next[0] - p_prev[0]
            dy = p_next[1] - p_prev[1]
            length = math.hypot(dx, dy) or 1.0
            tx, ty = dx / length, dy / length
            nx, ny = -ty, tx
            hw = self.nib_half_width(tx, ty, scale=weight)
            px, py = pts[i]
            outer.append(self.slant_pt(px + nx * hw, py + ny * hw))
            inner.append(self.slant_pt(px - nx * hw, py - ny * hw))
        return ensure_winding(outer, clockwise=True), ensure_winding(inner, clockwise=False)

    def dot_contour(self, cx, cy, rx=58, ry=60, steps=16):
        scale = self.cfg.nib_major / 58.0
        pts = []
        for i in range(steps):
            ang = -2.0 * math.pi * i / steps
            x = cx * self.cfg.x_scale + rx * scale * math.cos(ang)
            y = cy + ry * scale * math.sin(ang)
            pts.append(self.slant_pt(x, y))
        return ensure_winding(pts, clockwise=True)

    def oval_points(self, cx, cy, rx, ry, steps=36, squeeze_x=0.0):
        pts = []
        for i in range(steps):
            ang = 2.0 * math.pi * (i / steps)
            ca, sa = math.cos(ang), math.sin(ang)
            sc = math.copysign(abs(ca) ** 0.90, ca)
            ss = math.copysign(abs(sa) ** 0.90, sa)
            x = (cx + rx * sc + squeeze_x * ss) * self.cfg.x_scale
            y = cy + ry * ss
            pts.append((x, y))
        return pts

    def stroke_line(self, p0, p1, bow=0.0, weight=1.0, start_scale=1.03, end_scale=1.03, samples=12):
        pts = sample_cubic_chain([bowed_seg(self.sp(p0), self.sp(p1), bow)], samples_per_seg=samples)
        return self.expand_open_stroke(pts, weight=weight, start_scale=start_scale, end_scale=end_scale)

    def stroke_curve(self, segments, weight=1.0, start_scale=1.03, end_scale=1.03, samples=16):
        scaled_segs = [(self.sp(a), self.sp(b), self.sp(c), self.sp(d)) for (a, b, c, d) in segments]
        pts = sample_cubic_chain(scaled_segs, samples_per_seg=samples)
        return self.expand_open_stroke(pts, weight=weight, start_scale=start_scale, end_scale=end_scale)

    def scale_segs_y(self, segments, sy, cy=352.0):
        """Scale cubic Bezier control points vertically around cy (for optical overshoot without changing stroke weight)."""
        def ty(pt):
            return (pt[0], cy + (pt[1] - cy) * sy)
        return [(ty(a), ty(b), ty(c), ty(d)) for (a, b, c, d) in segments]


def contours_to_ttglyph(contours):
    pen = TTGlyphPen(None)
    for contour in contours:
        if len(contour) < 3:
            continue
        rpts = []
        for x, y in contour:
            pt = (int(round(x)), int(round(y)))
            if not rpts or pt != rpts[-1]:
                rpts.append(pt)
        if len(rpts) > 1 and rpts[0] == rpts[-1]:
            rpts.pop()
        if len(rpts) < 3:
            continue
        pen.qCurveTo(*rpts, None)
        pen.closePath()
    return pen.glyph()


def build_glyph_definitions(cfg: StyleConfig):
    E = CalligraphicEngine(cfg)
    G = {}
    H = CAP_H  # 700
    B = 0
    cm = cfg.counter_weight_mult

    G[".notdef"] = (E.adv(500), [
        E.stroke_line((90, 40), (90, 660), weight=0.8),
        E.stroke_line((90, 660), (410, 660), weight=0.8),
        E.stroke_line((410, 660), (410, 40), weight=0.8),
        E.stroke_line((410, 40), (90, 40), weight=0.8),
    ])

    G["space"] = (270 if cfg.weight_class == 400 else 285, [])

    # --- UPPERCASE A-Z ---

    G["A"] = (E.adv(498), [
        E.stroke_line((64, B + 2), (232, H + 6), bow=-8, weight=1.0),
        E.stroke_line((236, H + 6), (414, B - 4), bow=7, weight=1.02),
        E.stroke_line((124, 240), (354, 262), bow=-4, weight=0.90),
    ])

    # B: Opened upper & lower counters for crisp legibility at heavier weight
    G["B"] = (E.adv(502), [
        E.stroke_line((84, H + 4), (82, B), bow=-5, weight=1.0),
        E.stroke_curve([
            ((84, H), (252, H + 16), (390, H - 30), (384, 534)),
            ((384, 534), (380, 418), (266, 376), (96, 380)),
        ], weight=0.93 * cm),
        E.stroke_curve([
            ((96, 382), (288, 388), (422, 326), (418, 178)),
            ((418, 178), (414, 22), (272, -14), (82, B + 2)),
        ], weight=0.95 * cm),
    ])

    # C: Optical overshoot (~102.5% of H visual height)
    c_segs = E.scale_segs_y([
        ((400, 594), (352, H + 20), (190, H + 16), (114, 574)),
        ((114, 574), (56, 464), (56, 224), (118, 114)),
        ((118, 114), (188, -18), (350, -16), (404, 108)),
    ], sy=1.115)
    G["C"] = (E.adv(472), [
        E.stroke_curve(c_segs, weight=0.98, start_scale=0.85, end_scale=0.87),
    ])

    # D: Generous open counter
    G["D"] = (E.adv(508), [
        E.stroke_line((84, H + 2), (82, B), bow=-5, weight=1.0),
        E.stroke_curve([
            ((84, H), (278, H + 16), (428, 592), (428, 352)),
            ((428, 352), (428, 108), (288, -16), (82, B + 2)),
        ], weight=0.96 * cm),
    ])

    G["E"] = (E.adv(438), [
        E.stroke_line((84, H + 4), (82, B), bow=-5, weight=1.0),
        E.stroke_line((84, H - 2), (366, H + 8), bow=4, weight=0.92),
        E.stroke_line((84, 368), (332, 378), bow=3, weight=0.89),
        E.stroke_line((82, B + 2), (374, B + 10), bow=-4, weight=0.93),
    ])

    G["F"] = (E.adv(414), [
        E.stroke_line((84, H + 4), (80, B - 2), bow=-5, weight=1.0),
        E.stroke_line((84, H - 2), (362, H + 10), bow=4, weight=0.92),
        E.stroke_line((84, 364), (324, 374), bow=3, weight=0.89),
    ])

    # G: Optical overshoot (~102.5% of H visual height)
    g_segs = E.scale_segs_y([
        ((402, 592), (354, H + 20), (188, H + 16), (114, 574)),
        ((114, 574), (54, 464), (56, 224), (118, 114)),
        ((118, 114), (190, -18), (352, -18), (408, 128)),
        ((408, 128), (418, 195), (414, 272), (406, 336)),
    ], sy=1.115)
    G["G"] = (E.adv(498), [
        E.stroke_curve(g_segs, weight=0.98, start_scale=0.85, end_scale=0.94),
        E.stroke_line((262, 330), (410, 340), bow=3, weight=0.90),
    ])

    G["H"] = (E.adv(492), [
        E.stroke_line((84, H + 4), (80, B - 2), bow=-4, weight=1.0),
        E.stroke_line((404, H + 6), (400, B - 2), bow=5, weight=1.0),
        E.stroke_line((84, 360), (402, 378), bow=4, weight=0.90),
    ])

    # UPPERCASE I — Crossbar-I (for standalone pronoun I, I'M, I'LL, I'VE)
    G["I"] = (E.adv(344), [
        E.stroke_line((172, H + 2), (170, B), bow=-4, weight=1.0),
        E.stroke_line((62, H - 2), (282, H + 8), bow=4, weight=0.92),
        E.stroke_line((58, B + 2), (278, B + 10), bow=-4, weight=0.92),
    ])

    # LOWERCASE i — Barless comic I (for inside words!)
    G["i"] = (E.adv(212), [
        E.stroke_line((106, H + 4), (102, B), bow=-4, weight=1.0),
    ])

    G["J"] = (E.adv(406), [
        E.stroke_curve([
            ((318, H + 4), (320, 450), (318, 240), (306, 128)),
            ((306, 128), (288, 6), (170, -26), (72, 72)),
        ], weight=0.98, end_scale=0.85),
    ])

    G["K"] = (E.adv(482), [
        E.stroke_line((84, H + 4), (82, B - 2), bow=-4, weight=1.0),
        E.stroke_line((396, H + 4), (96, 336), bow=-6, weight=0.94),
        E.stroke_line((172, 412), (412, B - 4), bow=6, weight=0.98),
    ])

    G["L"] = (E.adv(402), [
        E.stroke_line((84, H + 4), (80, B + 2), bow=-5, weight=1.0),
        E.stroke_line((80, B + 2), (352, B + 12), bow=-4, weight=0.94),
    ])

    G["M"] = (E.adv(628), [
        E.stroke_line((76, B - 2), (96, H + 4), bow=-4, weight=0.98),
        E.stroke_line((98, H + 2), (314, 222), bow=4, weight=0.92),
        E.stroke_line((314, 222), (526, H + 4), bow=-4, weight=0.92),
        E.stroke_line((528, H + 4), (548, B - 2), bow=5, weight=1.0),
    ])

    G["N"] = (E.adv(512), [
        E.stroke_line((84, B - 2), (86, H + 4), bow=-4, weight=0.98),
        E.stroke_line((88, H + 2), (422, B), bow=5, weight=0.95),
        E.stroke_line((424, B), (426, H + 4), bow=4, weight=0.98),
    ])

    # O: Clean open counter + optical overshoot (~102.5% of H visual height)
    o_outer, o_inner = E.expand_closed_loop(E.oval_points(260, 352, 186, 372, steps=36, squeeze_x=4), weight=0.97 * cm)
    G["O"] = (E.adv(520), [o_outer, o_inner])

    G["P"] = (E.adv(468), [
        E.stroke_line((84, H + 4), (80, B - 2), bow=-4, weight=1.0),
        E.stroke_curve([
            ((84, H), (258, H + 14), (400, H - 34), (394, 518)),
            ((394, 518), (388, 368), (258, 316), (84, 328)),
        ], weight=0.95 * cm),
    ])

    # Q: Matches O overshoot + calligraphic tail
    q_outer, q_inner = E.expand_closed_loop(E.oval_points(260, 352, 186, 372, steps=36, squeeze_x=4), weight=0.97 * cm)
    G["Q"] = (E.adv(526), [
        q_outer, q_inner,
        E.stroke_curve([
            ((284, 172), (344, 95), (408, 12), (476, -56)),
        ], weight=0.94, end_scale=0.84),
    ])

    # R: Generous open upper counter + lively anchored leg
    G["R"] = (E.adv(492), [
        E.stroke_line((84, H + 4), (80, B - 2), bow=-4, weight=1.0),
        E.stroke_curve([
            ((84, H), (262, H + 16), (402, H - 32), (396, 524)),
            ((396, 524), (390, 376), (258, 328), (84, 338)),
        ], weight=0.95 * cm),
        E.stroke_curve([
            ((204, 340), (284, 232), (350, 114), (418, B - 4)),
        ], weight=0.98),
    ])

    # S: Generous open counters + optical overshoot (~102.5% of H visual height)
    s_segs = E.scale_segs_y([
        ((396, 594), (356, H + 20), (180, H + 20), (112, 608)),
        ((112, 608), (58, 534), (78, 428), (206, 376)),
        ((206, 376), (360, 316), (420, 252), (408, 136)),
        ((408, 136), (392, -4), (212, -26), (74, 88)),
    ], sy=1.115)
    G["S"] = (E.adv(478), [
        E.stroke_curve(s_segs, weight=0.96 * cm, start_scale=0.84, end_scale=0.86),
    ])

    G["T"] = (E.adv(448), [
        E.stroke_line((44, H - 4), (404, H + 10), bow=5, weight=0.94),
        E.stroke_line((224, H), (220, B - 2), bow=-4, weight=1.0),
    ])

    G["U"] = (E.adv(494), [
        E.stroke_curve([
            ((84, H + 4), (82, 460), (80, 265), (90, 155)),
            ((90, 155), (108, -12), (380, -14), (402, 155)),
            ((402, 155), (412, 265), (410, 460), (408, H + 4)),
        ], weight=0.98),
    ])

    G["V"] = (E.adv(488), [
        E.stroke_line((64, H + 4), (242, B - 4), bow=-6, weight=1.0),
        E.stroke_line((246, B - 4), (424, H + 4), bow=6, weight=0.96),
    ])

    G["W"] = (E.adv(664), [
        E.stroke_line((58, H + 4), (176, B - 4), bow=-5, weight=1.0),
        E.stroke_line((180, B - 4), (332, 558), bow=4, weight=0.94),
        E.stroke_line((336, 558), (482, B - 4), bow=-4, weight=0.98),
        E.stroke_line((486, B - 4), (606, H + 4), bow=5, weight=0.96),
    ])

    G["X"] = (E.adv(480), [
        E.stroke_line((72, H + 4), (406, B - 2), bow=6, weight=1.0),
        E.stroke_line((402, H + 4), (68, B - 2), bow=-6, weight=0.96),
    ])

    G["Y"] = (E.adv(468), [
        E.stroke_line((62, H + 4), (234, 338), bow=-5, weight=0.98),
        E.stroke_line((404, H + 4), (234, 338), bow=5, weight=0.94),
        E.stroke_line((234, 342), (230, B - 2), bow=-3, weight=1.0),
    ])

    G["Z"] = (E.adv(460), [
        E.stroke_line((68, H - 2), (394, H + 8), bow=4, weight=0.94),
        E.stroke_line((390, H + 2), (66, B + 4), bow=-6, weight=0.98),
        E.stroke_line((64, B + 2), (400, B + 12), bow=-4, weight=0.94),
    ])

    # --- NUMERALS 0-9 ---

    z_outer, z_inner = E.expand_closed_loop(E.oval_points(242, 350, 166, 344, steps=34), weight=0.95 * cm)
    G["zero"] = (E.adv(484), [z_outer, z_inner])

    G["one"] = (E.adv(334), [
        E.stroke_line((184, H + 2), (180, B), bow=-4, weight=1.0),
        E.stroke_line((90, 578), (184, H + 2), bow=5, weight=0.90),
        E.stroke_line((88, B + 2), (270, B + 8), bow=-3, weight=0.90),
    ])

    G["two"] = (E.adv(464), [
        E.stroke_curve([
            ((78, 565), (126, H + 18), (364, H + 16), (382, 545)),
            ((382, 545), (398, 405), (226, 225), (72, B + 6)),
        ], weight=0.96, start_scale=0.85),
        E.stroke_line((72, B + 4), (394, B + 10), bow=-4, weight=0.94),
    ])

    G["three"] = (E.adv(462), [
        E.stroke_curve([
            ((86, 592), (156, H + 18), (370, H + 12), (374, 542)),
            ((374, 542), (376, 422), (276, 368), (176, 368)),
        ], weight=0.94, start_scale=0.85),
        E.stroke_curve([
            ((176, 368), (302, 366), (402, 300), (394, 162)),
            ((394, 162), (386, 10), (202, -20), (78, 92)),
        ], weight=0.96, end_scale=0.85),
    ])

    G["four"] = (E.adv(482), [
        E.stroke_line((330, H + 2), (326, B - 2), bow=-3, weight=1.0),
        E.stroke_line((328, H + 2), (62, 232), bow=-6, weight=0.94),
        E.stroke_line((62, 232), (418, 240), bow=4, weight=0.94),
    ])

    G["five"] = (E.adv(464), [
        E.stroke_line((370, H + 4), (104, H - 2), bow=4, weight=0.94),
        E.stroke_line((104, H - 2), (88, 392), bow=-3, weight=0.96),
        E.stroke_curve([
            ((88, 392), (192, 456), (394, 426), (392, 215)),
            ((392, 215), (390, 18), (212, -22), (76, 86)),
        ], weight=0.96, end_scale=0.85),
    ])

    G["six"] = (E.adv(478), [
        E.stroke_curve([
            ((356, 622), (276, H + 24), (112, 660), (84, 410)),
            ((84, 410), (58, 170), (114, -16), (254, -12)),
            ((254, -12), (396, -8), (416, 152), (390, 280)),
            ((390, 280), (360, 415), (174, 420), (88, 265)),
        ], weight=0.93 * cm, start_scale=0.84, end_scale=0.90),
    ])

    G["seven"] = (E.adv(448), [
        E.stroke_line((64, H - 2), (384, H + 10), bow=4, weight=0.94),
        E.stroke_line((382, H + 4), (160, B - 4), bow=10, weight=0.98),
    ])

    # 8: Clean open upper & lower counters
    e_top_o, e_top_i = E.expand_closed_loop(E.oval_points(242, 532, 148, 168, steps=28), weight=0.88 * cm)
    e_bot_o, e_bot_i = E.expand_closed_loop(E.oval_points(242, 178, 172, 184, steps=28), weight=0.91 * cm)
    G["eight"] = (E.adv(484), [e_top_o, e_top_i, e_bot_o, e_bot_i])

    G["nine"] = (E.adv(478), [
        E.stroke_curve([
            ((390, 435), (304, 280), (118, 285), (88, 420)),
            ((88, 420), (62, 548), (84, H + 10), (224, H + 12)),
            ((224, H + 12), (364, H + 16), (420, 530), (394, 290)),
            ((394, 290), (368, 40), (202, -22), (120, 78)),
        ], weight=0.93 * cm, start_scale=0.90, end_scale=0.84),
    ])

    # --- PUNCTUATION & QUOTES (v5: dots lowered ~50u to align cleanly with visual bottom of H) ---

    G["period"] = (E.adv(212), [
        E.dot_contour(106, 4, rx=56, ry=58),
    ])

    G["comma"] = (E.adv(220), [
        E.dot_contour(114, 8, rx=54, ry=56),
        E.stroke_curve([
            ((132, 2), (128, -74), (98, -138), (54, -176)),
        ], weight=0.70, end_scale=0.45),
    ])

    G["exclam"] = (E.adv(242), [
        E.stroke_line((124, H + 12), (114, 198), bow=-4, weight=1.02, start_scale=1.08, end_scale=0.76),
        E.dot_contour(110, 4, rx=56, ry=58),
    ])

    G["question"] = (E.adv(430), [
        E.stroke_curve([
            ((84, 565), (126, H + 20), (352, H + 20), (360, 545)),
            ((360, 545), (366, 425), (210, 375), (202, 200)),
        ], weight=0.96, start_scale=0.84, end_scale=0.78),
        E.dot_contour(198, 4, rx=56, ry=58),
    ])

    G["colon"] = (E.adv(220), [
        E.dot_contour(114, 415, rx=54, ry=56),
        E.dot_contour(108, 8, rx=54, ry=56),
    ])

    G["semicolon"] = (E.adv(226), [
        E.dot_contour(116, 415, rx=54, ry=56),
        E.dot_contour(112, 8, rx=54, ry=56),
        E.stroke_curve([
            ((130, 2), (126, -74), (96, -138), (52, -176)),
        ], weight=0.70, end_scale=0.45),
    ])

    G["quotesingle"] = (E.adv(180), [
        E.stroke_curve([
            ((96, H + 8), (92, 620), (80, 550), (66, 502)),
        ], weight=0.88, start_scale=1.08, end_scale=0.50),
    ])

    G["quoteright"] = (E.adv(194), [
        E.dot_contour(102, 668, rx=50, ry=52),
        E.stroke_curve([
            ((118, 664), (114, 590), (86, 526), (46, 488)),
        ], weight=0.68, end_scale=0.45),
    ])

    G["quoteleft"] = (E.adv(194), [
        E.dot_contour(92, 546, rx=50, ry=52),
        E.stroke_curve([
            ((76, 550), (80, 624), (108, 688), (148, 726)),
        ], weight=0.68, end_scale=0.45),
    ])

    G["quotedbl"] = (E.adv(334), [
        E.stroke_curve([((98, H + 8), (94, 620), (82, 550), (68, 502))], weight=0.86, start_scale=1.06, end_scale=0.50),
        E.stroke_curve([((236, H + 8), (232, 620), (220, 550), (206, 502))], weight=0.86, start_scale=1.06, end_scale=0.50),
    ])

    G["quotedblleft"] = (E.adv(360), [
        E.dot_contour(94, 546, rx=46, ry=48),
        E.stroke_curve([((78, 550), (82, 624), (110, 688), (148, 724))], weight=0.66, end_scale=0.45),
        E.dot_contour(240, 546, rx=46, ry=48),
        E.stroke_curve([((224, 550), (228, 624), (256, 688), (294, 724))], weight=0.66, end_scale=0.45),
    ])

    G["quotedblright"] = (E.adv(360), [
        E.dot_contour(104, 668, rx=46, ry=48),
        E.stroke_curve([((120, 664), (116, 590), (88, 526), (50, 488))], weight=0.66, end_scale=0.45),
        E.dot_contour(250, 668, rx=46, ry=48),
        E.stroke_curve([((266, 664), (262, 590), (234, 526), (196, 488))], weight=0.66, end_scale=0.45),
    ])

    G["hyphen"] = (E.adv(320), [
        E.stroke_line((62, 336), (258, 344), bow=3, weight=0.90),
    ])

    G["endash"] = (E.adv(450), [
        E.stroke_line((58, 336), (392, 344), bow=4, weight=0.90),
    ])

    G["emdash"] = (E.adv(672), [
        E.stroke_line((52, 336), (620, 344), bow=5, weight=0.90),
    ])

    G["parenleft"] = (E.adv(286), [
        E.stroke_curve([
            ((224, H + 42), (104, 580), (92, 130), (224, -90)),
        ], weight=0.88, start_scale=0.82, end_scale=0.82),
    ])

    G["parenright"] = (E.adv(286), [
        E.stroke_curve([
            ((62, H + 42), (182, 580), (194, 130), (62, -90)),
        ], weight=0.88, start_scale=0.82, end_scale=0.82),
    ])

    G["bracketleft"] = (E.adv(292), [
        E.stroke_line((102, H + 36), (98, -78), bow=-4, weight=0.90),
        E.stroke_line((102, H + 34), (236, H + 40), bow=3, weight=0.86),
        E.stroke_line((98, -76), (236, -70), bow=-3, weight=0.86),
    ])

    G["bracketright"] = (E.adv(292), [
        E.stroke_line((192, H + 36), (188, -78), bow=4, weight=0.90),
        E.stroke_line((56, H + 34), (192, H + 40), bow=3, weight=0.86),
        E.stroke_line((56, -76), (188, -70), bow=-3, weight=0.86),
    ])

    G["ellipsis"] = (E.adv(580), [
        E.dot_contour(98, 4, rx=52, ry=54),
        E.dot_contour(288, 4, rx=52, ry=54),
        E.dot_contour(478, 4, rx=52, ry=54),
    ])

    G["slash"] = (E.adv(388), [
        E.stroke_line((326, H + 36), (62, -60), bow=-6, weight=0.90),
    ])

    G["ampersand"] = (E.adv(540), [
        E.stroke_curve([
            ((448, 16), (318, 168), (120, 424), (124, 560)),
            ((124, 560), (128, H + 4), (308, H + 4), (306, 558)),
            ((306, 558), (304, 442), (76, 334), (76, 178)),
            ((76, 178), (76, -8), (292, -18), (446, 244)),
        ], weight=0.88 * cm, start_scale=0.90, end_scale=0.84),
    ])

    G["dollar"] = (E.adv(484), [
        E.stroke_curve([
            ((392, 565), (354, 672), (180, 672), (112, 578)),
            ((112, 578), (62, 512), (82, 418), (206, 372)),
            ((206, 372), (354, 316), (414, 255), (404, 152)),
            ((404, 152), (388, 26), (212, 6), (78, 108)),
        ], weight=0.90 * cm, start_scale=0.84, end_scale=0.86),
        E.stroke_line((246, H + 64), (236, -72), bow=-3, weight=0.84),
    ])

    p1_o, p1_i = E.expand_closed_loop(E.oval_points(154, 566, 84, 98, steps=24), weight=0.70 * cm)
    p2_o, p2_i = E.expand_closed_loop(E.oval_points(430, 136, 84, 98, steps=24), weight=0.70 * cm)
    G["percent"] = (E.adv(590), [
        p1_o, p1_i, p2_o, p2_i,
        E.stroke_line((472, H + 16), (108, -18), bow=-6, weight=0.86),
    ])

    # --- ADDITIONAL SYMBOLS (@ ^ _ = + * #) ---

    # @ (at): Inner oval + tail + sweeping calligraphic outer spiral
    at_o, at_i = E.expand_closed_loop(E.oval_points(286, 342, 98, 128, steps=28), weight=0.74 * cm)
    G["at"] = (E.adv(610), [
        at_o, at_i,
        E.stroke_curve([
            ((392, 468), (382, 365), (376, 265), (386, 224)),
            ((386, 224), (398, 185), (468, 186), (506, 258)),
            ((506, 258), (546, 336), (534, 494), (470, 588)),
            ((470, 588), (392, 698), (218, 706), (122, 594)),
            ((122, 594), (44, 502), (42, 236), (118, 114)),
            ((118, 114), (192, -6), (374, -22), (484, 58)),
        ], weight=0.74 * cm, start_scale=0.92, end_scale=0.84),
    ])

    # ^ (asciicircum)
    G["asciicircum"] = (E.adv(396), [
        E.stroke_line((66, 460), (196, H + 14), bow=-4, weight=0.90),
        E.stroke_line((198, H + 14), (330, 460), bow=4, weight=0.90),
    ])

    # _ (underscore)
    G["underscore"] = (E.adv(464), [
        E.stroke_line((38, -88), (426, -82), bow=-3, weight=0.88),
    ])

    # = (equal)
    G["equal"] = (E.adv(430), [
        E.stroke_line((64, 434), (366, 444), bow=3, weight=0.90),
        E.stroke_line((64, 248), (366, 258), bow=-3, weight=0.90),
    ])

    # < and > (less, greater): comic translation angle brackets
    G["less"] = (E.adv(350), [
        E.stroke_line((278, 576), (72, 350), bow=-4, weight=0.90),
        E.stroke_line((72, 350), (278, 124), bow=-4, weight=0.90),
    ])

    G["greater"] = (E.adv(350), [
        E.stroke_line((72, 576), (278, 350), bow=4, weight=0.90),
        E.stroke_line((278, 350), (72, 124), bow=4, weight=0.90),
    ])

    # + (plus)
    G["plus"] = (E.adv(450), [
        E.stroke_line((62, 344), (388, 354), bow=3, weight=0.90),
        E.stroke_line((226, 544), (222, 152), bow=-3, weight=0.92),
    ])

    # * (asterisk): 6-arm comic star near upper half
    G["asterisk"] = (E.adv(390), [
        E.stroke_line((195, 686), (193, 418), bow=-2, weight=0.78),
        E.stroke_line((78, 616), (312, 488), bow=2, weight=0.76),
        E.stroke_line((312, 618), (78, 486), bow=-2, weight=0.76),
    ])

    # # (numbersign)
    G["numbersign"] = (E.adv(504), [
        E.stroke_line((182, H + 6), (138, B - 2), bow=-3, weight=0.86),
        E.stroke_line((364, H + 6), (320, B - 2), bow=3, weight=0.86),
        E.stroke_line((58, 460), (452, 472), bow=3, weight=0.84),
        E.stroke_line((44, 232), (438, 244), bow=-3, weight=0.84),
    ])

    # --- ACCENTED LATIN (ALL-CAPS COMIC FORMS; Í & Ï USE BARLESS i!) ---

    def acute_accent(cx, base_y=792):
        return [E.stroke_line((cx - 32, base_y), (cx + 64, base_y + 94), bow=-4, weight=0.80, start_scale=0.82, end_scale=1.02)]

    def dieresis_accent(cx, base_y=842):
        return [
            E.dot_contour(cx - 72, base_y, rx=44, ry=46),
            E.dot_contour(cx + 72, base_y, rx=44, ry=46),
        ]

    def tilde_accent(cx, base_y=834):
        return [
            E.stroke_curve([
                ((cx - 126, base_y - 16), (cx - 64, base_y + 52), (cx - 12, base_y + 24), (cx + 8, base_y)),
                ((cx + 8, base_y), (cx + 28, base_y - 24), (cx + 76, base_y - 46), (cx + 132, base_y + 26)),
            ], weight=0.76, start_scale=0.84, end_scale=0.84),
        ]

    G["Aacute"] = (G["A"][0], G["A"][1] + acute_accent(236, 796))
    G["Eacute"] = (G["E"][0], G["E"][1] + acute_accent(212, 796))
    G["Iacute"] = (E.adv(242), [E.stroke_line((122, H + 4), (118, B), bow=-4, weight=1.0)] + acute_accent(126, 796))
    G["Oacute"] = (G["O"][0], G["O"][1] + acute_accent(260, 808))
    G["Uacute"] = (G["U"][0], G["U"][1] + acute_accent(246, 796))
    G["Ntilde"] = (G["N"][0], G["N"][1] + tilde_accent(254, 838))
    G["Edieresis"] = (G["E"][0], G["E"][1] + dieresis_accent(216, 846))
    G["Idieresis"] = (E.adv(274), [E.stroke_line((138, H + 4), (134, B), bow=-4, weight=1.0)] + dieresis_accent(138, 846))

    return G


def build_kerning_pairs():
    """v3 Optical kerning pairs calibrated to X_SCALE=1.18 + audit refinements."""
    return {
        # Classic comic diagonal & overhang pairs
        ("A", "V"): -70, ("A", "W"): -58, ("A", "Y"): -74, ("A", "T"): -62,
        ("A", "C"): -24, ("A", "O"): -24, ("A", "G"): -24, ("A", "Q"): -24,
        ("A", "U"): -18, ("A", "J"): -14, ("A", "quotesingle"): -66, ("A", "quoteright"): -66,

        ("F", "A"): -70, ("F", "O"): -22, ("F", "C"): -18, ("F", "G"): -18,
        ("F", "J"): -50, ("F", "period"): -80, ("F", "comma"): -80, ("F", "i"): -10,

        # Opened LA (v4: ~40u optical clearance so L foot and A leg never nearly touch)
        ("L", "A"): -2, ("L", "T"): -66, ("L", "V"): -68, ("L", "W"): -56,
        ("L", "Y"): -72, ("L", "O"): -22, ("L", "C"): -20, ("L", "G"): -20,
        ("L", "U"): -20, ("L", "quotesingle"): -62, ("L", "quoteright"): -62,

        # Tightened PA (audit v3)
        ("P", "A"): -78, ("P", "J"): -42, ("P", "period"): -80, ("P", "comma"): -80,
        ("P", "O"): -14,

        # Loosened TT (+30u) and TY (+30u: -16 -> +14) per v6 audit
        ("T", "T"): 30,
        ("T", "A"): -66, ("T", "O"): -28, ("T", "C"): -26, ("T", "G"): -26,
        ("T", "Q"): -26, ("T", "J"): -42, ("T", "Y"): 14, ("T", "S"): -16,
        ("T", "period"): -76, ("T", "comma"): -76, ("T", "colon"): -30, ("T", "semicolon"): -30,
        ("T", "hyphen"): -38, ("T", "i"): -16,

        ("V", "A"): -70, ("V", "O"): -26, ("V", "C"): -24, ("V", "G"): -24,
        ("V", "J"): -42, ("V", "period"): -76, ("V", "comma"): -76, ("V", "hyphen"): -30,
        ("V", "i"): -12,

        ("W", "A"): -58, ("W", "E"): -16, ("W", "O"): -24, ("W", "C"): -22,
        ("W", "G"): -22, ("W", "J"): -36, ("W", "period"): -66, ("W", "comma"): -66,
        ("W", "hyphen"): -26, ("W", "i"): -10,

        ("Y", "A"): -74, ("Y", "O"): -30, ("Y", "C"): -28, ("Y", "G"): -28,
        ("Y", "Q"): -28, ("Y", "S"): -20, ("Y", "J"): -42,
        ("Y", "period"): -80, ("Y", "comma"): -80, ("Y", "hyphen"): -42, ("Y", "i"): -14,

        # Round/diagonal & comic dialogue pairs
        ("C", "A"): -22, ("C", "O"): -14, ("C", "G"): -14,
        ("D", "A"): -24, ("D", "V"): -22, ("D", "W"): -18, ("D", "Y"): -26,
        ("D", "T"): -20, ("D", "period"): -30, ("D", "comma"): -30,
        ("O", "A"): -22, ("O", "T"): -24, ("O", "V"): -24, ("O", "W"): -20,
        ("O", "Y"): -26, ("O", "X"): -20,
        ("K", "A"): -16, ("K", "O"): -26, ("K", "C"): -24, ("K", "G"): -24,
        ("K", "U"): -16, ("K", "Y"): -16,
        ("R", "O"): -16, ("R", "T"): -26, ("R", "Y"): -28, ("R", "V"): -24, ("R", "W"): -18,
        ("R", "U"): -14, ("R", "A"): -14,
        # Loosened BB (audit v3: prevents adjacent bowls pinching in KABBALISTIC at small sizes)
        ("B", "B"): 15,
        ("B", "A"): -16, ("B", "V"): -18, ("B", "Y"): -20, ("B", "T"): -16,
        ("G", "A"): -16, ("G", "T"): -18, ("G", "Y"): -20, ("G", "V"): -16,
        ("J", "A"): -24, ("J", "O"): -12,
        ("N", "A"): -14,
        ("S", "T"): -14, ("S", "Y"): -16, ("S", "A"): -12,
        ("U", "A"): -18, ("U", "period"): -26, ("U", "comma"): -26,
        ("X", "O"): -20, ("X", "C"): -18, ("X", "G"): -18,

        # Contractions & apostrophe/curly-quote pairs (v5: loosened I' / I’ from -58 -> -25)
        ("I", "quotesingle"): -25, ("I", "quoteright"): -25,
        ("N", "quotesingle"): -38, ("N", "quoteright"): -38,
        ("D", "quotesingle"): -32, ("D", "quoteright"): -32,
        ("T", "quotesingle"): -26, ("T", "quoteright"): -26,
        ("Y", "quotesingle"): -24, ("Y", "quoteright"): -24,
        ("E", "quotesingle"): -22, ("E", "quoteright"): -22,
        ("S", "quotesingle"): -22, ("S", "quoteright"): -22,

        # Opened 'T / ’T (v4: ~70u optical clearance so apostrophe breathes before T crossbar)
        ("quotesingle", "T"): 0, ("quoteright", "T"): 0,
        ("quotesingle", "S"): -38, ("quoteright", "S"): -38,
        ("quotesingle", "M"): -48, ("quoteright", "M"): -48,
        ("quotesingle", "V"): -44, ("quoteright", "V"): -44,
        ("quotesingle", "L"): -44, ("quoteright", "L"): -44,
        ("quotesingle", "D"): -38, ("quoteright", "D"): -38,
        ("quotesingle", "R"): -34, ("quoteright", "R"): -34,
        ("quotesingle", "A"): -68, ("quoteright", "A"): -68,
        ("quoteleft", "A"): -58,

        # Punctuation tightening
        ("R", "period"): -20, ("R", "comma"): -20,
        ("A", "exclam"): -14, ("L", "exclam"): -14,
    }


def build_font(output_path: str, cfg: StyleConfig):
    glyph_defs = build_glyph_definitions(cfg)
    glyph_order = list(glyph_defs.keys())

    cmap = {
        0x0020: "space",
        0x00A0: "space",
        0x0021: "exclam",
        0x0022: "quotedbl",
        0x0023: "numbersign",
        0x0024: "dollar",
        0x0025: "percent",
        0x0026: "ampersand",
        0x0027: "quotesingle",
        0x0028: "parenleft",
        0x0029: "parenright",
        0x002A: "asterisk",
        0x002B: "plus",
        0x002C: "comma",
        0x002D: "hyphen",
        0x002E: "period",
        0x002F: "slash",
        0x003A: "colon",
        0x003B: "semicolon",
        0x003C: "less",
        0x003D: "equal",
        0x003E: "greater",
        0x003F: "question",
        0x0040: "at",
        0x005B: "bracketleft",
        0x005D: "bracketright",
        0x005E: "asciicircum",
        0x005F: "underscore",
        0x00C1: "Aacute", 0x00E1: "Aacute",
        0x00C9: "Eacute", 0x00E9: "Eacute",
        0x00CB: "Edieresis", 0x00EB: "Edieresis",
        0x00CD: "Iacute", 0x00ED: "Iacute",
        0x00CF: "Idieresis", 0x00EF: "Idieresis",
        0x00D1: "Ntilde", 0x00F1: "Ntilde",
        0x00D3: "Oacute", 0x00F3: "Oacute",
        0x00DA: "Uacute", 0x00FA: "Uacute",
        0x2013: "endash",
        0x2014: "emdash",
        0x2018: "quoteleft",
        0x2019: "quoteright",
        0x201C: "quotedblleft",
        0x201D: "quotedblright",
        0x2026: "ellipsis",
    }

    digits = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    for idx, name in enumerate(digits):
        cmap[ord("0") + idx] = name

    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        cmap[ord(ch)] = ch
    for ch in "abcdefghijklmnopqrstuvwxyz":
        if ch == "i":
            cmap[ord("i")] = "i"
        else:
            cmap[ord(ch)] = ch.upper()

    glyf_dict = {}
    hmtx_dict = {}
    for name, (adv, contours) in glyph_defs.items():
        g = contours_to_ttglyph(contours)
        glyf_dict[name] = g
        g.recalcBounds(None)
        lsb = g.xMin if g.numberOfContours != 0 else 0
        hmtx_dict[name] = (adv, lsb)

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyf_dict)
    fb.setupHorizontalMetrics(hmtx_dict)
    fb.setupHorizontalHeader(ascent=ASCENDER, descent=DESCENDER)

    name_strings = {
        "familyName": "Unsong Comic",
        "styleName": cfg.style_name,
        "uniqueFontIdentifier": cfg.unique_id,
        "fullName": cfg.full_name,
        "version": "Version 6.000",
        "psName": cfg.ps_name,
        "designer": "Unsong Graphic Novel Studio",
        "description": "Original hand-lettered comic dialogue typeface for Unsong.",
    }
    fb.setupNameTable(name_strings)
    fb.setupOS2(
        sTypoAscender=ASCENDER,
        sTypoDescender=DESCENDER,
        sTypoLineGap=140,
        usWinAscent=ASCENDER + 140,
        usWinDescent=abs(DESCENDER) + 20,
        sxHeight=CAP_H,
        sCapHeight=CAP_H,
        usWeightClass=cfg.weight_class,
        fsSelection=cfg.fs_selection,
    )
    fb.setupPost(italicAngle=-cfg.slant_deg)
    fb.setupHead(unitsPerEm=UPM, macStyle=cfg.mac_style)

    font = fb.font

    # 1. Legacy TrueType 'kern' table (format 0)
    kern_pairs = build_kerning_pairs()
    kern_table = newTable("kern")
    kern_table.version = 0
    subtable = KernTable_format_0()
    subtable.coverage = 1
    subtable.version = 0
    subtable.kernTable = dict(kern_pairs)
    kern_table.kernTables = [subtable]
    font["kern"] = kern_table

    # 2. OpenType 'GSUB' calt (automatic Crossbar-I) + 'GPOS' kern feature for HarfBuzz / Pillow+Raqm
    fea_lines = [
        "languagesystem DFLT dflt;",
        "languagesystem latn dflt;",
        "@LETTER = [A B C D E F G H I i J K L M N O P Q R S T U V W X Y Z Aacute Eacute Edieresis Iacute Idieresis Ntilde Oacute Uacute];",
        "feature calt {",
        "    sub @LETTER I' by i;",
        "    sub I' @LETTER by i;",
        "} calt;",
        "feature kern {",
    ]
    for (left, right), val in sorted(kern_pairs.items()):
        fea_lines.append(f"    pos {left} {right} {val};")
    fea_lines.append("} kern;")
    addOpenTypeFeaturesFromString(font, "\n".join(fea_lines))

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    tmp_path = output_path + ".tmp"
    font.save(tmp_path)
    os.replace(tmp_path, output_path)
    print(f"Built {output_path} ({cfg.style_name}, {len(glyph_order)} glyphs, {len(kern_pairs)} kern pairs)")


if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    build_font(os.path.join(BASE_DIR, "UnsongComic-Regular.ttf"), REGULAR_V3)
    build_font(os.path.join(BASE_DIR, "UnsongComic-BoldItalic.ttf"), BOLD_ITALIC_V3)
