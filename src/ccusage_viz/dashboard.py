from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DashboardPreset:
    panels: tuple[str, ...]
    columns: int
    spotlight: int = 0
    refresh_interval: float = 60.0
    sampling_interval: float = 15.0
    header_summary: str = "day"
    style: str = "split"
    row_weights: tuple[int, ...] | None = None


DEFAULT_DASHBOARD_PANELS = (
    "timeline --style line-points --theme nord --density compact",
    "stack --style stacked-pattern --theme solarized --density compact",
    "ranking --style dot --theme gruvbox --density compact",
    "monitor --by model --style ranking --theme dracula --density compact",
)
DEFAULT_DASHBOARD_MONITOR_PANEL = DEFAULT_DASHBOARD_PANELS[-1]
CLOCK_DASHBOARD_PANELS = (
    "timeline --period 14d --granularity day --weekdays show --other show "
    "--theme nord --style line-points --density compact --legend below-title",
    "ranking --period 14d --by project --top 11 --other show "
    "--theme gruvbox --style dot --density compact",
    "monitor --window 1h --by model --top 3 --theme classic "
    "--style cumulative-bars --density compact --legend below-title",
    "monitor --window 1h --by model --top 3 --theme dracula "
    "--style ranking-dot --density compact --legend below-title",
)
DASHBOARD_PRESETS = {
    "wide": DashboardPreset(DEFAULT_DASHBOARD_PANELS, 2, style="framed"),
    "narrow": DashboardPreset(
        (
            "timeline --period 14d --style line-points --theme nord --density compact",
            "ranking --period 14d --by project --style dot --theme gruvbox --density compact",
            "monitor --window 1h --by model --style ranking --theme dracula --density compact",
        ),
        1,
        style="framed",
    ),
    "all": DashboardPreset(
        (
            # Keep the complete narrow-clock composition available in the catalog preset.
            "animate digital-clock --overlay-command 'ccuv text time-state --run' "
            "--overlay-position bottom-right",
            *CLOCK_DASHBOARD_PANELS,
            "timeline --period 13mo --granularity month --style stem "
            "--theme solarized --density minimal",
            "calendar --theme github --density minimal",
            "ranking --by model --style bar --theme nord --density minimal",
            "ranking --by agent --style dots --theme github --density minimal",
            "ranking --by project --style list --theme contrast --density minimal",
            "stack --style stacked-pattern --theme dracula --density minimal",
            "stack --style grouped-thin --theme contrast --density minimal",
            "stack --style normalized --theme solarized --density minimal",
            "monitor --window 1h --by model --top 3 --style line --theme github --density minimal",
            "monitor --window 1h --by model --top 3 --style ranking --theme nord --density minimal",
            "monitor --window 1h --by model --top 3 --style list "
            "--theme solarized --density minimal",
        ),
        2,
        style="split",
    ),
}

DASHBOARD_PRESETS["narrow-clock"] = DashboardPreset(
    ("animate digital-clock", *CLOCK_DASHBOARD_PANELS),
    1,
    style="split",
    row_weights=(1, 9, 5, 5, 5),
)
DASHBOARD_PRESETS["wide-clock"] = DashboardPreset(
    ("animate digital-clock", *CLOCK_DASHBOARD_PANELS),
    2,
    spotlight=1,
    style="split",
    row_weights=(1, 9, 5),
)
DASHBOARD_PRESETS["single"] = DashboardPreset(
    ("animate analog-clock",),
    1,
    header_summary="none",
    style="minimal",
)
