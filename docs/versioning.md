# Versioning

`ccusage-viz` uses semantic versioning while it remains pre-1.0:

- **Patch (`0.1.x`)**: bug fixes, verified rendering/query improvements, documentation, and Alpha-stage CLI or interaction refinements. Compatibility changes are documented in the release notes.
- **Minor (`0.x.0`)**: substantial new user-facing capabilities or source integrations before 1.0.
- Before `1.0`, public interfaces may still change between releases.

## 0.4.3

This patch simplifies default Dashboard composition and Monitor presentation,
fixes a year-summary crash, and reconciles current documentation with the public
CLI. Built-in Token
calculations, Dataset protocol identifiers, and query/retention contracts are
unchanged; no collector or completed-result cache is introduced.

### Monitor presentation and animation

- Monitor defaults to `ranking` with the Mole Cat attachment. `ranking-dot` and
  `list` also enable that attachment by default, for native and Custom Panes;
  switching into any of these styles at runtime enables/restores the default
  attachment. Animation stays presentation-only and runs within available Pane
  space; native activity waits for a comparable accepted sampling interval.
- The selectable cycle is `ranking`, `ranking-dot`, `list`, `line`, and
  `cumulative-bars`. Remove the redundant rolling-window styles `bars`, `step`,
  `points`, and `line-points`; `line` remains the single throughput trend.
  Custom value metrics continue to exclude cumulative bars.
- Custom Monitor `ranking-dot` Top extent uses the latest accepted observation,
  consistently with the other ranking-like views, rather than retained trend
  history.

### Clock presets and editable gallery

- `wide-clock` and `narrow-clock` share four charts below their digital clock
  and bottom-right time-state command Overlay: a Nord 14-day `line-points`
  Timeline, a Gruvbox 14-day project `dot` Ranking (Top 11), a Classic model
  `cumulative-bars` Monitor (Top 3), and a Dracula model `ranking-dot` Monitor
  (Top 3, with Mole Cat). Both Monitors start with a 1h observation window and
  the cumulative chart retains its separate local-day bucket semantics.
- `narrow-clock` uses one column with row proportions `1:9:5:5:5`;
  `wide-clock` keeps two columns below one full-width clock, with row
  proportions `1:9:5` (normalized by the layout engine to `2:18:10`). Both use
  `split` chrome and compact chart density.
- `all` becomes a 16-Pane editable gallery containing the complete clock/four-chart
  composition plus additional Timeline, Calendar, Ranking, Stack, and Monitor
  examples. Remove, replace, reorder, and resize its Panes, then save a personal
  Dashboard. It includes every retained Monitor style, not every possible
  effect/theme/parameter combination.

### Year-summary crash fix

- Add the missing English and Chinese `summary.year_over_year.year` messages.
  Switching the Dashboard Header summary to `year` previously could terminate
  the TUI when rendering a ready, pending, or failed annual comparison. This is
  a localization-key defect, not proof of missing user history; regressions
  cover all three comparison states in both languages.
