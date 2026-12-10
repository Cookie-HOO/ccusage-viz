import pytest

from ccusage_viz.i18n import detect_language
from ccusage_viz.locales import EN_MESSAGES, ZH_MESSAGES


def test_catalogs_have_the_same_keys_and_placeholders() -> None:
    assert EN_MESSAGES.keys() == ZH_MESSAGES.keys()
    assert EN_MESSAGES["label.monitor_sampling"] == "sampling"
    assert ZH_MESSAGES["label.monitor_sampling"] == "采样中"
    assert (
        EN_MESSAGES["status.empty_pane_hint"]
        == "Double-click to select, then press r to choose a type"
    )
    assert ZH_MESSAGES["status.empty_pane_hint"] == "双击选中，然后按 r 选择类型"
    assert ZH_MESSAGES["label.pane_empty"] == "空白 (Empty)"
    assert ZH_MESSAGES["label.pane_custom"] == "自定义 (Custom)"
    assert EN_MESSAGES["help.columns"] == "Number of Panes per ordinary row"
    assert ZH_MESSAGES["help.columns"] == "普通区域每行的 Pane 数量"
    assert "spotlight-wide2" not in EN_MESSAGES["help.dashboard_preset"]
    assert "spotlight-wide2" not in ZH_MESSAGES["help.dashboard_preset"]
    assert "wide-clock" in EN_MESSAGES["help.dashboard_preset"]
    assert "wide-clock" in ZH_MESSAGES["help.dashboard_preset"]
    assert "single" in EN_MESSAGES["help.dashboard_preset"]
    assert "single" in ZH_MESSAGES["help.dashboard_preset"]
    assert "spotlight-" + "tall" not in EN_MESSAGES["help.dashboard_preset"]
    assert "spotlight-" + "tall" not in ZH_MESSAGES["help.dashboard_preset"]
    assert "spotlight-monitor" not in EN_MESSAGES["help.dashboard_preset"]
    assert "spotlight-monitor" not in ZH_MESSAGES["help.dashboard_preset"]
    assert EN_MESSAGES["help.spotlight"] == "Number of leading full-width Panes"
    assert ZH_MESSAGES["help.spotlight"] == "顶部全宽聚焦 Pane 数量"
    assert "Advanced" not in EN_MESSAGES["status.tui_global_quick_controls"]
    assert "高级" not in ZH_MESSAGES["status.tui_global_quick_controls"]
    assert "status.tui_global_advanced_controls" not in EN_MESSAGES
    assert "H header" in EN_MESSAGES["status.tui_global_quick_controls"]
    assert "p/P summary period" in EN_MESSAGES["status.tui_global_quick_controls"]
    assert "H 页眉" in ZH_MESSAGES["status.tui_global_quick_controls"]
    assert "p/P 摘要周期" in ZH_MESSAGES["status.tui_global_quick_controls"]
    assert (
        EN_MESSAGES["status.tui_global_operations"]
        == "Global operations: c show or hide controls · u undo · U redo · h open help"
    )
    assert (
        ZH_MESSAGES["status.tui_global_operations"]
        == "全局操作：c 显示或隐藏控制栏 · u 撤销 · U 重做 · h 打开帮助"
    )
    assert (
        EN_MESSAGES["status.tui_preset_operations"]
        == "Ctrl-S save as new preset · P manage presets"
    )
    assert ZH_MESSAGES["status.tui_preset_operations"] == "Ctrl-S 保存为新预设 · P 管理预设"
    assert " d adjust dashboard " in EN_MESSAGES["status.tui_chart_controls"]
    assert "c {action}" not in EN_MESSAGES["status.tui_chart_controls"]
    assert " d 调整仪表盘 " in ZH_MESSAGES["status.tui_chart_controls"]
    assert "c {action}" not in ZH_MESSAGES["status.tui_chart_controls"]
    assert EN_MESSAGES["status.tui_pane_management_divider"] == "━━ Dashboard Pane Management ━━"
    assert ZH_MESSAGES["status.tui_pane_management_divider"] == "━━ Dashboard 子图管理 ━━"
    assert EN_MESSAGES["label.adjust_replace"] == "replace"
    assert ZH_MESSAGES["label.adjust_replace"] == "替换"
    assert EN_MESSAGES["label.adjust_select_pane"] == "select pane"
    assert ZH_MESSAGES["label.adjust_select_pane"] == "选择子图"
    assert EN_MESSAGES["label.adjust_custom_logs"] == "logs"
    assert ZH_MESSAGES["label.adjust_custom_logs"] == "日志"
    assert EN_MESSAGES["label.adjust_chart"] == "adjust chart"
    assert ZH_MESSAGES["label.adjust_chart"] == "调整图表"
    assert EN_MESSAGES["label.adjust_partition"] == "partition"
    assert ZH_MESSAGES["label.adjust_partition"] == "分区"
    assert (
        EN_MESSAGES["status.custom_partition_restricted"]
        == "This chart is limited to its declared partition."
    )
    assert ZH_MESSAGES["status.custom_partition_restricted"] == "该图表仅支持能力声明中的分区。"
    assert "status.tui_help_modes" not in EN_MESSAGES
    assert "status.tui_help_current" not in EN_MESSAGES
    for mode in ("browse", "pane", "global"):
        assert f"status.tui_help_{mode}_enter" in EN_MESSAGES
        assert f"status.tui_help_{mode}_exit" in EN_MESSAGES
        assert "—" not in EN_MESSAGES[f"status.tui_help_{mode}_label"]
        assert "—" not in ZH_MESSAGES[f"status.tui_help_{mode}_label"]
    for key in (
        "status.tui_help_mode",
        "status.tui_help_mode_pages",
        "status.tui_help_pane_settings",
        "status.tui_help_pane_content",
        "status.tui_help_pane_structure",
        "status.tui_help_dashboard_settings",
        "status.tui_help_parameter_quick",
        "status.tui_help_parameter_advanced",
        "status.tui_help_intervals_dashboard",
        "status.tui_help_interval_historical",
        "status.tui_help_interval_monitor_dashboard",
        "status.tui_help_interval_header",
        "status.tui_help_schedule_coalesce",
        "status.tui_help_idle_close",
        "status.tui_help_section_policy",
        "status.tui_help_summary_scope",
        "status.tui_help_summary_scope_fixed",
        "status.tui_help_summary_scope_filters",
        "status.tui_help_summary_comparisons",
        "status.tui_help_summary_comparisons_day",
        "status.tui_help_summary_comparisons_month_quarter",
        "status.tui_help_summary_comparisons_year",
        "status.tui_help_browse_hint",
        "status.tui_help_animation_hint",
        "status.tui_help_interval_monitor",
        "status.tui_help_animation_schedule",
        "status.tui_help_chooser_selected",
        "status.tui_help_common",
        "status.tui_help_content_insert",
        "status.tui_help_structure_move",
        "status.tui_help_layout_chooser",
        "status.tui_help_layout_draft",
        "status.tui_help_tip",
        "status.tui_help_text_navigation",
        "status.tui_help_editor_title",
        "status.tui_help_editor_close",
        "status.tui_help_editor_source",
        "status.tui_help_editor_source_text",
        "status.tui_help_editor_source_command",
        "status.tui_help_editor_source_switch",
        "status.tui_help_editor_navigation",
        "status.tui_help_editor_navigation_detail",
        "status.tui_help_editor_draft",
        "status.tui_help_editor_draft_detail",
        "status.tui_help_editor_complete",
        "status.tui_help_editor_complete_detail",
        "status.tui_help_editor_dashboard",
        "status.tui_help_editor_dashboard_height",
    ):
        assert key in EN_MESSAGES
        assert key in ZH_MESSAGES
    assert EN_MESSAGES["status.tui_help_pane_settings"] == "Pane parameter adjustment"
    assert ZH_MESSAGES["status.tui_help_pane_settings"] == "Pane 参数调整"
    assert EN_MESSAGES["status.tui_help_pane_structure"] == "Structure adjustment"
    assert ZH_MESSAGES["status.tui_help_pane_structure"] == "结构调整"
    assert EN_MESSAGES["status.tui_help_close"].startswith("Enter/Esc/h close")
    assert ZH_MESSAGES["status.tui_help_close"].startswith("Enter/Esc/h 关闭")
    for key in (
        "status.animation_help_close",
        "status.overlay_editor_help_close",
        "status.tui_help_editor_close",
        "status.tui_help_close",
    ):
        assert "10 min" in EN_MESSAGES[key]
        assert "10 分钟" in ZH_MESSAGES[key]
    assert "10 min" in EN_MESSAGES["status.tui_help_idle_close"]
    assert "10 分钟" in ZH_MESSAGES["status.tui_help_idle_close"]
    for key in (
        "status.overlay_editor_controls_navigation",
        "status.overlay_editor_controls_draft",
        "status.overlay_editor_controls_complete",
        "status.overlay_editor_controls_dashboard_overall",
    ):
        assert key in EN_MESSAGES
        assert key in ZH_MESSAGES
    assert "Ctrl-A home" in EN_MESSAGES["status.overlay_editor_controls_navigation"]
    assert "Ctrl-B previous word" in EN_MESSAGES["status.overlay_editor_controls_navigation"]
    assert "Ctrl-W next word" in EN_MESSAGES["status.overlay_editor_controls_navigation"]
    assert "Ctrl-A 行首" in ZH_MESSAGES["status.overlay_editor_controls_navigation"]
    assert "Ctrl-B 上个词" in ZH_MESSAGES["status.overlay_editor_controls_navigation"]
    assert "Ctrl-W 下个词" in ZH_MESSAGES["status.overlay_editor_controls_navigation"]
    assert "Tab switch source" in EN_MESSAGES["status.overlay_editor_controls_draft"]
    assert "? help" in EN_MESSAGES["status.overlay_editor_controls_draft"]
    assert "DEL delete" not in EN_MESSAGES["status.overlay_editor_controls_draft"]
    assert "Ctrl-U clear" in EN_MESSAGES["status.overlay_editor_controls_draft"]
    assert "Tab 切换来源" in ZH_MESSAGES["status.overlay_editor_controls_draft"]
    assert "? 帮助" in ZH_MESSAGES["status.overlay_editor_controls_draft"]
    assert "DEL 删除" not in ZH_MESSAGES["status.overlay_editor_controls_draft"]
    assert "Ctrl-U 清空" in ZH_MESSAGES["status.overlay_editor_controls_draft"]
    assert "OVERALL" in EN_MESSAGES["status.overlay_editor_controls_dashboard_overall"]
    assert "pane width" not in EN_MESSAGES["status.overlay_editor_controls_dashboard_overall"]
    assert "Ctrl-J / Ctrl-K" in EN_MESSAGES["status.overlay_editor_controls_dashboard_overall"]
    assert "整体" in ZH_MESSAGES["status.overlay_editor_controls_dashboard_overall"]
    assert "子图宽度" not in ZH_MESSAGES["status.overlay_editor_controls_dashboard_overall"]
    assert "Ctrl-J / Ctrl-K" in ZH_MESSAGES["status.overlay_editor_controls_dashboard_overall"]
    assert "status.tui_help_editor_detail" not in EN_MESSAGES
    assert EN_MESSAGES["status.tui_help_editor_source_text"] == (
        "TEXT MODE: edit literal content displayed directly"
    )
    assert "COMMAND MODE" in EN_MESSAGES["status.tui_help_editor_source_command"]
    assert (
        "shell command whose stdout is displayed"
        in EN_MESSAGES["status.tui_help_editor_source_command"]
    )
    assert ZH_MESSAGES["status.tui_help_editor_source_text"] == "文本模式：编辑直接显示的字面内容"
    assert "命令模式" in ZH_MESSAGES["status.tui_help_editor_source_command"]
    assert "输出 stdout 的 Shell 命令" in ZH_MESSAGES["status.tui_help_editor_source_command"]
    assert "Ctrl-B/Ctrl-W word" in EN_MESSAGES["status.tui_help_editor_navigation_detail"]
    assert "? help" in EN_MESSAGES["status.tui_help_editor_draft_detail"]
    assert "Enter apply active source" in EN_MESSAGES["status.tui_help_editor_complete_detail"]
    assert "Ctrl-B/Ctrl-W 词语" in ZH_MESSAGES["status.tui_help_editor_navigation_detail"]
    assert "? 帮助" in ZH_MESSAGES["status.tui_help_editor_draft_detail"]
    assert "Enter 应用当前来源" in ZH_MESSAGES["status.tui_help_editor_complete_detail"]
    assert "Ctrl-J/Ctrl-K" in EN_MESSAGES["status.tui_help_editor_dashboard_height"]
    assert "子图高度" in ZH_MESSAGES["status.tui_help_editor_dashboard_height"]
    assert EN_MESSAGES["status.overlay_editor_cleared"] == "Draft cleared"
    assert ZH_MESSAGES["status.overlay_editor_cleared"] == "草稿已清空"
    assert "Dashboard undo/redo history" in EN_MESSAGES["status.tui_help_tip"]
    assert "仪表盘撤销/重做历史" in ZH_MESSAGES["status.tui_help_tip"]
    assert "10 min" not in EN_MESSAGES["status.tui_help_tip"]
    assert "10 分钟" not in ZH_MESSAGES["status.tui_help_tip"]
    assert "60s" in EN_MESSAGES["status.tui_help_interval_historical"]
    assert "15s" in EN_MESSAGES["status.tui_help_interval_monitor_dashboard"]
    assert "60s" in EN_MESSAGES["status.tui_help_interval_header"]
    assert "默认 60 秒" in ZH_MESSAGES["status.tui_help_interval_historical"]
    assert "默认 15 秒" in ZH_MESSAGES["status.tui_help_interval_monitor_dashboard"]
    assert "默认 60 秒" in ZH_MESSAGES["status.tui_help_interval_header"]
    assert "30 seconds" not in EN_MESSAGES["status.tui_help_intervals_dashboard"]
    assert "30 秒" not in ZH_MESSAGES["status.tui_help_intervals_dashboard"]
    assert all("30 seconds" not in EN_MESSAGES[key] for key in EN_MESSAGES if "editor" in key)
    assert all("30 秒" not in ZH_MESSAGES[key] for key in ZH_MESSAGES if "editor" in key)
    assert "30 seconds" in EN_MESSAGES["status.tui_help_browse_hint"]
    assert "30 秒" in ZH_MESSAGES["status.tui_help_browse_hint"]
    assert "coalesce" not in EN_MESSAGES["status.tui_help_browse_hint"]
    assert "合并" not in ZH_MESSAGES["status.tui_help_browse_hint"]
    assert "coalesce" in EN_MESSAGES["status.tui_help_schedule_coalesce"]
    assert "合并" in ZH_MESSAGES["status.tui_help_schedule_coalesce"]
    assert "Dashboard Pane adjustment" in EN_MESSAGES["status.tui_help_mode_pages_detail"]
    assert "trailing periods" not in EN_MESSAGES["status.tui_help_mode_pages_detail"]
    assert "Dashboard 子图调整" in ZH_MESSAGES["status.tui_help_mode_pages_detail"]
    assert "尾随周期" not in ZH_MESSAGES["status.tui_help_mode_pages_detail"]
    assert "p/P wrap forward/backward" in EN_MESSAGES["status.tui_help_parameter_period"]
    assert "Ranking also offers 1d and all" in EN_MESSAGES["status.tui_help_parameter_period"]
    assert (
        "P cycles project label detail"
        not in EN_MESSAGES["status.tui_help_parameter_project_label_context"]
    )
    assert "1d" in ZH_MESSAGES["status.tui_help_parameter_period"]
    assert "all" in ZH_MESSAGES["status.tui_help_parameter_period"]
    assert "当前粒度预设" not in ZH_MESSAGES["status.tui_help_parameter_period"]
    assert (
        "P 切换项目名称细节" not in ZH_MESSAGES["status.tui_help_parameter_project_label_context"]
    )
    assert EN_MESSAGES["status.tui_help_section_policy"] == "STRATEGY"
    assert ZH_MESSAGES["status.tui_help_section_policy"] == "策略"
    assert EN_MESSAGES["status.tui_help_summary_scope"] == "SUMMARY SCOPE [COMPUTATION LOGIC]"
    assert ZH_MESSAGES["status.tui_help_summary_scope"] == "摘要统计 [计算逻辑]"
    assert EN_MESSAGES["status.tui_help_summary_comparisons"] == (
        "COMPARISON WINDOWS [COMPUTATION LOGIC]"
    )
    assert ZH_MESSAGES["status.tui_help_summary_comparisons"] == "对比区间 [计算逻辑]"
    assert "selected-range total only" in EN_MESSAGES["status.tui_help_summary_scope_fixed"]
    assert "grouping, Top N, and Other" in EN_MESSAGES["status.tui_help_summary_scope_filters"]
    assert "same weekday 7 days earlier" in EN_MESSAGES["status.tui_help_summary_comparisons_day"]
    assert "equal elapsed days" in EN_MESSAGES["status.tui_help_summary_comparisons_month_quarter"]
    assert (
        EN_MESSAGES["status.tui_help_summary_comparisons_year"]
        == "Year: prior-year elapsed days only"
    )
    assert "仅显示所选范围总量" in ZH_MESSAGES["status.tui_help_summary_scope_fixed"]
    assert (
        "分组、Top N 和其他仅影响展示序列" in ZH_MESSAGES["status.tui_help_summary_scope_filters"]
    )
    assert "7 天前同一星期几" in ZH_MESSAGES["status.tui_help_summary_comparisons_day"]
    assert "等长已过天数" in ZH_MESSAGES["status.tui_help_summary_comparisons_month_quarter"]
    assert ZH_MESSAGES["status.tui_help_summary_comparisons_year"] == "年：仅对比去年已过天数"
    assert "Tip" not in EN_MESSAGES["status.tui_help_tip"]
    assert "💡" not in ZH_MESSAGES["status.tui_help_tip"]
    assert EN_MESSAGES["status.tui_history_empty_undo"] == "nothing to undo"
    assert ZH_MESSAGES["status.tui_history_empty_redo"] == "没有可重做的操作"
    assert EN_MESSAGES["label.monitor_distribution_hour"] == "Hourly"
    assert ZH_MESSAGES["label.monitor_distribution_hour"] == "每小时"
    assert EN_MESSAGES["label.monitor_distribution_half-hour"] == "30 min"
    assert ZH_MESSAGES["label.monitor_distribution_half-hour"] == "30分钟"
    assert EN_MESSAGES["label.monitor_distribution_unobserved"] == "not observed"
    assert ZH_MESSAGES["label.monitor_distribution_unobserved"] == "未观测"
    assert EN_MESSAGES["animation.compact"] == "{style} · expand terminal to play"
    assert ZH_MESSAGES["animation.projection_failed"] == "{style} · 动画不可用"
    assert (
        EN_MESSAGES["status.monitor_attachment_settings"] == " · ANIMATION {style} · THEME {theme}"
    )
    assert ZH_MESSAGES["status.monitor_attachment_settings"] == " · 动画 {style} · 主题 {theme}"
    assert EN_MESSAGES["status.animation_gallery_controls"] == "t/T switch selected theme"
    assert ZH_MESSAGES["status.animation_gallery_controls"] == "t/T 切换选中主题"
    assert EN_MESSAGES["status.hide_controls"] == "hide controls"
    assert ZH_MESSAGES["status.show_controls"] == "显示控制栏"


