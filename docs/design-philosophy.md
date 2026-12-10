# Design Philosophy

This document records the stable product concepts and design constraints of `ccusage-viz`. Command syntax, defaults, complete key maps, and Preset parameters belong in user documentation; implementation and release sequencing belong in design specifications and the roadmap.

## Guiding principles

These principles summarize the constraints below; the corresponding sections define their precise rules and exceptions.

1. **Respect facts and analytical boundaries.** Do not infer metrics unsupported by a source, treat unknown as zero, or present obsolete results as current. Filtering, comparisons, and display projections keep explicit data semantics.
2. **Make ownership explicit; avoid implicit effects.** Sources provide facts, charts interpret them, and Dashboard composes and runs them. Settings affect only their owned scope; presentation work does not initiate data queries.
3. **Keep choices simple and compositions useful.** Provide practical defaults and avoid redundant choices. Presets are editable starting points; composition, topology, and appearance changes preserve each chart's analytical contract.
4. **Make interaction direct and state truthful.** Ordinary adjustments take effect promptly; only complete-input or coordinated choices require drafts. Controls and help match the active context, and asynchronous work does not disguise effective state.
5. **Keep parts independent and the whole stable.** Panes independently accept results, handle failures, and adapt to space. Slow work is not a completion barrier; optimization and degradation never sacrifice data correctness or silently rewrite user configuration.
6. **Explain and reproduce configuration, not execution.** Inspection explains current content; commands and presets reproduce effective configuration. Query results, playback progress, drafts, and transient errors are not replayable configuration. Executable local sources require explicit trust.
7. **Layer documentation and keep contracts consistent.** The summary explains trade-offs, detailed principles record constraints, architecture describes implementation, and user guides describe operation. Layers and translations stay aligned; historical decisions and plans are not current capabilities.

## Product boundaries and forms

1. **Built-in token analytics express token consumption and directly supported derivatives only.**

   Built-in token analytics express token consumption and directly supported derivatives; TPM is their rate metric. They do not infer cost, monetary estimates, call or request counts, quotas, QPM, or rate limits from token counts. V2 Datasets may separately declare non-token metrics, units, and capabilities backed by their sources. Such metrics do not redefine built-in token analytics or authorize inferred financial or quota data.

   Provider-free animations, clocks, and their Overlays are presentation resources, not token analytics. They may show static context, local-time state, or trusted local-command output, but they neither create a token metric nor query a Provider.

2. **Focused charts and multi-Pane compositions share one Dashboard host.**

   Every interactive chart interface is a TUI. A focused Timeline, Calendar, Stack, Ranking, or Monitor command creates a one-Pane Dashboard, not an independent standalone chart host. Dashboard also composes independently configured Chart, Animation, and Empty Panes. Animation is a playback surface rather than a Token chart; it may own a declarative Overlay source and transient playback state.

3. **Composition preserves each Chart Pane's data and chart semantics.**

   Focus, placement, ordering, and switching must not change a chart's time or metric contract. Dashboard owns historical refresh and Monitor sampling cadence. Copying a Pane as a focused chart command materializes the applicable Interval. Animation Panes have neither data cadence nor a Provider lifecycle: the host owns their playback clocks and repaint deadlines.

## Configuration ownership

1. **Dashboard settings control only the scope they explicitly own.**

   Configuration ownership has three categories. A setting affects only its category and never rewrites another through implicit inheritance.

   | Independent Dashboard setting | Scope | Pane behavior |
   | --- | --- | --- |
   | Topology, Weights, focus, Pane order | Dashboard geometry and navigation | Not part of Pane configuration |
   | Controls | Dashboard session shell | Panes own no local Controls state |
   | Dashboard Theme and Style | Shell, Header, and Summary | Does not change Pane Theme or chart Style |
   | Header Style, Summary period, and Header Interval | Dashboard Header presentation and cadence | Does not change Pane Density, Scope, Granularity, or cadence |

   | Uniform Dashboard setting | Effect on Panes |
   | --- | --- |
   | ASCII | Shell and every Pane use basic characters without color |
   | Real or Demo source mode | Summary and every Pane use one source mode |
   | Demo Size | Demo Summary and every Pane use one scale |
   | Refresh Interval | Drives historical Panes; a Pane owns no local refresh cadence |
   | Sampling Interval | Drives every Monitor Pane; a Pane owns no local sampling cadence |
   | Timezone | Resolves chart dates uniformly; a Pane cannot override it |

   | Independent Pane setting | Ownership boundary |
   | --- | --- |
   | Time range and Filters | Each Pane defines its own Data Scope |
   | By, Top, and Other | Each Pane defines its own analysis and visible series |
   | Theme, Style, Density, and Legend | Each Pane defines chart presentation; Theme does not inherit Dashboard Theme |
   | Chart-specific settings | Belong only to the corresponding Pane |

   Chart Pane fragments do not contain host-owned settings such as Demo mode, Interval, ASCII, Timezone, or refresh cadence. Animation Pane fragments may additionally carry their declarative Overlay source and presentation settings. Focused commands supply host context for a one-Pane Dashboard. Every Pane must remain independently explainable; copying a Chart Pane as a focused command materializes the necessary host-owned context.

