"""OwnHaiLing_Skin：可自定义角色立绘与品牌名的 MaiBot WebUI 虎鲸海盐主题插件。

特性：
- 非侵入式向 dashboard dist 注入受控 CSS / JS / WebP 资源，停用或卸载即无损还原；
- 支持 custom_assets/ 目录（或 config.persona.custom_assets_dir）一键放入 PNG/JPG/WebP 覆盖默认形象；
- 自动将非 WebP 图片转码为保留透明通道的 WebP，并以内容 SHA-256 摘要生成 ?v= 缓存戳。
"""

from pathlib import Path
from typing import Any, ClassVar
import asyncio
import hashlib
import json
import logging
import re
import shutil

from maibot_sdk import MaiBotPlugin, PluginConfigBase
from maibot_sdk.types import CONFIG_RELOAD_SCOPE_SELF

try:
    from .config import SUPPORTED_CONFIG_VERSION, OwnHaiLingThemeConfig
except ImportError:
    from config import SUPPORTED_CONFIG_VERSION, OwnHaiLingThemeConfig

EXPECTED_CONFIG_VERSION = SUPPORTED_CONFIG_VERSION
_PLUGIN_DEFAULTS = OwnHaiLingThemeConfig().model_dump()["plugin"]
assert _PLUGIN_DEFAULTS["config_version"] == EXPECTED_CONFIG_VERSION

logger = logging.getLogger(__name__)

STYLE_ID = "own-hailing-theme-style"
SCRIPT_ID = "own-hailing-theme-script"
PLUGIN_ID = "github.BBLwan2befat.OwnHaiLing_Skin"
# 卸载/迁移时一并清理旧版私有主题标签，避免重复注入
_ALL_STYLE_IDS = (STYLE_ID, "hailin-theme-style")
_ALL_SCRIPT_IDS = (SCRIPT_ID, "hailin-theme-script")
_STYLE_RES = [re.compile(rf"\n?<style id=\"{re.escape(sid)}\"[^>]*>.*?</style>", re.S) for sid in _ALL_STYLE_IDS]
_SCRIPT_RES = [re.compile(rf"\n?<script id=\"{re.escape(sid)}\"[^>]*>.*?</script>", re.S) for sid in _ALL_SCRIPT_IDS]
HTML_ATTR_RE = re.compile(r"\s+data-hailin-(?:theme|glow|motion|char|nav|hero|pose)=\"[^\"]*\"")
HTML_TAG_RE = re.compile(r"<html\b[^>]*>", re.I)

PLUGIN_DIR = Path(__file__).parent
ASSETS_SRC = PLUGIN_DIR / "assets"
DEFAULT_CUSTOM_ASSETS_DIR = PLUGIN_DIR / "custom_assets"
CSS_PARTS_DIR = PLUGIN_DIR / "theme" / "parts"
SCRIPT_FILE = PLUGIN_DIR / "theme" / "own-hailing-theme.js"
# 非 immutable 路径（避开 static.py 对 assets/* 的 1 年强缓存）
DIST_ASSET_DIR = Path("own-hailing-theme")
ASSET_URL_BASE = "/own-hailing-theme/"
SUPPORTED_CUSTOM_EXTS = (".webp", ".png", ".jpg", ".jpeg")

ASSET_NAMES = (
    "avatar.webp",
    "avatar-joy.webp",
    "avatar-wink.webp",
    "avatar-smug.webp",
    "character.webp",
    "character-front.webp",
    "character-back.webp",
    "stamp-card.webp",
    "chibi-card.webp",
    "pawbeans-card.webp",
    "turnaround-sheet.webp",
)


def _css_quote(value: str) -> str:
    """将任意文本安全转义为 CSS 单引号字符串字面量。"""
    escaped = value.replace("\\", "\\\\").replace("'", "\\'").replace("\r", " ").replace("\n", " ")
    return f"'{escaped}'"


def _find_custom_file(override_dir: Path, stem: str) -> Path | None:
    if not override_dir.is_dir():
        return None
    for ext in SUPPORTED_CUSTOM_EXTS:
        candidate = override_dir / f"{stem}{ext}"
        if candidate.is_file():
            return candidate
    return None