@pytest.mark.parametrize(
    ("locale_name", "expected"),
    [
        ("zh_CN", "zh"),
        ("zh-Hans-CN", "zh"),
        ("zh_SG", "zh"),
        ("zh_TW", "zh"),
        ("zh-Hant", "zh"),
        ("en_US", "en"),
        (None, "en"),
    ],
)
def test_locale_detection(
    locale_name: str | None, expected: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    if locale_name is None:
        for name in ("CCUV_LANG", "LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
            monkeypatch.delenv(name, raising=False)
        monkeypatch.setattr("ccusage_viz.i18n._system_ui_locale", lambda: None)
        monkeypatch.setattr("locale.getlocale", lambda: (None))
        assert detect_language() == expected
    else:
        assert detect_language(locale_name) == expected


def test_language_detection_prefers_override_then_system_ui_then_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CCUV_LANG", "en")
    monkeypatch.setenv("LANG", "zh_CN.UTF-8")
    monkeypatch.setattr("ccusage_viz.i18n._system_ui_locale", lambda: "zh-Hans-CN")
    assert detect_language() == "en"

    monkeypatch.delenv("CCUV_LANG")
    assert detect_language() == "zh"

    monkeypatch.setattr("ccusage_viz.i18n._system_ui_locale", lambda: None)
    assert detect_language() == "zh"
