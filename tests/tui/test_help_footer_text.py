"""Footer guidance follows input ownership; no dispatch changes are required."""

from os import terminal_size
from types import SimpleNamespace

import pytest

import ccusage_viz.tui.help as help_ui
from ccusage_viz.custom_filter_draft import _custom_filter_controls, run_custom_filter_editor
from ccusage_viz.formatting import display_width, strip_ansi
from ccusage_viz.i18n import load_translator
from ccusage_viz.terminal import Terminal
from ccusage_viz.tui.models import TuiAnimationPane, TuiChartPane
from ccusage_viz.tui_preset_manager import (
    PresetCatalogSnapshot,
    PresetManagerState,
    render_preset_manager,
)


def session(language="en", **changes):
    result = SimpleNamespace(
        translator=load_translator(language),
        help_overlay=None,
        overlay_editor=None,
        custom_logs=None,
        overlay_history=None,
        preset_manager=None,
        dataset_modal=None,
        focused=None,
        panes=[],
        layout_draft=None,
        adjustment_mode=None,
        adjustment_page="quick",
        controls_hidden=False,
        dashboard_theme="no-color",
        body_view="chart",
    )
    result.__dict__.update(changes)
    return result


@pytest.fixture(autouse=True)
def wide_terminal(monkeypatch):
    monkeypatch.setattr(help_ui, "get_terminal_size", lambda: terminal_size((300, 40)))


@pytest.mark.parametrize("language", ["en", "zh"])
def test_editor_footer_replaces_global_operations(language):
    rendered = "\n".join(help_ui.controls(session(language, overlay_editor=object())))
    assert "?" in rendered and "h/c/u/U" in rendered
    assert load_translator(language).text("status.tui_global_operations") not in rendered


@pytest.mark.parametrize(
    "stage",
    [
        "metric",
        "source_loading",
        "browse_loading",
        "browse_confirm",
        "installing",
        "github_installing",
    ],
)
def test_dataset_stages_without_help_have_no_global_footer(stage):
    modal = SimpleNamespace(stage=stage)
    assert help_ui.controls(session(dataset_modal=modal)) == ()


@pytest.mark.parametrize(
    "stage,ready",
    [
        ("source", False),
        ("source", True),
        ("installed", False),
        ("installed", True),
        ("browse", False),
        ("browse", True),
    ],
)
def test_dataset_selection_help_only_for_nonempty_ready_selection(stage, ready):
    modal = SimpleNamespace(
        stage=stage,
        statuses=[object()] if ready else [],
        chart_kinds=["timeline"] if ready else [],
        entries=[object()] if ready else [],
        future=None,
    )
    rows = help_ui.controls(session(dataset_modal=modal))
    assert bool(rows) is ready
    if rows:
        assert rows == ("h help for this selection",)


@pytest.mark.parametrize("stage", ["local", "github"])
def test_acquisition_footer_uses_ctrl_h_not_global_h(stage):
    modal = SimpleNamespace(stage=stage, draft=SimpleNamespace(field=2), future=None, artifact=None)
    assert help_ui.controls(session(dataset_modal=modal)) == (
        "Type text (h/c/u/U insert text) · Ctrl-H help",
    )


def test_custom_logs_and_history_have_only_local_actions():
    logs = session(
        custom_logs=SimpleNamespace(pane_index=0), panes=[SimpleNamespace(logs=[object()])]
    )
    rows = help_ui.controls(logs)
    assert rows == (logs.translator.text("status.custom_logs_controls"),)
    assert "h " not in rows[0]
    history = session(
        overlay_history=SimpleNamespace(pane_index=0),
        panes=[SimpleNamespace(overlay=SimpleNamespace(history=[object()]))],
    )
    rows = help_ui.controls(history)
    assert "h help" in rows[0] and "J/K" in rows[0]
    assert "u undo" not in rows[0] and "c show" not in rows[0]