def resolve_asset_sources(override_dir: Path | None = None) -> dict[str, tuple[Path, bool]]:
    """解析全部 11 个素材槽位 -> (源文件, 是否来自自定义目录)。

    支持极简替换：
    - 若自定义目录仅放了 avatar.(png/jpg/webp)，自动复用至 avatar-joy / avatar-wink / avatar-smug；
    - 若仅放了 avatar-joy，自动复用至 avatar；
    - 若仅放了 character-front 或 character，两者互相兜底。
    """
    custom_dir = override_dir if override_dir is not None else DEFAULT_CUSTOM_ASSETS_DIR
    custom_hits: dict[str, Path] = {}
    for name in ASSET_NAMES:
        found = _find_custom_file(custom_dir, Path(name).stem)
        if found is not None:
            custom_hits[name] = found

    avatar_fallback = (
        custom_hits.get("avatar.webp")
        or custom_hits.get("avatar-joy.webp")
        or custom_hits.get("avatar-wink.webp")
        or custom_hits.get("avatar-smug.webp")
    )
    standee_fallback = custom_hits.get("character-front.webp") or custom_hits.get("character.webp")

    resolved: dict[str, tuple[Path, bool]] = {}
    for name in ASSET_NAMES:
        if name in custom_hits:
            resolved[name] = (custom_hits[name], True)
            continue
        if name.startswith("avatar") and avatar_fallback is not None:
            resolved[name] = (avatar_fallback, True)
            continue
        if name in ("character.webp", "character-front.webp") and standee_fallback is not None:
            resolved[name] = (standee_fallback, True)
            continue
        resolved[name] = (ASSETS_SRC / name, False)
    return resolved


def _write_webp_or_copy(src: Path, dest: Path) -> bytes:
    """将源图片写入目标 .webp（非 WebP 自动经 Pillow 转码以保留透明度）。"""
    if src.suffix.lower() == ".webp":
        data = src.read_bytes()
        dest.write_bytes(data)
        return data
    try:
        from PIL import Image, ImageOps

        with Image.open(src) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA" if "A" in img.getbands() else "RGB")
            img.save(dest, format="WEBP", quality=92, method=6)
        return dest.read_bytes()
    except Exception as exc:
        logger.warning("[own-hailing] 转换 %s 为 WebP 失败（%s），直接复制原文件", src.name, exc)
        data = src.read_bytes()
        dest.write_bytes(data)
        return data


def compute_resolved_hash(resolved: dict[str, tuple[Path, bool]]) -> str:
    """基于各素材文件大小与前/后采样字节快速计算 8 位内容摘要。"""
    digest = hashlib.sha256()
    for name in ASSET_NAMES:
        src, is_custom = resolved[name]
        digest.update(f"{name}:{int(is_custom)}:".encode("utf-8"))
        if src.is_file():
            raw = src.read_bytes()
            digest.update(hashlib.sha256(raw).digest())
        else:
            digest.update(b"missing")
    return digest.hexdigest()[:8]


def load_theme_css() -> str:
    return "\n".join(path.read_text(encoding="utf-8") for path in sorted(CSS_PARTS_DIR.glob("*.css")))


def build_dynamic_css(brand_name: str, brand_subtitle: str, asset_ver: str) -> str:
    safe_name = (brand_name or "海盐虎鲸").strip() or "海盐虎鲸"
    safe_sub = (brand_subtitle or "ORCA · HYDROGEL").strip() or "ORCA · HYDROGEL"
    title_token = f"{safe_name} ✦" if "✦" not in safe_name else safe_name
    return (
        "\n/* OwnHaiLing dynamic persona & cache-busted asset vars */\n"
        "html[data-hailin-theme='on'] {\n"
        f"  --hl-brand-title: {_css_quote(title_token)};\n"
        f"  --hl-brand-subtitle: {_css_quote(safe_sub)};\n"
        f"  --hl-avatar-joy: url('{ASSET_URL_BASE}avatar-joy.webp?v={asset_ver}');\n"
        f"  --hl-avatar-wink: url('{ASSET_URL_BASE}avatar-wink.webp?v={asset_ver}');\n"
        f"  --hl-avatar-smug: url('{ASSET_URL_BASE}avatar-smug.webp?v={asset_ver}');\n"
        "}\n"
    )


def parse_card_titles(raw: str) -> list[str]:
    defaults = ["邮票跃浪", "正背设定", "果冻眨眼", "冰蓝印记"]
    if not raw or not raw.strip():
        return defaults
    parts = [item.strip() for item in re.split(r"[,，]", raw) if item.strip()]
    return [(parts[i] if i < len(parts) else defaults[i]) for i in range(4)]


