"""Generate original MIT-licensed default Orca Hydrogel assets for OwnHaiLing_Skin.

All artwork is procedurally rendered with Pillow at 2x supersampling (LANCZOS downscale).
No external copyrighted artwork or private character assets are used.

Usage:
    python tools/generate_default_assets.py
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
ICON_PATH = ROOT / "icon.png"

# Exact palette aligned with theme/parts/00-tokens.css
OBSIDIAN = (18, 22, 36, 255)
OBSIDIAN_MID = (30, 38, 60, 255)
OBSIDIAN_SOFT = (44, 56, 86, 255)
SNOW = (248, 251, 255, 255)
SNOW_SHADE = (214, 232, 250, 255)
JELLY_DEEP = (27, 108, 227, 255)
JELLY_BLUE = (47, 150, 255, 255)
JELLY_CYAN = (103, 223, 255, 255)
JELLY_MIST = (212, 245, 255, 255)
AMBER = (232, 166, 75, 255)
AMBER_BRIGHT = (255, 217, 138, 255)
BLUSH = (244, 132, 150, 175)
RIM_BLUE = (118, 208, 255, 220)


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/consolab.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "C:/Windows/Fonts/consola.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for path in candidates:
        p = Path(path)
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                pass
    return ImageFont.load_default()


def _linear_gradient(
    size: tuple[int, int],
    c1: tuple[int, int, int, int],
    c2: tuple[int, int, int, int],
    angle_deg: float = 135.0,
) -> Image.Image:
    w, h = size
    rad = math.radians(angle_deg)
    dx, dy = math.cos(rad), math.sin(rad)
    img = Image.new("RGBA", (w, h))
    # Build on smaller grid for speed, resize smoothly
    sw, sh = max(2, w // 4), max(2, h // 4)
    small = Image.new("RGBA", (sw, sh))
    px = small.load()
    max_proj = abs(dx) * (sw - 1) + abs(dy) * (sh - 1) or 1.0
    min_proj = (dx * (sw - 1) if dx < 0 else 0.0) + (dy * (sh - 1) if dy < 0 else 0.0)
    span = (dx * (sw - 1) if dx > 0 else 0.0) + (dy * (sh - 1) if dy > 0 else 0.0) - min_proj or 1.0
    for y in range(sh):
        for x in range(sw):
            t = max(0.0, min(1.0, (x * dx + y * dy - min_proj) / span))
            r = int(c1[0] + (c2[0] - c1[0]) * t)
            g = int(c1[1] + (c2[1] - c1[1]) * t)
            b = int(c1[2] + (c2[2] - c1[2]) * t)
            a = int(c1[3] + (c2[3] - c1[3]) * t)
            px[x, y] = (r, g, b, a)
    del max_proj
    return small.resize((w, h), Image.Resampling.BILINEAR)


def _draw_sparkle(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill: tuple[int, int, int, int]) -> None:
    inner = r * 0.28
    pts = []
    for i in range(8):
        ang = i * math.pi / 4.0 - math.pi / 2.0
        rad = r if i % 2 == 0 else inner
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    draw.polygon(pts, fill=fill)


def _draw_diamond(draw: ImageDraw.ImageDraw, cx: float, cy: float, rx: float, ry: float, fill: tuple[int, int, int, int], outline=None, width: int = 0) -> None:
    pts = [(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)]
    draw.polygon(pts, fill=fill, outline=outline)
    if outline and width > 1:
        draw.line(pts + [pts[0]], fill=outline, width=width)


def _draw_bubble(canvas: Image.Image, cx: float, cy: float, r: float, tint=JELLY_CYAN) -> None:
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    bbox = (cx - r, cy - r, cx + r, cy + r)
    d.ellipse(bbox, fill=(tint[0], tint[1], tint[2], 78), outline=(228, 250, 255, 220), width=max(2, int(r * 0.08)))
    # Crescent highlight
    hr = r * 0.56
    d.arc((cx - hr, cy - hr, cx + hr, cy + hr), start=200, end=275, fill=(255, 255, 255, 235), width=max(2, int(r * 0.14)))
    d.ellipse((cx - r * 0.42, cy - r * 0.48, cx - r * 0.14, cy - r * 0.22), fill=(255, 255, 255, 230))
    canvas.alpha_composite(ov)


def _draw_wave_band(canvas: Image.Image, y_base: float, amp: float, phase: float, fill, stroke=None, stroke_w: int = 0) -> None:
    w, h = canvas.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pts = []
    steps = 90
    for i in range(steps + 1):
        x = w * i / steps
        y = y_base + math.sin(i / steps * math.pi * 2.2 + phase) * amp + math.cos(i / steps * math.pi * 4.0 + phase * 0.5) * (amp * 0.25)
        pts.append((x, y))
    poly = pts + [(w, h), (0, h)]
    d.polygon(poly, fill=fill)
    if stroke and stroke_w > 0:
        d.line(pts, fill=stroke, width=stroke_w)
    canvas.alpha_composite(ov)


def _draw_radial_glow(canvas: Image.Image, cx: float, cy: float, radius: float, color: tuple[int, int, int, int]) -> None:
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=color)
    ov = ov.filter(ImageFilter.GaussianBlur(radius * 0.42))
    canvas.alpha_composite(ov)


def draw_orca_mascot(
    size: tuple[int, int],
    pose: str = "joy",
    back_view: bool = False,
    head_only: bool = False,
    bg_transparent: bool = True,
    with_glow: bool = True,
) -> Image.Image:
    """Render an adorable 2x-supersampled geometric chibi Orca Hydrogel mascot."""
    w, h = size[0] * 2, size[1] * 2
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0) if bg_transparent else OBSIDIAN)
    cx = w * 0.5
    if head_only:
        s = min(w, h) * 0.78
        cy = h * 0.54
    else:
        s = min(w, h) * 0.64
        cy = h * 0.44

    # Soft cyan halo behind mascot on standalone transparent standees
    if bg_transparent and not head_only and with_glow:
        _draw_radial_glow(img, cx, cy + s * 0.14, s * 0.48, (64, 182, 255, 68))

    d = ImageDraw.Draw(img)

    # Tail fin (behind body on front view, prominent on back view)
    if not head_only:
        tx = cx + (0 if back_view else s * 0.34)
        ty = cy + s * (0.48 if back_view else 0.52)
        if back_view:
            # Sweeping curved whale tail
            tail_pts = [
                (cx - s * 0.08, ty - s * 0.08),
                (cx - s * 0.42, ty + s * 0.02),
                (cx - s * 0.54, ty + s * 0.16),
                (cx - s * 0.18, ty + s * 0.16),
                (cx, ty + s * 0.08),
                (cx + s * 0.18, ty + s * 0.16),
                (cx + s * 0.54, ty + s * 0.16),
                (cx + s * 0.42, ty + s * 0.02),
                (cx + s * 0.08, ty - s * 0.08),
            ]
            d.polygon(tail_pts, fill=OBSIDIAN, outline=RIM_BLUE)
            d.line(tail_pts + [tail_pts[0]], fill=RIM_BLUE, width=max(4, int(s * 0.015)))
            # Specular tail shine
            d.arc((cx - s * 0.38, ty - s * 0.01, cx - s * 0.05, ty + s * 0.18), 205, 315, fill=(215, 245, 255, 210), width=max(4, int(s * 0.016)))
            d.arc((cx + s * 0.05, ty - s * 0.01, cx + s * 0.38, ty + s * 0.18), 225, 335, fill=(215, 245, 255, 190), width=max(4, int(s * 0.014)))
        else:
            tail_pts = [
                (tx - s * 0.18, ty - s * 0.1),
                (tx + s * 0.12, ty - s * 0.04),
                (tx + s * 0.28, ty - s * 0.24),
                (tx + s * 0.2, ty + s * 0.06),
                (tx + s * 0.32, ty + s * 0.18),
                (tx + s * 0.02, ty + s * 0.12),
                (tx - s * 0.18, ty + s * 0.04),
            ]
            d.polygon(tail_pts, fill=OBSIDIAN)
            d.line(tail_pts + [tail_pts[0]], fill=RIM_BLUE, width=max(3, int(s * 0.012)))
            d.arc((tx - s * 0.05, ty - s * 0.14, tx + s * 0.24, ty + s * 0.08), 240, 340, fill=JELLY_CYAN, width=max(3, int(s * 0.012)))

    # Cute side ear-fins (orca-themed rounded fins on head top)
    for side in (-1, 1):
        ear = [
            (cx + side * s * 0.22, cy - s * 0.30),
            (cx + side * s * 0.44, cy - s * 0.50),
            (cx + side * s * 0.40, cy - s * 0.18),
        ]
        d.polygon(ear, fill=OBSIDIAN)
        d.line([ear[0], ear[1], ear[2]], fill=RIM_BLUE, width=max(3, int(s * 0.012)))
        # Inner hydrogel fin gleam
        inner = [
            (cx + side * s * 0.26, cy - s * 0.28),
            (cx + side * s * 0.38, cy - s * 0.41),
            (cx + side * s * 0.35, cy - s * 0.23),
        ]
        d.polygon(inner, fill=(47, 150, 255, 195))

    # Body (when not head_only)
    if not head_only:
        bx1, by1, bx2, by2 = cx - s * 0.36, cy + s * 0.08, cx + s * 0.36, cy + s * 0.62
        d.rounded_rectangle((bx1, by1, bx2, by2), radius=s * 0.26, fill=OBSIDIAN)
        d.rounded_rectangle((bx1, by1, bx2, by2), radius=s * 0.26, outline=RIM_BLUE, width=max(3, int(s * 0.013)))

        if not back_view:
            # Snow-white belly patch
            d.ellipse((cx - s * 0.22, cy + s * 0.18, cx + s * 0.22, cy + s * 0.60), fill=SNOW)
            d.ellipse((cx - s * 0.19, cy + s * 0.22, cx + s * 0.19, cy + s * 0.57), fill=SNOW)
            # Flipper arms
            for side in (-1, 1):
                fx1 = cx + side * s * 0.32 - s * 0.11
                fx2 = cx + side * s * 0.32 + s * 0.11
                d.ellipse((fx1, cy + s * 0.24, fx2, cy + s * 0.48), fill=OBSIDIAN, outline=RIM_BLUE, width=max(3, int(s * 0.01)))
                # Jelly paw pad tip
                d.ellipse((cx + side * s * 0.32 - s * 0.045, cy + s * 0.36, cx + side * s * 0.32 + s * 0.045, cy + s * 0.44), fill=JELLY_CYAN)
        else:
            # Back view dorsal fin & white saddle patch
            dorsal = [
                (cx - s * 0.07, cy + s * 0.12),
                (cx + s * 0.02, cy - s * 0.08),
                (cx + s * 0.09, cy + s * 0.14),
            ]
            d.polygon(dorsal, fill=OBSIDIAN_MID, outline=RIM_BLUE)
            d.ellipse((cx - s * 0.18, cy + s * 0.24, cx + s * 0.18, cy + s * 0.40), fill=(235, 245, 255, 210))

        # Cerulean hydrogel collar ruff
        d.rounded_rectangle(
            (cx - s * 0.30, cy + s * 0.14, cx + s * 0.30, cy + s * 0.27),
            radius=s * 0.07,
            fill=JELLY_BLUE,
            outline=JELLY_MIST,
            width=max(2, int(s * 0.01)),
        )
        # Hanging amber diamond charm
        _draw_diamond(d, cx, cy + s * 0.30, s * 0.055, s * 0.075, AMBER_BRIGHT, outline=AMBER, width=max(2, int(s * 0.01)))

    # Head base (rounded squircle orca helmet)
    hx1, hy1, hx2, hy2 = cx - s * 0.44, cy - s * 0.38, cx + s * 0.44, cy + s * 0.26
    d.rounded_rectangle((hx1, hy1, hx2, hy2), radius=s * 0.30, fill=OBSIDIAN)
    d.rounded_rectangle((hx1, hy1, hx2, hy2), radius=s * 0.30, outline=RIM_BLUE, width=max(4, int(s * 0.014)))

    # Top wet-vinyl glossy crescent reflection
    d.arc((hx1 + s * 0.10, hy1 + s * 0.05, hx2 - s * 0.10, hy1 + s * 0.36), start=205, end=315, fill=(230, 248, 255, 195), width=max(4, int(s * 0.018)))

    if back_view:
        # Back hair / twin amber V-sparks & cyan wave crest
        for side in (-1, 1):
            d.ellipse((cx + side * s * 0.24 - s * 0.09, cy - s * 0.14, cx + side * s * 0.24 + s * 0.09, cy + s * 0.04), fill=SNOW)
        _draw_sparkle(d, cx, cy - s * 0.10, s * 0.085, AMBER_BRIGHT)
    else:
        # Iconic snow-white lower face / cheek mask
        d.ellipse((cx - s * 0.38, cy - s * 0.06, cx + s * 0.38, cy + s * 0.245), fill=SNOW)
        # Signature Orca white eye-patches on dark brow
        for side in (-1, 1):
            px_c = cx + side * s * 0.23
            py_c = cy - s * 0.18
            d.ellipse((px_c - s * 0.11, py_c - s * 0.055, px_c + s * 0.11, py_c + s * 0.055), fill=SNOW)

        # Amber-gold V-bang crystal accent on forehead
        bang_pts = [
            (cx - s * 0.085, cy - s * 0.35),
            (cx, cy - s * 0.11),
            (cx + s * 0.085, cy - s * 0.35),
            (cx, cy - s * 0.28),
        ]
        d.polygon(bang_pts, fill=AMBER_BRIGHT, outline=AMBER)
        _draw_diamond(d, cx, cy - s * 0.24, s * 0.032, s * 0.045, JELLY_MIST)

        # Rosy cheeks
        for side in (-1, 1):
            chx = cx + side * s * 0.235
            chy = cy + s * 0.095
            d.ellipse((chx - s * 0.065, chy - s * 0.035, chx + s * 0.065, chy + s * 0.035), fill=BLUSH)

        # Expressions by pose
        ew = max(4, int(s * 0.02))
        ey = cy + s * 0.02
        if pose == "wink":
            # Left winking '> ' eye
            lx = cx - s * 0.165
            d.line([(lx - s * 0.055, ey - s * 0.04), (lx + s * 0.04, ey), (lx - s * 0.055, ey + s * 0.04)], fill=OBSIDIAN, width=ew, joint="curve")
            # Right glossy ice-blue eye
            rx = cx + s * 0.165
            d.ellipse((rx - s * 0.06, ey - s * 0.072, rx + s * 0.06, ey + s * 0.072), fill=OBSIDIAN)
            d.ellipse((rx - s * 0.04, ey - s * 0.01, rx + s * 0.04, ey + s * 0.055), fill=JELLY_CYAN)
            d.ellipse((rx - s * 0.035, ey - s * 0.05, rx - s * 0.002, ey - s * 0.015), fill=SNOW)
            # Playful open smile
            d.arc((cx - s * 0.065, cy + s * 0.065, cx + s * 0.065, cy + s * 0.165), start=10, end=170, fill=OBSIDIAN, width=max(3, int(s * 0.016)))
        elif pose == "smug":
            # Half-lidded smug eyes + :3 cat mouth
            for side in (-1, 1):
                ex = cx + side * s * 0.165
                d.ellipse((ex - s * 0.06, ey - s * 0.03, ex + s * 0.06, ey + s * 0.06), fill=OBSIDIAN)
                d.ellipse((ex - s * 0.04, ey + s * 0.005, ex + s * 0.04, ey + s * 0.045), fill=JELLY_BLUE)
                d.line([(ex - s * 0.08, ey - s * 0.03), (ex + s * 0.08, ey - s * 0.03)], fill=OBSIDIAN, width=ew)
                d.ellipse((ex - s * 0.028, ey - s * 0.015, ex + s * 0.004, ey + s * 0.012), fill=SNOW)
            # :3 mouth
            d.arc((cx - s * 0.075, cy + s * 0.075, cx + s * 0.005, cy + s * 0.145), start=10, end=175, fill=OBSIDIAN, width=max(3, int(s * 0.014)))
            d.arc((cx - s * 0.005, cy + s * 0.075, cx + s * 0.075, cy + s * 0.145), start=5, end=170, fill=OBSIDIAN, width=max(3, int(s * 0.014)))
        else:
            # Joyful sparkling eyes + happy smile
            for side in (-1, 1):
                ex = cx + side * s * 0.165
                d.ellipse((ex - s * 0.062, ey - s * 0.075, ex + s * 0.062, ey + s * 0.075), fill=OBSIDIAN)
                d.ellipse((ex - s * 0.042, ey - s * 0.005, ex + s * 0.042, ey + s * 0.058), fill=JELLY_CYAN)
                d.ellipse((ex - s * 0.038, ey - s * 0.052, ex - s * 0.002, ey - s * 0.014), fill=SNOW)
                d.ellipse((ex + s * 0.01, ey + s * 0.022, ex + s * 0.03, ey + s * 0.042), fill=SNOW)
            # Happy wide D-smile
            d.pieslice((cx - s * 0.07, cy + s * 0.06, cx + s * 0.07, cy + s * 0.175), start=0, end=180, fill=OBSIDIAN)
            d.chord((cx - s * 0.045, cy + s * 0.105, cx + s * 0.045, cy + s * 0.17), start=0, end=180, fill=BLUSH)

    # Floating hydrogel bubbles and amber stars
    if not head_only:
        _draw_bubble(img, cx - s * 0.48, cy - s * 0.02, s * 0.085)
        _draw_bubble(img, cx + s * 0.50, cy + s * 0.16, s * 0.07)
        _draw_bubble(img, cx + s * 0.42, cy - s * 0.28, s * 0.05)
        sd = ImageDraw.Draw(img)
        _draw_sparkle(sd, cx - s * 0.44, cy - s * 0.40, s * 0.065, AMBER_BRIGHT)
        _draw_sparkle(sd, cx + s * 0.48, cy + s * 0.42, s * 0.052, JELLY_MIST)
    else:
        sd = ImageDraw.Draw(img)
        _draw_sparkle(sd, w * 0.84, h * 0.18, s * 0.085, AMBER_BRIGHT)
        _draw_bubble(img, w * 0.16, h * 0.22, s * 0.065)

    return img.resize(size, Image.Resampling.LANCZOS)


def make_avatar(pose: str) -> Image.Image:
    size = (320, 320)
    bg = _linear_gradient(size, (18, 28, 52, 255), (26, 78, 152, 255), angle_deg=135)
    if pose == "wink":
        _draw_radial_glow(bg, 220, 80, 120, (103, 223, 255, 110))
    elif pose == "smug":
        _draw_radial_glow(bg, 90, 90, 110, (245, 179, 76, 95))
    else:
        _draw_radial_glow(bg, 160, 70, 125, (72, 182, 255, 120))
    mascot = draw_orca_mascot(size, pose=pose, head_only=True, bg_transparent=True)
    bg.alpha_composite(mascot)
    return bg.convert("RGB")


def make_icon() -> Image.Image:
    w = 512
    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    mask = Image.new("L", (w, w), 0)
    ImageDraw.Draw(mask).rounded_rectangle((12, 12, w - 12, w - 12), radius=112, fill=255)
    bg = _linear_gradient((w, w), (16, 20, 32, 255), (20, 56, 122, 255), 140)
    _draw_wave_band(bg, w * 0.72, 18, 0.3, (47, 150, 255, 190), stroke=JELLY_MIST, stroke_w=5)
    mascot = draw_orca_mascot((w, w), pose="joy", head_only=True, bg_transparent=True)
    bg.alpha_composite(mascot)
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((18, 18, w - 18, w - 18), radius=108, outline=(116, 204, 255, 150), width=6)
    _draw_sparkle(d, w * 0.80, w * 0.22, 28, AMBER_BRIGHT)
    img.paste(bg, (0, 0), mask)
    return img.resize((256, 256), Image.Resampling.LANCZOS)


def make_stamp_card() -> Image.Image:
    w, h = 600, 1200
    bg = _linear_gradient((w, h), (15, 29, 58, 255), (42, 148, 245, 255), 115)
    _draw_radial_glow(bg, w * 0.72, h * 0.18, 260, (103, 223, 255, 125))
    _draw_radial_glow(bg, w * 0.22, h * 0.76, 240, (245, 179, 76, 72))
    _draw_wave_band(bg, h * 0.62, 34, 0.4, (27, 108, 227, 210), stroke=JELLY_MIST, stroke_w=4)
    _draw_wave_band(bg, h * 0.72, 28, 1.9, (47, 150, 255, 220), stroke=(230, 250, 255, 210), stroke_w=3)
    _draw_wave_band(bg, h * 0.82, 22, 3.1, (103, 223, 255, 185), stroke=(255, 255, 255, 200), stroke_w=3)

    d = ImageDraw.Draw(bg)
    # Subtle star rail
    rail_x = w - 62
    _draw_sparkle(d, rail_x, 120, 18, AMBER_BRIGHT)
    for idx in range(6):
        r = 5
        yy = 175 + idx * 42
        d.ellipse((rail_x - r, yy - r, rail_x + r, yy + r), fill=(224, 248, 255, 210))
    _draw_sparkle(d, rail_x, 452, 18, AMBER_BRIGHT)

    # Dashed inner stamp frame
    pad = 34
    for x in range(pad, w - pad, 22):
        d.line([(x, pad), (min(x + 12, w - pad), pad)], fill=(230, 248, 255, 150), width=3)
        d.line([(x, h - pad), (min(x + 12, w - pad), h - pad)], fill=(230, 248, 255, 150), width=3)
    for y in range(pad, h - pad, 22):
        d.line([(pad, y), (pad, min(y + 12, h - pad))], fill=(230, 248, 255, 150), width=3)
        d.line([(w - pad, y), (w - pad, min(y + 12, h - pad))], fill=(230, 248, 255, 150), width=3)

    # Orca mascot centered in stamp (glow drawn on full card canvas to prevent clipping seams)
    _draw_radial_glow(bg, w * 0.5, 540, 220, (103, 223, 255, 85))
    mascot = draw_orca_mascot((500, 625), pose="joy", bg_transparent=True, with_glow=False)
    bg.alpha_composite(mascot, (50, 232))

    # Crisp bubbles & label footer
    _draw_bubble(bg, 110, 240, 34)
    _draw_bubble(bg, 470, 680, 28)
    _draw_bubble(bg, 130, 860, 42)
    f_big = _load_font(40, bold=True)
    f_sm = _load_font(20, bold=False)
    d = ImageDraw.Draw(bg)
    d.text((58, h - 145), "ORCA · HYDROGEL", font=f_big, fill=SNOW)
    d.text((60, h - 92), "SEA-SALT POSTMARK EDITION · MIT", font=f_sm, fill=JELLY_MIST)
    return bg.convert("RGB")


def make_turnaround_sheet() -> Image.Image:
    w, h = 1360, 800
    bg = _linear_gradient((w, h), (13, 17, 28, 255), (20, 30, 52, 255), 145)
    d = ImageDraw.Draw(bg)
    # Subtle blueprint dot matrix
    for y in range(40, h, 40):
        for x in range(40, w, 40):
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(116, 204, 255, 38))

    # Header bar
    f_title = _load_font(34, bold=True)
    f_sub = _load_font(18, bold=False)
    f_label = _load_font(20, bold=True)
    d.text((64, 44), "ORCA · HYDROGEL  //  CHARACTER SPEC SHEET", font=f_title, fill=SNOW)
    d.text((64, 92), "Default MIT Mascot Pack — Replace freely via custom_assets/", font=f_sub, fill=(148, 206, 255, 220))
    _draw_sparkle(d, w - 82, 72, 20, AMBER_BRIGHT)

    # Two standee showcase cards
    card_specs = [(64, 150, 520, 560, "FRONT VIEW", False), (620, 150, 1076, 560, "BACK VIEW", True)]
    for x1, y1, x2, y2, lbl, is_back in card_specs:
        d.rounded_rectangle((x1, y1, x2, y2), radius=26, fill=(22, 30, 48, 210), outline=(104, 200, 255, 95), width=2)
        standee = draw_orca_mascot((380, 475), pose="joy", back_view=is_back, bg_transparent=True, with_glow=False)
        bg.alpha_composite(standee, (x1 + ((x2 - x1) - 380) // 2, y1 + 10))
        d = ImageDraw.Draw(bg)
        d.text((x1 + 26, y2 - 44), lbl, font=f_label, fill=JELLY_CYAN)

    # Palette swatches panel
    swatches = [
        ("OBSIDIAN", "#121520", (18, 21, 32, 255)),
        ("SNOW FUR", "#F8FBFF", SNOW),
        ("HYDROGEL", "#2F96FF", JELLY_BLUE),
        ("ICE CYAN", "#67DFFF", JELLY_CYAN),
        ("AMBER", "#E8A64B", AMBER),
    ]
    px1, py1, px2, py2 = 1112, 150, 1296, 560
    d.rounded_rectangle((px1, py1, px2, py2), radius=24, fill=(22, 30, 48, 210), outline=(232, 166, 75, 110), width=2)
    d.text((px1 + 20, py1 + 18), "PALETTE", font=f_label, fill=AMBER_BRIGHT)
    f_hex = _load_font(15, bold=False)
    for idx, (name, hx, col) in enumerate(swatches):
        sy = py1 + 64 + idx * 66
        d.rounded_rectangle((px1 + 20, sy, px1 + 64, sy + 44), radius=12, fill=col, outline=(255, 255, 255, 120), width=2)
        d.text((px1 + 78, sy + 4), name, font=f_hex, fill=SNOW)
        d.text((px1 + 78, sy + 24), hx, font=f_hex, fill=(168, 204, 240, 210))

    d.text((64, 730), "OWNHAILING_SKIN  ·  NON-INVASIVE MAIBOT WEBUI THEME  ·  MIT LICENSE", font=f_sub, fill=(140, 184, 224, 190))
    return bg.convert("RGB")


def make_chibi_card() -> Image.Image:
    w, h = 540, 960
    bg = _linear_gradient((w, h), (22, 48, 98, 255), (96, 208, 252, 255), 130)
    _draw_radial_glow(bg, w * 0.3, h * 0.25, 200, (255, 255, 255, 120))
    _draw_wave_band(bg, h * 0.72, 26, 1.0, (27, 108, 227, 150), stroke=SNOW, stroke_w=4)
    _draw_radial_glow(bg, w * 0.5, 430, 195, (140, 232, 255, 92))
    mascot = draw_orca_mascot((480, 600), pose="wink", bg_transparent=True, with_glow=False)
    bg.alpha_composite(mascot, (30, 150))
    _draw_bubble(bg, 100, 175, 36)
    _draw_bubble(bg, 438, 290, 26)
    _draw_bubble(bg, 412, 710, 42)
    d = ImageDraw.Draw(bg)
    _draw_sparkle(d, 430, 155, 22, AMBER_BRIGHT)
    _draw_sparkle(d, 118, 690, 18, SNOW)
    d.text((48, h - 98), "JELLY WINK >_0", font=_load_font(34, bold=True), fill=SNOW)
    return bg.convert("RGB")


def make_pawbeans_card() -> Image.Image:
    w, h = 640, 900
    bg = _linear_gradient((w, h), (16, 24, 46, 255), (36, 128, 232, 255), 145)
    _draw_radial_glow(bg, w * 0.5, h * 0.45, 260, (103, 223, 255, 115))
    d = ImageDraw.Draw(bg)

    # Glossy translucent hydrogel paw-bean cluster
    def jelly_bean(cx, cy, rx, ry, angle=0.0):
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(52, 168, 255, 220), outline=(228, 250, 255, 235), width=6)
        od.ellipse((cx - rx * 0.72, cy - ry * 0.62, cx + rx * 0.58, cy + ry * 0.42), fill=(116, 224, 255, 190))
        od.ellipse((cx - rx * 0.48, cy - ry * 0.55, cx - rx * 0.08, cy - ry * 0.2), fill=(255, 255, 255, 235))
        if angle:
            ov = ov.rotate(angle, center=(cx, cy), resample=Image.Resampling.BICUBIC)
        bg.alpha_composite(ov)

    # 4 toe beans
    jelly_bean(178, 345, 58, 72, -24)
    jelly_bean(272, 260, 56, 74, -8)
    jelly_bean(378, 264, 56, 74, 10)
    jelly_bean(468, 355, 58, 72, 25)
    # Main heart-ish pad
    jelly_bean(320, 505, 146, 112, 0)

    # Tiny amber diamond claw glints above toes
    d = ImageDraw.Draw(bg)
    for tx, ty in [(152, 258), (258, 170), (390, 174), (496, 268)]:
        _draw_diamond(d, tx, ty, 12, 22, AMBER_BRIGHT, outline=AMBER, width=2)
    _draw_bubble(bg, 120, 660, 34)
    _draw_bubble(bg, 520, 600, 26)
    _draw_sparkle(d, 515, 170, 22, AMBER_BRIGHT)
    d = ImageDraw.Draw(bg)
    d.text((62, h - 130), "HYDROGEL BEANS", font=_load_font(40, bold=True), fill=SNOW)
    d.text((64, h - 78), "SEA-SALT GLOSS · AMBER SPARK", font=_load_font(20, bold=False), fill=JELLY_MIST)
    return bg.convert("RGB")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    ICON_PATH.parent.mkdir(parents=True, exist_ok=True)

    make_icon().save(ICON_PATH, format="PNG")
    print(f"wrote {ICON_PATH.name}")

    avatars = {
        "avatar.webp": make_avatar("joy"),
        "avatar-joy.webp": make_avatar("joy"),
        "avatar-wink.webp": make_avatar("wink"),
        "avatar-smug.webp": make_avatar("smug"),
    }
    for name, im in avatars.items():
        im.save(ASSETS_DIR / name, format="WEBP", quality=92, method=6)
        print(f"wrote assets/{name} {im.size}")

    front = draw_orca_mascot((800, 1000), pose="joy", back_view=False, bg_transparent=True)
    back = draw_orca_mascot((800, 1000), pose="joy", back_view=True, bg_transparent=True)
    for name, im in {
        "character.webp": front,
        "character-front.webp": front,
        "character-back.webp": back,
    }.items():
        im.save(ASSETS_DIR / name, format="WEBP", quality=92, method=6)
        print(f"wrote assets/{name} {im.size}")

    cards = {
        "stamp-card.webp": make_stamp_card(),
        "turnaround-sheet.webp": make_turnaround_sheet(),
        "chibi-card.webp": make_chibi_card(),
        "pawbeans-card.webp": make_pawbeans_card(),
    }
    for name, im in cards.items():
        im.save(ASSETS_DIR / name, format="WEBP", quality=90, method=6)
        print(f"wrote assets/{name} {im.size}")


if __name__ == "__main__":
    main()
