# OwnHaiLing_Skin · 虎鲸海盐自定义主题

<div align="center">

<img src="icon.png?v=2" width="96" height="96" alt="OwnHaiLing_Skin Icon" />

**可自由替换角色立绘与品牌名的 MaiBot WebUI 主题插件**

虎鲸高反差黑白 × 海盐冰蓝果冻质感 × 2.5D 邮票登录台 × 悬浮果冻导航坞 × `MaisakaMonitor` / 思维过程浮窗精修

[![License: MIT](https://img.shields.io/badge/License-MIT-2F96FF.svg)](LICENSE)
[![MaiBot](https://img.shields.io/badge/MaiBot-1.4.x-E8A64B.svg)](https://github.com/Mai-with-u/MaiBot)
[![Manifest v2](https://img.shields.io/badge/Manifest-v2-67DFFF.svg)](_manifest.json)

</div>

---

## 预览效果（内置 MIT 原创默认素材，零隐私演示数据）

| 登录页 · 暗色双栏 2.5D 邮票舞台 | 首页 · 暗色虎鲸通讯舱 + 12 键果冻坞 |
| :---: | :---: |
| ![登录页暗色预览](docs/screenshots/v2-login-dark.png) | ![首页暗色预览](docs/screenshots/v2-home-dark.png) |

| 首页 · 亮色海盐白瓷 × 虎鲸黑胶撞色 | 聊天与观察页 · 浮岛布局 + 菱晶时间轴 |
| :---: | :---: |
| ![首页亮色预览](docs/screenshots/v2-home-light.png) | ![聊天观察页暗色预览](docs/screenshots/v2-chat-dark.png) |

---

## 核心特性

- **受控静态注入架构（不改动 MaiBot 源码仓库）**：因宿主暂未提供官方主题扩展槽，本插件加载时会向宿主 `dashboard/dist`（含 `maibot_dashboard.get_dist_path()`）写入 `<dist>/own-hailing-theme/` 目录（11 张 WebP 资源）并在 `<dist>/index.html` 中注入受控 `<style id="own-hailing-theme-style">`、`<script id="own-hailing-theme-script">` 与 `data-hailin-*` 属性；**默认不自动接管、不修改其他第三方主题状态，启动阶段不自动调用服务端外观接口**。在 WebUI 停用或卸载插件会自动清理注入并恢复官方界面（直接删除插件目录时的手动还原方式见下文）。
- **开箱即用 & 极速换自家 OC**：
  - 内置原创 MIT Q 版小海盐虎鲸插画素材包，附带 `tools/process_mascot_assets.py` 与 `tools/build_character_pack.py` 抠图切图工具。
  - 在 WebUI 插件设置中直接修改**角色/品牌名称、英文副标题、邮戳代号、画报标题与四卡标题**。
  - 将自家立绘放入 [`custom_assets/`](custom_assets/README.md) 即可一键覆盖，自动转码 WebP（保留透明通道）并生成 SHA-256 缓存戳，插件更新绝不覆盖用户图片。
- **悬浮虎鲸通讯舱 + 底部海盐果冻坞**：左侧栏采用亮/暗双模式恒定深色黑胶高对比度设计；全部 12 枚导航键展开为底部悬浮果冻胶囊坞（支持在「调音台」切回侧舱键帽模式）。
- **双栏 2.5D 邮票登录台 + 四卡手账画报**：登录页微倾邮票卡 + 锯齿邮戳；首页顶部可折叠四卡画报与高清灯箱（支持正/背面透明立绘切换）。
- **`/chat`、`MaisakaMonitor` 与「思维过程」浮窗重构**：
  - 拆除 5 层嵌套灰框，重构为独立悬浮玻璃岛布局。
  - 将传统像素方块节点替换为 **45° 发光菱晶时间轴**（琥珀金 `Planner` / 冰蓝工具与 `reply` / 朱红错误 / 圆点结果）。
  - 将工具原始 JSON 输出压缩为可滚动紧凑遥测抽屉，突出角色发言主角卡，并将「回复依据」标题弱化为虚线折叠标签。
  - 为「思维过程」浮窗定制恒定黑胶拖拽顶栏、迷你拍立得头像与 `规划器`/`回复器` 双色流式卡片。
- **内置双入口调音台**：支持免刷新切换导航形态、首页画报展开状态、伴随表情（微笑 / 眨眼 / 坏笑）与果冻动效；切换回官方风格或选择其他外观卡时会自动让位且不写入其他第三方主题状态。

---

## 安装方式

### 方式一：Git 克隆（推荐，方便后续 `git pull` 更新）

```bash
cd <你的 MaiBot 目录>/plugins
git clone https://github.com/BBLwan2befat/OwnHaiLing_Skin.git
```

### 方式二：下载 Release ZIP

从 [Releases](https://github.com/BBLwan2befat/OwnHaiLing_Skin/releases) 下载 `OwnHaiLing_Skin-v*.zip`，解压到 `<你的 MaiBot 目录>/plugins/OwnHaiLing_Skin/`（确保 `_manifest.json` 和 `plugin.py` 位于该目录顶层）。

### 启用

1. 重启 MaiBot（或在 WebUI「插件」页面加载 `OwnHaiLing · 虎鲸海盐自定义主题`）。
2. 打开 MaiBot WebUI 并按 **`Ctrl + F5`** 强制刷新浏览器缓存。
3. 插件默认 `auto_activate = false`，**不会在首次访问时自动接管界面**。请前往 **设置 → 外观**，主动点击第 4 张风格卡「虎鲸海盐」启用。
4. 主动点击启用时，插件会备份并同步服务端 `webui_style` 为 `0`；再次点击该卡停用时，会自动将服务端 `webui_style` 与本地偏好回滚为原值。

---

## 30 秒换成自家角色（OC）皮肤

1. **改名字与文案**：在 WebUI「插件」配置页找到 **OwnHaiLing · 虎鲸海盐自定义主题 → 角色与品牌定制**，填写你的角色昵称、英文副标题、邮戳代号与四卡标题后保存。
2. **换立绘与头像**：将自己的图片放入插件目录的 `custom_assets/` 中（支持 `.png` / `.jpg` / `.jpeg` / `.webp`）：
   - **极简模式**：只需放入 `avatar.png`（正方形头像）和 `character-front.png`（透明背景立绘）即可自动复用生效。
   - **完整 10 槽位**：详见 [custom_assets/README.md](custom_assets/README.md)。
3. **可选裁切与抠图脚本**：
   ```bash
   python tools/build_character_pack.py \
     --avatar my_avatar.png \
     --standee my_front.png --auto-remove-dark-bg \
     --back my_back.png \
     --stamp my_poster.jpg \
     --out custom_assets
   ```
4. 重载插件或重启 MaiBot，浏览器按 **`Ctrl + F5`** 刷新即可看到你的专属角色皮肤。

---

## 配置项一览

| 分组 | 配置项 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| 插件 | `enabled` | `true` | 关闭后自动移除注入并恢复官方界面 |
| 角色与品牌定制 | `brand_name` | `海盐虎鲸` | 侧栏铭牌与风格卡主名称 |
| 角色与品牌定制 | `brand_subtitle` | `ORCA · HYDROGEL` | 英文副标题与通行证眉标 |
| 角色与品牌定制 | `postmark_code` | `ORCA-01` | 登录页锯齿邮戳代号 |
| 角色与品牌定制 | `atelier_title` | `""` | 首页画报主标题（留空自动拼接） |
| 角色与品牌定制 | `card_titles` | `邮票跃浪,正背设定,果冻眨眼,冰蓝印记` | 首页四卡短标题（逗号分隔） |
| 角色与品牌定制 | `custom_assets_dir` | `""` | 外部立绘目录（留空读插件内 `custom_assets/`） |
| 虎鲸海盐外观 | `auto_activate` | `false` | 默认关闭；开启后仅影响尚未做出选择的浏览器，手动切换始终优先 |
| 虎鲸海盐外观 | `nav_layout` | `dock` | `dock`（底部果冻坞）/ `sidebar`（侧舱键帽） |
| 虎鲸海盐外观 | `hero_stage` | `full` | `full` / `compact` / `minimal` |
| 虎鲸海盐外观 | `motion` | `full` | `full`（灵动果冻）/ `calm`（静谧海盐） |

---

## 兼容性与卸载

- **MaiBot Host**：`1.4.0` – `1.4.99`（SDK `2.20.0` – `2.99.99`）
- **无额外 Python 依赖**：仅使用标准库；若环境安装 `Pillow`，会自动将用户放入的 PNG/JPG 转为保留透明通道的高质量 WebP。

### 注入范围与运行时状态说明

- **静态文件注入**：加载插件时会在宿主 `dashboard/dist`（以及 `maibot_dashboard.get_dist_path()`）下创建 `own-hailing-theme/` 目录写入 11 张 WebP 资源，并向 `index.html` 注入 `<style id="own-hailing-theme-style">`、`<script id="own-hailing-theme-script">` 及 `data-hailin-*` 属性。
- **浏览器本地状态**：仅在用户主动启用（或显式开启 `auto_activate`）时，读写本插件自身状态键与宿主 `maibot-theme-dashboard-style`、`maibot-theme-accent`、`maibot-theme-style-overrides`、`maibot-observation-settings-layout` 并保留原值备份；不会修改 `maibot-theme-mode` 或其他第三方主题的 `localStorage` / DOM 状态。
- **服务端外观接口**：启动阶段**不会**自动调用 `PATCH /api/host/settings/appearance`。仅在用户主动点击「虎鲸海盐」风格卡启用时记录原 `webui_style` 并同步为 `0`；再次点击该卡停用时自动回滚为原 `webui_style`。

### 推荐卸载步骤

1. 在 WebUI **设置 → 外观** 再次点击「虎鲸海盐」风格卡（或切换回官方风格）以恢复偏好与服务端 `webui_style`。
2. 在 WebUI **插件** 页面停用或卸载本插件（或将配置项 `enabled` 设为 `false` 并保存），以触发 `on_unload` 自动移除 `index.html` 注入标签与 `own-hailing-theme/` 目录。
3. 删除插件目录后重启 MaiBot，浏览器按 **`Ctrl + F5`** 强制刷新即可完全恢复官方 WebUI。

### 未经停用直接删除插件目录后的手动还原方式

> 直接删除插件目录**不会触发 `on_unload`**，因此宿主 `dashboard/dist/index.html` 中的注入标签与 `own-hailing-theme/` 资源目录会保留。如已直接删目录，请任选以下方式还原：

- **方式一（推荐）：重装或重建宿主前端资源**
  - 包安装方式：`pip install --force-reinstall --no-deps maibot-dashboard`（或使用 `uv`：`uv sync --reinstall-package maibot-dashboard`）。
  - 源码部署方式：在宿主前端目录重新构建 `dashboard/dist`。
- **方式二：手动清理注入**
  1. 定位宿主前端目录（例如执行 `python -c "from maibot_dashboard import get_dist_path; print(get_dist_path())"`，以及本地 `dashboard/dist`）。
  2. 删除该目录下的 `own-hailing-theme/` 文件夹。
  3. 编辑该目录下的 `index.html`：移除 `<style id="own-hailing-theme-style">...</style>`、`<script id="own-hailing-theme-script">...</script>` 两段标签，并删除 `<html>` 标签上的 `data-hailin-theme`、`data-hailin-nav`、`data-hailin-hero`、`data-hailin-pose`、`data-hailin-motion` 属性。
  4. 重启 MaiBot 并按 **`Ctrl + F5`** 刷新浏览器。

---

## 上架 MaiBot 插件市场说明（给维护者）

本仓库已按 `manifest_version: 2` 规范配置完毕，发布首个 Tag（如 `v1.0.0`）后会自动生成 Release ZIP。若要上架官方 WebUI 插件市场，Fork [`Mai-with-u/plugin-repo`](https://github.com/Mai-with-u/plugin-repo) 并按其 README 提交包含本仓库 URL 的 Pull Request 即可。

## 开源协议

本项目代码与内置默认虎鲸海盐素材（`icon.png`、`assets/*.webp`）均采用 [MIT License](LICENSE) 开源。用户自行放入 `custom_assets/` 的第三方或个人约稿立绘版权归各自权利人所有。
