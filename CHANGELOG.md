# Changelog

All notable changes to **OwnHaiLing_Skin** will be documented in this file.

## [1.1.0] - 2026-12-27

### Added
- 恢复底部 Dock 右侧原生设置分页与菜单胶囊（`‹ 1/3 › ···`），亮暗双模式自适应，并基于 `ResizeObserver` 动态居中对齐避免布局抖动。
- 新增 `扩展 N` 入口按钮与分组搜索抽屉（`#hailin-ext-drawer`），被动监听 `/api/webui/plugins/runtime/webui`（兼容单 Bot 与多 Bot 代理路径）与 DOM 兜底，尊重用户隐藏与排序偏好。
- 新增桌面端扩展模块吸顶二级返回与子页切换栏（`#hailin-ext-subnav`），支持一键 `← 返回` 上一来源页、同模块子页面快速切换及呼出全部扩展抽屉；停用主题时完整清理新增节点与 `--hl-dock-*` CSS 变量。

### Changed / Fixed
- 精细化文档流底部避让规则（优化 `v1.0.2`）：仅当 `[data-motion-page='true']` 的直接子级不含 `h-full`、`lg:h-full` 或 `[data-plugin-viewport='true']` 时才解除定高并施加 `padding-bottom: 108px`，避免影响固定视口高度的工作区页面。
- 优化底部 Dock 两侧留白（`padding: 6px 18px`）、激活态水平呼吸间距与超长标签截断（`max-width: 72px` + `ellipsis`）。
- 完整保留 `v1.0.1` 的所有默认不接管、跨主题边界与安全构建策略（`innerHTML` 仅写入静态 SVG）。

## [1.0.2] - 2026-12-26

### Fixed
- 修复桌面端底部悬浮果冻坞遮挡可滚动页面及非 `viewport` 模式插件扩展页（如「表情包含义库」底部分页栏）底部内容的问题：
  - MaiBot 桌面端默认给 `data-dashboard-workspace-content` 与内部 `MotionPage` 设置 `h-full` / `lg:h-full`，长内容向下溢出后导致 `[data-dashboard-main]` 上的 `padding-bottom: 92px` 无法落在内容尾部。
  - 在 `theme/parts/20-shell-and-dock.css` 中，仅对不含 `[data-plugin-viewport]` 的可滚动页面解除定高锁定，并将 `padding-bottom: 104px` 施加在 `workspace-content` 真正尾部（全视口 iframe 插件页与固定高度工作区保持原有行为不变）。

## [1.0.1] - 2026-12-25

### Changed
- 收敛主题激活与跨主题边界（响应 `Mai-with-u/plugin-repo#2165`）：
  - `config.py` 中 `auto_activate` 默认值改为 `false`；首次访问默认不自动接管、不写入 `localStorage` 或改写 `maibot-theme-mode`。
  - 移除 `theme/own-hailing-theme.js` 中的 `deactivateCompetitors()` 以及对 `cv-theme`、`hyperos4`、`efMotion` 的写入/属性修改。
  - 移除 `theme/parts/10-atmosphere.css` 中隐藏 `#hyperos4-panel` 的规则。
  - 移除 `plugin.py` 中硬编码清理的旧版私有标签 `hailin-theme-style` 与 `hailin-theme-script`，并移除旧全局 `__HAILIN_THEME_BOOT__` 兜底。
  - 取消启动阶段自动 `PATCH /api/host/settings/appearance`；仅在用户主动点击「虎鲸海盐」风格卡时备份并同步 `webui_style`，再次点击停用时自动回滚原值。
  - 切换其他风格卡时跳过服务端 `webui_style` 与 `maibot-theme-dashboard-style` 回滚，避免与目标风格卡产生竞态。
  - 停用时清理写入到 `document.documentElement.style` 的 `--hl-*` 内联 CSS 变量；保留对 `1.0.0` 旧版 `hailin-theme.prev-mode` 备份的兼容恢复。
- 安全与文档完善：
  - 重构 `syncAuthStage()` 与 `syncHomeAtelier()` 的 DOM 构建逻辑，避免将 `brandName`、`postmarkCode` 与 `cardTitles` 等配置项直接拼入 `innerHTML`。
  - 更新 `_manifest.json`、`plugin.py`、`config.py` 与 `README.md`，如实说明对宿主 `dashboard/dist` 的静态注入范围，并补充未经停用直接删除目录后的手动还原步骤。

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
