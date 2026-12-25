from typing import Literal

from maibot_sdk import Field, PluginConfigBase

SUPPORTED_CONFIG_VERSION = "1.0.1"


class PluginSectionConfig(PluginConfigBase):
    __ui_label__ = "插件"
    __ui_icon__ = "package"
    __ui_order__ = 0

    enabled: bool = Field(
        default=True,
        description="是否向宿主 dashboard/dist 注入 OwnHaiLing 虎鲸海盐主题资源；关闭并保存后会自动移除 index.html 注入标签并删除 own-hailing-theme/ 目录",
        json_schema_extra={
            "label": "启用主题",
            "hint": "关闭并保存后会自动移除 dashboard/dist/index.html 中的注入标签并删除 own-hailing-theme/ 资源目录，刷新页面恢复官方外观",
            "i18n": {
                "zh-CN": {
                    "label": "启用主题",
                    "hint": "关闭后移除注入标签与 own-hailing-theme/ 资源目录，刷新页面恢复官方外观",
                },
                "en-US": {
                    "label": "Enable theme",
                    "hint": "Removes injected tags from dashboard/dist/index.html and deletes own-hailing-theme/; reload WebUI to restore the official look",
                },
            },
        },
    )
    config_version: str = Field(
        default=SUPPORTED_CONFIG_VERSION,
        description="配置版本",
        json_schema_extra={"hidden": True, "disabled": True},
    )


class PersonaSectionConfig(PluginConfigBase):
    __ui_label__ = "角色与品牌定制"
    __ui_icon__ = "palette"
    __ui_order__ = 1

    brand_name: str = Field(
        default="海盐虎鲸",
        description="侧栏拍立得铭牌主名称、外观风格卡前缀与画报默认前缀（可改为自家 Bot 昵称）",
        json_schema_extra={
            "label": "角色/品牌名称",
            "hint": "显示在左侧通讯舱顶部与外观页风格卡中，例如：海盐虎鲸 / 自家 OC 昵称",
            "i18n": {
                "zh-CN": {
                    "label": "角色/品牌名称",
                    "hint": "显示在左侧通讯舱顶部与外观页风格卡中",
                },
                "en-US": {
                    "label": "Brand / character name",
                    "hint": "Shown on the sidebar badge and style card",
                },
            },
        },
    )
    brand_subtitle: str = Field(
        default="ORCA · HYDROGEL",
        description="侧栏副标题与登录通行证眉标",
        json_schema_extra={
            "label": "英文副标题",
            "hint": "建议简短大写英文，例如：ORCA · HYDROGEL",
            "i18n": {
                "zh-CN": {
                    "label": "英文副标题",
                    "hint": "建议简短大写英文，例如：ORCA · HYDROGEL",
                },
                "en-US": {
                    "label": "Subtitle badge",
                    "hint": "Short uppercase label under the brand name",
                },
            },
        },
    )
    postmark_code: str = Field(
        default="ORCA-01",
        description="登录页 2.5D 邮票天蓝锯齿邮戳中的代号",
        json_schema_extra={
            "label": "邮戳代号",
            "hint": "显示在登录页圆形邮戳中央，例如：ORCA-01",
            "i18n": {
                "zh-CN": {
                    "label": "邮戳代号",
                    "hint": "显示在登录页圆形邮戳中央",
                },
                "en-US": {
                    "label": "Postmark code",
                    "hint": "Short stamp code rendered on the login stage",
                },
            },
        },
    )
    atelier_title: str = Field(
        default="",
        description="首页四卡手账画报主标题；留空自动使用「<角色名称> · 虎鲸海盐观测志」",
        json_schema_extra={
            "label": "首页画报标题",
            "hint": "留空则自动拼接为「角色名称 · 虎鲸海盐观测志」",
            "i18n": {
                "zh-CN": {
                    "label": "首页画报标题",
                    "hint": "留空自动拼接「角色名称 · 虎鲸海盐观测志」",
                },
                "en-US": {
                    "label": "Home atelier title",
                    "hint": "Leave empty for automatic title",
                },
            },
        },
    )
    card_titles: str = Field(
        default="邮票跃浪,正背设定,果冻眨眼,冰蓝印记",
        description="首页四张收藏卡标题（用英文逗号或中文逗号分隔，按 01~04 顺序对应）",
        json_schema_extra={
            "label": "四卡标题",
            "hint": "以逗号分隔 4 个短标题，对应首页画报 01~04 卡片",
            "i18n": {
                "zh-CN": {
                    "label": "四卡标题",
                    "hint": "以逗号分隔 4 个短标题，对应首页画报 01~04 卡片",
                },
                "en-US": {
                    "label": "Gallery card titles",
                    "hint": "Comma-separated titles for the 4 home showcase cards",
                },
            },
        },
    )
    custom_assets_dir: str = Field(
        default="",
        description="可选：外部自定义立绘目录绝对路径；留空默认读取插件目录内的 custom_assets/",
        json_schema_extra={
            "label": "自定义立绘目录",
            "hint": "留空默认读取插件目录下的 custom_assets/（放入 PNG/JPG/WebP 自动覆盖）",
            "i18n": {
                "zh-CN": {
                    "label": "自定义立绘目录",
                    "hint": "留空则自动扫描插件内 custom_assets/ 文件夹",
                },
                "en-US": {
                    "label": "Custom assets directory",
                    "hint": "Leave empty to use ./custom_assets/",
                },
            },
        },
    )


