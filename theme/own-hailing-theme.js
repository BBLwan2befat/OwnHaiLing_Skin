/* OwnHaiLing_Skin — 虎鲸海盐自定义主题运行时引擎
 * - 第四张界面风格卡（默认不自动接管，需用户在「设置 → 外观」主动点击启用）
 * - 不写入或修改任何其他第三方主题的 localStorage / DOM 状态
 * - 支持通过插件配置（BOOT）或本地调音台自定义角色名、副标题、邮戳与立绘
 * - 实时同步专属 ColorTokens 至 maibot-theme-style-overrides 并备份原偏好
 * - 启动阶段不自动调用 PATCH /api/host/settings/appearance；仅主动点击风格卡时同步并备份 webui_style，停用时回滚原值
 * - 赛璐璐水花背景、双栏 2.5D 邮票登录台、首页四卡手账画报、内嵌调音台与高清灯箱
 */
(function () {
  'use strict'

  var BOOT = window.__OWN_HAILING_BOOT__ || {}
  var CARD_ID = 'hailin-theme-style-card'
  var ATMO_ID = 'hailin-theme-atmosphere'
  var AUTH_STAGE_ID = 'hailin-auth-stage'
  var AUTH_PASS_ID = 'hailin-auth-pass-head'
  var HOME_HERO_ID = 'hailin-home-atelier'
  var TUNER_ID = 'hailin-appearance-tuner'
  var QUICK_TUNER_ID = 'hailin-quick-tuner'
  var LIGHTBOX_ID = 'hailin-lightbox'
  var POSE_BTN_ID = 'hailin-pose-cycle-btn'
  var TOOLS_BTN_ID = 'hailin-tools-tuner-btn'

  var ACTIVE_KEY = 'hailin-theme.style-active'
  var NAV_KEY = 'hailin-theme.nav-layout'
  var HERO_KEY = 'hailin-theme.hero-stage'
  var POSE_KEY = 'hailin-theme.pose'
  var MOTION_KEY = 'hailin-theme.motion'
  var ART_KEY = 'hailin-theme.selected-art'

  var PREV_DASHBOARD_STYLE_KEY = 'hailin-theme.prev-dashboard-style'
  var PREV_WEBUI_STYLE_KEY = 'hailin-theme.prev-webui-style'
  var PREV_MODE_KEY = 'hailin-theme.prev-mode'
  var PREV_ACCENT_KEY = 'hailin-theme.prev-accent'
  var PREV_OVERRIDES_KEY = 'hailin-theme.prev-overrides'
  var PREV_SETTINGS_LAYOUT_KEY = 'hailin-theme.prev-settings-layout'

  var SETTINGS_LAYOUT_KEY = 'maibot-observation-settings-layout'
  var OVERRIDES_KEY = 'maibot-theme-style-overrides'
  var HAILIN_ACCENT_LIGHT = '209 92% 54%'
  var HAILIN_ACCENT_DARK = '204 96% 58%'
  var DEFAULT_ACCENT = '112.7 40.2% 47.8%'
  var TARGET_STYLE = 0
  var ASSET_BASE = BOOT.assetBase || '/own-hailing-theme/'
  var ASSET_VER = BOOT.assetVer ? '?v=' + BOOT.assetVer : '?v=1.0.1'
  var BRAND_KEY = 'own-hailing-theme.brand-name'
  var DEFAULT_BRAND_NAME = String(BOOT.brandName || '海盐虎鲸').trim() || '海盐虎鲸'
  var BRAND_SUB = String(BOOT.brandSubtitle || 'ORCA · HYDROGEL').trim() || 'ORCA · HYDROGEL'
  var POSTMARK_CODE = String(BOOT.postmarkCode || 'ORCA-01').trim() || 'ORCA-01'
  var RAW_CARD_TITLES = Array.isArray(BOOT.cardTitles) ? BOOT.cardTitles : []
  var CARD_TITLES = [
    String(RAW_CARD_TITLES[0] || '邮票跃浪'),
    String(RAW_CARD_TITLES[1] || '正背设定'),
    String(RAW_CARD_TITLES[2] || '果冻眨眼'),
    String(RAW_CARD_TITLES[3] || '冰蓝印记'),
  ]

  function getBrandName() {
    var local = readStorage(BRAND_KEY)
    if (local && local.trim()) return local.trim()
    return DEFAULT_BRAND_NAME
  }

  function getAtelierTitle() {
    var local = readStorage(BRAND_KEY)
    if (local && local.trim()) return local.trim() + ' · 虎鲸海盐观测志'
    var configured = String(BOOT.atelierTitle || '').trim()
    return configured || getBrandName() + ' · 虎鲸海盐观测志'
  }

  function cssQuote(value) {
    return "'" + String(value).replace(/\\/g, '\\\\').replace(/'/g, "\\'").replace(/[\r\n]/g, ' ') + "'"
  }

  var POSES = ['joy', 'wink', 'smug']
  var POSE_LABELS = { joy: '跃浪微笑', wink: '果冻眨眼', smug: '坏笑肉垫 :3' }

  var ARTWORKS = [
    {
      id: 'stamp',
      num: '01',
      title: CARD_TITLES[0],
      subtitle: '2.5D 邮票拍立得破框主视觉',
      src: ASSET_BASE + 'stamp-card.webp' + ASSET_VER,
      standee: ASSET_BASE + 'character-front.webp' + ASSET_VER,
    },
    {
      id: 'turnaround',
      num: '02',
      title: CARD_TITLES[1],
      subtitle: '虎鲸黑白与高光黑胶尾设定卡',
      src: ASSET_BASE + 'turnaround-sheet.webp' + ASSET_VER,
      standee: ASSET_BASE + 'character-back.webp' + ASSET_VER,
      views: [
        { label: '设定全图', src: ASSET_BASE + 'turnaround-sheet.webp' + ASSET_VER },
        { label: '正面立绘', src: ASSET_BASE + 'character-front.webp' + ASSET_VER },
        { label: '背面立绘', src: ASSET_BASE + 'character-back.webp' + ASSET_VER },
      ],
    },
    {
      id: 'chibi',
      num: '03',
      title: CARD_TITLES[2],
      subtitle: '冰蓝海盐果冻贴纸卡',
      src: ASSET_BASE + 'chibi-card.webp' + ASSET_VER,
      standee: ASSET_BASE + 'character-front.webp' + ASSET_VER,
    },
    {
      id: 'pawbeans',
      num: '04',
      title: CARD_TITLES[3],
      subtitle: '海盐肉垫与琥珀星光特写',
      src: ASSET_BASE + 'pawbeans-card.webp' + ASSET_VER,
      standee: ASSET_BASE + 'character-front.webp' + ASSET_VER,
    },
  ]

  var COLOR_OVERRIDES_LIGHT = {
    primary: '209 92% 54%',
    'primary-foreground': '0 0% 100%',
    secondary: '211 45% 90%',
    'secondary-foreground': '222 44% 16%',
    muted: '212 36% 91%',
    'muted-foreground': '216 22% 38%',
    accent: '38 84% 89%',
    'accent-foreground': '32 78% 22%',
    destructive: '354 74% 52%',
    'destructive-foreground': '0 0% 100%',
    background: '210 52% 95%',
    foreground: '226 38% 12%',
    card: '210 60% 99%',
    'card-foreground': '226 38% 12%',
    popover: '210 60% 99%',
    'popover-foreground': '226 38% 12%',
    border: '211 36% 83%',
    input: '211 34% 78%',
    ring: '209 92% 54%',
    'chart-1': '209 92% 54%',
    'chart-2': '184 78% 42%',
    'chart-3': '37 84% 52%',
    'chart-4': '228 76% 62%',
    'chart-5': '354 74% 54%',
  }

  var COLOR_OVERRIDES_DARK = {
    primary: '204 96% 58%',
    'primary-foreground': '0 0% 100%',
    secondary: '222 26% 18%',
    'secondary-foreground': '206 46% 93%',
    muted: '223 25% 15.5%',
    'muted-foreground': '212 20% 68%',
    accent: '37 64% 22%',
    'accent-foreground': '38 92% 76%',
    destructive: '354 78% 58%',
    'destructive-foreground': '0 0% 100%',
    background: '226 36% 7%',
    foreground: '206 50% 95%',
    card: '224 30% 11.5%',
    'card-foreground': '206 50% 95%',
    popover: '224 32% 13.5%',
    'popover-foreground': '206 50% 95%',
    border: '216 28% 23%',
    input: '216 28% 26%',
    ring: '198 98% 62%',
    'chart-1': '201 98% 60%',
    'chart-2': '178 82% 58%',
    'chart-3': '38 92% 64%',
    'chart-4': '226 84% 70%',
    'chart-5': '354 84% 66%',
  }

  var CARD_IDLE_CLASS =
    'bg-card hover:border-primary/70 hover:bg-accent/40 flex items-start gap-3 rounded-lg border p-4 text-left transition-all'
  var CARD_ACTIVE_CLASS =
    'flex items-start gap-3 rounded-lg border p-4 text-left transition-all border-primary bg-primary/10 shadow-sm'
  var ICON_IDLE_CLASS =
    'bg-background text-muted-foreground shrink-0 rounded-md border p-2 [&_svg]:h-5 [&_svg]:w-5'
  var ICON_ACTIVE_CLASS =
    'shrink-0 rounded-md border p-2 [&_svg]:h-5 [&_svg]:w-5 border-primary bg-primary text-primary-foreground'

  var ICON_SVG =
    '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" ' +
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<path d="M12 2.8c3.4 4.2 6.5 7.5 6.5 11.1a6.5 6.5 0 0 1-13 0C5.5 10.3 8.6 7 12 2.8Z"/>' +
    '<path d="M8.6 14.2c1.1 1.4 2.3 1.8 3.4.8 1.1-1 2.3-.6 3.4.8"/>' +
    '<path d="M18.6 2.6l.7 1.5 1.5.7-1.5.7-.7 1.5-.7-1.5-1.5-.7 1.5-.7.7-1.5Z" fill="currentColor" stroke="none"/>' +
    '</svg>'
  var CHECK_SVG =
    '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" ' +
    'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<path d="M20 6 9 17l-5-5"></path></svg>'

  var savedCards = new Map()
  var styleInFlight = false
  var lastSyncedDark = null
  var quickTunerOpen = false

  function readStorage(k) {
    try {
      return localStorage.getItem(k)
    } catch (e) {
      return null
    }
  }
  function writeStorage(k, v) {
    try {
      localStorage.setItem(k, v)
    } catch (e) {}
  }
  function removeStorage(k) {
    try {
      localStorage.removeItem(k)
    } catch (e) {}
  }

  function active() {
    return readStorage(ACTIVE_KEY) === '1'
  }
  function getNavLayout() {
    var v = readStorage(NAV_KEY) || BOOT.navLayout || 'dock'
    return v === 'sidebar' ? 'sidebar' : 'dock'
  }
  function getHeroStage() {
    var v = readStorage(HERO_KEY) || BOOT.heroStage || 'full'
    return v === 'compact' || v === 'minimal' ? v : 'full'
  }
  function getPose() {
    var v = readStorage(POSE_KEY) || BOOT.pose || 'joy'
    return POSES.indexOf(v) >= 0 ? v : 'joy'
  }
  function getMotion() {
    var v = readStorage(MOTION_KEY) || BOOT.motion || 'full'
    return v === 'calm' ? 'calm' : 'full'
  }
  function getSelectedArtId() {
    var v = readStorage(ART_KEY) || 'stamp'
    for (var i = 0; i < ARTWORKS.length; i++) if (ARTWORKS[i].id === v) return v
    return 'stamp'
  }
  function getArtwork(id) {
    for (var i = 0; i < ARTWORKS.length; i++) if (ARTWORKS[i].id === id) return ARTWORKS[i]
    return ARTWORKS[0]
  }
  function isDarkNow() {
    return document.documentElement.classList.contains('dark')
  }

  function todayStamp() {
    var d = new Date()
    var y = d.getFullYear()
    var m = String(d.getMonth() + 1)
    var day = String(d.getDate())
    if (m.length < 2) m = '0' + m
    if (day.length < 2) day = '0' + day
    return y + '.' + m + '.' + day
  }

  function applyBrandVars() {
    var root = document.documentElement
    var name = getBrandName()
    var titleToken = name.indexOf('✦') >= 0 ? name : name + ' ✦'
    root.style.setProperty('--hl-brand-title', cssQuote(titleToken))
    root.style.setProperty('--hl-brand-subtitle', cssQuote(BRAND_SUB))
    root.style.setProperty('--hl-avatar-joy', "url('" + ASSET_BASE + 'avatar-joy.webp' + ASSET_VER + "')")
    root.style.setProperty('--hl-avatar-wink', "url('" + ASSET_BASE + 'avatar-wink.webp' + ASSET_VER + "')")
    root.style.setProperty('--hl-avatar-smug', "url('" + ASSET_BASE + 'avatar-smug.webp' + ASSET_VER + "')")
  }

  function clearBrandVars() {
    var root = document.documentElement
    root.style.removeProperty('--hl-brand-title')
    root.style.removeProperty('--hl-brand-subtitle')
    root.style.removeProperty('--hl-avatar-joy')
    root.style.removeProperty('--hl-avatar-wink')
    root.style.removeProperty('--hl-avatar-smug')
  }

  function applyAttrs() {
    var root = document.documentElement
    var isOn = active()
    root.setAttribute('data-hailin-theme', isOn ? 'on' : 'off')
    root.setAttribute('data-hailin-nav', getNavLayout())
    root.setAttribute('data-hailin-hero', getHeroStage())
    root.setAttribute('data-hailin-pose', getPose())
    root.setAttribute('data-hailin-motion', getMotion())
    if (isOn) {
      root.dataset.dashboardStyle = 'modern'
      applyBrandVars()
    } else {
      clearBrandVars()
    }
  }

  function syncColorOverrides(force) {
    if (!active()) return
    var dark = isDarkNow()
    if (!force && lastSyncedDark === dark) return
    lastSyncedDark = dark
    var base = {}
    try {
      var parsed = JSON.parse(readStorage(OVERRIDES_KEY) || '{}')
      if (parsed && typeof parsed === 'object') base = parsed
    } catch (e) {
      base = {}
    }
    base.modern = base.modern && typeof base.modern === 'object' ? base.modern : {}
    base.modern.color = dark ? COLOR_OVERRIDES_DARK : COLOR_OVERRIDES_LIGHT
    writeStorage(OVERRIDES_KEY, JSON.stringify(base))
    writeStorage('maibot-theme-accent', dark ? HAILIN_ACCENT_DARK : HAILIN_ACCENT_LIGHT)
  }

  function ensureDockSettingsRows() {
    if (!active() || getNavLayout() !== 'dock') return false
    var raw = readStorage(SETTINGS_LAYOUT_KEY)
    var parsed = { rows: 2, order: [] }
    try {
      if (raw) {
        var tmp = JSON.parse(raw)
        if (tmp && typeof tmp === 'object') parsed = tmp
      }
    } catch (e) {}
    if (parsed.rows === 3) return false
    if (readStorage(PREV_SETTINGS_LAYOUT_KEY) === null && raw !== null) {
      writeStorage(PREV_SETTINGS_LAYOUT_KEY, raw)
    } else if (readStorage(PREV_SETTINGS_LAYOUT_KEY) === null) {
      writeStorage(PREV_SETTINGS_LAYOUT_KEY, '__NULL__')
    }
    parsed.rows = 3
    if (!Array.isArray(parsed.order)) parsed.order = []
    writeStorage(SETTINGS_LAYOUT_KEY, JSON.stringify(parsed))
    return true
  }

  function rememberPreferences() {
    if (readStorage(PREV_DASHBOARD_STYLE_KEY) === null) {
      var ds = readStorage('maibot-theme-dashboard-style')
      writeStorage(PREV_DASHBOARD_STYLE_KEY, ds !== null ? ds : '__NULL__')
    }
    if (readStorage(PREV_ACCENT_KEY) === null) {
      var ac = readStorage('maibot-theme-accent')
      writeStorage(PREV_ACCENT_KEY, ac !== null ? ac : '__NULL__')
    }
    if (readStorage(PREV_OVERRIDES_KEY) === null) {
      var ov = readStorage(OVERRIDES_KEY)
      writeStorage(PREV_OVERRIDES_KEY, ov !== null ? ov : '__NULL__')
    }
    if (readStorage(PREV_SETTINGS_LAYOUT_KEY) === null) {
      var sl = readStorage(SETTINGS_LAYOUT_KEY)
      writeStorage(PREV_SETTINGS_LAYOUT_KEY, sl !== null ? sl : '__NULL__')
    }
  }

  function applyHailinPreferences() {
    writeStorage('maibot-theme-dashboard-style', 'modern')
    syncColorOverrides(true)
    ensureDockSettingsRows()
  }

  function restorePreferences(restoreDashboardStyle) {
    var prevDashboardStyle = readStorage(PREV_DASHBOARD_STYLE_KEY)
    var prevMode = readStorage(PREV_MODE_KEY)
    var prevAccent = readStorage(PREV_ACCENT_KEY)
    var prevOverrides = readStorage(PREV_OVERRIDES_KEY)
    var prevSettings = readStorage(PREV_SETTINGS_LAYOUT_KEY)
    removeStorage(PREV_DASHBOARD_STYLE_KEY)
    removeStorage(PREV_MODE_KEY)
    removeStorage(PREV_ACCENT_KEY)
    removeStorage(PREV_OVERRIDES_KEY)
    removeStorage(PREV_SETTINGS_LAYOUT_KEY)
    if (restoreDashboardStyle !== false && prevDashboardStyle !== null) {
      if (prevDashboardStyle === '__NULL__') removeStorage('maibot-theme-dashboard-style')
      else writeStorage('maibot-theme-dashboard-style', prevDashboardStyle)
    }
    // 兼容清理 1.0.0 旧版本遗留的明暗模式备份
    if (prevMode !== null) {
      writeStorage('maibot-theme-mode', prevMode || 'system')
    }
    if (prevAccent === '__NULL__') removeStorage('maibot-theme-accent')
    else if (prevAccent !== null) writeStorage('maibot-theme-accent', prevAccent)
    else writeStorage('maibot-theme-accent', DEFAULT_ACCENT)
    if (prevOverrides === '__NULL__' || prevOverrides === null) removeStorage(OVERRIDES_KEY)
    else writeStorage(OVERRIDES_KEY, prevOverrides)
    if (prevSettings === '__NULL__' || prevSettings === null) removeStorage(SETTINGS_LAYOUT_KEY)
    else writeStorage(SETTINGS_LAYOUT_KEY, prevSettings)
    lastSyncedDark = null
  }

  ;(function initPreference() {
    if (readStorage(ACTIVE_KEY) === null) {
      if (BOOT.autoActivate === true) {
        writeStorage(ACTIVE_KEY, '1')
        rememberPreferences()
        applyHailinPreferences()
      }
    } else if (active()) {
      ensureDockSettingsRows()
      syncColorOverrides(true)
    }
    applyAttrs()
  })()

  function el(tag, className, text) {
    var node = document.createElement(tag)
    if (className) node.className = className
    if (text !== undefined) node.textContent = text
    return node
  }

  /* ============ 氛围层（边缘赛璐璐水花 + 星轨邮戳 + 果冻气泡） ============ */
  function buildAtmosphere() {
    var node = el('div', 'hailin-skin-atmosphere')
    node.id = ATMO_ID
    node.setAttribute('aria-hidden', 'true')
    var bubbles = ''
    for (var i = 0; i < 10; i++) bubbles += '<i></i>'
    var diamonds = ''
    for (var j = 0; j < 10; j++) diamonds += '<b></b>'
    node.innerHTML =
      '<div class="hailin-atmo-caustics"></div>' +
      '<svg class="hailin-atmo-splash" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice">' +
      '<defs>' +
      '<linearGradient id="hl-sp-blue" x1="0" y1="0" x2="1" y2="1">' +
      '<stop offset="0%" stop-color="#6ce4ff"/>' +
      '<stop offset="52%" stop-color="#2894ff"/>' +
      '<stop offset="100%" stop-color="#1752cc"/>' +
      '</linearGradient>' +
      '<linearGradient id="hl-sp-cyan" x1="0" y1="1" x2="1" y2="0">' +
      '<stop offset="0%" stop-color="#1b6be0"/>' +
      '<stop offset="58%" stop-color="#4dc7ff"/>' +
      '<stop offset="100%" stop-color="#c9f6ff"/>' +
      '</linearGradient>' +
      '</defs>' +
      '<g class="hailin-splash-corner--tr">' +
      '<path d="M1110 -12 C1176 48 1244 26 1314 68 C1368 100 1396 154 1460 176 L1460 -12 Z" fill="url(#hl-sp-blue)" opacity="0.72"/>' +
      '<path d="M1168 -8 C1222 36 1280 28 1336 62 C1382 88 1408 134 1456 150" fill="none" stroke="#e8fbff" stroke-width="2.6" stroke-linecap="round" opacity="0.72"/>' +
      '<path d="M1260 112 C1278 104 1298 114 1304 130 C1288 132 1272 126 1260 112 Z" fill="url(#hl-sp-cyan)"/>' +
      '<circle cx="1238" cy="146" r="5" fill="#7ee6ff" opacity="0.8"/>' +
      '<circle cx="1364" cy="198" r="3.5" fill="#f8c97a" opacity="0.85"/>' +
      '</g>' +
      '<g class="hailin-splash-corner--bl">' +
      '<path d="M-20 712 C48 730 98 784 166 798 C222 810 264 848 318 920 L-20 920 Z" fill="url(#hl-sp-cyan)" opacity="0.65"/>' +
      '<path d="M-10 738 C52 752 96 796 158 810 C206 820 242 856 286 908" fill="none" stroke="#f0fcff" stroke-width="2.4" stroke-linecap="round" opacity="0.65"/>' +
      '<path d="M188 736 C206 728 220 742 214 758 C200 756 190 748 188 736 Z" fill="url(#hl-sp-blue)"/>' +
      '<circle cx="242" cy="776" r="4.5" fill="#6fdfff" opacity="0.75"/>' +
      '<circle cx="118" cy="692" r="3" fill="#f8c97a" opacity="0.8"/>' +
      '</g>' +
      '</svg>' +
      '<div class="hailin-atmo-motifs">' +
      '<div class="hailin-motif-rail"><span>✦</span><i></i><i></i><i></i><i></i><i></i><span>✦</span></div>' +
      '<div class="hailin-motif-diamonds">' + diamonds + '</div>' +
      '</div>' +
      '<div class="hailin-atmo-bubbles">' + bubbles + '</div>'
    return node
  }

  function syncAtmosphere() {
    if (!document.body) return
    var existing = document.getElementById(ATMO_ID)
    if (!active()) {
      if (existing) existing.remove()
      return
    }
    if (!existing) document.body.appendChild(buildAtmosphere())
  }

  /* ============ 登录页（/auth）双栏 2.5D 邮票展示台 ============ */
  function syncAuthStage() {
    var page = document.querySelector('[data-auth-page="true"]')
    var existingStage = document.getElementById(AUTH_STAGE_ID)
    var existingPass = document.getElementById(AUTH_PASS_ID)
    if (!active() || !page) {
      if (existingStage) existingStage.remove()
      if (existingPass) existingPass.remove()
      return
    }
    var card = page.querySelector('[data-dashboard-card="true"]')
    if (!card) return

    if (!existingStage) {
      var brand = getBrandName()
      var stage = el('section', 'hailin-auth-stage')
      stage.id = AUTH_STAGE_ID
      stage.setAttribute('aria-label', brand + ' 邮票展示卡')

      var frame = el('div', 'hailin-auth-stage__frame')
      var stageImg = el('img', 'hailin-auth-stage__img')
      stageImg.src = ASSET_BASE + 'stamp-card.webp' + ASSET_VER
      stageImg.alt = brand + ' 邮票插画'
      frame.appendChild(stageImg)

      var rail = el('div', 'hailin-auth-stage__rail')
      rail.setAttribute('aria-hidden', 'true')
      rail.appendChild(el('span', '', '✦'))
      for (var r = 0; r < 5; r++) rail.appendChild(el('i'))
      rail.appendChild(el('span', '', '✦'))
      frame.appendChild(rail)
      stage.appendChild(frame)

      var postmark = el('div', 'hailin-auth-stage__postmark')
      postmark.setAttribute('aria-hidden', 'true')
      postmark.appendChild(document.createTextNode('OWN'))
      postmark.appendChild(el('span', '', POSTMARK_CODE))
      postmark.appendChild(document.createTextNode(todayStamp()))
      stage.appendChild(postmark)

      var caption = el('div', 'hailin-auth-stage__caption')
      var capLeft = el('div')
      capLeft.appendChild(el('div', 'hailin-auth-stage__title', brand + ' · 虎鲸海盐观测站'))
      var tags = el('div', 'hailin-auth-stage__tags')
      tags.appendChild(el('span', '', 'ORCA'))
      tags.appendChild(el('span', 'hl-tag-blue', 'HYDROGEL'))
      tags.appendChild(el('span', 'hl-tag-amber', 'AMBER CLAW'))
      capLeft.appendChild(tags)
      caption.appendChild(capLeft)

      var diamonds = el('div', 'hailin-auth-stage__diamonds')
      diamonds.setAttribute('aria-hidden', 'true')
      for (var i = 0; i < 10; i++) diamonds.appendChild(el('b'))
      caption.appendChild(diamonds)
      stage.appendChild(caption)

      page.insertBefore(stage, card)
    }

    if (!existingPass) {
      var brandPass = getBrandName()
      var pass = el('div', 'hailin-auth-pass-head')
      pass.id = AUTH_PASS_ID
      var passImg = el('img')
      passImg.src = ASSET_BASE + 'avatar-wink.webp' + ASSET_VER
      passImg.alt = '角色贴纸'
      pass.appendChild(passImg)

      var meta = el('div', 'hailin-auth-pass-meta')
      meta.appendChild(el('span', 'hailin-auth-pass-kicker', '✦ ACCESS PASS · ' + BRAND_SUB))
      meta.appendChild(el('span', 'hailin-auth-pass-sub', brandPass + ' 专属 WebUI 观测台通行证'))
      pass.appendChild(meta)

      card.insertBefore(pass, card.firstChild)
    }
  }

  /* ============ 原画高清鉴赏灯箱 ============ */
  function openLightbox(artId, subViewIndex) {
    var art = getArtwork(artId)
    var old = document.getElementById(LIGHTBOX_ID)
    if (old) old.remove()

    var overlay = el('div')
    overlay.id = LIGHTBOX_ID
    overlay.setAttribute('role', 'dialog')
    overlay.setAttribute('aria-modal', 'true')
    overlay.setAttribute('aria-label', '画报鉴赏：' + art.title)

    var card = el('div', 'hailin-lightbox__card')
    var head = el('div', 'hailin-lightbox__head')
    var titleWrap = el('div')
    titleWrap.appendChild(el('div', 'hailin-tuner-pill', 'ARCHIVAL ART · ' + art.num))
    var h = el('div', '', art.title + ' — ' + art.subtitle)
    h.style.fontSize = '1.05rem'
    h.style.fontWeight = '800'
    h.style.marginTop = '4px'
    titleWrap.appendChild(h)

    var closeBtn = el('button', 'hailin-tuner-btn', '关闭 ✕')
    closeBtn.type = 'button'
    closeBtn.addEventListener('click', closeLightbox)
    head.appendChild(titleWrap)
    head.appendChild(closeBtn)

    var stage = el('div', 'hailin-lightbox__stage')
    var img = el('img')
    var initialSrc = art.views && art.views[subViewIndex || 0] ? art.views[subViewIndex || 0].src : art.src
    img.src = initialSrc
    img.alt = art.title
    stage.appendChild(img)

    var tabs = el('div', 'hailin-lightbox__tabs')
    ARTWORKS.forEach(function (item) {
      var b = el('button', 'hailin-tuner-btn', item.num + ' ' + item.title)
      b.type = 'button'
      b.setAttribute('aria-pressed', item.id === art.id ? 'true' : 'false')
      b.addEventListener('click', function () {
        writeStorage(ART_KEY, item.id)
        syncHomeAtelierSelection()
        openLightbox(item.id, 0)
      })
      tabs.appendChild(b)
    })

    if (art.views) {
      var divider = el('span', '', '|')
      divider.style.opacity = '0.35'
      divider.style.alignSelf = 'center'
      divider.style.padding = '0 4px'
      tabs.appendChild(divider)
      art.views.forEach(function (v, idx) {
        var vb = el('button', 'hailin-tuner-btn', v.label)
        vb.type = 'button'
        vb.setAttribute('aria-pressed', idx === (subViewIndex || 0) ? 'true' : 'false')
        vb.addEventListener('click', function () {
          openLightbox(art.id, idx)
        })
        tabs.appendChild(vb)
      })
    }

    card.appendChild(head)
    card.appendChild(stage)
    card.appendChild(tabs)
    overlay.appendChild(card)
    overlay.addEventListener('click', function (ev) {
      if (ev.target === overlay) closeLightbox()
    })
    document.body.appendChild(overlay)
  }

  function closeLightbox() {
    var box = document.getElementById(LIGHTBOX_ID)
    if (box) box.remove()
  }

  /* ============ 首页四卡手账画报 ============ */
  function syncHomeAtelierSelection() {
    var hero = document.getElementById(HOME_HERO_ID)
    if (!hero) return
    var artId = getSelectedArtId()
    var art = getArtwork(artId)
    var cards = hero.querySelectorAll('.hailin-art-card')
    Array.prototype.forEach.call(cards, function (c) {
      c.setAttribute('data-selected', c.getAttribute('data-art-id') === artId ? 'true' : 'false')
    })
    var standeeImg = hero.querySelector('.hailin-atelier-standee img')
    if (standeeImg && art.standee && standeeImg.getAttribute('src') !== art.standee) {
      standeeImg.setAttribute('src', art.standee)
    }
  }

  function syncHomeAtelier() {
    var home = document.querySelector('[data-observation-home="true"]')
    var existing = document.getElementById(HOME_HERO_ID)
    if (!active() || !home) {
      if (existing) existing.remove()
      return
    }
    if (existing && home.contains(existing)) {
      syncHomeAtelierSelection()
      return
    }
    if (existing) existing.remove()

    var hero = el('section', 'hailin-home-atelier')
    hero.id = HOME_HERO_ID
    hero.setAttribute('aria-label', '虎鲸海盐四卡手账画报')

    var left = el('div', 'hailin-atelier-left')
    left.appendChild(el('span', 'hailin-atelier-badge', '◇ ' + BRAND_SUB + ' ATELIER'))
    left.appendChild(el('h2', 'hailin-atelier-title', getAtelierTitle()))
    left.appendChild(el('p', 'hailin-atelier-desc', '点击任意收藏卡切换立绘或开启高清设定集灯箱。'))
    var footer = el('div', 'hailin-atelier-footer-row')
    footer.appendChild(el('span', 'hailin-atelier-stamp', 'POSTMARK ' + todayStamp()))
    var foldBtn = el('button', 'hailin-atelier-mini-btn', getHeroStage() === 'compact' ? '展开画报' : '收起窄条')
    foldBtn.type = 'button'
    foldBtn.addEventListener('click', function () {
      var next = getHeroStage() === 'compact' ? 'full' : 'compact'
      writeStorage(HERO_KEY, next)
      applyAttrs()
      foldBtn.textContent = next === 'compact' ? '展开画报' : '收起窄条'
      syncAllTuners()
    })
    footer.appendChild(foldBtn)
    left.appendChild(footer)

    var gallery = el('div', 'hailin-atelier-gallery')
    ARTWORKS.forEach(function (art) {
      var btn = el('button', 'hailin-art-card')
      btn.type = 'button'
      btn.setAttribute('data-art-id', art.id)
      btn.setAttribute('data-selected', art.id === getSelectedArtId() ? 'true' : 'false')
      btn.title = art.title + '：' + art.subtitle
      var thumb = el('div', 'hailin-art-card__thumb')
      var thumbImg = el('img')
      thumbImg.src = art.src
      thumbImg.alt = art.title
      thumb.appendChild(thumbImg)
      btn.appendChild(thumb)

      var label = el('div', 'hailin-art-card__label')
      label.appendChild(el('span', '', art.title))
      label.appendChild(el('span', 'hailin-art-card__num', art.num))
      btn.appendChild(label)
      btn.addEventListener('click', function () {
        if (getSelectedArtId() === art.id) {
          openLightbox(art.id, 0)
        } else {
          writeStorage(ART_KEY, art.id)
          syncHomeAtelierSelection()
        }
      })
      gallery.appendChild(btn)
    })

    var curArt = getArtwork(getSelectedArtId())
    var standee = el('div', 'hailin-atelier-standee')
    standee.title = '点击打开高清设定集灯箱'
    var standeeImg = el('img')
    standeeImg.src = curArt.standee || ASSET_BASE + 'character-front.webp' + ASSET_VER
    standeeImg.alt = '角色透明立绘'
    standee.appendChild(standeeImg)
    standee.addEventListener('click', function () {
      openLightbox(getSelectedArtId(), 0)
    })

    hero.appendChild(left)
    hero.appendChild(gallery)
    hero.appendChild(standee)

    var boardRow = home.querySelector('[data-observation-board-row="true"]')
    if (boardRow && boardRow.parentElement) {
      boardRow.parentElement.insertBefore(hero, boardRow)
    } else {
      home.insertBefore(hero, home.firstChild)
    }
  }

  /* ============ 侧栏表情切换微钮与工具栏快捷调音钮 ============ */
  function syncSidebarButtons() {
    var brand = document.querySelector('aside[data-observation-sidebar="true"] [data-observation-brand="true"]')
    var existingPose = document.getElementById(POSE_BTN_ID)
    if (!active() || !brand) {
      if (existingPose) existingPose.remove()
    } else if (!existingPose || !brand.contains(existingPose)) {
      if (existingPose) existingPose.remove()
      var poseBtn = el('button', 'hailin-pose-cycle-btn', '✦')
      poseBtn.type = 'button'
      poseBtn.id = POSE_BTN_ID
      poseBtn.title = '切换伴随表情：' + POSE_LABELS[getPose()]
      poseBtn.setAttribute('aria-label', '切换伴随表情')
      poseBtn.addEventListener('click', function (ev) {
        ev.preventDefault()
        ev.stopPropagation()
        var cur = POSES.indexOf(getPose())
        var next = POSES[(cur + 1) % POSES.length]
        writeStorage(POSE_KEY, next)
        applyAttrs()
        poseBtn.title = '切换伴随表情：' + POSE_LABELS[next]
        syncAllTuners()
      })
      var collapseBtn = brand.querySelector('[data-observation-icon-key="true"]')
      if (collapseBtn) brand.insertBefore(poseBtn, collapseBtn)
      else brand.appendChild(poseBtn)
    }

    var footer = document.querySelector('aside[data-observation-sidebar="true"] footer[data-observation-tools="true"]')
    var existingTunerBtn = document.getElementById(TOOLS_BTN_ID)
    if (!active() || !footer) {
      if (existingTunerBtn) existingTunerBtn.remove()
      var qt = document.getElementById(QUICK_TUNER_ID)
      if (qt) qt.remove()
      quickTunerOpen = false
    } else if (!existingTunerBtn || !footer.contains(existingTunerBtn)) {
      if (existingTunerBtn) existingTunerBtn.remove()
      var tBtn = el('button', 'hailin-tools-tuner-btn', '◇')
      tBtn.type = 'button'
      tBtn.id = TOOLS_BTN_ID
      tBtn.title = '打开 ' + getBrandName() + ' · 虎鲸海盐 调音台'
      tBtn.setAttribute('aria-label', '虎鲸海盐调音台')
      tBtn.addEventListener('click', function () {
        quickTunerOpen = !quickTunerOpen
        syncQuickTuner()
      })
      footer.insertBefore(tBtn, footer.firstChild)
    }
  }

  /* ============ 调音台组件（复用于外观页与侧栏浮层） ============ */
  function makeTunerGroup(label, options, getCurrent, onPick) {
    var grp = el('div', 'hailin-tuner-group')
    grp.appendChild(el('span', 'hailin-tuner-label', label))
    var opts = el('div', 'hailin-tuner-opts')
    options.forEach(function (opt) {
      var b = el('button', 'hailin-tuner-btn', opt.label)
      b.type = 'button'
      b.setAttribute('aria-pressed', getCurrent() === opt.value ? 'true' : 'false')
      b.addEventListener('click', function () {
        onPick(opt.value)
      })
      opts.appendChild(b)
    })
    grp.appendChild(opts)
    return grp
  }

  function buildTunerPanel(id, isFloating) {
    var panel = el('section', 'hailin-tuner-panel')
    panel.id = id
    panel.setAttribute('aria-label', getBrandName() + ' · 虎鲸海盐专属调音台')

    var head = el('div', 'hailin-tuner-head')
    var title = el('div', 'hailin-tuner-title')
    title.appendChild(el('span', '', getBrandName() + ' · 虎鲸海盐 调音台'))
    title.appendChild(el('span', 'hailin-tuner-pill', 'v' + String(BOOT.version || '1.0.1')))
    head.appendChild(title)

    var actions = el('div', 'hailin-tuner-opts')
    var artBtn = el('button', 'hailin-tuner-btn', '四卡灯箱')
    artBtn.type = 'button'
    artBtn.addEventListener('click', function () {
      openLightbox(getSelectedArtId(), 0)
    })
    actions.appendChild(artBtn)
    if (isFloating) {
      var closeBtn = el('button', 'hailin-tuner-btn', '✕')
      closeBtn.type = 'button'
      closeBtn.addEventListener('click', function () {
        quickTunerOpen = false
        syncQuickTuner()
      })
      actions.appendChild(closeBtn)
    }
    head.appendChild(actions)
    panel.appendChild(head)

    var grid = el('div', 'hailin-tuner-grid')
    grid.appendChild(
      makeTunerGroup(
        '导航形态',
        [
          { value: 'dock', label: '底部果冻坞' },
          { value: 'sidebar', label: '侧舱键帽' },
        ],
        getNavLayout,
        function (val) {
          writeStorage(NAV_KEY, val)
          var changedRows = val === 'dock' ? ensureDockSettingsRows() : false
          applyAttrs()
          syncAllTuners()
          if (changedRows) {
            location.reload()
          }
        }
      )
    )
    grid.appendChild(
      makeTunerGroup(
        '首页画报',
        [
          { value: 'full', label: '展开画报' },
          { value: 'compact', label: '邮票窄条' },
          { value: 'minimal', label: '隐藏' },
        ],
        getHeroStage,
        function (val) {
          writeStorage(HERO_KEY, val)
          applyAttrs()
          syncHomeAtelier()
          syncAllTuners()
        }
      )
    )
    grid.appendChild(
      makeTunerGroup(
        '伴随表情',
        [
          { value: 'joy', label: '跃浪露齿' },
          { value: 'wink', label: '胶液眨眼' },
          { value: 'smug', label: '坏笑 :3' },
        ],
        getPose,
        function (val) {
          writeStorage(POSE_KEY, val)
          applyAttrs()
          var pb = document.getElementById(POSE_BTN_ID)
          if (pb) pb.title = '切换伴随表情：' + POSE_LABELS[val]
          syncAllTuners()
        }
      )
    )
    grid.appendChild(
      makeTunerGroup(
        '果冻动效',
        [
          { value: 'full', label: '灵动果冻' },
          { value: 'calm', label: '静谧海盐' },
        ],
        getMotion,
        function (val) {
          writeStorage(MOTION_KEY, val)
          applyAttrs()
          syncAllTuners()
        }
      )
    )
    panel.appendChild(grid)
    return panel
  }

  function syncQuickTuner() {
    var old = document.getElementById(QUICK_TUNER_ID)
    if (!active() || !quickTunerOpen) {
      if (old) old.remove()
      return
    }
    if (old) old.remove()
    document.body.appendChild(buildTunerPanel(QUICK_TUNER_ID, true))
  }

  function syncAppearanceTuner() {
    var cards = document.querySelectorAll('[data-dashboard-option-card]')
    var old = document.getElementById(TUNER_ID)
    if (!active() || !cards.length) {
      if (old) old.remove()
      return
    }
    var grid = cards[0].parentElement
    if (!grid || !grid.parentElement) return
    if (!old || old.previousElementSibling !== grid) {
      if (old) old.remove()
      var panel = buildTunerPanel(TUNER_ID, false)
      grid.parentElement.insertBefore(panel, grid.nextSibling)
    }
  }

  function syncAllTuners() {
    var oldApp = document.getElementById(TUNER_ID)
    if (oldApp && oldApp.parentElement) {
      var parent = oldApp.parentElement
      var next = oldApp.nextSibling
      oldApp.remove()
      parent.insertBefore(buildTunerPanel(TUNER_ID, false), next)
    }
    if (quickTunerOpen) syncQuickTuner()
  }

  /* ============ 服务端 style 同步与第四张风格卡 ============ */
  function patchWebuiStyle(value) {
    return fetch('/api/host/settings/appearance', {
      method: 'PATCH',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-MaiBot-Host': '1' },
      body: JSON.stringify({ webui_style: value }),
    })
  }

  function syncServerStyleOnEnable() {
    if (styleInFlight || location.pathname.indexOf('/auth') === 0) return Promise.resolve(false)
    styleInFlight = true
    return fetch('/api/host/settings', { credentials: 'same-origin', cache: 'no-store' })
      .then(function (resp) {
        if (!resp.ok) throw new Error('settings ' + resp.status)
        return resp.json()
      })
      .then(function (data) {
        var raw = data && data.webui ? data.webui.webui_style : undefined
        var current = raw === undefined || raw === null || raw === '' ? NaN : Number(raw)
        if (isNaN(current)) return false
        if (readStorage(PREV_WEBUI_STYLE_KEY) === null) {
          writeStorage(PREV_WEBUI_STYLE_KEY, String(current))
        }
        if (current === TARGET_STYLE) return false
        return patchWebuiStyle(TARGET_STYLE).then(function () {
          return true
        })
      })
      .catch(function () {
        return false
      })
      .then(
        function (needsReload) {
          styleInFlight = false
          return needsReload
        },
        function () {
          styleInFlight = false
          return false
        }
      )
  }

  function restoreServerStyle() {
    var rawPrev = readStorage(PREV_WEBUI_STYLE_KEY)
    removeStorage(PREV_WEBUI_STYLE_KEY)
    if (rawPrev === null || rawPrev === '' || location.pathname.indexOf('/auth') === 0) {
      return Promise.resolve(false)
    }
    var prevStyle = Number(rawPrev)
    if (isNaN(prevStyle) || prevStyle === TARGET_STYLE) return Promise.resolve(false)
    return patchWebuiStyle(prevStyle).then(
      function () {
        return true
      },
      function () {
        return false
      }
    )
  }

  function dimOtherCards() {
    var cards = document.querySelectorAll('[data-dashboard-option-card]')
    Array.prototype.forEach.call(cards, function (card) {
      if (card.id === CARD_ID) return
      if (!savedCards.has(card)) {
        var indicator = card.querySelector('[data-option-part="indicator"]')
        var icon = card.querySelector('[data-option-part="icon"]')
        savedCards.set(card, {
          className: card.className,
          pressed: card.getAttribute('aria-pressed'),
          iconClass: icon ? icon.className : '',
          indicatorSelected: indicator ? indicator.getAttribute('data-selected') : null,
          indicatorHtml: indicator ? indicator.innerHTML : '',
        })
      }
      card.setAttribute('aria-pressed', 'false')
      card.className = CARD_IDLE_CLASS
      var iconNow = card.querySelector('[data-option-part="icon"]')
      if (iconNow) iconNow.className = ICON_IDLE_CLASS
      var indicatorNow = card.querySelector('[data-option-part="indicator"]')
      if (indicatorNow) {
        indicatorNow.setAttribute('data-selected', 'false')
        indicatorNow.innerHTML = ''
      }
    })
  }

  function restoreOtherCards() {
    savedCards.forEach(function (saved, card) {
      card.className = saved.className
      if (saved.pressed === null) card.removeAttribute('aria-pressed')
      else card.setAttribute('aria-pressed', saved.pressed)
      var icon = card.querySelector('[data-option-part="icon"]')
      if (icon) icon.className = saved.iconClass
      var indicator = card.querySelector('[data-option-part="indicator"]')
      if (indicator) {
        if (saved.indicatorSelected === null) indicator.removeAttribute('data-selected')
        else indicator.setAttribute('data-selected', saved.indicatorSelected)
        indicator.innerHTML = saved.indicatorHtml
      }
    })
    savedCards.clear()
  }

  function syncCard() {
    var card = document.getElementById(CARD_ID)
    if (!card) return
    var isOn = active()
    card.setAttribute('aria-pressed', isOn ? 'true' : 'false')
    card.className = isOn ? CARD_ACTIVE_CLASS : CARD_IDLE_CLASS
    var icon = card.querySelector('[data-option-part="icon"]')
    if (icon) icon.className = isOn ? ICON_ACTIVE_CLASS + ' hailin-card-icon' : ICON_IDLE_CLASS + ' hailin-card-icon'
    var indicator = card.querySelector('[data-option-part="indicator"]')
    if (indicator) {
      indicator.setAttribute('data-selected', isOn ? 'true' : 'false')
      indicator.innerHTML = isOn ? CHECK_SVG : ''
    }
    if (isOn) dimOtherCards()
  }

  function setActive(value) {
    writeStorage(ACTIVE_KEY, value ? '1' : '0')
    if (value) {
      writeStorage('maibot-theme-dashboard-style', 'modern')
    } else {
      restoreOtherCards()
    }
    applyAttrs()
    syncAtmosphere()
    syncAuthStage()
    syncHomeAtelier()
    syncSidebarButtons()
    syncCard()
    syncAppearanceTuner()
    syncQuickTuner()
  }

  function enableAndReload() {
    rememberPreferences()
    applyHailinPreferences()
    setActive(true)
    var reloadFn = function () {
      location.reload()
    }
    syncServerStyleOnEnable().then(reloadFn, reloadFn)
  }

  function disableAndRestore(reload, options) {
    var opts = options || {}
    var restoreServer = opts.restoreServer !== false
    var restoreDashboardStyle = opts.restoreDashboardStyle !== false
    setActive(false)
    restorePreferences(restoreDashboardStyle)
    var done = function () {
      if (reload !== false) location.reload()
    }
    if (restoreServer) {
      restoreServerStyle().then(done, done)
    } else {
      removeStorage(PREV_WEBUI_STYLE_KEY)
      done()
    }
  }

  function buildCard() {
    var card = el('button')
    card.type = 'button'
    card.id = CARD_ID
    card.setAttribute('data-dashboard-option-card', 'true')
    card.className = CARD_IDLE_CLASS

    var icon = el('span')
    icon.setAttribute('data-option-part', 'icon')
    icon.className = ICON_IDLE_CLASS + ' hailin-card-icon'
    icon.innerHTML = ICON_SVG

    var text = el('span', 'min-w-0 flex-1 space-y-1')
    text.appendChild(el('span', 'block font-semibold', getBrandName() + ' · 虎鲸海盐'))
    text.appendChild(
      el('span', 'text-muted-foreground block text-sm', '黑白撞色 × 海盐果冻坞 × 2.5D 邮票舞台（支持自定义立绘）')
    )

    var indicator = el('span')
    indicator.setAttribute('data-option-part', 'indicator')
    indicator.setAttribute('aria-hidden', 'true')

    card.appendChild(icon)
    card.appendChild(text)
    card.appendChild(indicator)

    card.addEventListener('click', function () {
      if (active()) disableAndRestore()
      else enableAndReload()
    })
    return card
  }

  function ensureCard() {
    var cards = document.querySelectorAll('[data-dashboard-option-card]')
    if (!cards.length) return
    var container = cards[0].parentElement
    if (!container) return
    if (!document.getElementById(CARD_ID)) container.appendChild(buildCard())
    syncCard()
    syncAppearanceTuner()
  }

  function watchNativeCardClicks() {
    document.addEventListener(
      'click',
      function (event) {
        var target = event.target
        if (!target || !target.closest) return
        var card = target.closest('[data-dashboard-option-card]')
        if (!card || card.id === CARD_ID) return
        if (!active()) return
        disableAndRestore(false, { restoreServer: false, restoreDashboardStyle: false })
        setTimeout(function () {
          location.reload()
        }, 150)
      },
      true
    )
  }

  function watchKeyboard() {
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape') {
        if (document.getElementById(LIGHTBOX_ID)) {
          closeLightbox()
        } else if (quickTunerOpen) {
          quickTunerOpen = false
          syncQuickTuner()
        }
      }
    })
  }

  var scheduled = false
  function schedule() {
    if (scheduled) return
    scheduled = true
    setTimeout(function () {
      scheduled = false
      if (document.hidden) return
      applyAttrs()
      syncColorOverrides(false)
      syncAtmosphere()
      syncAuthStage()
      syncHomeAtelier()
      syncSidebarButtons()
      ensureCard()
    }, 120)
  }

  function start() {
    applyAttrs()
    syncColorOverrides(true)
    watchNativeCardClicks()
    watchKeyboard()
    syncAtmosphere()
    syncAuthStage()
    syncHomeAtelier()
    syncSidebarButtons()
    ensureCard()

    // 监听 html class（明/暗切换）同步色板覆写，避免色板预览陈旧
    new MutationObserver(function () {
      if (active()) {
        syncColorOverrides(false)
      }
    }).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] })

    new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true })
    window.addEventListener('hashchange', schedule)
    window.addEventListener('popstate', schedule)
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start)
  } else {
    start()
  }

  window.__hailinTheme = {
    get active() {
      return active()
    },
    version: String(BOOT.version || '1.0.1'),
    enable: enableAndReload,
    disable: function () {
      disableAndRestore(true)
    },
    openLightbox: openLightbox,
    setBrandName: function (name) {
      if (name && String(name).trim()) writeStorage(BRAND_KEY, String(name).trim())
      else removeStorage(BRAND_KEY)
      applyBrandVars()
      var oldHero = document.getElementById(HOME_HERO_ID)
      if (oldHero) oldHero.remove()
      syncHomeAtelier()
      var oldAuth = document.getElementById(AUTH_STAGE_ID)
      if (oldAuth) oldAuth.remove()
      var oldPass = document.getElementById(AUTH_PASS_ID)
      if (oldPass) oldPass.remove()
      syncAuthStage()
      syncAllTuners()
    },
    setNavLayout: function (v) {
      writeStorage(NAV_KEY, v === 'sidebar' ? 'sidebar' : 'dock')
      applyAttrs()
      syncAllTuners()
    },
    setHeroStage: function (v) {
      writeStorage(HERO_KEY, v)
      applyAttrs()
      syncHomeAtelier()
      syncAllTuners()
    },
    setPose: function (v) {
      if (POSES.indexOf(v) >= 0) {
        writeStorage(POSE_KEY, v)
        applyAttrs()
        syncAllTuners()
      }
    },
  }
})()
