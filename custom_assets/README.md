# 自定义角色立绘目录（`custom_assets/`）

将你自己的 OC / Bot 立绘放入本目录（支持 `.webp`、`.png`、`.jpg`、`.jpeg`），插件加载或更新配置时会自动将其转换为 WebP（保留 PNG 透明通道）并生成新的 `?v=<hash>` 缓存戳，无需改动任何代码。

> 本目录除本 `README.md` 外均已加入 `.gitignore` 与 Release 打包排除列表，后续 `git pull` 或在插件市场更新版本时**不会覆盖你的私人图片**。

## 极简模式（只放 1~2 张图即可生效）

| 文件名 | 作用与自动复用规则 | 建议尺寸 |
| :--- | :--- | :--- |
| `avatar.png`（或 `.webp`/`.jpg`） | 自动复用至全部表情头像槽位（`avatar`、`avatar-joy`、`avatar-wink`、`avatar-smug`） | `320×320`（正方形） |
| `character-front.png` | 首页画报右侧破框透明立绘，自动同步至 `character` | 透明背景 `800×1000` |

## 完整模式（10 槽位全替换）

| 文件名 | 使用位置 | 建议尺寸 / 格式 |
| :--- | :--- | :--- |
| `avatar.webp` | 默认角色头像 | `320×320` |
| `avatar-joy.webp` | 跃浪微笑表情（侧栏铭牌 / 聊天默认 Bot 头像） | `320×320` |
| `avatar-wink.webp` | 眨眼表情（登录通行证 / 空状态 / 思维过程浮窗顶栏） | `320×320` |
| `avatar-smug.webp` | 坏笑表情（侧栏 `✦` 按钮切换第三态） | `320×320` |
| `character-front.webp` | 首页画报正面破框透明立绘 | 透明 RGBA `800×1000` |
| `character-back.webp` | 卡片 02 背面透明立绘（支持灯箱切换） | 透明 RGBA `800×1000` |
| `stamp-card.webp` | 登录页 2.5D 邮票主视觉 & 首页卡片 `01` | 竖图 `600×1200` |
| `turnaround-sheet.webp` | 首页卡片 `02` 设定集卡 | 横图 `1360×800` |
| `chibi-card.webp` | 首页卡片 `03` 贴纸卡 | 竖图 `540×960` |
| `pawbeans-card.webp` | 首页卡片 `04` 细节特写卡 | 竖图 `640×900` |

## 快速裁切与去底色脚本

如果你只有原始大图或黑/白底立绘，可以使用仓库自带的通用 CLI 工具一键生成（不会影响原图）：

```bash
python tools/build_character_pack.py \
  --avatar my_avatar.png \
  --standee my_front.png --auto-remove-dark-bg \
  --back my_back.png \
  --stamp my_poster.jpg \
  --out custom_assets
```

完成后在 MaiBot WebUI 中重启/重载本插件（或在插件设置点击保存），再对浏览器按 **`Ctrl + F5`** 强制刷新即可看到你的专属角色皮肤。