class AppearanceSectionConfig(PluginConfigBase):
    __ui_label__ = "虎鲸海盐外观"
    __ui_icon__ = "sparkles"
    __ui_order__ = 2

    auto_activate: bool = Field(
        default=False,
        description="默认关闭，需用户在「设置 → 外观」主动点击「虎鲸海盐」风格卡启用；开启后仅影响尚未做出选择的浏览器，手动切换始终优先",
        json_schema_extra={
            "label": "首次默认启用",
            "hint": "默认关闭（推荐），需在「设置 → 外观」点击风格卡启用；开启后仅影响未做选择的浏览器，手动切换始终优先",
            "i18n": {
                "zh-CN": {
                    "label": "首次默认启用",
                    "hint": "默认关闭，请在「设置 → 外观」主动点击风格卡启用；开启后仅影响未做选择的浏览器",
                },
                "en-US": {
                    "label": "Auto-enable on first visit",
                    "hint": "Off by default; select the card in Settings → Appearance to enable. When enabled, only affects browsers with no prior choice",
                },
            },
        },
    )
    nav_layout: Literal["dock", "sidebar"] = Field(
        default="dock",
        description="默认导航布局：底部海盐果冻灵动坞或虎鲸侧舱键帽",
        json_schema_extra={
            "label": "默认导航形态",
            "hint": "可在外观页「调音台」或侧栏快捷按钮中免刷新切换",
            "i18n": {
                "zh-CN": {
                    "label": "默认导航形态",
                    "hint": "可在外观页「调音台」或侧栏快捷按钮中实时切换",
                    "choice:dock": "底部海盐果冻坞",
                    "choice:sidebar": "虎鲸侧舱键帽",
                },
                "en-US": {
                    "label": "Default navigation",
                    "hint": "Toggleable live in the Atelier Tuner",
                    "choice:dock": "Floating Hydrogel Dock",
                    "choice:sidebar": "Sidebar Keys",
                },
            },
        },
    )
    hero_stage: Literal["full", "compact", "minimal"] = Field(
        default="full",
        description="首页四卡手账画报的默认展开形态",
        json_schema_extra={
            "label": "首页画报形态",
            "hint": "可在首页画报右上角随时折叠或隐藏",
            "i18n": {
                "zh-CN": {
                    "label": "首页画报形态",
                    "hint": "可在首页画报右上角随时折叠或隐藏",
                    "choice:full": "展开四卡画报",
                    "choice:compact": "极简邮票窄条",
                    "choice:minimal": "隐藏画报",
                },
                "en-US": {
                    "label": "Home hero stage",
                    "hint": "Toggleable directly on the Home hero card",
                    "choice:full": "Full Gallery",
                    "choice:compact": "Compact Strip",
                    "choice:minimal": "Hidden",
                },
            },
        },
    )
    motion: Literal["full", "calm"] = Field(
        default="full",
        description="背景焦散光斑、果冻气泡与导航弹性动效",
        json_schema_extra={
            "label": "果冻动效",
            "hint": "灵动模式开启柔和焦散与果冻气泡，静谧模式保持静止",
            "i18n": {
                "zh-CN": {
                    "label": "果冻动效",
                    "hint": "灵动模式开启柔和焦散与果冻气泡，静谧模式保持静止",
                    "choice:full": "灵动果冻",
                    "choice:calm": "静谧海盐",
                },
                "en-US": {
                    "label": "Motion",
                    "hint": "Full enables gentle caustics and floating hydrogel bubbles",
                    "choice:full": "Full",
                    "choice:calm": "Calm",
                },
            },
        },
    )


class OwnHaiLingThemeConfig(PluginConfigBase):
    plugin: PluginSectionConfig = Field(default_factory=PluginSectionConfig)
    persona: PersonaSectionConfig = Field(default_factory=PersonaSectionConfig)
    appearance: AppearanceSectionConfig = Field(default_factory=AppearanceSectionConfig)
