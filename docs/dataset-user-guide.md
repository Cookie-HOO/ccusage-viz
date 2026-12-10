# Dataset User Guide

[简体中文](dataset-user-guide.zh-CN.md) · [Developer guide](dataset-developer-guide.md)

Datasets add metrics that do not come from `ccusage`, such as reading, CI,
build, spend, or a local service's activity. ccuv renders and controls the
charts; each Dataset executable knows how to query its own source.

## What A Dataset Can And Cannot Do

A Dataset can add separately selectable Metrics with their own units, filters,
groupings, summaries, historical chart support, and source-owned Monitor
observations. A Dataset may also put related Metrics in author-declared Metric
Groups for clearer selection and quick switching. This makes it suitable for external activity such as reading,
builds, requests, amounts, bytes, or a local service's status. ccuv still owns
the terminal UI, Dashboard layout, refresh scheduling, and built-in `ccusage`
token charts; a Dataset does not alter or merge into built-in token collection.

At present, every Dataset is an executable command that ccuv starts for each
operation. ccuv sends one JSON request to the command's stdin, reads one JSON
response from stdout, and the command exits. This is not a plugin system, a
persistent service connection, or a file-import feature. A Dataset may access
its own APIs, files, databases, or local service internally, but users install
or register the executable command rather than connecting ccuv directly to an
HTTP endpoint, socket, Python module, or data file.

## Before You Start

Run `ccuv dataset` in an interactive terminal. It opens the Dataset manager.
Run `ccuv dataset list` when you only need a text list of registrations and
their readiness.

A Dataset becomes **Available** only when it is enabled, its latest Probe
succeeded, and all required environment variables are present. `Setup required`
means a required variable is missing. `Unavailable` means a refresh could not
run its Probe successfully. `Disabled` means ccuv hides it from Dashboard
selection and skips refreshes.

## Install Or Register A Dataset

### Local command: development or a tool already on your machine

Use this when you have an executable command locally. The command may include
fixed arguments; ccuv stores the argv, not a shell string.

```bash
ccuv dataset add-local /absolute/path/to/my-dataset --profile personal
ccuv dataset list
```

The command runs its Probe immediately. The program's returned Dataset ID, not
the executable filename, is the ID you later use with `--dataset`. Re-run the
same command after a developer changes Probe metadata. If the command reports
an already registered Dataset ID, `add-local` replaces that local registration.

You can also register it through the manager: `ccuv dataset`, press `+`, choose
**Local command**, type the command exactly as you would in a shell, then press
Enter to Probe and register it. The manager uses shell-like quoting only while
splitting the typed text into argv; it does not execute a shell.

### Official Dataset

1. Run `ccuv dataset`.
2. Press `+`, select **Browse official datasets**, and press Enter.
3. Select a Dataset with `j`/`k` or arrow keys; Enter shows version, supported
   charts, environment requirements, and source details.
4. Press Enter again to download, verify, install, and register the compatible
   release asset. Escape returns without installing.

Official entries come from ccuv's signed catalog. A catalog entry can still be
unavailable when it has no archive for your operating system and architecture.

### Any GitHub repository with a compatible release

1. Run `ccuv dataset`, press `+`, choose **Install from GitHub**.
2. Enter either `OWNER/REPOSITORY` or
   `https://github.com/OWNER/REPOSITORY`, then press Enter.
3. ccuv discovers the latest release, finds your platform archive and checksum,
   and shows a confirmation.
4. Press Enter to install or Escape to edit/cancel.

The repository must publish a compatible native archive and checksum. ccuv
rejects a repository that lacks a matching platform asset, checksum, valid
manifest, or executable. GitHub installation does not imply the Dataset is
official. If the same repository is in the official catalog, ccuv uses the
verified official artifact path instead.

## Configure And Maintain Datasets

In `ccuv dataset`:

