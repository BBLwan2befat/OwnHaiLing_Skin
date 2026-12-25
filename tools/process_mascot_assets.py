"""Process illustrated Q-chibi Orca Hydrogel source sheets into OwnHaiLing_Skin assets.

Cuts out die-cut white-bordered Front/Back standees via exterior BFS flood-fill from image
edges (preserving dark obsidian fur/tail and white belly inside the sticker border), composes
the archival turnaround spec sheet, crops the 3 collector cards, and generates centered
avatars + rounded app icon.

Usage:
    python tools/process_mascot_assets.py \
      --turnaround <turnaround.jpg> \
      --stamp <stamp.jpg> \
      --wink <wink.jpg> \
      --pawbeans <pawbeans.jpg>
"""

from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
ICON_PATH = ROOT / "icon.png"

OBSIDIAN = (18, 22, 36, 255)
SNOW = (248, 251, 255, 255)
JELLY_BLUE = (47, 150, 255, 255)
JELLY_CYAN = (103, 223, 255, 255)
AMBER = (232, 166, 75, 255)
AMBER_BRIGHT = (255, 217, 138, 255)


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/consolab.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
        if bold
        else ["C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    )
    for path in candidates:
        p = Path(path)
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                pass
    return ImageFont.load_default()


def remove_dark_outer_bg(img: Image.Image, threshold: int = 34) -> Image.Image:
    """Remove flat dark navy/black background from the outer borders only via BFS flood-fill.
    Adds a subtle 1px anti-alias alpha feather on pixels adjacent to the removed background."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    # Sample actual corner colors so slight JPEG compression shifts around #070A12 are tolerated cleanly
    corners = [px[0, 0][:3], px[w - 1, 0][:3], px[0, h - 1][:3], px[w - 1, h - 1][:3]]
    bg_r = sum(c[0] for c in corners) / 4.0
    bg_g = sum(c[1] for c in corners) / 4.0
    bg_b = sum(c[2] for c in corners) / 4.0

    def is_bg(r: int, g: int, b: int) -> bool:
        return (
            abs(r - bg_r) <= threshold
            and abs(g - bg_g) <= threshold
            and abs(b - bg_b) <= threshold
            and max(r, g, b) <= 68
        )

    visited = bytearray(w * h)
    removed = bytearray(w * h)
    q: deque[tuple[int, int]] = deque()

    def push(x: int, y: int) -> None:
        idx = y * w + x
        if visited[idx]:
            return
        r, g, b, _ = px[x, y]
        if is_bg(r, g, b):
            visited[idx] = 1
            removed[idx] = 1
            q.append((x, y))

    for x in range(w):
        push(x, 0)
        push(x, h - 1)
    for y in range(h):
        push(0, y)
        push(w - 1, y)

    while q:
        x, y = q.popleft()
        px[x, y] = (0, 0, 0, 0)
        if x > 0:
            push(x - 1, y)
        if x + 1 < w:
            push(x + 1, y)
        if y > 0:
            push(x, y - 1)
        if y + 1 < h:
            push(x, y + 1)

    # Smooth 1px edge against the sticker border so no jagged dark JPEG pixels linger
    alpha = rgba.getchannel("A")
    # Any opaque pixel bordering removed dark bg with dark luminance gets cleaned slightly
    a_px = alpha.load()
    for y in range(1, h - 1):
        row = y * w
        for x in range(1, w - 1):
            if removed[row + x]:
                continue
            if removed[row + x - 1] or removed[row + x + 1] or removed[row - w + x] or removed[row + w + x]:
                r, g, b, _ = px[x, y]
                lum = 0.299 * r + 0.587 * g + 0.114 * b
                if lum < 90:
                    a_px[x, y] = 0
                elif lum < 170:
                    a_px[x, y] = int((lum - 90) / 80.0 * 220)
    rgba.putalpha(alpha.filter(ImageFilter.GaussianBlur(0.45)))
    # Enforce pure transparent corners
    out_px = rgba.load()
    for cx, cy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        out_px[cx, cy] = (0, 0, 0, 0)
    return rgba


def fit_standee_canvas(cutout: Image.Image, canvas_size: tuple[int, int] = (800, 1000), max_box: tuple[int, int] = (740, 930)) -> Image.Image:
    bbox = cutout.getbbox()
    if bbox:
        cutout = cutout.crop(bbox)
    cutout.thumbnail(max_box, Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    ox = (canvas_size[0] - cutout.size[0]) // 2
    oy = (canvas_size[1] - cutout.size[1]) // 2
    canvas.alpha_composite(cutout, (ox, oy))
    # Verify cutout sanity
    px = canvas.load()
    cw, ch = canvas_size
    for cx, cy in ((0, 0), (cw - 1, 0), (0, ch - 1), (cw - 1, ch - 1)):
        assert px[cx, cy][3] == 0, f"Corner {(cx, cy)} is not transparent!"
    alpha_bytes = canvas.getchannel("A").tobytes()
    cov = sum(1 for a in alpha_bytes if a > 20) / len(alpha_bytes)
    print(f"  standee coverage={cov:.1%}")
    assert 0.15 <= cov <= 0.85, f"Unexpected standee coverage: {cov:.1%}"
    return canvas


def smart_square_crop(img: Image.Image, cx_ratio: float, cy_ratio: float, box_ratio: float, size: int = 320) -> Image.Image:
    w, h = img.size
    side = int(min(w, h) * box_ratio)
    cx = int(w * cx_ratio)
    cy = int(h * cy_ratio)
    x1 = max(0, min(w - side, cx - side // 2))
    y1 = max(0, min(h - side, cy - side // 2))
    return img.crop((x1, y1, x1 + side, y1 + side)).resize((size, size), Image.Resampling.LANCZOS)


def make_turnaround_sheet(front: Image.Image, back: Image.Image) -> Image.Image:
    w, h = 1360, 800
    bg = Image.new("RGBA", (w, h), (13, 17, 28, 255))
    # Vertical-diagonal deep ocean backdrop
    grad = Image.new("RGBA", (2, 2))
    grad.putpixel((0, 0), (14, 19, 32, 255))
    grad.putpixel((1, 0), (20, 34, 62, 255))
    grad.putpixel((0, 1), (16, 24, 44, 255))
    grad.putpixel((1, 1), (26, 48, 88, 255))
    bg = grad.resize((w, h), Image.Resampling.BILINEAR)
    d = ImageDraw.Draw(bg)
    for y in range(40, h, 40):
        for x in range(40, w, 40):
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(116, 204, 255, 38))

    f_title = _load_font(34, bold=True)
    f_sub = _load_font(18, bold=False)
    f_label = _load_font(20, bold=True)
    f_hex = _load_font(15, bold=False)

    d.text((64, 44), "ORCA · HYDROGEL  //  CHARACTER SPEC SHEET", font=f_title, fill=SNOW)
    d.text((64, 92), "Default MIT Mascot Pack — Replace freely via custom_assets/", font=f_sub, fill=(148, 206, 255, 220))

    cards = [(64, 150, 560, 690, "FRONT VIEW", front), (590, 150, 1086, 690, "BACK VIEW", back)]
    for x1, y1, x2, y2, lbl, standee in cards:
        d.rounded_rectangle((x1, y1, x2, y2), radius=28, fill=(22, 31, 50, 195), outline=(108, 204, 255, 105), width=2)
        st = standee.copy()
        st.thumbnail((x2 - x1 - 48, y2 - y1 - 84), Image.Resampling.LANCZOS)
        bg.alpha_composite(st, (x1 + ((x2 - x1) - st.size[0]) // 2, y1 + 18))
        d = ImageDraw.Draw(bg)
        d.text((x1 + 26, y2 - 44), lbl, font=f_label, fill=JELLY_CYAN)

    swatches = [
        ("OBSIDIAN", "#121520", (18, 21, 32, 255)),
        ("SNOW FUR", "#F8FBFF", SNOW),
        ("HYDROGEL", "#2F96FF", JELLY_BLUE),
        ("ICE CYAN", "#67DFFF", JELLY_CYAN),
        ("AMBER", "#E8A64B", AMBER),
    ]
    px1, py1, px2, py2 = 1114, 150, 1296, 690
    d.rounded_rectangle((px1, py1, px2, py2), radius=26, fill=(22, 31, 50, 195), outline=(232, 166, 75, 115), width=2)
    d.text((px1 + 20, py1 + 22), "PALETTE", font=f_label, fill=AMBER_BRIGHT)
    for idx, (name, hx, col) in enumerate(swatches):
        sy = py1 + 78 + idx * 84
        d.rounded_rectangle((px1 + 20, sy, px1 + 66, sy + 46), radius=12, fill=col, outline=(255, 255, 255, 130), width=2)
        d.text((px1 + 78, sy + 4), name, font=f_hex, fill=SNOW)
        d.text((px1 + 78, sy + 26), hx, font=f_hex, fill=(168, 204, 240, 215))

    d.text((64, 732), "OWNHAILING_SKIN  ·  NON-INVASIVE MAIBOT WEBUI THEME  ·  MIT LICENSE", font=f_sub, fill=(140, 184, 224, 195))
    return bg.convert("RGB")


def make_icon(avatar_img: Image.Image) -> Image.Image:
    size = 512
    im = avatar_img.convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((12, 12, size - 12, size - 12), radius=112, fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((16, 16, size - 16, size - 16), radius=108, outline=(124, 212, 255, 185), width=8)
    return out.resize((256, 256), Image.Resampling.LANCZOS)


def main() -> None:
    parser = argparse.ArgumentParser(description="Process Q-chibi Orca illustrations into OwnHaiLing_Skin assets")
    parser.add_argument("--turnaround", required=True)
    parser.add_argument("--stamp", required=True)
    parser.add_argument("--wink", required=True)
    parser.add_argument("--pawbeans", required=True)
    parser.add_argument("--threshold", type=int, default=38)
    parser.add_argument("--joy-crop", default="0.49,0.35,0.75", help="cx,cy,box ratio on stamp card")
    parser.add_argument("--wink-crop", default="0.50,0.34,0.96", help="cx,cy,box ratio on wink card")
    parser.add_argument("--smug-crop", default="0.50,0.33,0.90", help="cx,cy,box ratio on pawbeans card")
    args = parser.parse_args()

    def parse_crop(s: str) -> tuple[float, float, float]:
        a, b, c = s.split(",")
        return float(a), float(b), float(c)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Split & cut out Front / Back die-cut stickers
    sheet = ImageOps.exif_transpose(Image.open(args.turnaround)).convert("RGB")
    sw, sh = sheet.size
    left_half = sheet.crop((0, 0, sw // 2, sh))
    right_half = sheet.crop((sw // 2, 0, sw, sh))

    print("Cutting out front standee...")
    front = fit_standee_canvas(remove_dark_outer_bg(left_half, threshold=args.threshold))
    print("Cutting out back standee...")
    back = fit_standee_canvas(remove_dark_outer_bg(right_half, threshold=args.threshold))

    front.save(ASSETS_DIR / "character.webp", format="WEBP", quality=92, method=6)
    front.save(ASSETS_DIR / "character-front.webp", format="WEBP", quality=92, method=6)
    back.save(ASSETS_DIR / "character-back.webp", format="WEBP", quality=92, method=6)
    print("wrote character.webp, character-front.webp, character-back.webp")

    # 2. Archival turnaround spec card
    turn_card = make_turnaround_sheet(front, back)
    turn_card.save(ASSETS_DIR / "turnaround-sheet.webp", format="WEBP", quality=92, method=6)
    print("wrote turnaround-sheet.webp")

    # 3. 3 scenic collector cards
    stamp_src = ImageOps.exif_transpose(Image.open(args.stamp)).convert("RGB")
    wink_src = ImageOps.exif_transpose(Image.open(args.wink)).convert("RGB")
    paw_src = ImageOps.exif_transpose(Image.open(args.pawbeans)).convert("RGB")

    ImageOps.fit(stamp_src, (600, 1200), method=Image.Resampling.LANCZOS, centering=(0.5, 0.42)).save(
        ASSETS_DIR / "stamp-card.webp", format="WEBP", quality=92, method=6
    )
    ImageOps.fit(wink_src, (540, 960), method=Image.Resampling.LANCZOS, centering=(0.5, 0.42)).save(
        ASSETS_DIR / "chibi-card.webp", format="WEBP", quality=92, method=6
    )
    ImageOps.fit(paw_src, (640, 900), method=Image.Resampling.LANCZOS, centering=(0.5, 0.46)).save(
        ASSETS_DIR / "pawbeans-card.webp", format="WEBP", quality=92, method=6
    )
    print("wrote stamp-card.webp, chibi-card.webp, pawbeans-card.webp")

    # 4. Avatars & app icon
    av_joy = smart_square_crop(stamp_src, *parse_crop(args.joy_crop), size=320)
    av_wink = smart_square_crop(wink_src, *parse_crop(args.wink_crop), size=320)
    av_smug = smart_square_crop(paw_src, *parse_crop(args.smug_crop), size=320)

    av_joy.save(ASSETS_DIR / "avatar.webp", format="WEBP", quality=92, method=6)
    av_joy.save(ASSETS_DIR / "avatar-joy.webp", format="WEBP", quality=92, method=6)
    av_wink.save(ASSETS_DIR / "avatar-wink.webp", format="WEBP", quality=92, method=6)
    av_smug.save(ASSETS_DIR / "avatar-smug.webp", format="WEBP", quality=92, method=6)
    make_icon(av_joy).save(ICON_PATH, format="PNG")
    print("wrote avatars & icon.png")


if __name__ == "__main__":
    main()
