"""Help surfaces describe dispatch-reachable controls, not legacy key lists."""

from dataclasses import replace
from os import terminal_size
from types import SimpleNamespace

import pytest

import ccusage_viz.tui.help as help_ui
import ccusage_viz.tui.painting as painting
from ccusage_viz.adjustment_timeout import AdjustmentIdleTimer
from ccusage_viz.cli.configuration import _to_options
from ccusage_viz.command_parsing.parser import build_parser
from ccusage_viz.formatting import strip_ansi
from ccusage_viz.i18n import load_translator
from ccusage_viz.tui.models import (
    HelpOverlayState,
    TuiAnimationPane,
    TuiChartPane,
    TuiEmptyPane,
)
from ccusage_viz.tui.session import LayoutDraft
from ccusage_viz.tui_input import KeyEvent

from .custom_helpers import _accepted_metric_help_pane, _custom_monitor_component


def session_for(*, pane=None, mode=None, body_view="chart", language="en"):
    translator = load_translator(language)
    options = _to_options(build_parser(translator).parse_args(["dashboard", "--empty"]))
    return SimpleNamespace(
        translator=translator,
        options=options,
        dashboard_theme="no-color",
        adjustment_mode=mode,
        adjustment_page="quick",
        focused=0 if mode == "pane" else None,
        panes=[pane or TuiEmptyPane()],
        body_view=body_view,
        layout_draft=None,
        help_overlay=None,
        dashboard_text_line_count=0,
        dashboard_text_visible_rows=10,
    )


def text(session):
    return strip_ansi("\n".join(help_ui.help_lines(session, 300)))


def test_layout_help_is_transactional_and_has_no_grid_claim():
    session = session_for(mode="global")
    rendered = text(session)
    assert "Z " not in rendered and "grid" not in rendered.lower()
    assert "ordinary row" in rendered and "leading full-width Panes" in rendered
    assert "Enter applies both values as one edit" in rendered
    session.layout_draft = LayoutDraft(2, 1)
    rendered = text(session)
    assert "Esc cancels the draft" in rendered
    assert "h opens Help without applying it" in rendered
    assert "t / T theme" not in rendered
    assert session.layout_draft == LayoutDraft(2, 1)


@pytest.mark.parametrize("overflow", (False, True))
def test_browse_command_help_only_exposes_reachable_controls(overflow):
    session = session_for(body_view="full-command")
    session.dashboard_text_line_count = 20 if overflow else 1
    rendered = text(session)
    assert "v/V view" in rendered and "y copy" in rendered
    assert ("↑/↓ scroll" in rendered) is overflow
    for stale in ("m Pane:", "d Dashboard:", "r refresh:", "Ctrl-S save", "Enter: d", "Enter: m"):
        assert stale not in rendered


def test_pane_text_help_has_no_parameter_or_structure_claims():
    pane = TuiChartPane(component=None, scheduler=None, lifecycle=None, body_view="full-command")
    rendered = text(session_for(pane=pane, mode="pane"))
    for stale in (
        "Pane parameter adjustment",
        "Structure adjustment",
        "r replace:",
        "N / n insert:",
        "a switch page",
    ):
        assert stale not in rendered
    assert "v/V view" in rendered and "y copy" in rendered
    assert "Finish: Enter/Esc" in rendered


def test_empty_pane_help_has_structure_but_no_view_or_parameter_claims():
    rendered = text(session_for(mode="pane"))
    assert "r replace:" in rendered and "N / n insert:" in rendered
    assert "v/V view" not in rendered and "Pane parameter adjustment" not in rendered
    assert "a switch page" not in rendered and "x delete:" not in rendered


def test_animation_help_explains_advanced_h_shadowing():
    pane = TuiAnimationPane(session=None, renderer=None, overlay=None)
    session = session_for(pane=pane, mode="pane")
    session.adjustment_page = "advanced"
    rendered = text(session)
    assert "h moves left instead of opening Help" in rendered
    assert "switch to Quick with a, then press h" in rendered
    assert "h Help: open this reference" not in rendered