2. **Command Overlays are bounded trusted-local presentation work.**

   An Overlay has exactly one source: static text or a command. A command Overlay runs through the local shell with stdin disabled, a bounded execution time and output, sanitized display text, and bounded run-local result history. It inherits the environment visible to ccuv at launch, so the command and its execution environment are trusted-local input. Its execution and repaint deadlines are host-local presentation work: they never create a Token query or alter Provider scheduling.

3. **Process context is not Pane configuration.**

   Language, the `ccusage` executable, query timeout, and Provider execution environment apply uniformly within the process and are not Pane-overridable settings.

## Data scope and analytical semantics

1. **Time and Filters define Data Scope together.**

   Time range and Agent, Model, and Project Filters determine the data used by both chart and Summary. Selections use OR within a dimension and AND across dimensions. Candidate values for each dimension depend only on time range; dimensions do not narrow one another.

2. **By, Top, and Other do not change Data Scope.**

   By reorganizes scoped data into visible series, Top truncates those series, and Other controls whether excluded series are combined. Summary always aggregates the complete Scope. Other never consumes a Top slot and is always last. When Ranking hides Other, its title exposes `Top N · X% of total`; showing Other restores full Scope coverage and omits the share.

3. **Display range and comparison Coverage are independent.**

   Display range determines chart dates. Comparison Coverage supplies Summary baselines only. The Component owns accepted comparison facts, Coverage, and supplemental state. Continuous Hosts render applicable uncovered comparisons as `??` and query only missing intervals: adjacent gaps may merge, while disjoint baselines remain separate rather than expanding into one continuous query. A successful empty covered interval is numeric zero; supplemental failure retains `??` and adds a local Notice.