| Action | Key | Result |
| --- | --- | --- |
| Select | `j` / `k` or arrows | Moves the selected registration. |
| Details | Enter | Shows Metrics, supported charts, environment variables, source, and version. Enter/Escape returns. |
| Add | `+` | Choose official, GitHub, or local command source. |
| Refresh | `r` | Re-runs Probe for every enabled Dataset, updates safe metadata, and checks managed official/GitHub Datasets for new releases. The completion notice reports unavailable and upgradeable counts. Dashboard's chooser uses the successful registered Probe snapshot without blocking on a new Probe; a Custom Monitor still performs a fresh runtime Probe before sampling. |
| Enable/disable | `d` | Toggles the selected registration's availability in Dashboard and refreshes. |
| Remove | `x` | Confirms removal. Local removal deletes only ccuv's registration; managed official/GitHub removal also deletes its installed artifact. |
| Upgrade current | `u` | Confirms and upgrades only the selected Dataset when it has a detected release. |
| Upgrade all | `U` | Confirms and upgrades every Dataset with a detected release, continuing if an individual upgrade fails. The list and details show current and candidate versions. |
| Help | `h` | Explains current manager controls and required setup. |
| Exit | Ctrl-C | Closes the manager. |

Set required variables in the environment from which you launch ccuv. For
example, on macOS/Linux:

```bash
export EXAMPLE_ACTIVITY_TOKEN='...'
ccuv dataset
```

The manager displays variable names and the Dataset's setup instructions but
never prints or persists their values. After changing an environment variable,
restart ccuv and press `r` to refresh readiness.

## Use A Dataset In A Standalone Chart

Start with a chart kind that the selected Metric declares. `--dataset` is the
registered Dataset ID. Add `--metric` when the Dataset has multiple Metrics and
no default Metric, or whenever you want a non-default Metric.

```bash
# Historical Dataset Metric
ccuv chart timeline --dataset example-activity --metric events
ccuv chart ranking --dataset example-activity --metric events --period 30d

# Source-owned Custom Monitor Metric
ccuv chart monitor --dataset router --metric tokens
```

Use `ccuv dataset` details to see which chart kinds each Metric supports. A
historical Metric may support Timeline, Calendar, Stack, and/or Ranking.
Monitor is only available when that Metric declares Monitor capability.

Custom Timeline and Stack axes follow the same Metric formatting policy as
Ranking: `sum_format: "number"` defaults to compact K/M/B labels regardless of
unit ID, while `duration-minute` and `duration-second` show natural durations.
Numeric precision follows the declared Unit; axis labels omit the repeated Unit
label to preserve plotting space. A sole total series uses the theme's first
categorical color, without changing grouped-series color identities. Dataset
Metric titles remain source-owned (for example, Router Token Count). Pane
summaries and localized, display-width-wrapped warnings reserve space before the
plot is sized, keeping the date axis inside the available chart area.

When a Dataset declares Metric Groups, the interactive Dataset picker shows a
localized Group heading and indents its Metrics below it. Empty Groups are not
shown. Metrics without a Group remain flat entries after all Groups. A Dataset
that does not declare Groups keeps the original flat picker. In a short chooser,
Up first reveals a clipped Group heading before the selection wraps, so the
selected Metric always regains its context.

In a selected Custom chart pane, `m` and `M` cycle forward and backward among
Metrics in the current Group that support the active chart kind. ccuv keeps the
compatible query choices rather than blindly applying all target startup
defaults. It normalizes partition/grouping against the target capability and can
retry a reported unsupported period, partition, grouping, non-Ranking granularity,
filter, or Top using target defaults/capabilities. Only a successful target
response commits the switch. While pending, the accepted Metric and facts remain
selected; ultimate failure rolls back to the prior chart or Monitor with an error.

In a Custom historical Pane, `p` / `P` cycles only through the selected Metric
and chart kind's non-empty ordered `periods` declaration. If `periods` is omitted,
ccuv uses its generic cycle and the Dataset may reject requests dynamically. A
correct declaration prevents users from entering known-unsupported periods. If
one chart's groupings have different source limits, the Dataset must declare the
period intersection valid for every advertised grouping, or model them as
separate capabilities.