@pytest.mark.parametrize("columns", (36, 180))
@pytest.mark.parametrize("language", ("en", "zh"))
def test_help_scroll_bounds_use_rendering_wrap_width(monkeypatch, columns, language):
    session = session_for(language=language)
    session.help_overlay = HelpOverlayState(AdjustmentIdleTimer(), None)
    monkeypatch.setattr(help_ui, "get_terminal_size", lambda: terminal_size((columns, 14)))
    monkeypatch.setattr(painting, "paint", lambda *_args, **_kwargs: None)
    expected = max(0, len(help_ui.help_lines(session, help_ui._help_content_width(columns))) - 9)
    session.help_overlay.scroll_offset = 10000
    help_ui.process_help_event(session, KeyEvent("\x1b[B"))
    assert session.help_overlay.scroll_offset == expected
    session.help_overlay.scroll_offset = 0
    help_ui.process_help_event(session, KeyEvent("\x1b[A"))
    assert session.help_overlay.scroll_offset == 0


@pytest.mark.parametrize("language", ("en", "zh"))
def test_monitor_cumulative_help_describes_day_and_bucket_controls(language):
    translator = load_translator(language)
    launch = _to_options(
        build_parser(translator).parse_args(["chart", "monitor", "--style", "cumulative-bars"])
    )
    component = SimpleNamespace(candidate=launch, accepted_options=launch)
    pane = TuiChartPane(component=component, scheduler=None, lifecycle=None)
    rendered = text(session_for(pane=pane, mode="pane", language=language))
    assert translator.text("status.tui_help_parameter_window_cumulative") in rendered
    assert translator.text("status.tui_help_parameter_granularity_cumulative") in rendered
    assert translator.text("status.tui_help_parameter_window") not in rendered
    assert translator.text("status.tui_help_interval_monitor_cumulative") in rendered


def test_stack_cache_is_cli_only_and_c_remains_global():
    launch = _to_options(build_parser(load_translator("en")).parse_args(["chart", "stack"]))
    pane = TuiChartPane(
        component=SimpleNamespace(candidate=launch, accepted_options=launch),
        scheduler=None,
        lifecycle=None,
    )
    rendered = text(session_for(pane=pane, mode="pane"))
    assert "c controls:" in rendered
    assert "c cache" not in rendered and "combine or split cache" not in rendered
    from ccusage_viz.options import adjust_chart

    assert launch.chart.cache == "combined"
    assert adjust_chart(launch.chart, "c") == launch.chart
    split = _to_options(
        build_parser(load_translator("en")).parse_args(["chart", "stack", "--cache", "split"])
    )
    assert split.chart.cache == "split"
    assert adjust_chart(split.chart, "c") == split.chart


def test_period_help_matches_shared_interactive_sequence():
    from ccusage_viz.options import INTERACTIVE_PERIOD_PRESETS

    detail = load_translator("en").text("status.tui_help_parameter_period")
    assert " → ".join(INTERACTIVE_PERIOD_PRESETS) in detail
    assert "1d and all" in detail and "Fixed date ranges do not change" in detail


@pytest.mark.parametrize("language", ("en", "zh"))
def test_custom_ranking_help_explains_metric_partition_spacing_percentage_logs_and_search(
    language,
):
    from ccusage_viz.custom_models import CustomChartCapability

    pane = _accepted_metric_help_pane()
    pane.component.candidate = replace(pane.component.candidate, kind="ranking", group_by="model")
    pane.component.set_capability(
        CustomChartCapability((), ("model", "project"), (), partition_by=(None, "project"))
    )
    descriptor = pane.component.v2_descriptor
    from ccusage_viz.custom_models import V2MetricGroup

    pane.component.v2_descriptor = replace(
        descriptor,
        metrics=tuple(replace(metric, group_id="group") for metric in descriptor.metrics),
        metric_groups=(V2MetricGroup("group", descriptor.dataset.title),),
    )
    session = session_for(pane=pane, mode="pane", language=language)
    rendered = text(session)
    for label in ("metric", "partition", "spacing", "percentage", "custom_logs"):
        assert session.translator.text(f"status.tui_help_parameter_{label}") in rendered
    assert session.translator.text("status.tui_help_ranking_search") in rendered
    assert "Enter/y/Y" in rendered


def test_editor_question_mark_closes_help_without_closing_underlying_editor(monkeypatch):
    session = session_for()
    session.help_overlay = HelpOverlayState(AdjustmentIdleTimer(), None, context="editor")
    session.overlay_editor = object()
    editor = session.overlay_editor
    monkeypatch.setattr(painting, "paint", lambda *_args, **_kwargs: None)
    help_ui.process_help_event(session, KeyEvent("?"))
    assert session.help_overlay is None and session.overlay_editor is editor