4. **Rolling and fixed date modes make different promises.**

   Period defines a rolling range whose bounds advance with natural days in the selected timezone (defaulting to the host's local IANA timezone). Day periods are trailing windows including today; calendar periods align to natural boundaries and end today. A trailing span that does not need calendar alignment can be expressed in days.

   Supplying Since or Until selects fixed-date mode; Until alone is invalid, while Since alone resolves its end to today's date in the selected timezone at startup. Every fixed-date view presents the resolved start and end dates explicitly, including a lone Since; it does not use a special since-to-date title. Fixed boundaries never advance during the session: an included current day may continue accumulating, but after midnight in the selected timezone the range remains on that original date and becomes fully historical. Granularity is independent of the date mode and may be adjusted without changing the range. Supported periods and defaults belong in the [user guide](usage.md); the native Dashboard Header's timezone-alignment exception is recorded in [known issues](known-issues.md).

5. **Historical Ranking and observed Monitor Ranking share visual grammar only.**

   Historical Ranking orders accumulated token consumption over a date range. Monitor Ranking orders only the newest valid cumulative sample pair: Total and Model express TPM calculated from actual monotonic elapsed time, while Agent and Project express that pair's Token delta. Historical Ranking and Monitor Ranking both support `list`: compact label/value rows without ordinal or bar encoding, retaining markers only where applicable. Retained Timeline history does not redefine or repopulate the current Ranking value. The two Ranking forms do not share a time or metric contract. Monitor's temporal `cumulative-bars` view is a separate calendar-day Token accumulation view, not an encoding of current observed Ranking. Animation and Monitor-attachment playback are presentation only: they do not query data or advance observations.

6. **Project names are safe display projections, not identities.**

   Timeline and Ranking treat opaque Claude IDs only as hyphen-separated tokens. Before Top or Other selects visible entries, they remove the deepest prefix proven shared within each branch of the complete post-filter token tree. Tokens have no path or quality semantics; a suffix must only be non-empty and unambiguous. An ID without a proved shared prefix displays its complete opaque identifier, never a decoded filesystem path. Timeline and Ranking may update the process-local cache, which retains the shortest safe suffix actually produced by a proven removal. Monitor may read that cache but never writes it. These rules never change raw project identity, token attribution, selector membership, aggregation keys, or Claude–Codex pairing.

   Every project chart defaults to Name aggregation: it conservatively merges only a proven Claude–Codex pair and displays an agent-free label. Exact aggregation keeps source projects separate and always displays their Agent. Monitor preserves exact counters and deltas upstream, applying either display grouping only after sampling.

7. **Inspection normally reflects the rendered chart model, with bounded provenance.**

   Markdown and JSON data views serialize the displayed project name as `display_project` and expose `merge_group` for every project view. A non-empty `merge_group` is a deterministic, payload-local explanation of a real cross-Agent Name merge; exact or unmerged rows use no group. Project Ranking additionally expands a displayed cross-Agent aggregate into safe source contributor rows so users can audit its membership and arithmetic. This remains a narrowly bounded explanation of automatic aggregation: it must not expose raw records, paths, or become a general export surface.

## Data consistency and asynchronous results

1. **`??` means that required data is unknown, never a real zero.**

   Required values become unknown as soon as a committed change invalidates them, including during debounce, pending execution, or active execution. Only affected values become unknown; presentation-only changes and values recomputable from accepted data remain available. Applicable uncovered comparisons retain `??` while pending or after supplemental failure, with a separate Notice explaining failure. Unavailable capabilities, inapplicable fields, and other errors require explicit presentation rather than an ambiguous placeholder. A successful empty interval is numeric zero only when authoritative Coverage confirms it.

2. **A new generation is needed only when requirements cannot be satisfied locally.**

   Candidate configuration and visible structure update immediately. Presentation changes repaint; changes fully supported by accepted facts reprocess locally. Replacement data work invalidates the old generation; supplemental comparison gaps follow their own coverage lifecycle. Repeated adjustment must converge on one internally consistent state.

3. **Only current results may update component state or Coverage.**

   Obsolete completions cannot overwrite the latest candidate state, update its Coverage, or clear its placeholder. Each component independently owns its generation, Coverage, observer, success time, and error state.

4. **Continuous TUIs permit eventual completion.**

   Focused and multi-Pane Dashboards may temporarily show `??` and fill it as current results arrive. Explicit refresh and committed-configuration work remain independent of periodic scheduling.

## Presentation and visual semantics

1. **Density controls information outside the narrow chart.**

   Density has four ordered values: `minimal`, `compact`, `full`, and `detailed`. Minimal retains identity, chart, and compact live state without a summary or audit. Compact adds the current filtered-Scope token value and active Filter-dimension count without comparisons or audit. Full adds applicable period comparisons and observed metrics without the passive runtime audit footer. Detailed adds that same complete content plus Host-supplied runtime audit. Ranking initially uses Full in both focused and Pane entry paths, unless explicitly overridden. Other focused charts initially use Detailed; other new Panes use Compact. Presets may explicitly choose different densities. Dashboard has no global chart Density.

2. **Theme, Style, and Density each have one responsibility.**

   Theme controls semantic color. Style controls the current object's visual grammar. Density controls information volume. Dashboard Style specifically controls borders, separators, spacing, and focus emphasis; it does not propagate into Pane chart Style. Style choices should be minimal and nonredundant: each expresses a distinct useful visual grammar, not a duplicate of Theme or Density.

3. **Summary uses one metric and comparison grammar across product forms.**

   Focused and composed Chart Pane Summaries calculate and present built-in Token values and comparisons consistently from their chart's filtered Scope, before By, Top, and Other projection. The independent Dashboard Header Summary owns unfiltered data and Coverage and never inherits Pane Scope. Identity, Summary, and runtime status remain distinct information. A fixed date range has no inferred range-outside comparison baseline.

4. **Controls and Notices are independent of Density.**

   Controls are a session-level interaction shell and may be hidden to reclaim space. Notices required to interpret the output correctly must not disappear merely because Density is low. In Dashboard, each Notice remains in a bounded band inside its source Pane; Notices are neither globally aggregated nor deduplicated, and one Pane cannot consume another Pane's space.

5. **Dynamic TUI is the primary experience, with deliberate fallbacks for other environments.**

   Continuous, runtime-adjustable TUI views are the product experience; there is no public Watch, no-Watch, or Pause mode. ASCII provides an explicit compatibility path for constrained terminals. Capability checks must fail clearly and recommend a supported path rather than silently changing user configuration. Exact flags, conflicts, terminal requirements, and fallback behavior belong in the [user guide](usage.md).

## Interaction principles

1. **CLI establishes initial state; TUI provides what-you-see-is-what-you-get adjustment for frequent changes.**

   Users may supply initial configuration through the CLI or enter the TUI from a default command and adjust visually. Runtime entry points cover product settings that users may compare or change repeatedly during a session. An adjustment must immediately represent the effective state and remain reproducible through a copied command.

   **Exception:** Settings that normally remain stable during a session, require open-ended string input, change the entire data lifecycle, or belong to the execution environment are CLI-only and do not appear in runtime adjustment. These include ASCII, real or Demo source mode, Language, the `ccusage` executable, query timeout, and Provider execution environment. Dashboard ASCII and source mode still apply uniformly to the Summary and every Pane and cannot be overridden by a Pane. Actual rendering, Full Details, or Full Command may expose these effective values for inspection, but the settings surface does not show read-only controls. Demo Size is a presentation scale within Demo mode and remains runtime-adjustable there.

2. **Runtime-adjustable configuration uses explicit modes; exceptional execution intent uses flags.**

   A persistent, copyable setting whose states users compare or change at runtime is expressed as a valued CLI mode even when it currently has only two states. The CLI, TUI, status display, and copied command share the same concepts and canonical values. This keeps commands self-describing without requiring users to remember defaults or translate between a TUI state and a positive or negative flag. For example, Weekdays and Other use `show | hide`, while Stack Cache uses `combined | split`. Compact commands may omit default modes; Full commands state every effective mode explicitly.

   **Exception:** A conspicuous capability choice or execution-lifecycle exception that is normally absent may remain a flag when its presence fully expresses the intent and it is not an ordinary runtime-adjustable setting. ASCII is one such exception. A deprecated compatibility flag is not a current product surface: it is neither promoted in user documentation nor used by copied commands. Mode consistency must not create redundant controls for behavior already owned by a higher-level setting such as Density, Style, or topology.

3. **Quick and Advanced reveal capability progressively.**

   Quick and Advanced are divided by usage frequency rather than an internal distinction between data and appearance. Quick covers Data Scope, analysis, and primary presentation in common analytical workflows. Advanced contains infrequent, precise, or conditional controls. Both operate on the same immediate configuration, and contextually meaningless options are omitted rather than shown disabled.

   Chart Pane adjustment combines chart-specific controls with Dashboard management. Dashboard-global adjustment has one page and no Pane-specific actions. Animation and Empty Panes expose only their applicable controls, not chart data settings. Text inspection is read-only: configuration and lifecycle edits require returning to Chart view. Finishing adjustment preserves already-effective changes; only an active adjustment session has an inactivity timeout. Narrow terminals omit complete low-priority action units and report how many remain available by keyboard. Complete key maps and page contents belong in the [user guide](usage.md).

4. **Finite choices preserve and truthfully display any valid startup value.**

   The CLI may accept a wider range of valid values than the TUI's common choices. The TUI must preserve and display the current concrete value without labeling its origin, and opening, browsing, or leaving settings must not snap it to a choice. If the value is in the common sequence, adjustment continues from it. Otherwise, the first explicit adjustment enters the sequence at its first value, after which adjustment cycles through common choices only. Copied commands always reflect the current effective value. Equivalent settings follow this rule in focused and multi-Pane Dashboard contexts.

   **Exception:** Topology Weights adjust directly from the current integer proportions rather than restarting from a preset sequence. Free-form or execution parameters without a runtime entry are also outside this rule.

5. **Configuration takes effect immediately unless a valid value requires a draft.**

   Most settings commit on each adjustment. Visible configuration and locally derivable data update at once. Enter and Escape leave an ordinary settings surface without saving, discarding, or rolling back already-effective changes. Direct Weight adjustment follows this rule.

   **Exception:** Operations requiring complete input or a coordinated choice use isolated drafts, including Filter, Overlay source editing, Pane Replace/Add, and topology. Enter commits a valid complete draft; Escape cancels only that child operation. Dashboard `z` edits Columns and Spotlight transactionally with live preview, preserving Pane identities, order, focus, accepted facts, Monitor history, and lifecycles. Compatible Weight vectors survive; only an axis whose band count changes loses incompatible Weights. There is no public Grid, Layout, or Auto chooser. Replacement and insertion apply once a valid selection is complete. Pane replacement immediately installs the new lifecycle and retires the old Pane; subsequent query failure belongs to the new Pane. Related-Metric switching is a separate transaction that retains the prior Metric until a valid target result is accepted. A second confirmation is reserved for destructive, difficult-to-reverse, or unclear consequences. Exact keys and flows belong in the [user guide](usage.md).

6. **Committed configuration and displayed data must describe the same state.**

   A committed change updates visible configuration immediately. If accepted facts cannot satisfy its requirements, obsolete replacement work is invalidated, affected values display `??`, and a refresh intent is created. A short trailing debounce may replace repeated intermediate refreshes with one request for the latest state, but it must not delay required invalidation, placeholders, or generation changes. Enter or Escape leaving an immediate settings surface flushes a refresh intent still waiting in the debounce window.

   Only affected values become unknown. Presentation-only changes require only repaint; changes fully computable from accepted data reprocess immediately; changes requiring new data use `??` until the current generation is accepted. Obsolete completion cannot restore stale values or clear the placeholder. Explicit manual refresh and committed-configuration work remain independent of periodic scheduling.

7. **Keys express scoped, stable concepts.**

   `m` means modify the selected Pane in focused or multi-Pane Dashboard browse mode. A primary click selects or arms a Pane; double-click enters Pane adjustment. While adjusting, double-clicking another Pane transfers focus. `d` opens Dashboard-global settings. For an ordered finite selector that presents a lowercase/uppercase pair, lowercase advances, uppercase reverses, and both directions wrap. This applies to periods, historical granularity, theme, style, Pane views, and Dashboard Header summary scope.

   **Exception:** Capitalization is not a generic reverse rule. `N` and `n` deliberately insert before or after the focused Pane; `u/U` remain undo/redo; `H` is Dashboard Header presentation; `L` is custom diagnostics or animation history; `P` opens the preset manager in chart browse mode and reverses period selection during Pane adjustment. Other controls remain lowercase-only unless their active footer explicitly presents a directional pair.

8. **Non-text directional surfaces support both arrow keys and `hjkl`, except when one set already owns navigation at that scope.** Animation Overlay offset uses `hjkl` in its Advanced adjustment page so arrow keys remain available for Pane navigation.

   A navigation or adjustment surface that is not a text editor must also accept `k`, `j`, `h`, or `l` respectively and perform the identical state transition. Controls may combine both key sets in space-sensitive guidance, but the two entry paths must never differ in boundaries, cycling, or confirmation behavior. Text editors retain their own text-entry contract.

9. **Help is contextual, read-only evidence of the active surface.**

   Help reflects the current mode, page, Pane kind, dialog, editor, and history surface rather than restating a fixed global key map. It does not mutate configuration or create work, and its content must remain aligned with the controls currently available.

10. **Responsibility boundaries prevent semantic confusion rather than useful multiple entry points.**

   Focused and multi-Pane Dashboards share terminology, ordering, state representation, and adjustment behavior, but each operation appears only where its target is unambiguous. Multiple entry points are valid when they express the same intent and produce the same result. One interaction concept must not silently change another; for example, changing Granularity does not change Period.

11. **Startup-blocking configuration errors should be actionable, not speculative repairs.**

   Startup configuration is validated before entering the TUI. Diagnostics identify the invalid input or violated constraint and may provide supported guidance. They must not imply a general automatic repair guarantee or fabricate user intent. Runtime data, Provider, terminal-space, and no-data conditions are distinct from configuration validation.

12. **Inspection shows content before enabling copy.**

   Generic copy belongs to displayed inspection content; Custom Ranking may provide dedicated copy markers for explicit entries or groups. Non-Chart views such as Command, Markdown Table, and JSON identify both the current content and the next view, and copy always captures the complete current content.

   **Exception:** Dashboard-global inspection offers compact and full commands only, not cross-Pane Markdown or JSON. Each Pane owns its own `v` view cycle across Chart, Command, Full Command, data table, and data JSON. Dashboard does not provide a temporary terminal text-selection `c` mode; ordinary xterm mouse reporting remains enabled for Pane selection and is restored during terminal cleanup.

## Dashboard layout and sizing

1. **Columns and Spotlight define topology; Weights describe relative size within it only.**

   `columns` fixes the number of ordinary Pane columns while allowing trailing empty cells. The first `spotlight` Panes each occupy a consecutive full-width row; remaining Panes flow left-to-right below them. Pane order therefore determines spotlight identity.

   A positional Preset is a complete launch template containing Pane order, presentation, topology, and optional Weights. Topology remains independently overrideable with `--columns C --spotlight N`. Runtime `z` opens one transactional editor with live preview: Up/Down selects a field, Left/Right adjusts it, Enter commits once, and Escape cancels. It preserves Pane identity, accepted data, configuration, Monitor history, and lifecycle state; only an axis whose band count changes loses its incompatible Weights.

   Full-command copying expands the current Pane list and emits the current topology rather than the source Preset, reproducing the actual session instead of reinserting a template. Commands record applicable positive integer Weights, never terminal-dependent absolute dimensions. No terminal pixels are reverse-engineered.

2. **Panes share column proportions and per-row heights.**

   A width adjustment changes the selected ordinary Pane's shared logical column; it is a no-op for a full-width Spotlight Pane. A height adjustment changes its logical row or band. `{`/`}` adjust width, `J`/`K` adjust height, and `+`/`-` remain chart Top controls. A low-total Weight vector expands deterministically to a minimum 24-share pool before adjustment; a larger explicit vector remains exact. Each adjustment then transfers exactly one share against the next logical band, using the preceding band at an edge, without reducing the active integers. Copied commands reproduce those exact positive integer Weights. Each Spotlight Pane owns a full-width logical row: `J`/`K` adjust its row Weight and width adjustment is a no-op. Reordering swaps content without changing geometry or Weights; the first N Pane list entries determine Spotlight identity, independently of interaction focus. Insertion preserves columns and adds only necessary rows; deletion removes only wholly empty trailing rows. Arbitrary coordinates, overlap, per-cell topology, pagination, and Pane scrolling are not supported.

3. **The Safety Minimum protects correctness, not comfortable readability.**

   Dashboard applies a small uniform floor that prevents invalid geometry while preserving identity, focus, and a compact diagnostic. Explicit topology and Weights are not blocked merely for falling below a recommended visual size; sparse Ranking and Monitor Ranking may remain useful in small areas.

4. **A Renderer adapts and degrades inside its own Pane.**

   A Renderer may reduce labels, ticks, decoration, or visible rows according to space. It shows a local space notice only when meaningful output is impossible. One Renderer's requirements must not trigger global reflow.

## Dashboard scheduling, execution, and repainting

1. **Dashboard uses two fixed Tick sequences.**

   Refresh Tick offers work to historical Panes. Sampling Tick offers work to Monitor Panes. The independent Header Summary has its own cadence. Their session baselines do not move because of execution duration, success or failure, or manual refresh. Changing one Interval rebuilds only its corresponding sequence.

2. **Data-affecting adjustments complete the latest state after a debounce.**

   A setting takes effect immediately. Content computable from accepted facts updates at once without a replacement generation or query. Only unmet requirements invalidate replacement work as needed, show affected values as `??`, and offer a refresh opportunity after a short trailing debounce. Continued adjustment resets the debounce, preventing queries for intermediate states. A fixed Tick or manual refresh that occurs first satisfies and cancels the pending debounce without moving Tick baselines.

   **Exception:** Presentation-only changes and adjustments fully computable from existing data schedule no query; changing an Interval only rebuilds its Tick sequence.

3. **A shared trigger is not a shared completion barrier.**

   Every component independently starts, completes, fails, validates generation, and accepts results. A slow Pane does not delay another Pane, and a Tick never waits for the class to finish as a group.

4. **A slow component keeps at most one Pending opportunity.**

   When another Tick arrives during execution, the component starts no overlapping work and records one Pending flag. Completion services it immediately. Multiple missed Ticks do not queue. An Interval shorter than sustainable execution may cause continuous querying; this is an observable configuration outcome, not something the system silently corrects.

5. **Execution Coordinator reduces physical work without merging business state.**

   Summary and Panes produce logical requests carrying owner, generation, trigger, logical plan, source mode, and execution options. The Coordinator deduplicates strictly identical in-flight physical queries and may share a common Monitor raw snapshot that the product has explicitly proven safe, then delivers immutable results independently to each owner.

   **Exception:** The Coordinator currently does not union date ranges or differing Filters, create Provider field supersets, reuse completed stale results, or delay Ticks to collect a batch. A Provider-specific implementation may perform advanced optimization only through explicit coalescing and distribution contracts. Interval semantics always remain outside the Coordinator.

6. **Automatic updates submit a complete logical Frame.**

   Every result produces a complete Frame that is compared with the previous Frame before changed terminal rows are written. Components may update as their own results arrive, but no partial physical write may bypass Frame state.

7. **Refresh includes the reconciliation and repaint required by its results.**

   `r` always refreshes the current data-bearing context. Sorting, derived computation, and full repaint caused by refreshed data are consequences of that same operation, not separate re-sort or repaint commands. A Dashboard manual refresh gives the Header and Chart Panes an immediate refresh opportunity, invalidates the paint cache, and covers the full Dashboard. Resize automatically recomputes all geometry and clears obsolete regions without requiring a data query. Animation playback, Overlay execution, and Monitor-attachment repaint use their own host-local deadlines rather than this data-refresh operation. Full repaint does not imply an unconditional terminal clear.

   A Monitor baseline, sampling gap, data-affecting reconfiguration, or counter reset clears the separate current observation until the next valid sample pair; retained Timeline history remains available and discontinuities remain Gaps. A built-in Monitor attachment uses accepted delta state for active/idle projection, while Custom Monitor uses the latest accepted source-owned observation total. Attachments may repaint idle scenes without advancing observation or starting a query. Focused charts use the same host-owned refresh and sampling model.

## Reproducibility and documentation boundaries

1. **Effective configuration must be reproducible as a command.**

   Copying Dashboard expands the actual topology, Weights, Panes, and global settings. Copying a Pane produces an executable focused chart command and materializes the applicable Dashboard Interval. Compact commands omit defaults; full commands state effective configuration explicitly.

2. **Presets are recommended starting points and editable compositions, not runtime topology choices.**

   A Preset supplies a complete initial Dashboard template. Named built-in and saved Presets reject appended Panes and accept only the explicit startup override allowlist in the [user guide](usage.md#dashboard-startup-and-composition). Unnamed `--empty` may start without an explicit Pane, retaining supplied fragments and padding with Empty Panes. Named `--empty` replaces every template Pane, including clocks, without modifying the saved template.

   Presets recommend useful starting compositions; the gallery invites removal, replacement, and rearrangement into a personal Dashboard. Runtime `z` changes geometry only, not template content. Copying expands the actual state rather than relying on a source Preset name. Exact templates, settings, and allowed flags belong in the user guide.

3. **Presentation configuration is reproducible; execution state is transient.**

   Animation Theme/Style and declarative Overlay source, position, offsets, and display settings are configuration: they copy with their Pane and persist in saved Presets and configuration history. Playback position, current focus, Controls visibility, inspection view, editor drafts, transient errors, and command-result history are run-local and do not enter copied commands or saved Presets.

4. **Undo/redo is bounded session navigation, not persistence.**

   `u` and `U` undo and redo Dashboard configuration edits through a bounded, session-local history; a new edit after undo replaces the redo branch. History restores Dashboard-state-represented composition and settings, including declarative Overlay source, position, offsets, and display settings. It does not restore drafts, playback position, focus, command results or command-history state, Provider results, or chart facts; the history itself never enters copied commands.

   Named user Presets are a separate persistence boundary using schema `ccuv.dashboard-presets/v2`; v1 collections are not migrated. Saved executable Dataset sources and command Overlays remain trusted-local inputs. Saving or loading a Preset does not verify or sandbox its executable sources; users must explicitly trust them. Persistence details belong in the user guide.

5. **Design philosophy records stable constraints only.**

   Complete CLI spelling, option matrices, key maps, Preset contents, and operating examples belong in user guides. Component interfaces, state machines, and test criteria belong in formal design specifications. A new feature should fit one of these principles; any necessary exception must state its boundary explicitly.

6. **Documentation is layered by depth and kept consistent in one maintenance pass.**

   The README builds first-contact understanding through natural explanations and a small product map. Architecture documents define implemented ownership and runtime boundaries, while design philosophy explains stable principles and reasons. Formal design specifications preserve decisions and test criteria; the roadmap describes planned work only. English and Simplified Chinese documents must describe the same contracts, and changes to terminology, defaults, or ownership are reconciled across these layers rather than deferred.
