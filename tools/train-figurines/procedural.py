"""Parametric procedural chess figurine generator (hollow, semi-filled, filled) + hard synthetic negatives."""

from __future__ import annotations

import math
import random
from PIL import Image, ImageDraw
import numpy as np


def _draw_base(
    draw: ImageDraw.ImageDraw,
    cx: float,
    y_bot: float,
    half_w: float,
    h: float,
    fill_color: int,
    outline_color: int,
    stroke: int,
    tiers: int = 2,
) -> float:
    """Draw a 1- or 2-tier figurine pedestal and return the top y coordinate."""
    y = y_bot
    for t in range(tiers):
        tw = half_w * (1.0 - 0.14 * t)
        th = h * (0.55 if t == 0 else 0.45)
        draw.rounded_rectangle(
            [cx - tw, y - th, cx + tw, y],
            radius=max(1.0, th * 0.35),
            fill=fill_color,
            outline=outline_color,
            width=stroke,
        )
        y -= th * 0.85
    return y


def _render_rook(rng: random.Random, size: int, filled: bool, stroke: int) -> Image.Image:
    img = Image.new("L", (size, size), 255)
    d = ImageDraw.Draw(img)
    cx = size * 0.5
    fill = 0 if filled else 255
    out = 0

    base_w = size * rng.uniform(0.30, 0.39)
    base_h = size * rng.uniform(0.14, 0.21)
    y_top_base = _draw_base(d, cx, size * 0.90, base_w, base_h, fill, out, stroke, tiers=rng.choice([1, 2]))

    # Tower shaft (tapered trapezoid)
    shaft_bot_w = base_w * rng.uniform(0.68, 0.84)
    shaft_top_w = shaft_bot_w * rng.uniform(0.74, 0.94)
    y_neck = size * rng.uniform(0.34, 0.44)
    d.polygon(
        [
            (cx - shaft_bot_w, y_top_base + 1),
            (cx + shaft_bot_w, y_top_base + 1),
            (cx + shaft_top_w, y_neck),
            (cx - shaft_top_w, y_neck),
        ],
        fill=fill,
        outline=out,
        width=stroke,
    )

    # Battlement head + 3 merlons
    head_w = shaft_top_w * rng.uniform(1.12, 1.38)
    head_bot = y_neck + size * rng.uniform(0.02, 0.05)
    merlon_top = size * rng.uniform(0.10, 0.18)
    merlon_h = size * rng.uniform(0.09, 0.16)
    notch_y = merlon_top + merlon_h
    n_merlons = 3
    # Build polygon tracing battlement
    pts = [
        (cx - head_w, head_bot),
        (cx - head_w, merlon_top),
    ]
    total_w = 2.0 * head_w
    gap_ratio = rng.uniform(0.16, 0.24)
    gap_w = total_w * gap_ratio
    merlon_w = (total_w - (n_merlons - 1) * gap_w) / n_merlons
    x = cx - head_w
    for i in range(n_merlons):
        pts.append((x, merlon_top))
        pts.append((x + merlon_w, merlon_top))
        if i < n_merlons - 1:
            pts.append((x + merlon_w, notch_y))
            pts.append((x + merlon_w + gap_w, notch_y))
        x += merlon_w + gap_w
    pts.append((cx + head_w, head_bot))
    d.polygon(pts, fill=fill, outline=out, width=stroke)

    # Horizontal accent lines (classic hollow or white-on-black bands)
    line_col = 255 if filled else 0
    if filled and rng.random() < 0.75:
        d.line([(cx - shaft_top_w * 0.85, y_neck + 2), (cx + shaft_top_w * 0.85, y_neck + 2)], fill=line_col, width=max(1, stroke // 2))
        d.line([(cx - base_w * 0.75, y_top_base), (cx + base_w * 0.75, y_top_base)], fill=line_col, width=max(1, stroke // 2))
    elif not filled and rng.random() < 0.55:
        d.line([(cx - head_w * 0.9, head_bot), (cx + head_w * 0.9, head_bot)], fill=0, width=stroke)
    return img


def _render_bishop(rng: random.Random, size: int, filled: bool, stroke: int) -> Image.Image:
    img = Image.new("L", (size, size), 255)
    d = ImageDraw.Draw(img)
    cx = size * 0.5
    fill = 0 if filled else 255
    out = 0

    base_w = size * rng.uniform(0.28, 0.39)
    base_h = size * rng.uniform(0.12, 0.19)
    y_top_base = _draw_base(d, cx, size * 0.90, base_w, base_h, fill, out, stroke, tiers=rng.choice([1, 2]))

    # Optional curved ribbon / collar above base
    if rng.random() < 0.65:
        cw = base_w * rng.uniform(0.55, 0.72)
        ch = size * rng.uniform(0.05, 0.08)
        d.rounded_rectangle([cx - cw, y_top_base - ch, cx + cw, y_top_base + 1], radius=ch * 0.4, fill=fill, outline=out, width=stroke)
        y_collar = y_top_base - ch
    else:
        y_collar = y_top_base

    # Mitre body (pointed teardrop / dome)
    mitre_w = size * rng.uniform(0.20, 0.30)
    mitre_top = size * rng.uniform(0.18, 0.25)
    mitre_mid = (mitre_top + y_collar) * rng.uniform(0.48, 0.58)
    pts = []
    # Trace smooth pointed mitre using parametric curve
    steps = 16
    for i in range(steps + 1):
        t = i / steps
        ang = t * math.pi
        # right side from top (0) to bottom (pi)
        w_t = mitre_w * (math.sin(ang) ** rng.uniform(0.65, 0.95))
        y_t = mitre_top + (y_collar - mitre_top) * (0.5 - 0.5 * math.cos(ang))
        pts.append((cx + w_t, y_t))
    for i in range(steps, -1, -1):
        t = i / steps
        ang = t * math.pi
        w_t = mitre_w * (math.sin(ang) ** rng.uniform(0.65, 0.95))
        y_t = mitre_top + (y_collar - mitre_top) * (0.5 - 0.5 * math.cos(ang))
        pts.append((cx - w_t, y_t))
    d.polygon(pts, fill=fill, outline=out, width=stroke)

    # Top finial knob
    knob_r = size * rng.uniform(0.045, 0.075)
    ky = mitre_top - knob_r * rng.uniform(0.7, 1.1)
    d.ellipse([cx - knob_r, ky - knob_r, cx + knob_r, ky + knob_r], fill=fill, outline=out, width=stroke)

    # Characteristic mitre slit or cross!
    style = rng.choice(["slit_r", "slit_l", "cross", "slit_r"])
    mark_col = 255 if filled else 0
    mark_w = max(2, int(round(stroke * rng.uniform(0.9, 1.4))))
    if style == "cross":
        cs = mitre_w * rng.uniform(0.45, 0.65)
        d.line([(cx - cs, mitre_mid), (cx + cs, mitre_mid)], fill=mark_col, width=mark_w)
        d.line([(cx, mitre_mid - cs * 1.1), (cx, mitre_mid + cs * 1.1)], fill=mark_col, width=mark_w)
    else:
        sgn = 1.0 if style == "slit_r" else -1.0
        # Diagonal notch cutting from side into center of mitre
        x1 = cx + sgn * mitre_w * rng.uniform(0.75, 1.05)
        y1 = mitre_top + (y_collar - mitre_top) * rng.uniform(0.22, 0.36)
        x2 = cx - sgn * mitre_w * rng.uniform(0.05, 0.30)
        y2 = mitre_top + (y_collar - mitre_top) * rng.uniform(0.55, 0.70)
        if not filled:
            # Draw white gap then dark slit line for crisp open notch
            d.line([(x1, y1), (x2, y2)], fill=255, width=mark_w + 2)
            d.line([(x1, y1), (x2, y2)], fill=0, width=mark_w)
        else:
            d.line([(x1, y1), (x2, y2)], fill=255, width=mark_w + 1)
    return img


def _render_queen(rng: random.Random, size: int, filled: bool, stroke: int) -> Image.Image:
    img = Image.new("L", (size, size), 255)
    d = ImageDraw.Draw(img)
    cx = size * 0.5
    fill = 0 if filled else 255
    out = 0

    base_w = size * rng.uniform(0.28, 0.38)
    base_h = size * rng.uniform(0.14, 0.21)
    y_top_base = _draw_base(d, cx, size * 0.90, base_w, base_h, fill, out, stroke, tiers=rng.choice([1, 2]))

    # Crown with 3, 4, or 5 spikes fanning outward
    n_spikes = rng.choice([3, 5, 5, 5])
    crown_bot_w = base_w * rng.uniform(0.80, 0.96)
    crown_top_w = size * rng.uniform(0.35, 0.44)
    valley_y = size * rng.uniform(0.46, 0.58)
    tip_y_mid = size * rng.uniform(0.16, 0.24)
    tip_y_side = tip_y_mid + size * rng.uniform(0.05, 0.14)

    pts = [(cx - crown_bot_w, y_top_base + 1)]
    tip_coords = []
    for i in range(n_spikes):
        frac = -1.0 + 2.0 * i / (n_spikes - 1)  # -1 .. +1
        tx = cx + frac * crown_top_w
        ty = tip_y_mid + (tip_y_side - tip_y_mid) * (frac * frac)
        pts.append((tx, ty))
        tip_coords.append((tx, ty))
        if i < n_spikes - 1:
            frac_mid = -1.0 + 2.0 * (i + 0.5) / (n_spikes - 1)
            vx = cx + frac_mid * crown_bot_w * rng.uniform(0.75, 0.95)
            vy = valley_y + size * rng.uniform(-0.03, 0.03)
            pts.append((vx, vy))
    pts.append((cx + crown_bot_w, y_top_base + 1))
    d.polygon(pts, fill=fill, outline=out, width=stroke)

    # Pearls / orbs on crown tips
    if rng.random() < 0.85:
        orb_r = size * rng.uniform(0.032, 0.055)
        for tx, ty in tip_coords:
            d.ellipse([tx - orb_r, ty - orb_r, tx + orb_r, ty + orb_r], fill=fill, outline=out, width=max(1, stroke - 1))

    # Band line on base when filled
    if filled and rng.random() < 0.75:
        d.line([(cx - crown_bot_w * 0.85, y_top_base - 1), (cx + crown_bot_w * 0.85, y_top_base - 1)], fill=255, width=max(1, stroke // 2))
    return img


def _render_king(rng: random.Random, size: int, filled: bool, stroke: int) -> Image.Image:
    img = Image.new("L", (size, size), 255)
    d = ImageDraw.Draw(img)
    cx = size * 0.5
    fill = 0 if filled else 255
    out = 0

    base_w = size * rng.uniform(0.28, 0.37)
    base_h = size * rng.uniform(0.13, 0.19)
    y_top_base = _draw_base(d, cx, size * 0.90, base_w, base_h, fill, out, stroke, tiers=rng.choice([1, 2]))

    # Two rounded side lobes (crown body)
    lobe_top = size * rng.uniform(0.32, 0.42)
    lobe_bot = y_top_base + 1
    lobe_spread = size * rng.uniform(0.14, 0.20)
    lobe_rx = size * rng.uniform(0.16, 0.23)
    lobe_cy = (lobe_top + lobe_bot) * 0.5
    lobe_ry = (lobe_bot - lobe_top) * 0.52

    # Draw left and right lobes + central spine
    d.ellipse([cx - lobe_spread - lobe_rx, lobe_cy - lobe_ry, cx - lobe_spread + lobe_rx, lobe_cy + lobe_ry], fill=fill, outline=out, width=stroke)
    d.ellipse([cx + lobe_spread - lobe_rx, lobe_cy - lobe_ry, cx + lobe_spread + lobe_rx, lobe_cy + lobe_ry], fill=fill, outline=out, width=stroke)
    # Central arch/core bridging the lobes
    core_w = size * rng.uniform(0.08, 0.14)
    d.ellipse([cx - core_w, lobe_top - size * 0.03, cx + core_w, lobe_bot], fill=fill, outline=out, width=stroke)

    # Interior vertical divider (classic King silhouette detail)
    if filled:
        if rng.random() < 0.7:
            d.line([(cx, lobe_top + 3), (cx, lobe_bot - 4)], fill=255, width=max(1, stroke // 2))
            d.line([(cx - base_w * 0.75, y_top_base), (cx + base_w * 0.75, y_top_base)], fill=255, width=max(1, stroke // 2))
    else:
        d.line([(cx, lobe_top + 2), (cx, lobe_bot - 2)], fill=0, width=max(1, stroke))

    # Top cross (defining feature of King!)
    cross_bot = lobe_top - size * rng.uniform(0.01, 0.04)
    cross_top = size * rng.uniform(0.07, 0.14)
    cross_mid = cross_top + (cross_bot - cross_top) * rng.uniform(0.35, 0.50)
    cross_arm = size * rng.uniform(0.09, 0.15)
    cw = max(2, int(round(stroke * rng.uniform(1.0, 1.8))))
    d.line([(cx, cross_top), (cx, cross_bot)], fill=0, width=cw)
    d.line([(cx - cross_arm, cross_mid), (cx + cross_arm, cross_mid)], fill=0, width=cw)
    return img


def _render_knight(rng: random.Random, size: int, filled: bool, stroke: int) -> Image.Image:
    img = Image.new("L", (size, size), 255)
    d = ImageDraw.Draw(img)
    cx = size * 0.5
    fill = 0 if filled else 255
    out = 0

    base_w = size * rng.uniform(0.29, 0.39)
    base_h = size * rng.uniform(0.11, 0.18)
    y_top_base = _draw_base(d, cx, size * 0.90, base_w, base_h, fill, out, stroke, tiers=rng.choice([1, 2]))

    # Horse head silhouette facing left (mirror ~15% at end)
    # Normalized key points (x in [-0.45..0.45], y in [0.10..y_top_base])
    j = lambda lo, hi: rng.uniform(lo, hi)
    neck_r = cx + base_w * j(0.75, 0.95)
    neck_l = cx - base_w * j(0.55, 0.78)
    y_bot = y_top_base + 1
    ear_x = cx + size * j(-0.08, 0.06)
    ear_y = size * j(0.09, 0.17)
    crown_x = cx + size * j(0.08, 0.20)
    crown_y = size * j(0.15, 0.24)
    mane_mid_x = cx + size * j(0.28, 0.40)
    mane_mid_y = size * j(0.36, 0.50)
    mane_low_x = cx + size * j(0.30, 0.41)
    mane_low_y = size * j(0.60, 0.72)

    snout_top_x = cx - size * j(0.32, 0.42)
    snout_top_y = size * j(0.42, 0.52)
    snout_bot_x = cx - size * j(0.26, 0.36)
    snout_bot_y = size * j(0.52, 0.62)
    jaw_x = cx - size * j(0.04, 0.14)
    jaw_y = size * j(0.46, 0.56)
    chest_x = cx - size * j(0.18, 0.28)
    chest_y = size * j(0.64, 0.74)
    forehead_x = cx - size * j(0.14, 0.24)
    forehead_y = size * j(0.24, 0.34)

    poly = [
        (neck_l, y_bot),
        (chest_x, chest_y),
        (jaw_x, jaw_y),
        (snout_bot_x, snout_bot_y),
        (snout_top_x, snout_top_y),
        (forehead_x, forehead_y),
        (ear_x, ear_y),
        (crown_x, crown_y),
        (mane_mid_x, mane_mid_y),
        (mane_low_x, mane_low_y),
        (neck_r, y_bot),
    ]
    d.polygon(poly, fill=fill, outline=out, width=stroke)

    # Eye dot & nostril detail
    detail_col = 255 if filled else 0
    ex = cx - size * j(0.06, 0.14)
    ey = size * j(0.31, 0.38)
    er = max(1.5, size * j(0.025, 0.045))
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=detail_col)
    if rng.random() < 0.7:
        # Mane curve line
        d.line(
            [(crown_x - size * 0.04, crown_y + size * 0.06), (mane_mid_x - size * 0.07, mane_mid_y), (mane_low_x - size * 0.08, mane_low_y)],
            fill=detail_col,
            width=max(1, stroke // 2),
        )
    if rng.random() < 0.15:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    return img


RENDERERS = {
    "N": _render_knight,
    "B": _render_bishop,
    "R": _render_rook,
    "Q": _render_queen,
    "K": _render_king,
}


def render_procedural_piece(piece: str, rng: random.Random, size: int = 96) -> np.ndarray:
    """Render a procedural figurine ('N','B','R','Q','K') as uint8 grayscale [size, size]."""
    filled = rng.random() < 0.36
    stroke = rng.randint(max(2, size // 32), max(4, size // 14))
    img = RENDERERS[piece](rng, size, filled=filled, stroke=stroke)
    return np.array(img, dtype=np.uint8)


def render_synthetic_noise(rng: random.Random, size: int = 64) -> np.ndarray:
    """Render non-figurine noise/lines/blobs/fragments for the OTHER class."""
    img = Image.new("L", (size, size), 255)
    d = ImageDraw.Draw(img)
    kind = rng.choice(["hline", "vline", "box", "blobs", "slash", "bracket", "grid", "dots"])
    if kind == "hline":
        y = rng.randint(size // 4, 3 * size // 4)
        d.line([(4, y), (size - 4, y)], fill=0, width=rng.randint(2, 7))
    elif kind == "vline":
        x = rng.randint(size // 4, 3 * size // 4)
        d.line([(x, 4), (x, size - 4)], fill=0, width=rng.randint(2, 7))
    elif kind == "box":
        x0, y0 = rng.randint(6, 18), rng.randint(6, 18)
        x1, y1 = rng.randint(size - 18, size - 6), rng.randint(size - 18, size - 6)
        fill = 0 if rng.random() < 0.3 else 255
        d.rectangle([x0, y0, x1, y1], fill=fill, outline=0, width=rng.randint(2, 6))
    elif kind == "blobs":
        for _ in range(rng.randint(2, 6)):
            x = rng.randint(8, size - 8)
            y = rng.randint(8, size - 8)
            r = rng.randint(3, 12)
            d.ellipse([x - r, y - r, x + r, y + r], fill=0)
    elif kind == "slash":
        d.line([(rng.randint(6, 20), size - 8), (size - rng.randint(6, 20), 8)], fill=0, width=rng.randint(3, 8))
    elif kind == "bracket":
        x = rng.randint(size // 3, 2 * size // 3)
        d.arc([x - 16, 6, x + 16, size - 6], start=rng.choice([90, 270]), end=rng.choice([270, 90]), fill=0, width=rng.randint(3, 7))
    elif kind == "grid":
        for _ in range(rng.randint(2, 4)):
            p = rng.randint(8, size - 8)
            d.line([(6, p), (size - 6, p)], fill=0, width=2)
            d.line([(p, 6), (p, size - 6)], fill=0, width=2)
    else:
        for _ in range(rng.randint(2, 4)):
            x = rng.randint(8, size - 8)
            y = size - rng.randint(10, 20)
            r = rng.randint(3, 6)
            d.ellipse([x - r, y - r, x + r, y + r], fill=0)
    return np.array(img, dtype=np.uint8)