Dataset defaults can set an initial period, group, Top N, Other,
style, theme, Ranking label-color mode, and Monitor display horizon. They are suggestions. Your explicit
options override them:

```bash
ccuv chart timeline --dataset example-activity --metric events \
  --period 30d --group-by project --top 3 --filter category=work \
  --style points --theme classic
```

For custom Datasets, use `--group-by`, not the built-in `--by`; use repeated
`--filter ID=OPTION` only after the Dataset has returned the corresponding
runtime filter option. Run `ccuv chart KIND --help`
to see the accepted presentation arguments. A Dataset cannot accept built-in
`--agent`, `--model`, `--project`, or `--cache` alongside `--dataset`.

When a same-query refresh fails, ccuv may retain its accepted view with the
localized error. A changed query immediately shows the candidate title/range and
`querying` state without stale facts; if it fails, only the candidate/error remains.
Related-Metric switches are separate transactions and roll back on ultimate failure. If a Dataset default itself is invalid, ccuv
ignores just that field and opens the chart with the normal standalone default.

### Ranking label colors and V2 bands (ccuv 0.4.1+)

```bash
ccuv chart ranking --dataset example-activity --metric events \
  --label-color band --legend below-title
```

`--label-color` accepts `change` (default), `increase`, `decrease`, `direction`,
`band`, and `none`. The first four use numeric change, `band` uses the current
V2 Ranking response's `data.bands` / entry `band_id`, and `none` disables label
coloring. Refresh deltas—including zero—take precedence over prior-period
comparison; equal consecutive values show a neutral `-` without change-based
label highlighting. Band coloring remains active regardless of numeric change. Sorting, values, arrows, and search highlighting are unaffected.

Bands are optional response facts, not Dataset RGB color settings. A Metric
can separately suggest an initial mode with `defaults.ranking.label_color_mode`
(starting with ccuv 0.4.2),
for example `band`. Bands alone never enable coloring. `--label-color none`
explicitly disables that suggestion; any explicit CLI mode, saved preset mode,
or later Advanced `C` choice takes priority. A successful related-Metric switch
applies the new Metric's declared mode only without an explicit user choice;
if omitted, an inherited mode returns to `change`. A failed switch keeps the
old mode. Replacing a Pane's chart kind creates a fresh Pane with its own
startup defaults. Only represented,
named bands get legends; unnamed bands may still color labels, while
unclassified and Other remain ordinary. Ranking accepts only
`--legend below-title|hidden`: `below-title` is the default and uses separate
legend rows; `hidden` hides the legend but keeps coloring. Advanced `C` cycles available modes and `l` toggles the legend;
these local choices do not query, support undo/redo, and are saved in presets.
Advanced `%` toggles both group and item shares, including in `list`; the
Dataset's default remains active until you explicitly override it. `C` offers
`band` only when the accepted response has bands, but an explicit/saved `band`
preference is retained without them, displaying ordinary labels and no legend.
Legends occupy separate rows below group headings or the flat chart title
and remain stable through search and scrolling. `l` is offered only in `band`
mode when the accepted projection contains a represented named band; it remains
available while the legend is hidden so it can be shown again. Colors follow the theme and repeat as needed;
legends use at most two rows when height permits.

