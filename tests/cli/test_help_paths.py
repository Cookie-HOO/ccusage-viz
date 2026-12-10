"""Exercise help through main, before any business configuration is touched."""

import argparse
from pathlib import Path

import pytest

from ccusage_viz.cli import main
from ccusage_viz.cli.routing import ShortCircuitKind, probe_short_circuit
from ccusage_viz.command_parsing.parser import build_parser
from ccusage_viz.i18n import load_translator

HELP_PATHS = (
    (),
    ("chart",),
    *(("chart", kind) for kind in ("timeline", "calendar", "stack", "ranking", "monitor")),
    ("dashboard",),
    ("animate",),
    ("dataset",),
    ("dataset", "list"),
    ("dataset", "add-local"),
    ("backend",),
    ("backend", "setup"),
    ("text",),
)


def test_help_route_inventory_covers_every_public_parser() -> None:
    def paths(parser, prefix=()):
        yield prefix
        for action in parser._actions:
            if isinstance(action, argparse._SubParsersAction):
                for name, child in action.choices.items():
                    yield from paths(child, (*prefix, name))

    assert set(paths(build_parser(load_translator("en")))) == set(HELP_PATHS)
    assert len(HELP_PATHS) == 15


@pytest.mark.parametrize("language", ("en", "zh"))
@pytest.mark.parametrize("equals", (False, True))
@pytest.mark.parametrize("path", HELP_PATHS)
def test_main_help_is_localized_and_has_no_business_side_effects(
    language: str,
    equals: bool,
    path: tuple[str, ...],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    def forbidden(*_args, **_kwargs):
        pytest.fail("help must not perform business setup, discovery, or execution")

    monkeypatch.setenv("CCUV_STATE_DIR", str(tmp_path))
    monkeypatch.setenv("HOME", str(tmp_path))
    for name in ("_to_options", "_validate_configuration", "_route", "run"):
        monkeypatch.setattr(f"ccusage_viz.cli.entrypoint.{name}", forbidden)
    monkeypatch.setattr("ccusage_viz.cli.entrypoint.detect_language", forbidden)
    monkeypatch.setattr("ccusage_viz.datasets.service.DatasetService.__init__", forbidden)
    monkeypatch.setattr(
        "ccusage_viz.dashboard_preset_store.DashboardPresetStore.__init__", forbidden
    )
    monkeypatch.setattr("ccusage_viz.animation._animation_specs", forbidden)
    monkeypatch.setattr("ccusage_viz.backend.setup", forbidden)
    monkeypatch.setattr("ccusage_viz.backend.status", forbidden)

    lang_args = [f"--lang={language}"] if equals else ["--lang", language]
    with pytest.raises(SystemExit) as caught:
        main([*lang_args, *path, "--help"])
    assert caught.value.code == 0
    output = capsys.readouterr()
    assert not output.err
    text = " ".join(output.out.split())
    tr = load_translator(language)
    key = "app.description" if not path else f"help.{path[-1].replace('-', '_')}"
    if path == ("dataset", "list"):
        key = "help.dataset_list"
    elif path == ("dataset", "add-local"):
        key = "help.dataset_add_local"
    elif path == ("backend", "setup"):
        key = "help.backend_setup"
    assert " ".join(tr.text(key).split()) in text
    if path:
        assert " ".join(path) in text
    assert "==SUPPRESS==" not in text
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("language", ("en", "zh"))
@pytest.mark.parametrize("operation", ("list", "add-local"))
@pytest.mark.parametrize("placement", ("before", "parent", "leaf"))
def test_dataset_leaf_help_accepts_language_at_each_level(
    language: str,
    operation: str,
    placement: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def forbidden(*_args, **_kwargs):
        pytest.fail("Dataset leaf help must not register, list, or execute a Dataset")

    monkeypatch.setattr("ccusage_viz.datasets.service.DatasetService.__init__", forbidden)
    monkeypatch.setattr("ccusage_viz.cli.entrypoint.detect_language", forbidden)
    args = ["dataset", operation]
    index = {"before": 0, "parent": 1, "leaf": 2}[placement]
    args[index:index] = [f"--lang={language}"]
    with pytest.raises(SystemExit) as caught:
        main([*args, "--help"])
    assert caught.value.code == 0
    output = capsys.readouterr()
    assert not output.err
    key = f"help.dataset_{operation.replace('-', '_')}"
    assert "".join(load_translator(language).text(key).split()) in "".join(output.out.split())
    assert f"dataset {operation}" in output.out


@pytest.mark.parametrize("operation", ("list", "add-local"))
def test_dataset_leaf_probe_preserves_help_route(operation: str) -> None:
    route = probe_short_circuit(["dataset", operation, "--lang=zh", "--help"])
    assert route is not None
    assert route.kind is ShortCircuitKind.HELP
    assert route.command == f"dataset {operation}"
    assert route.language == "zh"


@pytest.mark.parametrize("language", ("en", "zh"))
def test_help_explains_current_defaults_and_dataset_flags(language, capsys) -> None:
    for path, keys in (
        (
            ("chart", "timeline"),
            (
                "help.chart",
                "help.period",
                "help.since",
                "help.until",
                "help.granularity",
                "help.dataset_id",
                "help.dataset_metric",
                "help.dataset_command",
                "help.dataset_filter",
                "help.dataset_group_by",
                "help.dataset_partition_by",
            ),
        ),
        (("chart", "monitor"), ("help.chart", "help.monitor_style", "help.monitor_top")),
        (
            ("dashboard",),
            (
                "help.dashboard_preset",
                "help.dashboard_overrides",
                "help.header_summary",
                "help.dashboard_style",
                "help.refresh_interval",
                "help.sampling_interval",
                "help.pane",
                "help.lang",
                "help.timezone",
                "help.ascii",
            ),
        ),
        (
            ("animate",),
            (
                "help.animate_style",
                "help.animate_gallery",
                "help.overlay_position",
                "help.overlay_interval",
                "help.overlay_max_width",
                "help.ascii",
            ),
        ),
        (("backend", "setup"), ("help.backend_setup", "help.backend_choice", "help.backend_yes")),
        (("dataset",), ("help.dataset",)),
        (
            ("chart", "monitor"),
            ("help.window", "help.interval", "help.other", "help.density", "help.monitor_by"),
        ),
        (
            ("chart", "ranking"),
            ("help.by", "help.top", "help.other", "help.density", "help.style"),
        ),
        (("dataset", "add-local"), ("help.dataset_local_command",)),
    ):
        with pytest.raises(SystemExit):
            main([*path, f"--lang={language}", "--help"])
        text = " ".join(capsys.readouterr().out.split())
        for key in keys:
            # argparse may wrap at hyphens inside option names.
            assert "".join(load_translator(language).text(key).split()) in "".join(text.split())
    assert "rain" not in load_translator(language).text("help.animate_style")


@pytest.mark.parametrize(
    ("language", "period_words", "monitor_words", "preset_words"),
    (
        (
            "en",
            ("Monday", "1q", "14d", "365d", "Dataset defaults"),
            ("ranking/ranking-dot/list", "Mole Cat", "latest-pair", "cumulative observed"),
            ("Explicit built-in or saved", "Without PRESET", "non-layout overrides"),
        ),
        (
            "zh",
            ("周一", "1q", "14d", "365d", "Dataset 默认"),
            ("ranking/ranking-dot/list", "Mole Cat", "最新采样对", "累计观测"),
            ("显式指定的内置或已保存", "未指定 PRESET", "非布局设置"),
        ),
    ),
)
def test_help_semantics_match_native_and_dataset_defaults(
    language: str,
    period_words: tuple[str, ...],
    monitor_words: tuple[str, ...],
    preset_words: tuple[str, ...],
) -> None:
    tr = load_translator(language)
    for key, words in (
        ("help.period", period_words),
        ("help.monitor_style", monitor_words),
        ("help.dashboard_overrides", preset_words),
    ):
        for word in words:
            assert word in tr.text(key)
    assert "--since" in tr.text("error.date_conflict")
    assert "--until" in tr.text("error.date_conflict")


@pytest.mark.parametrize("language", ("en", "zh"))
def test_help_scope_caveats_are_explicit_in_both_languages(language: str) -> None:
    tr = load_translator(language)
    required_tokens = {
        "help.header_summary": ("none", "day"),
        "help.refresh_interval": ("--pane", "15", "wide-clock", "60", "Dataset"),
        "help.interval": ("10", "2", "15", "5", "demo", "1", "Dataset"),
        "help.window": ("m", "h", "5m", "24h", "1h", "cumulative-bars", "Dataset", "CLI"),
        "help.dashboard_style": ("minimal", "split", "framed", "accent"),
        "help.by": ("Timeline", "Stack", "composition", "Ranking", "project", "--group-by"),
        "help.top": ("3", "10", "--by", "Dataset", "--group-by"),
        "help.other": ("show", "Dataset", "Monitor"),
        "help.dataset_metric": ("--dataset",),
        "help.dataset_filter": ("--dataset", "ID=OPTION"),
        "help.dataset_group_by": ("--dataset", "--by"),
        "help.dataset_partition_by": ("--dataset", "Ranking", "--group-by"),
        "help.pane": (
            "timeline/calendar/stack/ranking/monitor",
            "chart KIND",
            "custom KIND",
            "animate EFFECT",
            "empty",
        ),
        "help.overlay_position": ("--overlay-text", "--overlay-command"),
        "help.overlay_interval": ("--overlay-command", "60", "5"),
        "help.overlay_max_width": ("40",),
        "help.backend_setup": ("--backend", "--yes"),
        "help.density": ("detailed", "full", "compact"),
        "help.lang": ("argparse", "en"),
        "help.timezone": ("IANA", "Dataset", "ccusage"),
        "help.ascii": ("ASCII", "--theme", "Pane"),
    }
    for key, tokens in required_tokens.items():
        for token in tokens:
            assert token in tr.text(key), (language, key, token)
    assert "hidden" not in tr.text("help.header_summary")
    assert tr.text("help.style") != tr.text("help.dashboard_style")
