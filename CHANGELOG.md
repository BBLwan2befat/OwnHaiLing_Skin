# Changelog

All notable changes to **OwnHaiLing_Skin** will be documented in this file.

## [1.0.0] - 2026-12-25

### Added
- 首个开源发行版（MIT License），基于 MaiBot `manifest_version: 2` 非侵入注入架构。
- 全新绘制原创 **虎鲸海盐（Orca Hydrogel）** 默认素材包（`icon.png` 与 11 张 `.webp`），无任何私有 OC 素材与个人信息。
- 完整角色与品牌自定义能力：
  - WebUI 插件设置支持 `brand_name`、`brand_subtitle`、`postmark_code`、`atelier_title`、`card_titles` 与 `custom_assets_dir`。
  - 支持零代码拖入 `custom_assets/` 覆盖默认立绘（`.png` / `.jpg` / `.jpeg` / `.webp` 自动转码为 WebP 并生成 SHA-256 缓存戳），支持仅放 `avatar` / `character-front` 的极简替换模式。
  - 提供通用 CLI 切图与背景抠图工具 `tools/build_character_pack.py` 与默认素材生成脚本 `tools/generate_default_assets.py`。
- 完整视觉特性：
  - 亮暗双模式撞色：恒定黑胶背壳左侧悬浮「虎鲸通讯舱」+ 底部悬浮「海盐果冻灵动坞」（12 键完整展开）。
  - 双栏 2.5D 邮票登录舞台（`/auth`）、首页四卡手账画报与高清灯箱（支持正/背面立绘切换）。
  - `/chat` 与 `MaisakaMonitor` 全面重构：拆箱浮岛布局、45° 发光菱晶时间轴节点、可滚动工具 JSON 抽屉、发言主角卡与降级虚线「回复依据」标签、黑胶顶栏「思维过程」实时浮窗。
  - 内置双入口「调音台」（导航形态 / 首页画报 / 伴随表情 / 果冻动效），与官方风格及常见第三方主题互斥让位。
- 附带 GitHub Actions 自动打包发布工作流（`.github/workflows/release-zip.yml`）。