@pytest.mark.parametrize("language", ["en", "zh"])
def test_empty_logs_and_history_do_not_claim_selection(language):
    logs = session(
        language, custom_logs=SimpleNamespace(pane_index=0), panes=[SimpleNamespace(logs=[])]
    )
    assert help_ui.controls(logs) == (logs.translator.text("status.custom_logs_empty_controls"),)
    history = session(
        language,
        overlay_history=SimpleNamespace(pane_index=0),
        panes=[SimpleNamespace(overlay=SimpleNamespace(history=[]))],
    )
    assert help_ui.controls(history) == (
        history.translator.text("status.overlay_history_dashboard_empty_controls"),
    )


def test_ranking_search_intercepts_global_guidance(monkeypatch):
    import ccusage_viz.tui.custom_adjustments as adjustments

    monkeypatch.setattr(adjustments, "_ranking_search_eligible", lambda pane: True)
    pane = TuiChartPane(component=None, scheduler=None, lifecycle=None)
    pane.ranking_search.editing = True
    rows = help_ui.controls(session(panes=[pane], focused=0))
    assert rows == (load_translator("en").text("status.tui_ranking_search_input"),)
    assert "h/c/u/U insert text" in rows[0]


def test_animation_advanced_footer_explains_h_move_left(monkeypatch):
    monkeypatch.setattr(help_ui, "_animation_adjustment_footer", lambda *args, **kwargs: ())
    pane = TuiAnimationPane(session=None, renderer=None, overlay=None)
    rows = help_ui.controls(
        session(panes=[pane], focused=0, adjustment_mode="pane", adjustment_page="advanced")
    )
    assert "h move left" in rows[-1] and "a switch to Quick, then h" in rows[-1]
    assert "h open help" not in rows[-1]


@pytest.mark.parametrize("language", ["en", "zh"])
@pytest.mark.parametrize("width", [30, 80, 300])
def test_filter_search_footer_is_bounded_and_not_help(language, width):
    translator = load_translator(language)
    row = _custom_filter_controls(translator, width, search_editing=True)
    assert display_width(row) <= width
    assert row == translator.text("status.custom_filter_search_controls")[: len(row)]
    assert translator.text("status.custom_filter_controls_left") not in row
    query_row = _custom_filter_controls(translator, 300, query=True)
    assert translator.text("status.custom_filter_query_controls_right") in query_row


def test_filter_frames_show_h_as_text_and_esc_two_steps():
    frames = []
    events = iter(["/", "h", "\x1b", "\x1b"])
    result = run_custom_filter_editor(
        (),
        (),
        load_translator("en"),
        width=300,
        paint=lambda body, footer: frames.append((body, footer)),
        read_key=lambda: next(events),
    )
    assert result is None
    assert "h inserts text" in frames[1][1]
    assert "Esc clear search, then Esc cancel" in frames[2][1]
    assert "h Help" in frames[3][1]


def test_preset_save_frame_does_not_advertise_h_help():
    frame = render_preset_manager(
        PresetManagerState(mode="save"),
        PresetCatalogSnapshot(()),
        load_translator("en"),
        Terminal(200, 20, False, False),
    )
    rendered = strip_ansi("\n".join(frame.rows))
    assert "Enter save" in rendered and "h help" not in rendered and "h open help" not in rendered
    assert help_ui.controls(session(preset_manager=PresetManagerState(mode="save"))) == ()
    from ccusage_viz.tui_input import KeyEvent
    from ccusage_viz.tui_preset_manager import reduce_preset_manager

    update = reduce_preset_manager(
        PresetManagerState(mode="save"), PresetCatalogSnapshot(()), KeyEvent("h")
    )
    assert update.state.draft_name == "h"


def test_dormant_footer_catalog_has_no_grid_or_cache_shortcuts():
    translator = load_translator("en")
    assert "Z " not in translator.text("status.tui_global_quick_controls")
    assert "u summary" not in translator.text("status.tui_adjust_controls")
    assert "CACHE" not in translator.text(
        "status.runtime_adjustment_stack_advanced",
        other=True,
        legend_position="right",
        weekday=True,
    )