@pytest.mark.parametrize("language", ("en", "zh"))
@pytest.mark.parametrize("body_view", ("chart", "full-command", "json"))
def test_real_custom_capability_settings_remain_in_text_help(language, body_view):
    from ccusage_viz.custom_models import CustomChartCapability
    from ccusage_viz.tui.custom_adjustments import _custom_pane_adjustment_keys

    pane = _accepted_metric_help_pane()
    pane.component.set_capability(CustomChartCapability(("day", "week"), (None,), ()))
    pane.body_view = body_view
    session = session_for(pane=pane, mode="pane", language=language)
    rendered = text(session)
    assert "g" in _custom_pane_adjustment_keys(pane, "quick")
    assert session.translator.text("status.tui_help_parameter_granularity_custom") in rendered
    assert session.translator.text("status.tui_help_parameter_granularity") not in rendered
    assert session.translator.text("status.tui_help_mode_pages_detail") in rendered
    assert session.translator.text("status.tui_help_parameter_custom_logs") in rendered
    if body_view != "chart":
        assert session.translator.text("status.tui_help_content_replace") not in rendered
        assert session.translator.text("status.tui_help_structure_select") not in rendered
    pane.component.set_capability(CustomChartCapability(("day",), (None,), ()))
    assert session.translator.text("status.tui_help_parameter_granularity_custom") not in text(
        session
    )


@pytest.mark.parametrize("language", ("en", "zh"))
@pytest.mark.parametrize("monitor", (False, True))
def test_custom_error_help_scrolls_without_arrow_pane_selection(language, monitor):
    pane = _accepted_metric_help_pane()
    if monitor:
        pane.component = _custom_monitor_component()
    pane.component.error = "query failed"
    if not monitor:
        pane.component.model = None
    pane.error_line_count = 30
    pane.error_visible_rows = 5
    session = session_for(pane=pane, mode="pane", language=language)
    rendered = text(session)
    for key in ("structure_select_error", "text_scroll", "error_navigation", "content_replace"):
        assert session.translator.text(f"status.tui_help_{key}") in rendered
    assert session.translator.text("status.tui_help_structure_select") not in rendered
    assert session.translator.text("status.tui_help_text_copy") not in rendered


@pytest.mark.parametrize("language", ("en", "zh"))
def test_real_custom_cumulative_capability_has_no_bucket_or_sampling_control(language):
    from ccusage_viz.tui.custom_adjustments import _custom_pane_adjustment_keys

    pane = _accepted_metric_help_pane()
    pane.component = _custom_monitor_component()
    chart = pane.component.candidate
    chart = replace(chart, presentation=replace(chart.presentation, style="cumulative-bars"))
    pane.component.configure(chart, data_affecting=False)
    session = session_for(pane=pane, mode="pane", language=language)
    rendered = text(session)
    keys = _custom_pane_adjustment_keys(pane, "quick")
    assert "w" in keys and "g" not in keys and "G" not in keys and "i" not in keys
    assert session.translator.text("status.tui_help_parameter_window_cumulative") in rendered
    assert session.translator.text("status.tui_help_interval_custom_monitor") in rendered
    assert (
        session.translator.text("status.tui_help_parameter_granularity_cumulative") not in rendered
    )
    assert "--distribution" not in rendered


@pytest.mark.parametrize("language", ("en", "zh"))
def test_dataset_chart_help_uses_metric_descriptions_and_navigation(language):
    session = session_for(language=language)
    session.help_overlay = HelpOverlayState(AdjustmentIdleTimer(), None, context="dataset-chooser")
    session.dataset_modal = SimpleNamespace(
        stage="installed",
        chart_kinds=("timeline", "stack", "calendar", "ranking", "monitor"),
        index=0,
    )
    rendered = text(session)
    assert session.translator.text("status.tui_help_dataset_chart_detail") in rendered
    for kind in session.dataset_modal.chart_kinds:
        assert session.translator.text(f"status.tui_help_dataset_option_{kind}") in rendered
        assert session.translator.text(f"status.tui_help_chooser_option_{kind}") not in rendered


