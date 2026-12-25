"""Generic CLI helper to build a custom character WebP pack for OwnHaiLing_Skin.

No paths are hardcoded. Point the flags at your own PNG/JPG/WebP artwork and this tool
resizes, converts to WebP, and optionally flood-fills away solid dark or white backgrounds
from the image border while preserving dark hair/outfits inside the silhouette.

Example:
    python tools/build_character_pack.py ^
      --avatar my_avatar.png ^
      --standee my_front.png --auto-remove-dark-bg ^
      --back my_back.png ^
      --stamp my_poster.jpg ^
      --out custom_assets
"""

from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path
from PIL import Image, ImageOps


def remove_border_bg(img: Image.Image, target_mode: str = "dark", threshold: int = 28) -> Image.Image:
    """Exterior BFS flood-fill from image edges so interior dark/white colors stay intact."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    def matches(r: int, g: int, b: int, a: int) -> bool:
        if a < 16:
            return True
        if target_mode == "dark":
            return r <= threshold and g <= threshold and b <= threshold
        return r >= 255 - threshold and g >= 255 - threshold and b >= 255 - threshold

    visited = [[False] * w for _ in range(h)]
    queue: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if matches(*px[x, y]):
                visited[y][x] = True
                queue.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not visited[y][x] and matches(*px[x, y]):
                visited[y][x] = True
                queue.append((x, y))

    while queue:
        x, y = queue.popleft()
        r, g, b, _ = px[x, y]
        px[x, y] = (r, g, b, 0)
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                if matches(*px[nx, ny]):
                    visited[ny][nx] = True
                    queue.append((nx, ny))
    return rgba


def _fit_square(img: Image.Image, size: int) -> Image.Image:
    return ImageOps.fit(img, (size, size), method=Image.Resampling.LANCZOS, centering=(0.5, 0.35))


def _fit_max(img: Image.Image, max_w: int, max_h: int) -> Image.Image:
    out = img.copy()
    out.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    return out


def _save_webp(img: Image.Image, dest: Path, quality: int = 92) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(dest, format="WEBP", quality=quality, method=6)
    print(f"saved {dest} ({img.size[0]}x{img.size[1]}, {img.mode})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build custom WebP artwork for OwnHaiLing_Skin")
    parser.add_argument("--out", default="custom_assets", help="Output directory (default: custom_assets)")
    parser.add_argument("--avatar", help="Default avatar image (auto-cropped to 320x320)")
    parser.add_argument("--avatar-joy", help="Joy pose avatar (320x320)")
    parser.add_argument("--avatar-wink", help="Wink pose avatar (320x320)")
    parser.add_argument("--avatar-smug", help="Smug pose avatar (320x320)")
    parser.add_argument("--standee", help="Front transparent standee (max 900x1100)")
    parser.add_argument("--back", help="Back transparent standee (max 900x1100)")
    parser.add_argument("--stamp", help="Login / card 01 poster (max 640x1280)")
    parser.add_argument("--turnaround", help="Card 02 spec sheet (max 1360x800)")
    parser.add_argument("--chibi", help="Card 03 sticker card (max 560x1000)")
    parser.add_argument("--pawbeans", help="Card 04 macro detail card (max 640x920)")
    parser.add_argument("--auto-remove-dark-bg", action="store_true", help="Remove solid dark border background on standees")
    parser.add_argument("--auto-remove-white-bg", action="store_true", help="Remove solid white border background on standees")
    parser.add_argument("--threshold", type=int, default=26, help="Flood-fill color tolerance (default: 26)")
    args = parser.parse_args()

    out = Path(args.out)

    def load(path_str: str) -> Image.Image:
        with Image.open(path_str) as im:
            return ImageOps.exif_transpose(im).copy()

    def process_standee(path_str: str) -> Image.Image:
        im = load(path_str)
        if args.auto_remove_dark_bg:
            im = remove_border_bg(im, "dark", args.threshold)
        elif args.auto_remove_white_bg:
            im = remove_border_bg(im, "white", args.threshold)
        else:
            im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
        return _fit_max(im, 900, 1100)

    avatar_map = {
        "avatar.webp": args.avatar,
        "avatar-joy.webp": args.avatar_joy,
        "avatar-wink.webp": args.avatar_wink,
        "avatar-smug.webp": args.avatar_smug,
    }
    for name, src in avatar_map.items():
        if src:
            _save_webp(_fit_square(load(src).convert("RGB"), 320), out / name)

    if args.standee:
        im = process_standee(args.standee)
        _save_webp(im, out / "character.webp")
        _save_webp(im, out / "character-front.webp")

    if args.back:
        _save_webp(process_standee(args.back), out / "character-back.webp")

    card_specs = [
        ("stamp-card.webp", args.stamp, 640, 1280),
        ("turnaround-sheet.webp", args.turnaround, 1360, 800),
        ("chibi-card.webp", args.chibi, 560, 1000),
        ("pawbeans-card.webp", args.pawbeans, 640, 920),
    ]
    for name, src, mw, mh in card_specs:
        if src:
            _save_webp(_fit_max(load(src).convert("RGB"), mw, mh), out / name, quality=90)


if __name__ == "__main__":
    main()