Without a Dataset-owned `display`, fallback values (including Other) follow the
Metric's `sum_format`. The default `number` uses decimal K/M/B and retains the
unit; `duration-minute` / `duration-second` produce localized hour/minute/second
text. Dataset-owned displays remain unchanged. Older ccuv versions may show the Ranking normally without band coloring.
Dataset authors should follow the [developer guide](dataset-developer-guide.md#ranking-classification-facts).

## Use A Dataset In Dashboard

### Interactive workflow

1. Start `ccuv dashboard --empty` for a clean layout, or open your normal
   Dashboard.
2. Double-click an empty Pane to select it, then press `r` to choose a type.
3. Choose **Dataset**, select an Available registration, then select a Metric
   if the Dataset has more than one. When it declares Metric Groups, Metrics
   appear indented below their Group headings.
4. Select one chart kind from the kinds that Metric declared.
5. ccuv uses the registered Probe snapshot for selection, applies valid Dataset
   defaults, then queries the Pane. A Custom Monitor first performs a fresh runtime
   Probe. A setup or source failure appears in the Pane instead of replacing data
   with zero.

`r` also replaces an existing Pane through the same chooser. Choose **Local
command** for the advanced Dataset ID/command form; Dataset selection does not
show a command path. Animation's Advanced `e` is the separate Overlay editor,
not a Dataset source editor.

Without a name, `dashboard --empty` preserves explicit panes and pads to at least
four with Empty panes (never truncating larger lists); `--columns` / `--spotlight`
control placement and `--column-weight` / `--row-weight` control weights. It adds
no clock. With a named preset, `dashboard NAME --empty` replaces every pane,
including clocks/animations, while preserving the preset's count and other
configuration in memory. It never rewrites the saved preset. Named launches
allow only `--demo`, `--lang`, `--empty`, `--ccusage-bin`, `--timezone`, and those
four topology/weight options as additional overrides.

Use the Pane adjustment controls afterward: period, grouping, runtime-provided filters, Top,
Other, style, theme, and local Monitor display window are local choices. They
do not rewrite the Dataset or its registration.

### Declarative Pane command

For an installed/registered Dataset, you can build a Dashboard from the CLI:

```bash
ccuv dashboard --empty --columns 2 --spotlight 0 \
  --pane 'chart timeline --dataset example-activity --metric events' \
  --pane 'chart ranking --dataset example-activity --metric events --period 30d' \
  --pane 'empty' \
  --pane 'chart monitor --dataset router --metric tokens'
```

Each `--pane` is a normal chart fragment. Dataset metric capabilities still
limit what ccuv will request; command-line options remain explicit overrides of
Dataset defaults. Presets retain Custom Ranking item spacing and Monitor
attachments. Panes sharing one Dataset ID must resolve to the same command;
ccuv rejects ambiguous source commands rather than choosing one silently.

## Save And Share

Dashboard presets save Dataset identity and chart configuration, but never query
results, environment values, or credentials. They also preserve local-command
Dataset argv and command-driven overlays. A saved preset is therefore trusted
local automation: loading it can execute its stored commands. Save and load only
presets you trust; use a published GitHub or official Dataset when the setup
must be portable to another machine.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| `Dataset ... is not installed` | Run `ccuv dataset`, add/register the Dataset, then use the ID Probe returns. |
| `Setup required` | Open details, set every listed required environment variable, restart ccuv, press `r`. |
| GitHub install cannot find a release | The repo needs a latest non-draft release, a platform-named `.tar.gz`, and a checksum asset. |
| A Metric or chart type is not selectable | The Metric's Probe does not declare that capability. Choose a supported Metric/kind or contact the Dataset developer. |
| A selected filter/group fails | The Dataset may have changed its capability. Refresh (`r`) and choose a declared option. |
| Dashboard shows `Unavailable` after choosing a Dataset | The fresh Probe found no selectable Metric/chart capability, or the Dataset response was invalid. Inspect the Dataset with `ccuv dataset`, correct its setup, and try again. |
| Dashboard refuses a Dataset command conflict | Panes with the same Dataset ID must use equivalent command argv (absolute-path aliases to the same files are accepted). Replace or remove the conflicting Pane. |
| Monitor looks like it covers the wrong time period | The Dataset owns the factual `window_seconds`; the local `window` control merely changes how much accepted Monitor history ccuv displays. |
| Old data remains after a failed request | ccuv retains the last accepted view for a same-query refresh. A changed query shows its candidate/error rather than facts from a different selection. |