@pytest.mark.parametrize("language", ("en", "zh"))
def test_dataset_source_and_pane_chooser_help_names_only_vertical_keys(language):
    from ccusage_viz.tui.datasets.chooser import _PANE_COMMANDS

    session = session_for(language=language)
    session.help_overlay = HelpOverlayState(
        AdjustmentIdleTimer(), None, context="chooser", action="replace", selected=_PANE_COMMANDS[0]
    )
    rendered = text(session)
    assert session.translator.text("status.tui_help_chooser_detail") in rendered
    assert "j/k" in rendered and "↑/↓" in rendered
    descriptor = _accepted_metric_help_pane().component.v2_descriptor
    status = SimpleNamespace(
        registration=SimpleNamespace(probe=SimpleNamespace(descriptor=descriptor)),
        availability="ready",
        missing_environment=(),
    )
    session.dataset_modal = SimpleNamespace(stage="source", statuses=(status,), index=0)
    session.help_overlay.context = "dataset-chooser"
    rendered = text(session)
    for key in ("dataset_source_navigation", "dataset_chooser_manage"):
        assert session.translator.text(f"status.tui_help_{key}") in rendered


@pytest.mark.parametrize("language", ("en", "zh"))
@pytest.mark.parametrize("fixed", (False, True))
def test_native_granularity_help_matches_default_period_reset_and_fixed_noop(language, fixed):
    from ccusage_viz.options import DEFAULT_PERIODS, adjust_chart

    translator = load_translator(language)
    args = ["chart", "timeline"]
    if fixed:
        args.extend(("--since", "2026-10-01", "--until", "2026-10-08"))
    launch = _to_options(build_parser(translator).parse_args(args))
    pane = TuiChartPane(
        component=SimpleNamespace(candidate=launch, accepted_options=launch),
        scheduler=None,
        lifecycle=None,
    )
    rendered = text(session_for(pane=pane, mode="pane", language=language))
    assert translator.text("status.tui_help_parameter_granularity") in rendered
    assert translator.text("status.tui_help_parameter_granularity_custom") not in rendered
    updated = adjust_chart(launch.chart, "g")
    if fixed:
        assert updated == launch.chart
    else:
        assert updated.granularity != launch.chart.granularity
        assert updated.date_range.period == DEFAULT_PERIODS[updated.granularity]


@pytest.mark.parametrize("language", ("en", "zh"))
def test_input_help_distinguishes_local_fields_and_github(language):
    session = session_for(language=language)
    session.help_overlay = HelpOverlayState(AdjustmentIdleTimer(), None, context="dataset-input")
    session.dataset_modal = SimpleNamespace(stage="local")
    assert session.translator.text("status.tui_help_dataset_input") in text(session)
    session.dataset_modal.stage = "github"
    rendered = text(session)
    assert session.translator.text("status.tui_help_dataset_github_input") in rendered
    assert session.translator.text("status.tui_help_dataset_input") not in rendered


@pytest.mark.parametrize("language", ("en", "zh"))
def test_overlay_editor_and_history_reference_navigation_resize_and_help_close(language):
    session = session_for(language=language)
    session.help_overlay = HelpOverlayState(AdjustmentIdleTimer(), None, context="editor")
    rendered = text(session)
    assert session.translator.text("status.tui_help_editor_navigation_detail") in rendered
    assert "Home/Ctrl-A" in rendered and "End/Ctrl-E" in rendered
    assert "Ctrl-H" in strip_ansi("\n".join(help_ui.help_panel(session, 300, 100)))
    session.help_overlay.context = "history"
    rendered = text(session)
    assert session.translator.text("status.tui_help_history_overlay_detail") in rendered
    assert "{/}" in rendered and "J/K" in rendered
    assert "Ctrl-H" in session.translator.text("status.tui_help_close")


@pytest.mark.parametrize("context", ("dashboard", "editor", "history", "dataset-input"))
def test_ctrl_h_closes_help_without_changing_underlying_context(monkeypatch, context):
    session = session_for()
    session.help_overlay = HelpOverlayState(AdjustmentIdleTimer(), None, context=context)
    marker = object()
    session.dataset_modal = marker
    session.overlay_editor = marker
    session.overlay_history = marker
    monkeypatch.setattr(painting, "paint", lambda *_args, **_kwargs: None)
    help_ui.process_help_event(session, KeyEvent("\x08"))
    assert session.help_overlay is None
    assert session.dataset_modal is session.overlay_editor is session.overlay_history is marker
