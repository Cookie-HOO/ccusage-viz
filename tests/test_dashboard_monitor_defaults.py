from dataclasses import replace
from datetime import date

import pytest

from ccusage_viz.chart_models import ComparisonState
from ccusage_viz.cli.configuration import _to_options
from ccusage_viz.command_parsing.parser import build_parser
from ccusage_viz.coverage import DateCoverage
from ccusage_viz.errors import UsageError
from ccusage_viz.i18n import load_translator
from ccusage_viz.options import COMMAND_STYLES, AnimationPaneConfig
from ccusage_viz.presets.document import preset_from_launch
from ccusage_viz.presets.values import _presentation_parse
from ccusage_viz.processing.summaries import build_period_summary, summary_intervals
from ccusage_viz.render.base import RenderContext
from ccusage_viz.render.summary import render_summary


@pytest.mark.parametrize("language", ("en", "zh"))
@pytest.mark.parametrize(
    "state", (ComparisonState.READY, ComparisonState.PENDING, ComparisonState.FAILED)
)
def test_year_summary_renders_prior_year_comparison(language, state):
    end = date(2026, 12, 10)
    summary = build_period_summary((), end, "year", DateCoverage(summary_intervals(end, "year")))
    assert summary is not None
    if state != ComparisonState.READY:
        summary = replace(summary, year_over_year=None, year_over_year_state=state)
    text = render_summary(summary, RenderContext(100, 10, load_translator(language), color=False))
    assert ("vs same period last year" if language == "en" else "同比去年同期") in text
    if state != ComparisonState.READY:
        assert "??" in text


@pytest.mark.parametrize(
    "name,columns,spotlight,weights",
    (
        ("narrow-clock", 1, 0, (1, 9, 5, 5, 5)),
        ("wide-clock", 2, 1, (1, 9, 5)),
    ),
)
def test_clock_presets_have_four_matching_charts(name, columns, spotlight, weights):
    parser = build_parser(load_translator("en"))
    launch = _to_options(parser.parse_args(["dashboard", name, "--timezone", "Asia/Shanghai"]))
    assert (launch.host.columns, launch.host.spotlight) == (columns, spotlight)
    assert launch.host.row_weights == tuple(
        weight * (2 if name == "wide-clock" else 1) for weight in weights
    )
    assert launch.host.style == "split"
    clock = launch.panes[0]
    assert isinstance(clock, AnimationPaneConfig)
    assert clock.animation.style == "digital-clock"
    assert clock.overlay.command == "ccuv text time-state --run"
    assert clock.overlay.position == "bottom-right"
    charts = [pane.chart for pane in launch.panes[1:]]
    assert [chart.kind for chart in charts] == ["timeline", "ranking", "monitor", "monitor"]
    assert [chart.presentation.style for chart in charts] == [
        "line-points",
        "dot",
        "cumulative-bars",
        "ranking-dot",
    ]
    assert [chart.presentation.theme for chart in charts] == [
        "nord",
        "gruvbox",
        "classic",
        "dracula",
    ]
    assert all(chart.presentation.density == "compact" for chart in charts)
    assert charts[0].date_range.period == charts[1].date_range.period == "14d"
    assert charts[1].by == "project" and charts[1].top == 11
    assert all(
        chart.by == "model" and chart.top == 3 and chart.window_seconds == 3600
        for chart in charts[2:]
    )
    assert launch.panes[-1].attachment_style == "mole-cat"
    # The new built-in defaults must also be persistable.
    preset_from_launch("clock", launch)


@pytest.mark.parametrize("style", ("bars", "step", "points", "line-points"))
def test_removed_monitor_styles_fail_in_cli_and_saved_presentation(style):
    parser = build_parser(load_translator("en"))
    with pytest.raises(UsageError):
        _to_options(parser.parse_args(["chart", "monitor", "--style", style]))
    with pytest.raises(ValueError):
        _presentation_parse(
            {"theme": "classic", "style": style, "legend": "below-title", "density": "compact"},
            "monitor",
        )


def test_monitor_styles_are_reduced():
    assert COMMAND_STYLES["monitor"] == (
        "ranking",
        "ranking-dot",
        "list",
        "line",
        "cumulative-bars",
    )
