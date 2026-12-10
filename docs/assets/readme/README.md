# README screenshots

This directory is the shared image location for the English and Simplified
Chinese READMEs. Both landing pages use these exact names and paths.

**Pending 0.4.3 asset refresh:** this documentation pass updates capture recipes,
not image pixels. Existing `dashboard-wide-clock.png`, `dashboard-narrow-clock.png`,
and `dashboard-all.png` may show the previous Pane composition/proportions and
must be recaptured before treating them as previews of the new defaults.

## Dashboard presets

| File | Used for | Command represented |
| --- | --- | --- |
| `dashboard-wide-clock.png` | Default Dashboard: two columns beneath a spotlight digital-clock Pane with time-state overlay | `ccuv dashboard` / `ccuv dashboard wide-clock` |
| `dashboard-narrow-clock.png` | Narrow Dashboard with a digital-clock Pane | `ccuv dashboard narrow-clock` |
| `dashboard-wide.png` | Balanced 2×2 Dashboard overview | `ccuv dashboard wide` |
| `dashboard-narrow.png` | Compact, vertically focused Dashboard | `ccuv dashboard narrow` |
| `dashboard-all.png` | Broad Dashboard gallery | `ccuv dashboard all` |
| `dashboard-spotlight-wide.png` | Dashboard with Timeline in the leading full-width row | `ccuv dashboard wide --spotlight 1` |
| `dashboard-spotlight-wide2.png` | Dashboard with Timeline and Stack in consecutive full-width rows | `ccuv dashboard wide --spotlight 2` |

The `dashboard-spotlight-wide*.png` filenames are retained asset names, not current
preset names; their recipes use topology flags. Regenerate against these recipes
rather than treating older screenshots as evidence of current defaults.

## Focused charts and standalone animations

| File | Used for | Command represented |
| --- | --- | --- |
| `standalone-calendar.png` | Calendar heatmap | `ccuv chart calendar` |
| `standalone-ranking.png` | Project ranking | `ccuv chart ranking --by project` |
| `standalone-stack-composition.png` | Token-composition Stack chart | `ccuv chart stack` |
| `standalone-stack-cache-split.png` | Stack chart with cache reads and creation separated | `ccuv chart stack --cache split` |
| `standalone-timeline-14d.png` | 14-day Timeline trend | `ccuv chart timeline` |
| `standalone-timeline-13mo.png` | 13-month Timeline trend | `ccuv chart timeline --period 13mo` |
| `standalone-animation-gallery.gif` | Animation-style gallery | `ccuv animate --gallery` |
| `standalone-monitor-throughput.png` | Observed Monitor throughput window | `ccuv chart monitor --style line` |
| `standalone-monitor-cumulative-bars.png` | Monitor local-day cumulative token distribution | `ccuv chart monitor --style cumulative-bars` |
| `standalone-monitor-ranking.png` | Monitor grouped ranking | `ccuv chart monitor --by project` |
| `standalone-monitor-list.png` | Monitor process/list detail | `ccuv chart monitor --style list` |
| `standalone-monitor-animation.gif` | Default Mole Cat attachment beneath Monitor ranking or list data | `ccuv chart monitor`; adjust with `m`, then `a`, then `s` |

Before committing a replacement, inspect it at native size. It must be legible
and settled, with no clipping, shell prompt, dependency-install prompt, error,
loading state, local path, or private usage data. Keep static images as PNG and
intentional motion captures as GIF in this directory; preserve the filename
contract above.