- This fix does **not** address the separate native Header timezone limitation;
  see [known issues](known-issues.md#dashboard-token-header-can-disagree-with-the-selected-timezone).

### CLI and contextual Help

- Correct Dataset `list`/`add-local` help routing and `--lang=...` detection;
  add localized Dataset option descriptions and accurate chart, period,
  animation-default, and named-preset guidance.
- TUI Help reflects browse, text, empty, animation, layout-draft, and Monitor
  contexts; remove obsolete Grid actions and describe cumulative day/bucket
  controls. Overlay-editor `?` closes its Help as advertised, and Help scrolling
  uses the rendered content width. Remove Stack's cache-switching binding and
  shortcut mutation: `--cache combined|split` is startup-only; global `c` always
  toggles controls.
- Add a principles summary before the existing detailed design-philosophy
  categories, retaining their structure and correcting inaccurate exceptions.

### Documentation and compatibility

- Reconcile current README, usage, architecture, design philosophy, Dataset
  guides, protocol, roadmap, and screenshot recipes with the focused-Dashboard
  Host, columns/spotlight topology, actual preset overrides, empty-pane behavior,
  Metric-switch normalization, and source-owned result acceptance. Historical
  specifications and prior release notes remain historical records.
- Removed Monitor styles are rejected in explicit CLI commands and saved preset
  presentations; there is no automatic fallback or migration. Update old
  commands/presets explicitly. Historical Timeline `step`, `points`, and
  `line-points` are unaffected. Existing saved configurations keep their
  declarative content and explicit attachment choices; changing built-in
  templates does not rewrite user presets or overwrite a same-named user preset.
- `term-animate` remains locked to 0.1.2 with requirement `>=0.1.2,<0.2.0`;
  no animation-library upgrade accompanies this patch. Preset schema remains
  `ccuv.dashboard-presets/v2`.

## 0.4.2

`0.4.2` is a patch release refining Dataset chart presentation and fixing Custom
Pane lifecycle/query behavior. It adds no collector and does not change built-in
Token calculations, numeric sorting, or Dataset-owned Metric titles.

### Dataset Ranking defaults

- V2 Metrics may suggest an initial label-color mode with
  `defaults.ranking.label_color_mode`: `change`, `increase`, `decrease`,
  `direction`, `band`, or `none`. For example,
  `{"defaults": {"ranking": {"label_color_mode": "band"}}}` suggests semantic
  band coloring without supplying RGB colors or classification thresholds;
- the field is optional and Ranking-only. Invalid values and declarations on
  other chart kinds are ignored. Returning `data.bands` alone never enables
  band coloring;
- explicit CLI options, saved preset modes, and local Advanced `C` choices take
  priority. A successful related-Metric switch follows the target's default only
  for an inherited mode, reverting to `change` if the target omits it. Failed
  switches preserve the old mode, including user edits made while a switch is
  pending. Chart-kind replacement creates a fresh Pane with startup defaults.

### Rendering and layout

- Custom Timeline and Stack axes now use the same Metric fallback formatter as
  Ranking: ordinary numbers use decimal K/M/B and declared precision, while
  `duration-minute` / `duration-second` use localized natural durations. Axis
  labels omit repeated Unit text; Decimal tick positions remain independent of
  display formatting, with consistent half-up rounding;
- a sole total series uses the theme's first categorical color for both native
  and Custom Timeline charts and Custom Stack charts. Non-total/grouped series
  retain their stable categorical identities;
- summaries, localized wrapped warnings, and errors reserve space before chart
  sizing. Short Timeline panes retain their date axis; standalone Custom charts
  also show response warnings. Audit rows no longer gain a stray blank line;
- historical Ranking removes column-header rows in list and comparison views,
  across built-in, Custom, flat, and grouped charts. Values, deltas, rank arrows,
  shares, descriptions, and alignment remain available, and viewport slicing
  no longer reserves phantom header rows. This is a visible layout change, not
  a change to ranking facts or comparison semantics.

### Custom Pane and query fixes

- history restoration, preset loading, and undo/redo no longer reuse an
  incompatible Custom component across Monitor/historical boundaries or changed
  sources. Unaffected panes retain their components and stable Pane identities;
- a completed V2 runtime Probe publishes its descriptor before the first chart
  query, so partition-capability declarations are correct from the first
  request. A V1 Probe clears a stale V2 descriptor.

### Compatibility

`label_color_mode` is an optional extension of `ccuv.custom/v2` introduced in
0.4.2; the protocol identifier and request shapes are unchanged. Semantic band
facts and `sum_format` remain the optional extensions introduced in 0.4.1.
Existing Datasets need no changes. Older readers may ignore the new default;
keep scalar values and labels usable without band coloring. Protocol,
Dataset developer, and user guides document the field, precedence, and
version requirements in English and Chinese.

## 0.4.1

`0.4.1` improves Ranking presentation, shared legends, and Dataset interactions
without changing built-in Token semantics or adding a collector:

- Ranking adds six `--label-color` modes, interactive shares (`%`), and optional
  V2 Dataset semantic bands (`data.bands` / entry `band_id`). Legends default to
  separate rows below titles; `l` toggles visibility only in `band` mode with a
  represented named band. Refresh indicators, list rendering, grouped alignment,
  and narrow-pane layouts are improved; equal consecutive values show a neutral `-`;
- Timeline, Stack, Monitor, and Dataset charts share width-aware legends with
  at most two rows and explicit overflow counts;
- additive Dataset Metrics may declare `sum_format` for ordinary numeric or
  natural minute/second duration fallbacks. The default keeps decimal K/M/B,
  while Dataset-owned `display` text remains unchanged. Localized filter
  summaries and title sizing are improved;
- Top controls follow available item counts: Custom Monitor timelines count
  series across the display horizon, cumulative bars use the selected day, and
  ranking/list use the latest observation rather than mixing these scopes.
  Local presentation adjustments support undo/redo without unnecessary queries
  or refresh-baseline resets.

Semantic bands and `sum_format` are optional extensions of `ccuv.custom/v2`, not
a new protocol version. Existing Datasets need no changes; omitting `sum_format`
keeps the numeric K/M/B fallback. Dataset development, usage, and
protocol guides document the new fields and controls.

## 0.4.0

`0.4.0` makes choosing and installing the Token statistics tool a first-class
workflow. Official ccusage remains the default; ccuv still bundles no collector
and does not change built-in Token semantics.

- `ccuv backend` shows the current statistics tool, selection origin, executable
  path, version, and availability without installing or changing settings;
- `ccuv backend setup` asks whether DSH or WorkBuddy usage is needed, reuses a
  working installation or installs the chosen distribution, and saves it as the
  default. Enter/unsure uses official ccusage for a new setup or preserves an
  existing saved choice; installation and saving require confirmation;
- the unofficial `my-ccusage` distribution can be installed from a checksum-verified
  GitHub Release into private ccuv storage on macOS/Linux x64 or ARM64 and Windows
  x64. Official ccusage remains separate and is installed through npm when needed;
- routine launches no longer need `--ccusage-bin my-ccusage`. Ordinary presets
  follow the global selection; custom paths remain pinned, and explicit
  `--ccusage-bin` still overrides the current invocation. For historical preset
  compatibility, a saved `ccusage` command name means follow the global choice;
- a missing saved tool reports repair/switch guidance instead of silently
  switching distributions. Demo, help, and empty/Dataset-only launches do not
  trigger setup; noninteractive setup requires `--backend official|enhanced --yes`;
- English and Chinese terminal messages use readable tool names and explicit
  defaults. The README gives installation Agents a shareable project URL and
  requires them to ask about DSH/WorkBuddy, obtain consent, prepare prerequisites
  only as needed, and verify the result;
- Monitor distribution views now honor the selected legend mode even with only
  one series;
- `term-animate` now requires at least 0.1.2, removing the previous default
  Pillow/CairoSVG dependency chain from the lockfile.

DSH/WorkBuddy collection itself was already available through the separate
`my-ccusage` distribution; this release simplifies its setup rather than adding a
ccuv-native collector. That distribution synchronizes upstream after verification
and may lag official releases. WorkBuddy coverage is unified daily statistics and
project/session attribution, not every focused report. Automatic backend updates
and uninstall are not included. Release checksums detect corruption, not independent
publisher authentication; no remote installation scripts are executed by ccuv.

## 0.3.5

`0.3.5` separates Dashboard presets from flexible topology and improves upgrade
behavior without changing ccuv's default official-ccusage dependency or built-in
Token semantics:

- Dashboard topology is now expressed by `--columns` plus a leading `--spotlight`
  Pane count: spotlight Panes occupy consecutive full-width rows and the remainder
  flow through the selected columns; the global `z` editor previews both values
  transactionally, while `{`/`}` and `J`/`K` retain direct column/row sizing;
- `wide`, `narrow`, `all`, clock variants, and `single` remain complete presets,
  while the old `--grid`, `--layout`, `spotlight-wide`, and `spotlight-wide2`
  interfaces are removed;
- saved Dashboard presets use `ccuv.dashboard-presets/v2`; v1 presets are not
  migrated or loaded, but the first new save archives the original v1 file before
  creating a v2 collection. Malformed or unknown-schema files remain protected;
- the README now leads with ccusage Token visualization and groups optional
  DSH/WorkBuddy coverage and arbitrary Dataset metrics under later extension paths;
- the official WeRead Dataset update no longer offers grouped Ranking ranges that
  its source cannot serve.

## 0.3.4

`0.3.4` improves Dataset maintenance and custom-filter editing without changing
ccuv's default official-ccusage dependency or built-in Token semantics:

- Dataset refresh now checks managed official/GitHub installations for newer
  releases, shows current and candidate versions in the list and detail views,
  and reports unavailable and upgradeable counts;
- `u` upgrades the selected Dataset while `U` confirms and upgrades every
  detected candidate, continuing after individual failures;
- custom Dataset filters now update tab counts from the in-progress draft,
  use `C` to clear every filter, and use `1`/`2`/`3` to select the column count;
- the README documents optional `my-ccusage` native installers and the explicit
  `--ccusage-bin my-ccusage` selection required for DSH and WorkBuddy support.

## 0.3.3

`0.3.3` fixes Windows Dashboard interaction and makes Dataset diagnostics easier
to inspect without changing query or Token metric semantics:

- Windows redirected text output uses UTF-8, so emoji-backed clock overlays no
  longer fail under a GBK code page; Windows VT input also enables Dashboard
  mouse reporting and restores the prior console mode on exit;
- Pane adjustment supports double-click focus, cyclic previous/next selection
  with Left/Right or Tab, and topology-aware Up/Down selection while preserving
  arrows for scrolling text and error views;
- every Custom Dataset Pane now offers a selectable `L` request history shared
  with Overlay history navigation, and copies one safe protocol request plus its
  validated diagnostic without credentials or raw stderr;
- Dashboard preset management uses plain `P` rather than terminal-reserved
  Ctrl shortcuts, with controls, contextual help, and public documentation
  updated consistently.

## 0.3.2

`0.3.2` improves Windows terminal compatibility and tightens Dashboard, Dataset,
and preset interactions without changing data or Token metric semantics:

- Windows console input now normalizes arrows and related extended keys, enables
  virtual-terminal output where available, and supports native clipboard copy;
  Linux Wayland/X11 clipboard tools are supported alongside macOS `pbcopy`;
- animated Unicode row fallback now paints replacement content before erasing its
  old suffix, preventing framed Dashboard panes from visibly flashing when a
  Windows console cannot hide intermediate synchronized-output states;
- Dataset installation prompts handle editing consistently, distinguish GitHub
  connectivity failures, and show registered but unavailable Datasets with their
  readiness state and missing environment-variable names;
- Dashboard preset management uses `P` instead of a terminal-reserved Ctrl shortcut; list and layout
  selectors accept arrow keys, named presets accept timezone overrides, and saved
  presets retain language, timezone, and `ccusage-bin` while remaining compatible
  with existing preset files;
- language detection now consults an explicit override, Windows/macOS UI language,
  standard locale environment variables, and Python locale fallback; Chinese UI
  locales, including Traditional Chinese locales, use the available Chinese catalog;
- Overlay editing treats Backspace as deletion, uses `?` for editor help, and moves
  Overlay offsets with `h/j/k/l` in the Animation Pane Advanced page so arrows remain
  available for Pane navigation;
- Monitor `ranking` and `list` views now enable the `mole-cat` attachment by default,
  including newly inserted Monitor panes and all presets that use those views; temporal
  Monitor views remain animation-free.

## 0.3.1

`0.3.1` hardens cross-platform startup and small CLI failure paths, and replaces
the non-working DSH installation guidance:

- local timezone discovery now uses `tzlocal` before the existing Unix-oriented
  fallbacks, so Windows and other hosts without `/etc/localtime` can resolve an
  IANA timezone for date boundaries and copied commands;
- omitting the required `ccuv text` preset now reports the supported preset list
  through the same localized error path as an invalid preset;
- the README no longer recommends installing a pnpm monorepo through npm's Git
  dependency flow. It links to the pinned, unofficial
  [`Cookie-HOO/ccusage-dsh`](https://github.com/Cookie-HOO/ccusage-dsh)
  distribution, whose checksum-verifying installers provide native DSH-enabled
  builds for Windows, macOS, and Linux.

The DSH distribution remains separate from ccuv: this release does not add a
ccuv-native collector or change built-in Token metric semantics.

## 0.3.0

`0.3.0` makes Dataset extensions a first-class data-source capability and
unifies focused charts with the Dashboard runtime:

- the Dataset manager can register local commands, browse a signed official
  catalog, and install, update, or remove compatible GitHub release artifacts;
  installed sources are probed before use and remain explicit executable
  commands rather than in-process plugins;
- the new `ccuv.custom/v2` protocol supports multiple described Metrics,
  source-owned scalar values, historical charts and Ranking, custom Monitor
  observations, declared periods, grouping and partition dimensions, filters,
  warnings, and query snapshots, while legacy V1 historical Datasets remain
  supported;
- Dataset Panes can select and transactionally switch related Metrics, retain
  valid source-owned refresh behavior, and expose capability-aware controls and
  diagnostics without mixing observations or comparison facts across Metrics;
- Ranking gains grouped and partitioned results, source descriptions and links,
  scalar values, local search, copy actions, keyboard and pointer scrolling,
  responsive virtualized rendering, and clearer comparison and Top/Other
  behavior;
- `ccuv chart KIND` now launches every focused chart as a one-Pane Dashboard,
  sharing Pane lifecycle, controls, inspection, rendering, and refresh behavior;
  named user Dashboard presets can persist trusted local configurations and be
  managed from the terminal UI;
- terminal frame diffing, narrow-Pane layout handling, query coordination,
  project fallback refreshes, CLI typo guidance, headings, Help, and bilingual
  Dataset documentation received substantial correctness and usability work.

Compatibility notes:

- focused chart commands now live under `ccuv chart`—for example,
  `ccuv chart timeline` and `ccuv chart monitor`—instead of the previous
  top-level chart routes;
- Dataset V2 is an Alpha-stage protocol introduced in this minor release. Its
  source-owned Metric semantics are separate from ccuv's built-in Token metrics;
- Dataset commands and executable Overlay commands saved in Dashboard presets
  are trusted local automation and run when their configuration is loaded.

This release does not add a ccuv-native usage collector or change the meaning of
built-in Token metrics.

## 0.2.2

`0.2.2` fixes terminal animation repaint behavior and clarifies Dashboard Help
without changing token collection or token-derived metrics:

- animation, gallery, and Dashboard animation panes use safer atomic terminal
  paints with cursor cleanup, avoiding right-edge flicker on exact-width frames;
- Dashboard Help now separates its Historical, Monitor, and header intervals,
  explains their effective defaults and CLI-only configuration, separates
  scheduled-update coalescing from query limits, and consistently states its
  10-minute idle close behavior;
- opening Help while adjusting an Animation Pane no longer references an
  obsolete localization key.

No collector, custom-command, query-semantic, or token-metric capability is
added in this patch release.

## 0.2.1

`0.2.1` refines the animation-host and Dashboard interaction experience while
keeping token collection and semantics unchanged:

- animation catalog and gallery integration now follow the installed
  `term-animate` catalog, including the added clock animation;
- animation Overlays add run-local static context or trusted local command output.
  The shipped clock presets use a localized local-time status command at
  bottom-right by default;
- the default Dashboard preset is `wide-clock`, with an Analog Clock in its
  leading `spotlight-wide` Pane; `narrow-clock` retains its Digital Clock;
- Dashboard gains bounded session-only undo/redo, contextual Help, and deliberate
  keybinding and click-feedback refinements across Browse, Pane, and Dashboard
  adjustment modes;
- Dashboard shutdown handling now attempts to repair the case where a stalled
  session could only be exited with `Ctrl-C`. The mitigation remains under
  observation; the known-issues entry records its status.

These are presentation and interaction changes only: Overlay/animation deadlines
never introduce token queries, no collector is added, and no token-derived metric
changes meaning.

## 0.2.0

`0.2.0` makes terminal animation a first-class presentation capability while
keeping ccuv's token data contract unchanged:

- `ccuv animate` runs a provider-free standalone animation, and ccuv-owned
  `--gallery` browsing compares the available styles without delegating to an
  external CLI;
- Dashboard accepts explicit animation Panes and adds the `wide-clock` and
  `narrow-clock` presets, each with an independently owned clock Pane;
- Monitor `ranking` and `list` gain an opt-in animation attachment. It is
  disabled by default, begins only after a comparable accepted interval, and
  uses accepted token deltas only for state-aware activity; repaint deadlines
  never issue usage queries;
- project attribution and `ccusage` provider handling are more conservative
  and reliable for path-backed identities, with matching data-view coverage;
- terminal interaction and transient feedback behavior were refined across
  standalone and Dashboard views.

Animations are presentation-only: they do not add a collector, change token
semantics, or introduce a ccuv-native DSH data source.

## 0.1.3

`0.1.3` refines the Alpha interaction and presentation contracts:

- historical ranges, Monitor query scopes, copied commands, and forwarded `ccusage`
  queries now use the host machine's local natural date; `--timezone` is no longer
  accepted, so users who relied on a different IANA boundary must run ccuv on a
  host configured for that local date;
- command, full-command, Markdown-table, and JSON inspection pages now scroll
  complete rendered text with Up/Down, `h` (top), and `e` (end); notices and
  controls remain fixed, and copying always retains the complete payload;
- the existing Monitor `cumulative-bars` presentation now uses clearer
  day/granularity titles, centered local-time labels, adaptive bar widths,
  responsive legends, deterministic Dashboard Demo warmup, and README examples;
- removed the redundant notice emitted when all groups already fit within
  `--top` and therefore no Other series is needed.

This release does not reconstruct historical intraday data or add any collector
integration.

## 0.1.2

`0.1.2` adds a Monitor-only view of retained token increments by local time of
day:

- `cumulative-bars` projects accepted Monitor samples into local calendar-day
  token bars instead of TPM, with existing Total, Agent, Model, and Project
  grouping plus full-day Top/Other selection;
- Monitor adjustment adds Today/Yesterday and hourly/30-minute bucket controls.
  These reproject retained samples without rebaselining the observer or changing
  the sampling cadence;
- distribution buckets retain full, partial, and unobserved coverage states,
  distinguish observed zero from missing observation data in table/JSON output,
  preserve sampling/reset gaps, and handle local DST fall-back days;
- Monitor table and JSON views expose aware bucket bounds, selected day and
  granularity, token-unit values, coverage, and the existing bounded project
  display provenance fields;
- standalone and Dashboard Monitor controls, renderer behavior, English and
  Simplified Chinese usage guidance, and regression coverage were aligned around
  the new view;
- Dashboard's `z` layout chooser now keeps fixed-capacity layouts visible but
  marks choices that cannot fit the current Pane count as unavailable, and
  navigation skips those choices.

This is observed, in-memory Monitor history only. It does not reconstruct
intraday history from historical providers or add a collector integration.

## 0.1.1

`0.1.1` improves project attribution safety, interactive reliability, and
project-oriented inspection:

- safer project presentation that never reconstructs opaque Claude identifiers as
  filesystem paths, with conservative Claude–Codex Name aggregation, clearer
  Agent-qualified Exact labels, and improved incomplete-attribution notices;
- project-grouped Monitor support for `--project-aggregation name|exact`, while
  preserving exact counters and deltas before display projection;
- bounded aggregation provenance in project Markdown and JSON data views through
  chart-matching `display_project` labels and payload-local `merge_group` values;
  Ranking expands Name groups into safe contributor rows, while `Other` remains
  aggregate-only;
- complete, case-insensitive matching for Agent, Model, and Project selectors,
  with one normalized lower-case model identity across filtering, aggregation,
  Monitor counters, and display;
- clearer candidate query, refresh, and partial-result states, including
  width-aware active-filter summaries in historical views, Monitor, and the TUI;
- recovery-oriented handling for recognized transient `unified_daily`
  local-database failures: accepted views remain available when possible and UI
  notices provide a sanitized retry/next-refresh path without exposing stderr;
- automatic return from standalone and Dashboard adjustment modes after three
  minutes without keyboard or mouse interaction; open filter drafts cancel with
  the same semantics as `Esc`;
- updated English and Simplified Chinese usage, design, README, and known-issues
  guidance.

`merge_group` is deterministic only within the current data payload; it is not a
durable project identifier. Its contributor rows are bounded display provenance,
not a raw-record or filesystem-path export.

## Deferred collector integration

A subsequent minor release may integrate the npm-packaged `ccuv-collector` once
its package and JSON protocol are stable. That integration will use a
collector-owned, opaque agent identity and provenance contract.