class OwnHaiLingThemePlugin(MaiBotPlugin):
    config_model: ClassVar[type[PluginConfigBase] | None] = OwnHaiLingThemeConfig

    async def on_load(self) -> None:
        await asyncio.to_thread(self._apply)

    async def on_unload(self) -> None:
        removed = await asyncio.to_thread(self._remove)
        self.ctx.logger.info("[own-hailing] 卸载完成，移除注入=%s；刷新 WebUI 后完全恢复", removed)

    async def on_config_update(self, scope: str, config_data: dict[str, Any], version: str) -> None:
        del config_data, version
        if scope == CONFIG_RELOAD_SCOPE_SELF:
            await asyncio.to_thread(self._apply)

    @staticmethod
    def _target_dist_dirs() -> list[Path]:
        candidates: list[Path] = []
        seen: set[Path] = set()
        try:
            from maibot_dashboard import get_dist_path

            pkg_dist = Path(get_dist_path()).resolve()
            if (pkg_dist / "index.html").is_file() and pkg_dist not in seen:
                seen.add(pkg_dist)
                candidates.append(pkg_dist)
        except Exception as exc:
            logger.warning("[own-hailing] 无法定位 maibot_dashboard dist：%s", exc)

        local_dist = (PLUGIN_DIR.parent.parent / "dashboard" / "dist").resolve()
        if (local_dist / "index.html").is_file() and local_dist not in seen:
            seen.add(local_dist)
            candidates.append(local_dist)

        return candidates

    @staticmethod
    def _strip_injections(html: str) -> str:
        for pat in _STYLE_RES:
            html = pat.sub("", html)
        for pat in _SCRIPT_RES:
            html = pat.sub("", html)
        match = HTML_TAG_RE.search(html)
        if match:
            tag = HTML_ATTR_RE.sub("", match.group(0))
            html = html[: match.start()] + tag + html[match.end() :]
        return html

    @staticmethod
    def _set_html_attrs(html: str, attrs: str) -> str:
        match = HTML_TAG_RE.search(html)
        if not match:
            return html
        tag = HTML_ATTR_RE.sub("", match.group(0))
        tag = tag[:-1] + attrs + ">"
        return html[: match.start()] + tag + html[match.end() :]

    @staticmethod
    def _resolve_custom_dir(configured: str) -> Path:
        raw = (configured or "").strip()
        if raw:
            candidate = Path(raw).expanduser()
            if candidate.is_dir():
                return candidate
            logger.warning("[own-hailing] 自定义立绘目录不存在，回退默认 custom_assets/：%s", candidate)
        return DEFAULT_CUSTOM_ASSETS_DIR

    @staticmethod
    def _install_assets(dist: Path, resolved: dict[str, tuple[Path, bool]]) -> str:
        target = dist / DIST_ASSET_DIR
        target.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha256()
        for name in ASSET_NAMES:
            src, is_custom = resolved[name]
            digest.update(f"{name}:{int(is_custom)}:".encode("utf-8"))
            if src.is_file():
                payload = _write_webp_or_copy(src, target / name)
                digest.update(hashlib.sha256(payload).digest())
            else:
                logger.warning("[own-hailing] 缺少主题素材：%s", src)
                digest.update(b"missing")
        return digest.hexdigest()[:8]

    @staticmethod
    def _remove_assets(dist: Path) -> None:
        shutil.rmtree(dist / DIST_ASSET_DIR, ignore_errors=True)

    def _build_script(self, asset_ver: str) -> str:
        if not SCRIPT_FILE.is_file():
            return ""
        ap = self.config.appearance
        ps = self.config.persona
        brand_name = (ps.brand_name or "海盐虎鲸").strip() or "海盐虎鲸"
        atelier_title = (ps.atelier_title or "").strip() or f"{brand_name} · 虎鲸海盐观测志"
        boot = json.dumps(
            {
                "version": EXPECTED_CONFIG_VERSION,
                "autoActivate": bool(ap.auto_activate),
                "navLayout": ap.nav_layout,
                "heroStage": ap.hero_stage,
                "motion": ap.motion,
                "pose": "joy",
                "assetBase": ASSET_URL_BASE,
                "assetVer": asset_ver,
                "brandName": brand_name,
                "brandSubtitle": (ps.brand_subtitle or "ORCA · HYDROGEL").strip() or "ORCA · HYDROGEL",
                "postmarkCode": (ps.postmark_code or "ORCA-01").strip() or "ORCA-01",
                "atelierTitle": atelier_title,
                "cardTitles": parse_card_titles(ps.card_titles),
            },
            ensure_ascii=True,
        ).replace("</", "<\\/")
        return f"window.__OWN_HAILING_BOOT__ = {boot};\n" + SCRIPT_FILE.read_text(encoding="utf-8")

    def _apply_to_dists(self, dist_dirs: list[Path]) -> None:
        ps = self.config.persona
        ap = self.config.appearance
        override_dir = self._resolve_custom_dir(ps.custom_assets_dir)
        resolved = resolve_asset_sources(override_dir)
        custom_count = sum(1 for _, is_custom in resolved.values() if is_custom)
        asset_ver = compute_resolved_hash(resolved)

        base_css = load_theme_css()
        dynamic_css = build_dynamic_css(ps.brand_name, ps.brand_subtitle, asset_ver)
        css = base_css + dynamic_css
        script = self._build_script(asset_ver)
        if not script or not base_css:
            logger.warning("[own-hailing] 主题样式或脚本为空，跳过注入")
            return

        style_tag = f'\n<style id="{STYLE_ID}" data-plugin="{PLUGIN_ID}">\n{css}\n</style>'
        script_tag = f'\n<script id="{SCRIPT_ID}" data-plugin="{PLUGIN_ID}">\n{script}</script>'
        default_attrs = (
            f' data-hailin-theme="off"'
            f' data-hailin-nav="{ap.nav_layout}"'
            f' data-hailin-hero="{ap.hero_stage}"'
            f' data-hailin-pose="joy"'
            f' data-hailin-motion="{ap.motion}"'
        )

        for dist in dist_dirs:
            index = dist / "index.html"
            html = index.read_text(encoding="utf-8")
            cleaned = self._strip_injections(html)
            if "</head>" not in cleaned:
                logger.warning("[own-hailing] %s 缺少 </head>", index)
                continue
            written_ver = self._install_assets(dist, resolved)
            if written_ver != asset_ver:
                # 若转码后 WebP 字节摘要与源文件不同，同步更新脚本与样式内的版本戳
                css = base_css + build_dynamic_css(ps.brand_name, ps.brand_subtitle, written_ver)
                script = self._build_script(written_ver)
                style_tag = f'\n<style id="{STYLE_ID}" data-plugin="{PLUGIN_ID}">\n{css}\n</style>'
                script_tag = f'\n<script id="{SCRIPT_ID}" data-plugin="{PLUGIN_ID}">\n{script}</script>'
                asset_ver = written_ver
            updated = cleaned.replace("</head>", f"{style_tag}{script_tag}</head>", 1)
            updated = self._set_html_attrs(updated, default_attrs)
            if updated != html:
                index.write_text(updated, encoding="utf-8")
            logger.info(
                "[own-hailing] OwnHaiLing_Skin v%s 注入完成：%s (custom_slots=%d, hash=%s)",
                EXPECTED_CONFIG_VERSION,
                dist,
                custom_count,
                asset_ver,
            )

    def _apply(self) -> None:
        dist_dirs = self._target_dist_dirs()
        if not dist_dirs:
            logger.warning("[own-hailing] 未找到任何可注入的 dashboard dist 目录")
            return

        if not self.config.plugin.enabled:
            for dist in dist_dirs:
                index = dist / "index.html"
                html = index.read_text(encoding="utf-8")
                cleaned = self._strip_injections(html)
                self._remove_assets(dist)
                if cleaned != html:
                    index.write_text(cleaned, encoding="utf-8")
            logger.info("[own-hailing] 插件已停用，注入内容已移除")
            return

        self._apply_to_dists(dist_dirs)

    def _remove(self) -> bool:
        removed_any = False
        for dist in self._target_dist_dirs():
            index = dist / "index.html"
            html = index.read_text(encoding="utf-8")
            cleaned = self._strip_injections(html)
            self._remove_assets(dist)
            if cleaned != html:
                index.write_text(cleaned, encoding="utf-8")
                removed_any = True
        return removed_any


def create_plugin() -> OwnHaiLingThemePlugin:
    return OwnHaiLingThemePlugin()
