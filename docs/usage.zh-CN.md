# 使用指南

[English](usage.md)

<!-- guide:overview -->

## 概览与前置条件

本文是 `ccusage-viz` 及其短命令 `ccuv` 的操作参考。两个已安装命令等价；也可通过模块运行：

```bash
ccuv --help
ccusage-viz --help
python -m ccusage_viz --help
```

请按 [README](../README.zh-CN.md) 安装本程序。要查询真实数据，需另行安装
[`ccusage`](https://github.com/ryoppippi/ccusage) 并使其位于 `PATH`；
`ccusage-viz` 不内置它。若其命令名或位置不同，请使用 `--ccusage-bin`。

图表面向交互式终端。`--demo`、`--demo small`、`--demo medium` 和 `--demo large`
都会运行实时、异步的进程内模拟：每次调用的合成活动都会变化，档位控制规模。裸 `--demo`
等同于 `--demo medium`。Demo 模式不会运行 `ccusage`，也不会保存数据。

`timeline` 是隐式命令。以下写法等价：

```bash
ccuv
ccuv chart timeline
ccuv --demo
ccuv --lang zh --demo
```

安装与视觉概览请参阅 README。实现和维护者背景请参阅[架构文档](architecture.zh-CN.md)，
不要将其当作命令参考。

<!-- guide:command-map -->

## 快速开始与命令地图

首次体验可从 Demo 数据开始：

```bash
ccuv chart timeline --demo
ccuv chart calendar --demo
ccuv chart stack --demo --cache split
ccuv chart ranking --demo --by project
ccuv chart monitor --demo --by model
ccuv dashboard wide --demo
```

| 路由 | 数据模型 | 终端组成 | 主要问题 |
| --- | --- | --- | --- |
| 时间趋势 `timeline` | 历史日期范围 | 聚焦单 Pane Dashboard | Token 使用量随时间如何变化？ |
| 活跃日历 `calendar` | 历史日期范围 | 聚焦单 Pane Dashboard | 哪些日期活跃、强度如何？ |
| 分组构成 `stack` | 历史日期范围 | 聚焦单 Pane Dashboard | 输入、输出和缓存 Token 的构成如何？ |
| 累计排名 `ranking` | 历史日期范围 | 聚焦单 Pane Dashboard | 哪个 Agent、模型或项目使用 Token 最多？ |
| 监测 `monitor` | 滚动观测窗口 | 聚焦单 Pane Dashboard | 当前进程观测到了什么吞吐量？ |
| `dashboard` | Host 全局节奏与独立 Pane | 多 Pane Dashboard | 多个已配置图表如何并排比较？ |
| 通过 `chart KIND --dataset ID` 使用 Dataset Metric | 命令返回的历史值或 Monitor observation | 聚焦 Dashboard 或新增 Pane | 外部 Dataset Metric 如何变化、排名或呈现当前状态？ |
| `animate` | 不需要用量数据 | 单个独立动画 | 不查询 Provider，直接显示本地终端动画。 |
| `text` | 不需要用量数据 | 单个动态文本值 | 为 Overlay 命令生成不依赖 Provider 的文本。 |

历史路由查询日期范围。`monitor` 则在当前进程运行期间重复采集累计快照；它不能重建
启动前的吞吐历史。`ccuv chart KIND ...` 会将参数转换为隐藏 header 和 summary 的单 Pane Dashboard；启动后它就是普通 Dashboard，可以继续添加 Pane。

## 动画

`animate` 不依赖 Provider：它不会安装、调用或查询 `ccusage`。它默认播放 rain，并在运行时从已安装的
`term-animate` curated catalog 发现动画。参数使用库稳定的 effect ID，因此新发布且允许当前 Host 使用的
动画不需要 ccuv 再维护第二份动画清单：

```bash
ccuv animate                 # 默认 rain
ccuv animate mole-cat
ccuv animate snow
ccuv animate night-sky
ccuv animate lightning
ccuv animate meteor-shower
```

独立 Host 完全拥有输入：`q`、Escape、Ctrl-C 退出；`m` 打开调整视图；
高频页的 `t`/`T` 切换 ccuv 主题，`s` 循环当前发现的独立动画。`a` 在高频和高级页间切换；
第一个高级页没有动画专属设置。底层动画库不会接收键盘输入。

动画使用当前终端的颜色能力并遵守 `--ascii`。ccuv 会把可用 viewport 直接交给 term-animate，
由其投影逻辑保证画面有边界。动画状态仅在内存中保留：独立 Host、Dashboard 动画 Pane 和 Monitor
附件都有独立的主题、样式与播放状态，退出 ccuv 后全部丢弃。

Dashboard Pane 必须显式给出样式，裸 `animate` 无效：

```bash
ccuv dashboard --pane "timeline --period 7d" --pane "animate rain"
```

`single`、`wide-clock`、`narrow-clock` 和 `all` 预设包含时钟动画 Pane；
Dashboard 面板选择器也可加入默认 rain 的动画 Pane，其快捷调整页会循环当前所有符合条件的 catalog 动画。

对于 `monitor` 的 `ranking`、`ranking-dot` 与 `list` 样式，默认启用 `mole-cat` 附件。在高级调整页中，`s`/`S` 会循环
term-animate 声明的所有效果，最后进入 ccuv 本地的`无`。
启用后的附件使用 `classic` 动画库主题，独立于 Monitor 图表主题。内置 Monitor 建立可比较的已接受 interval 前，
附件不会显示；之后仅当最近一次**已接受** interval 的总 Token 增量严格大于零时播放。零增量会让支持状态的
场景显示 idle；基线/重新基线、pending、error 和丢弃的样本都不会推进它。Custom Monitor 使用最新已接受的数据源 observation total 判断活动状态，不合成 Token 增量采样对。`t`/`T` 调整保存的附件主题。
`无`只移除该 Monitor 附件；它不是独立 `animate` 或 Dashboard 动画 Pane 的样式。其他 Monitor 样式不会展示
或消费这些附件控制。

<!-- guide:shared-standalone-options -->

## 聚焦图表共用 CLI 参数

下列参数配置 `ccuv chart` 创建的初始 Pane。**默认值**是解析器默认值；命令专属默认值在后续表格中列出。

### 呈现与进程参数

| 参数 | 可接受值 | 默认值 | 适用范围 | 行为 |
| --- | --- | --- | --- | --- |
| `--demo [SIZE]` | `small`、`medium`、`large` | 关闭；裸参数为 `medium` | 全部 | 运行实时、异步的进程内模拟而不调用 `ccusage`；每次调用的活动会变化，档位控制规模。 |
| `--lang LANG` | `en`、`zh` | 系统检测语言 | 全部 | 选择英文或简体中文消息/帮助；可置于命令之前。 |
| `--ccusage-bin PATH` | 命令名或路径 | `ccusage` | 全部 | 实时查询所用的可执行文件。 |
| `--query-timeout SECONDS` | 正且有限的数字 | `30` | 全部 | 实时查询最长时间。该高级受支持参数刻意不显示在常规 `--help` 中。 |
| `--ascii` | 标志 | 关闭 | 全部 | 使用 ASCII 兼容渲染。不能和显式提供的 `--theme` 同用。 |
| `--theme THEME` | `classic`、`vivid`、`contrast`、`dracula`、`catppuccin`、`solarized`、`gruvbox`、`nord`、`github`、`mono`、`no-color` | `classic` | 全部 | 图表配色；`no-color` 关闭图表颜色。 |
| `--density DENSITY` | `minimal`、`compact`、`full`、`detailed` | `detailed`（Ranking 为 `full`） | 全部聚焦图表 | 图表细节与装饰的数量。 |
| `--style STYLE` | 命令专属，见图表表格 | 命令专属 | 全部 | 所选图表的渲染样式。 |
| `--legend POSITION` | Timeline：`below-title`、`inside`、`hidden`；Stack/Ranking：`below-title`、`hidden`；Monitor：`below-title`、`inside`、`hidden`、`values` | `below-title` | Timeline、Stack、Ranking、Monitor | 图例位置/内容。 |
| `--label-color MODE` | `change`、`increase`、`decrease`、`direction`、`band`、`none` | `change` | Ranking（内置与 Dataset） | 只影响标签的着色策略，见下文。 |

Ranking Advanced 页新增 `%` 占比开关；所有样式（包括 `list` 和分区标题）共用该设置。变化图标使用固定槽位：首次响应为空，增长/下降显示 `↑`/`↓`，连续相同值显示中性 `-`；Dataset Ranking 按原始 Decimal 值判断，即使 `display` 不变或禁用周期比较也有效。仅在尚无刷新差值时回退到周期比较；切换指标、分组、筛选或周期会重建基线。

#### Ranking 标签颜色与分段图例

`--label-color change|increase|decrease|direction|band|none` 控制标签颜色：默认 `change` 高亮任意非零变化，`increase` / `decrease` 只着色对应方向，`direction` 区分两个方向，`band` 使用 Dataset 分类，`none` 不着色。Advanced 页用 `C` 切换；仅在 `band` 模式且当前有实际使用的具名分段时提供 `l`，在 `below-title`（默认，独立图例行）/ `hidden` 间切换，隐藏时仍保留操作入口；这些纯展示设置支持撤销、重做和 preset，不影响查询、排序、数值、箭头或搜索高亮。

Dataset V2 Ranking 可通过响应级 `bands` 和条目 `band_id` 提供分类事实。`band` 模式按声明顺序为当前条目着色，并只为实际出现且具名的分段生成图例；无名分段可着色，未分类和 Other 保持普通样式。隐藏图例不关闭着色。完整协议见 [Dataset 开发者指南](dataset-developer-guide.zh-CN.md#ranking-分类事实)。

```bash
ccuv chart ranking --label-color increase
ccuv chart ranking --dataset example-activity --metric events --label-color band --legend below-title
```

交互式 Top 调整按当前数量工作：`All -` 减少一项，增加到完整数量后恢复 All。Dataset fallback 数值遵循 Metric 的 `sum_format`：普通数值使用十进制 K/M/B 并保留单位，分钟/秒时长使用自然的本地化时间文本；Dataset 自带的 `display` 不变。Timeline、Stack、Monitor 的系列图例统一为宽度感知布局，最多两行，溢出显示 `…(+N)`。

`--ascii --theme classic` 与 `--ascii --theme no-color` 都无效：冲突由**显式**指定主题导致。
不指定 `--theme` 时使用 `--ascii` 是有效的。

### 历史范围、筛选与调度

| 参数 | 可接受值 | 默认值 | 适用范围 | 行为 |
| --- | --- | --- | --- | --- |
| `--period PERIOD` | 正整数加 `d`、`w`、`mo`、`q` 或 `y`，如 `14d`、`2w`、`13mo`、`1q`；Ranking 还接受 `all` | Timeline/Stack/Ranking：`14d`；Calendar：`365d` | 历史路由 | 以所选时区的当天结束；`1w`、`1mo`、`1y` 表示截至今天的本周、本月、本年。 |
| `--since YYYY-MM-DD` | ISO 日期 | 未设置 | 历史路由 | 固定或开放范围的起始日期。 |
| `--until YYYY-MM-DD` | ISO 日期 | 未设置 | 历史路由 | 固定范围的结束日期；需要 `--since`。 |
| `--agent VALUE` | 可重复文本 | 无 | 历史路由与 Monitor | 按完整 Agent 值筛选。 |
| `--model VALUE` | 可重复文本 | 无 | 历史路由与 Monitor | 按完整模型值筛选。 |
| `--project VALUE` | 可重复文本 | 无 | 历史路由与 Monitor | 按完整安全项目标签筛选。 |
| `--interval SECONDS` | 有限数字；历史图表至少 `2` | `10` | 历史路由 | 监听时的刷新节奏。 |

历史图表日期和自然日边界默认使用运行 ccuv 的主机本地 IANA 时区。`--timezone AREA/LOCATION`
可覆盖主机默认值，ccuv 会在每个 custom Dataset 请求中显式发送解析后的时区。Dashboard
Pane 继承 Dashboard 时区，不能单独覆盖；复制的命令会保留 `--timezone`，以复现相同的日期解释。
原生 Dashboard Header 的时区对齐仍有限制，参阅[已知问题](known-issues.zh-CN.md)。

同一维度重复筛选值表示匹配其中任一个值，不同维度之间同时生效。例如，以下表示
**Agent A 或 B**，使用**模型 X**，且属于**项目 one 或 two**：

```bash
ccuv chart timeline --agent A --agent B --model X --project one --project two
```

所有 Agent、模型和项目选择器都是**完整值、不区分大小写的精确匹配**。ccusage-viz
不会回退为前缀、子串、包含匹配或其他隐式匹配：`--agent "CLAUDE CODE"` 可匹配
`Claude Code`，但 `--agent claude` 不会匹配；`--model` 和 `--project` 同样遵循此规则。

项目身份以 Agent 为作用域；不同 Agent 出现同名项目时，请使用 TUI 显示的安全消歧项目标签。
Claude 的不透明上游标识绝不会被还原为文件系统路径。Timeline 和 Ranking 只将其视为连字符分隔的
token，并在完整筛选后项目池的每个 token 前缀树分支中，消除可证明共享的最深前缀。任何 token 都
没有特殊的路径语义；缩短只受非空且无歧义后缀约束。无法证明共享前缀的 ID 展示完整不透明标识符。
不同的独立发现范围可能显示不同标签。Timeline 和 Ranking 会在 Top 或 Other 选择前记录已验证的
最短后缀；后续范围过窄的 Monitor 采样可以复用该进程内标签，但绝不会更新它。
整个产品中的模型名均不区分大小写：筛选、聚合、Monitor 和显示都会使用小写模型名。

<!-- guide:historical-rules -->

## 历史范围、刷新与呈现规则

### 范围与刷新

`--period` 选择相对范围。`14d`、`2w`、`3mo`、`1q`、`1y` 有效；`0d`、`month` 无效。
`1w`、`1mo`、`1y` 表示截至今天的本周、本月、本年。Ranking 还接受 `all`
（从 1971-01-01 至今天），`1d` 表示今天。
若显式 `--since` 没有 `--until`，命令启动时的当天就是结束日期。两个日期同时提供时范围固定；
相对范围可随本地自然日推进。

下列组合会被拒绝：

| 无效组合 | 原因 |
| --- | --- |
| `--period` 与 `--since` 或 `--until` | 请选择相对范围或显式日期，不能同时使用。 |
| `--until` 没有 `--since` | 结束日期需要起始日期。 |
| `--since` 晚于 `--until` | 日期顺序无效。 |
| 未来的 `--until` | 历史数据不能在未来结束。 |
| 历史 `--interval` 小于 `2` | 历史监听最小间隔是两秒。 |

历史图表通过 Dashboard Host 持续刷新。

### 密度、样式与分组

- `minimal` 不显示摘要或审计；`compact` 增加当前值与筛选摘要，适合 Pane；`full` 增加比较和已观测指标但不显示审计页脚；`detailed` 增加该页脚，聚焦 Ranking 默认 `full`，其他聚焦图表默认 `detailed`。
- Timeline 样式为 `linear`、`step`、`no-line`、`points`、`line-points`、`stem`、`area`。
  分组 Timeline（`--by ...`）不能使用 `area`。
- Calendar 样式为 `relative` 和 `grid`。
- Stack 样式为 `stacked`、`stacked-pattern`、`grouped`、`grouped-thin`、`normalized`。
- Ranking 样式为 `bar`、`dot`、`dots`、`list`。
- Monitor 样式为 `ranking`（默认）、`ranking-dot`、`list`、`line`、`cumulative-bars`。`ranking`、`ranking-dot` 和 `list` 默认启用 Mole Cat 附件动画。

筛选发生在分组和 Top 选择之前。Timeline 接受 `--by composition|agent|model|project`，默认总计；
Stack 接受相同维度，默认 `composition`。Composition 按 Token 类别拆分，Stack 的 `--cache`
只适用于 composition。Timeline、Stack 和 Monitor 的 `--top` 需要分组，分组后默认 `3`。
Ranking 始终分组（默认 `project`），也接受 `composition`，默认 `--top 10`。Top 必须为正整数。
`--other show|hide` 控制 Timeline、Stack 和 Ranking 的剩余分组是否显示为 **Other**。

### 项目聚合与项目归因覆盖范围

按项目分组时，只会合并
无歧义的 Claude–Codex 配对，绝不会合并同一 Agent 内的项目。先比较安全的末级名称；当 Codex
存在重名末级目录时，可以仅用私有父级后缀选择保守的一对一配对。这些后缀只是分组键，不会显示为
标签，也不代表重建出的路径。简洁的合并标签仅用于呈现，不代表这些记录来自同一个工作目录。筛选
始终先针对精确来源项目身份执行，再应用这一呈现聚合。

项目筛选会先针对精确上游身份执行，再应用这一呈现聚合。跨 Agent 分组不会人为生成单独的 Agent 值。

所有项目数据视图都包含 `display_project` 和 `merge_group`。`display_project` 是图表当前实际显示的
标签。相同且非空的 `merge_group` 表示来源项目会相加为同一个跨 Agent Name 分组；空值表示该行是
Exact 或其他未合并项目。编号从 `0` 开始，只在当前输出内按确定性顺序有效，并非跨范围、筛选或 Top
选择的持久项目标识。项目 Ranking 还会将一个 Name 分组展开为安全的来源行，这些行共享该图表项目的
`rank`。Other 仍为聚合行，不会虚构来源明细。

下方兼容性基线在 macOS 上使用 **ccusage 20.0.23** 完成验证。Token 总量指 ccusage 在统一
用量数据中报告某个 Agent；历史项目归因还要求每条记录具有稳定、真实的项目身份。

| Agent | Token 总量 | 历史项目归因 | Agent 版本 | ccusage 版本 | 依据 |
| --- | --- | --- | --- | --- | --- |
| Claude Code | 已验证 | 已验证 | 2.1.278 | 20.0.23 | `claude daily --instances --json` 提供项目记录。 |
| Codex | 已验证 | 已验证 | 0.139.0 | 20.0.23 | 优先使用 ccusage 的 `cwd`/项目字段；缺失时仅读取匹配本地 `session_meta.cwd` 元数据。 |
| OpenCode | 已验证 | 不支持（已验证） | 1.17.20 | 20.0.23 | 真实 session 输出没有项目身份字段。 |
| Antigravity | 已验证 | 不支持（已验证） | 2.0.10 | 20.0.23 | 真实 `projectPath` 都是通用常量 `Antigravity`，不是工作目录。 |

对于 Codex session，ccusage 的 `cwd`/项目字段具有最高优先级。当当前输出仅有 session ID 与存储
`directory` 时，ccusage-viz 仅读取匹配本地 session 的 `session_meta.cwd`；`directory` 绝不作为项目
身份。若两者都无法提供 cwd，用量仍会显示为**Unassigned Codex**，并以通用提示标记项目归因不完整。不会
分析、存储或显示对话、工具或消息内容。

历史项目请求若在所选范围内发现 OpenCode、Antigravity 或其他不支持的 Agent，会显示一条列出其名称的
警告。由于 ccusage-viz 不会虚构项目记录，这些 Agent 的项目用量可能缺失或不完整。该警告不改变
项目总量、覆盖范围或筛选行为，也不适用于 Monitor 独立的累计项目行为。

只有在同一改动包含脱敏的非空真实数据 fixture、parser/provider 覆盖、项目 Ranking 端到端验证、
与统一 daily Token 总量的核对，以及精确的 Agent 与 ccusage 测试版本时，才可将该 Agent 标为**已验证**。

<!-- guide:standalone-charts -->

## 聚焦图表参考

### 时间趋势 `timeline`

历史标题采用“指标 · 图表 · by 维度 · 周期”；未分组时省略维度。分区累计排名使用
“by 分区 → 维度”。例如：

```text
Token · 时间趋势 · by 模型 · 14d
Star · 累计排名 · by 语言 → 仓库 · 30d
```

```bash
ccuv chart timeline --period 30d --by model --top 5 --style line-points
```

| 参数 | 值/默认值 | 含义 |
| --- | --- | --- |
| `--by` | `composition`、`agent`、`model`、`project`；默认总计 | 分组时间序列或 Token 类别。 |
| `--top` | 正整数；选择 `--by` 后默认 `3` | 显示的分组数量；需要 `--by`。 |
| `--other` | `show`（默认）、`hide` | 显示/隐藏 Top 选择后的剩余值。 |
| `--granularity` | `day`（默认）、`week`、`month`、`quarter`、`year` | 历史范围的分桶粒度。 |
| `--weekdays` | `show`（默认）、`hide` | 在适用位置显示/隐藏星期标签。 |
| `--legend` | `below-title`（默认）、`inside`、`hidden` | 图例位置。 |
| `--style` | Timeline 样式 | 分组时 `area` 不可用。 |

### 活跃日历 `calendar`

```bash
ccuv chart calendar --period 1y --style grid
```

| 参数 | 值/默认值 | 含义 |
| --- | --- | --- |
| `--style` | `relative`（默认）、`grid` | 活跃日历的呈现方式。 |
| 历史共用参数 | 见上文 | 范围、筛选、语言/进程/呈现与监听行为。 |

活跃日历没有分组、Top、Other、粒度、星期标签或图例参数。

### 分组构成 `stack`

```bash
ccuv chart stack --period 30d --granularity month --cache split
```

| 参数 | 值/默认值 | 含义 |
| --- | --- | --- |
| `--by` | `composition`（默认）、`agent`、`model`、`project` | 选择 Token 构成或分组总量。 |
| `--top` | 正整数；默认 `3` | 显示的分组数量。 |
| `--other` | `show`（默认）、`hide` | 显示/隐藏 Top 以外的值。 |
| `--cache` | `combined`（默认）、`split` | 仅适用于 composition：合并缓存 Token，或分别显示缓存读取和创建。 |
| `--granularity` | `day`（默认）、`week`、`month`、`quarter`、`year` | 历史范围的分桶粒度。 |
| `--weekdays` | `show`（默认）、`hide` | 在适用位置显示/隐藏星期标签。 |
| `--legend` | `below-title`（默认）、`hidden` | 图例可见性。 |
| `--style` | Stack 样式 | 选择堆叠、分组或归一化渲染。 |

例如：

```bash
ccuv chart stack --demo --cache split --style stacked-pattern
```

### 累计排名 `ranking`

```bash
ccuv chart ranking --period 30d --by project --top 15 --other hide --style dots
```

| 参数 | 值/默认值 | 含义 |
| --- | --- | --- |
| `--by` | `project`（默认）、`agent`、`model`、`composition` | 排名维度。 |
| `--top` | 正整数；默认 `10` | 排名值数量。 |
| `--other` | `show`（默认）、`hide` | 显示/隐藏 Top 以外的值。 |
| `--style` | `dot`（默认）、`bar`、`dots`、`list` | 排名呈现方式。 |

### 监测 `monitor`

“监测”是选择器中的产品类型；渲染后的标题直接使用当前视图名称：**趋势**、**排名**、
**列表**或**累计柱**。例如：

```text
TPM · 趋势 · 1h 窗口（建立基线中）
```

这里的时长只表示渲染数据的事实窗口，不是本地显示保留范围或采样节奏。临时状态以低调样式
留在同一标题行的括号内；就绪状态不显示。

```bash
ccuv chart monitor --window 30m --by model --top 5 --style ranking
```

Monitor 在本次运行期间从重复累计快照观测吞吐量。第一个被接受的快照建立基线；观测历史仅属于
当前进程，进程退出后即消失。时间线样式会在本次运行的启动时刻仍位于可见滚动窗口内时标记它，
明确表示此前时间未被观测，而不是零用量。所有密度都会显示该线；空间允许时，compact、full 和 detailed
密度会显示标签。ranking 和 list 样式不显示这个时间线标记。

| 参数 | 值/默认值 | 含义 |
| --- | --- | --- |
| `--window` | `Nm` 或 `Nh`，范围 `5m` 至 `24h`；默认 `1h` | 滚动观测窗口。 |
| `--interval` | 真实数据至少 `5` 秒，Demo 至少 `1` 秒 | 采样节奏；未显式提供时，真实数据默认 `15` 秒，Demo 默认 `1` 秒。 |
| `--by` | `agent`、`model`、`project`；默认总计 | 分组观测吞吐量。 |
| `--top` | 正整数；选择 `--by` 后默认 `3` | 显示的分组数量；需要 `--by`。 |
| `--legend` | `below-title`（默认）、`inside`、`hidden`、`values` | 图例模式。 |
| `--style` | `ranking`（默认）、`ranking-dot`、`list`、`line`、`cumulative-bars` | 排名/列表展示观测条目详情；`line` 是唯一保留的滚动窗口趋势样式。 |

Monitor 始终连续运行。
总计模式报告总 Token/分钟。分组 `model` 报告模型吞吐量；分组 Agent 和项目视图使用观测到的
最新成对 Token 增长。

`cumulative-bars` 是独立的按自然日 Token 视图：显示本地自然小时（或半小时）内累计的增量，
而不是 TPM。按 `w` 在默认的**今天**和**昨天**之间切换，按 `g` 在**每小时**和**30 分钟**
桶之间切换。它沿用其他 Monitor 样式的分组、Top/Other 和稳定系列颜色。当前未结束的桶和
启动后的残缺桶会标为部分覆盖；采样间隔及其他没有可信观测的数据以暗色/斜线占位，而不是零。
已观测到的零值仍显示为零值桶。为支持该视图，Monitor 最多保留 50 小时的分钟级聚合；
不会根据仅按日期提供的历史数据重建日内历史。`ranking` 和 `list` 已经描述当前观测，
因此不显示 `w`。

<!-- guide:dashboard-startup -->

## Dashboard 启动与组合

Dashboard 是多 Pane Host。未提供位置预设时，裸调用启动 `wide-clock` 预设：

```bash
ccuv dashboard
ccuv dashboard single
ccuv dashboard wide-clock
ccuv dashboard wide
ccuv dashboard --demo small
ccuv dashboard wide --demo medium
ccuv dashboard narrow --demo large
```

未命名的 `--empty` 关闭默认 ccusage Pane 组装和 Header 工作，保留显式 `--pane` 片段，
用 `empty` Pane 补齐至至少四个 Pane。拓扑只控制排列，不决定补齐数量；不会添加时钟。
显式数据 Pane 仍会查询其数据源。具名预设的 `--empty` 会替换全部 Pane（包括时钟），
保留预设设置且不修改已保存的预设。

```bash
ccuv dashboard --empty --columns 2 --spotlight 0 \
  --pane 'empty' \
  --pane 'chart timeline --dataset weread' \
  --pane 'empty' \
  --pane 'animate rain'
```

`empty` Pane 没有 Provider、调度、数据或汇总贡献，但参与布局、焦点、鼠标处理、Tab 导航、插入、删除和复制命令序列化。它显示 `空白子图` 与 `双击选中，然后按 r 选择类型`。显式位置会在复制命令中保留，包括配置 Pane 之间的空 Pane。双击会进入该 Pane 的管理上下文；其中只显示 Dashboard 结构和位置操作，不显示图表专属设置。`r` 打开共用的替换类型选择器，`N` 和 `n` 分别打开前插和后插选择器。固定的一级选择器依次分为 `ccusage`（时间趋势 (Timeline)、活跃日历 (Calendar)、分组构成 (Stack)、累计排名 (Ranking)、监测 (Monitor)）、**自定义**（数据集…）和**其他**（动画、空白）；分组标题不可选。数据集仍是二级流程，会列出本地命令编辑器、已安装的可执行数据集、`浏览官方数据集…` 和 `从 GitHub 安装…`。打开 Datasets 只读取本地状态；打开浏览页时才会获取并验证已签名的官方索引，并显示可通过 Esc 取消的加载提示。当前固定的官方索引 URL 在维护者提交有效且已签名的 `main/catalog/catalog.json` 前会显示不可用；ccuv 不会回退到未签名索引。选择当前平台可用的数据集后，会显示仓库、Release 标签、平台以及明确的原生可执行文件安装确认。从 GitHub 安装只需输入仓库链接（例如 `https://github.com/Cookie-HOO/ccuv-dataset-weread`）或 `Cookie-HOO/ccuv-dataset-weread`；ccuv 自动发现稳定 Release 中唯一匹配平台的归档，并要求 GitHub SHA-256 摘要或受支持的校验和文件才会提供安装确认。不支持当前平台的条目仍会显示但不能安装。选择就绪的已安装数据集后，再选择 Timeline、Stack、Calendar 或 Ranking。完成合法选择后，ccuv 立即安装新 Pane 并启动查询；失败会显示在新 Pane 内，不会恢复已替换的 Pane。`x` 删除空 Pane 后会压缩其余 Pane，不会自动添加占位。

### 预设

| 预设 | Pane 组成 | 列数 / 聚焦数 | Dashboard 样式 |
| --- | --- | --- | --- |
| `single` | 仅模拟时钟，无文字叠层和 Dashboard 边框 | `1 / 0` | `minimal` |
| `wide` | Timeline、Stack、Ranking、按模型分组的 Monitor | `2 / 0` | `framed` |
| `wide-clock` | 带时间状态叠层的数字时钟、14 天 Timeline、项目 Ranking、Monitor 累计柱、Monitor 排名 | `2 / 1` | `split` |
| `narrow` | 14 天 Timeline、项目 Ranking、模型 Monitor | `1 / 0` | `framed` |
| `narrow-clock` | 与 `wide-clock` 相同的时钟和四个图表 Pane，单列排列，行权重为 `1:9:5:5:5` | `1 / 0` | `split` |
| `all` | 完整的 `narrow-clock` 组合，以及额外 Timeline、Calendar、Ranking、Stack、Monitor 示例 | `2 / 0` | `split` |

`wide` 预设显式将全部 Pane 设为 `compact` 密度，并刻意采用不同图表主题/样式；通用 Ranking Pane 默认值则为 `full`。`all` 是完整样式画廊：可以删除、替换或重排其中 Pane，再形成自己的 Dashboard。`single`、`wide-clock` 与 `narrow-clock`
是时钟预设：它们的时钟都是完整的动画 Pane，而不是 Dashboard Header；`single` 使用模拟时钟，`wide-clock` 与 `narrow-clock` 使用数字时钟。

内置预设是完整启动模板；具名内置或用户预设只允许 `--demo`、`--lang`、`--empty`、
`--ccusage-bin`、`--timezone`、`--columns`、`--spotlight` 及重复的 `--column-weight` / `--row-weight`
覆盖，不允许 `--pane` 或其他配置覆盖。拓扑可独立调整。

### 构造自定义 Dashboard

Pane 片段是一个安全引用的图表命令及图表参数。Dataset 片段形式为 `chart <kind>` 并带有 Dataset ID：不提供 `--command` 时解析已安装 Dataset，开发者自定义命令则提供 `--command`；`empty` 是有效的临时片段。复制后的命令会保留这一数据源选择，并使用 `shlex.join` 序列化自定义 argv，因此 token 边界和中间空 Pane 位置可往返保留：

```bash
ccuv dashboard \
  --pane 'timeline --period 30d --by model --top 5 --style line-points' \
  --pane 'ranking --by project --top 10 --style dots' \
  --pane 'monitor --window 1h --by model --style ranking' \
  --columns 2 --spotlight 0
```

前 N 个聚焦 Pane 各占一整行，其余 Pane 按列数从左到右排列。

若片段未显式提供 `--density`，Ranking Pane（内置或 Dataset）默认 `full`，其他图表 Pane 默认 `compact`。已安装的 WeRead Dataset 不需要二进制路径或固定日期：

```bash
ccuv dashboard --empty --columns 1 --spotlight 0 \
  --pane 'chart timeline --dataset weread'
```


### Dashboard Host 参数

| 参数 | 值/默认值 | Host 所有的行为 |
| --- | --- | --- |
| `[PRESET]`（可选位置参数） | `single`、`wide`、`wide-clock`、`narrow`、`narrow-clock`、`all`；省略时默认 `wide-clock` | 选择启动模板；拓扑参数可覆盖其布局。 |
| `--demo [SIZE]`、`--lang`、`--ccusage-bin`、`--query-timeout` | 与聚焦图表语义相同；所有 Demo 形式都是实时、每次调用活动会变化的异步模拟，裸 Demo 为 `medium`；timeout 默认 `30` | 所有 Pane 的 Provider/进程/输入配置；`--query-timeout` 是隐藏高级配置。 |
| `--ascii` | 关闭 | Host 和 Pane 的 ASCII 渲染；与显式 Pane `--theme` 冲突。 |
| `--theme THEME` | `classic` | Dashboard 外壳主题，区别于每个 Pane 的图表主题。 |
| `--columns C` | 正整数，由预设/默认值提供 | 普通区域每行 Pane 数。 |
| `--spotlight N` | `0..Pane 数`，由预设/默认值提供 | 顶部全宽聚焦 Pane 数。 |
| `--column-weight WEIGHT` | 重复正整数 | 隐藏的高级逻辑列份额；数量必须匹配布局列数，具名预设也支持。 |
| `--row-weight WEIGHT` | 重复正整数 | 隐藏的高级逻辑行份额；数量必须匹配布局行数，具名预设也支持。 |
| `--refresh-interval SECONDS` | `15`；预设可能提供自己的默认值 | Dashboard 全局历史刷新节奏；最小 `1`。 |
| `--sampling-interval SECONDS` | `15`；预设可能提供自己的默认值 | Dashboard 全局 Monitor 采样节奏；最小 `1`。 |
| `--header-style STYLE` | `hidden`、`compact`、`banner`、`panel`；默认 `panel` | Dashboard Header 呈现。 |
| `--header-summary SUMMARY` | `day`、`week`、`month`、`quarter`、`year`、`none`；默认 `day` | Header 汇总周期。 |
| `--header-interval SECONDS` | `60` | Header 刷新节奏；最小 `1`。 |
| `--style STYLE` | `minimal`、`split`、`framed`、`accent`；没有预设时默认 `split` | Dashboard 外壳/边框样式，不是图表样式。 |

权重必须为正，且数量必须匹配解析后逻辑行/列带数量。Host 序列化完整命令时会规范化等价份额。
运行时调整大小只修改会话内逻辑权重。

### Host 与 Pane 的配置归属

Dashboard Host 负责布局、外壳主题/样式、Header、输入循环和节奏。Pane 负责图表选择、范围/窗口、
分组、Top/Other、筛选、图表主题/样式/密度，以及图表专属配置。

内置 Pane 片段直接以 `timeline`、`calendar`、`stack`、`ranking` 或 `monitor` 开头，不能加 `chart` 前缀；
其他形式为 `animate EFFECT` 或 `empty`。Dataset Pane 使用 `chart KIND --dataset ID`：不提供 `--command`
时使用已安装 Dataset，提供时使用任意命令；命令文本以 `shlex.split` 转为 argv，不经 shell 执行。
旧 `custom` 前缀仍兼容 Dataset Pane（包括 Monitor），但不是当前推荐写法。
Dashboard 内置预设仍是 Token 消耗的启动模板。所有片段均不得包含如下 Host/生命周期参数：

```text
--interval --ascii --demo --lang --timezone
--ccusage-bin --query-timeout --pane --columns --spotlight --refresh-interval
--sampling-interval --header-style --header-summary --header-interval
--help --version -h
```

Dashboard Header 刻意运行未筛选、全 Agent 的聚合查询；它不会变成当前 Pane 筛选结果的汇总。
同样，Dashboard `--style` 控制外壳，Pane `--style` 控制图表。Dashboard 的采样节奏属于 Host，
因此 Monitor Pane（包括聚焦 `chart monitor`）没有运行时 `i` 间隔控制。
`--grid`、`--layout` 和 `--watch` 已移除，不是有效的 Host 参数。

<!-- guide:interactive-controls -->

## 交互控制与 Pane 调整

### 聚焦图表通用控制

`chart` 命令会以一个 Pane 进入普通 Dashboard 浏览模式；控制栏和上下文帮助会显示当前 Dashboard 或 Pane 模式下的实际按键含义。

除非表中指定视图/模式限制，独立 TUI 运行时可使用以下控制：

| 按键 | 行为 |
| --- | --- |
| `Ctrl-C` | 退出。 |
| `r` | 仅在图表视图刷新历史查询或立即请求一个 Monitor 样本；非图表文字视图中无操作。 |
| `c` | 图表视图中显示/隐藏仅当前会话的控制栏。 |
| `h` | 在图表视图打开上下文帮助。 |
| `e` | 非图表文字视图中跳到末行。 |
| `Up` / `Down` | 非图表文字视图中逐渲染行滚动。 |
| `v` / `V` | 按 `m` 进入 Pane 调整后，切换图表、紧凑命令、完整命令、Markdown 表格和 JSON；普通 Dashboard 浏览模式只切换图表/完整命令。 |
| `y` | 从非图表文本视图复制当前命令/数据。 |
| `m` | 仅在图表视图打开调整。 |
| `s` / `d` / `l` | 在支持的调整器中分别控制样式/密度/图例。 |
| `L` | 打开自定义命令图表/Panes 和动画历史的有界诊断 Logs；小写 `l` 仍控制图例。 |

紧凑命令视图省略默认值和私有项目路径。完整命令视图包含实际生效的设置，包括私有项目路径、
选定的二进制路径和 query timeout。复制不等于持久化：程序不会自动写入配置。运行时调整仅在当前
进程存活；若要复用，请自行保存复制出的命令。滚动只改变可见视口；`y` 始终复制完整、未滚动的命令或数据载荷。

### 快捷键约定

调整快捷键以当前可见页面或 Dashboard 管理模式为作用域；控制栏始终展示当前按键含义。
对于控制栏展示的小写/大写有限有序档位，小写向前、大写向后，两个方向都会循环：`p/P`
周期、`g/G` 历史粒度、`b/B` 分组、`t/T` 主题、`s/S` 样式和 `v/V` 视图均遵循这一规则。

大小写不是通用的反向规则。`N`/`n` 分别表示前插/后插；`u/U` 表示撤销/重做；`H` 调整 Dashboard
Header 呈现；`L` 打开自定义诊断或动画历史。即使位于 Advanced 页，`f`、`l`、`o`、`k`
和 `c` 仍是小写直接操作。

历史图表的 `p/P` 在共享序列 `7d → 14d → 30d → 90d → 180d → 365d → 1w → 1mo → 1y`
中前进/后退，到达端点时循环。`1w`、`1mo`、`1y` 分别表示截至今天的本周、本月和本年。
这套序列适用于历史 token 图表和 Dataset 图表，而不取决于当前粒度；Ranking 在 `7d` 前增加 `1d`，
在 `1y` 后增加 `all`。固定的显式日期范围不受影响。

### 历史图表调整流程

Timeline、Calendar、Stack 和 Ranking 在图表视图按 `m` 打开调整器。调整器会预览修改；`a` 在
**Quick** 和 **Advanced** 页之间切换；`Enter`/换行与 `Esc` 都保留已生效设置并离开调整，只有子级草稿具有提交/取消语义。
纯视觉修改立即重绘；影响数据的修改也立即生效，并安排匹配的配置刷新。

调整模式在连续 **3 分钟**内没有键盘或鼠标交互时会自动结束。按 Enter、`Esc` 或发生该超时后，会回到普通 Dashboard 浏览模式，并将 Dashboard 主体和所有 Pane 都恢复为图表视图。已在调整器中生效的修改保留其正常关闭语义；打开的筛选草稿会像按 `Esc` 一样丢弃。Dashboard 的布局和 Pane 类型子选择器同样会取消并返回浏览模式。

| 图表 | Quick 页 | Advanced 页 |
| --- | --- | --- |
| Timeline | `p/P` 范围；`g/G` 粒度；`b/B` 分组；`+/-` Top；`d` 密度；`t/T` 主题；`s/S` 样式 | `f` 筛选；`o` Other；`l` 图例；`k` 星期标签 |
| Calendar | `p/P` 范围；`d` 密度；`t/T` 主题；`s/S` 样式 | `f` 筛选 |
| Stack | `p/P` 范围；`g/G` 粒度；`b/B` 分组；`+/-` Top；`d` 密度；`t/T` 主题；`s/S` 样式 | `f` 筛选；`o` Other；`l` 图例；`k` 星期标签 |
| Ranking | `p/P` 范围；`b/B` 分组；`+/-` Top；`d` 密度；`t/T` 主题；`s/S` 样式 | `f` 筛选；`o` Other；`%` 占比；`C` 标签颜色；`l` 分段图例 |
| Monitor | `line`：`w` 窗口；`b/B` 分组；`+/-` Top；`d` 密度；`t/T` 主题；`s/S` 样式。`cumulative-bars`：`w` 今天/昨天；`g` 每小时/30 分钟；`b/B` 分组；`+/-` Top；`d` 密度；`t/T` 主题；`s/S` 样式。ranking/ranking-dot/list 不显示 `w`。 | `f` 筛选；`l` 图例 |

`p` 向前、`P` 向后遍历共享历史序列
`7d → 14d → 30d → 90d → 180d → 365d → 1w → 1mo → 1y`。`1w`、`1mo`、`1y`
分别是截至今天的本周、本月和本年。Ranking 还循环 `1d` 与 `all`。
两个方向都会循环，且都不会修改固定的显式日期范围。
分组/样式变化会维持兼容样式；例如 Timeline 改为分组时，`area` 会替换为兼容样式。

Stack 缓存模式只在启动时通过 `--cache combined`（默认）或 `--cache split` 指定，不提供缓存切换快捷键；即使正在调整 Stack Pane，`c` 仍是全局显示/隐藏控制栏。

### 候选数据查询期间的显示

当控制项已切换到一个事实尚不可用的候选配置时，受影响图表的标题会立即附加低调的 `查询中`。
控制状态会立即生效；该标记用于解释这一刻刻意不完整的渲染。标记只属于受影响的图表，不会出现在
Dashboard 标题或其他 Pane。已接受配置的普通后台刷新可以显示 `刷新中`，但不会显示 `查询中`。

| 控制项变化 | 过渡期间的图表显示 |
| --- | --- |
| 历史图表的范围、筛选或分组 | 立即显示候选标题与汇总。旧图会隐藏，因为其日期、范围或排名不是候选配置的事实；匹配查询完成前，不可用数值以 `??` 显示。 |
| Timeline/Stack 粒度 | 立即重投影已接受的日记录。若只缺显示范围外的比较覆盖，图和当前值保持可见；仅比较值显示 `??`，并显示 `查询中`。 |
| 历史图表视觉控制 | 立即重绘或重投影已接受事实；不显示 `查询中`。 |
| Monitor 分组或筛选 | Pane 进入安全的空采样视图并显示 `查询中`；不会把此前观测值重新标记为候选分组/筛选的结果。 |
| Monitor 窗口、Top、分布日期/粒度或视觉控制 | 立即重投影或重绘保留的观测值；不显示 `查询中`。 |

因此，`??` 表示该显示事实尚未针对当前候选配置验证。当匹配结果被接受后，标记和未知值会一起消失。
若补充 comparison 查询失败，会保留已有失败提示和 `??`，但不再标记为 `查询中`。

### 筛选编辑器

Advanced 页的 `f` 编辑器会先起草筛选，再提交：

| 按键 | 行为 |
| --- | --- |
| `h` / `Left` | 上一个维度 |
| `l` / `Right` / `Tab` | 下一个维度 |
| `k` / `Up` | 上一个值 |
| `j` / `Down` | 下一个值 |
| `Space` | 切换当前值选择状态 |
| `Enter` | 提交草稿 |
| `Esc` | 取消草稿 |

### Monitor 调整器

在 Monitor 图表视图按 `m` 或 `M`。`a` 切换页面；`Enter`、换行或 `Esc` 关闭调整器。控制如下：

| 页面 | 控制 |
| --- | --- |
| Quick | `line`：`w` 窗口；`cumulative-bars`：`w` 今天/昨天、`g` 每小时/30 分钟；ranking/ranking-dot/list 不显示 `w`；所有适用样式保留 `b/B` 分组、`+/-` Top、`d` 密度、`t/T` 主题和 `s/S` 样式 |
| Advanced | `f` 筛选；`l` 图例 |

分组和筛选需要新的匹配观测基线；窗口变化会立即重投影保留的观测值。
采样属于 Host，聚焦 `chart monitor` 也没有运行时 `i`。启动时用 `--interval`（聚焦图表）
或 `--sampling-interval`（Dashboard）配置节奏。仅外观修改不会假装重建此前的观测历史。

### Dashboard 控制

Dashboard 有独立的导航和归属规则。浏览模式中：

| 按键 | 行为 |
| --- | --- |
| `r` | 仅在图表浏览模式刷新全部 Pane；完整命令视图中无操作。 |
| `Ctrl-S` | 将当前 Dashboard 保存为具名预设。 |
| `P` | 打开全屏 Dashboard 预设管理器。 |
| 鼠标点击 | 调整被点击的 Pane。 |
| `d` | 打开全局 Dashboard 调整。 |
| `h` | 打开与当前界面对应的帮助；完整命令视图中小写 `h` 跳到首行。 |
| `c` | 图表浏览模式中显示/隐藏 Dashboard 控制栏。 |
| `e`、`Up` / `Down` | 完整 Dashboard 命令视图中跳到末行或逐渲染行滚动。 |
| `v` / `V` | 在 Dashboard 图表与完整命令视图之间向前/向后循环。 |
| `y` | 从命令视图复制。 |
| `Ctrl-C` | 退出。 |

调整 Pane 时，`v` 向前、`V` 向后切换视图。内置和自定义 Dataset Pane 都在图表、紧凑命令、完整命令、数据表和 JSON 间循环；自定义数据导出表示 ccuv 当前本地投影的数据，而不是 Dataset 进程的原始响应。非图表 Pane 文字视图中，`Up`/`Down` 逐行滚动，`h` 跳到首行，`e`
跳到末行；Pane 通知保持固定。始终显示的控制栏只保留阅读、复制和视图切换操作，且仅在文字溢出时提示滚动；`r` 在此无操作，显示文字时不提供图表 Quick/Advanced 控制和 Dashboard Pane 管理。按 Enter、`Esc` 或发生无操作超时会结束调整，并将所有 Pane 恢复为图表视图。图表视图中，`r` 替换；`N` 在前插入；`n` 在后插入；当 Pane 多于一个时 `x`
删除；`[`/`]` 重排；`Tab` 切到下一个 Pane。`{`/`}` 调整逻辑列份额；`J`/`K` 调整逻辑行份额。
聚焦 Pane 的快捷键使用上面的历史/Monitor 图表控制；但 Monitor 没有 `i`，因为采样属于 Dashboard Host。全局 Dashboard 调整中，`t/T` 调整外壳主题，`s/S` 调整外壳样式，`H` 调整 Header
样式，`p/P` 调整 Header 汇总范围（包括 week），`z` 调整拓扑。按 `z` 打开事务式列数/聚焦数编辑器：
上下方向键或 `j`/`k` 选择字段，左右方向键或 `-`/`+` 调整数值，Enter 整体提交，Escape 取消。
实时预览在提交前不会修改已接受状态。

<!-- guide:troubleshooting -->

## 约束与排障

| 情况 | 处理方式 |
| --- | --- |
| 实时查询找不到 `ccusage` | 安装 `ccusage`、将其放入 `PATH`，或传入 `--ccusage-bin`。无需它即可用 `--demo` 探索。 |
| 图表过小或被截断 | 放大终端、降低密度，或使用更窄的 Dashboard 预设/布局。渲染器会执行最小可用尺寸约束。 |
| 分组 Timeline 拒绝 `area` | 改用其他 Timeline 样式，或取消分组。 |
| 已保存的 Monitor 使用已移除的 `bars`、`step`、`points` 或 `line-points` 样式 | 改用 `ranking`、`ranking-dot`、`list`、`line` 或 `cumulative-bars`；移除样式会直接报错，不会静默替换。 |
| `--top` 被拒绝 | 使用正值，并在需要处提供分组维度。 |
| `--ascii` 与主题冲突 | 省略显式 `--theme`；Dashboard 中也要省略显式 Pane 主题。 |
| Dashboard 命令被拒绝 | 使用预设、带引号的 `--pane` 或 `--empty`。具名预设拒绝 `--pane` 及不支持的覆盖；使用 `--columns` / `--spotlight`，不要使用已移除的 `--grid` / `--layout`。 |
| Pane 片段被拒绝 | 将 Host/生命周期参数放在 Dashboard 层；片段只能描述受支持图表、`empty`、动画或自定义数据源。 |
| 自定义命令失败或返回无效协议数据 | 检查 `L` Logs。同查询刷新可保留已接受事实，替换查询失败会隐藏不兼容事实；关联 Metric 切换具有独立回退语义。详见[自定义命令协议](custom-command-protocol.zh-CN.md)。 |
| Monitor 没有显示旧吞吐历史 | 这是预期行为：它只观测当前进程采集到的快照。 |
| 退出后运行时调整消失 | 这是预期行为：调整仅属于会话；如需复用，请自行保存复制出的命令。 |

关于间歇性的 `unified_daily` 本地 Agent 数据库访问失败，请参阅[已知问题](known-issues.zh-CN.md)。

使用 `ccuv --help` 查看路由列表，使用 `ccuv <command> --help` 查看本地化解析器帮助，例如
`ccuv --lang zh dashboard --help`。常规帮助刻意省略高级 `--query-timeout` 和 Dashboard 权重参数；本文记录它们以明确约束。


## 灵活的 Dashboard 拓扑（0.4.2）

Dashboard 预设（`single`、`wide`、`wide-clock`、`narrow`、`narrow-clock`、`all`）是完整的启动配置；空间布局独立使用两个整数：

```bash
ccuv dashboard wide --columns 3 --spotlight 2
```

前 `--spotlight N` 个 Pane 从上到下各占一整行，其余 Pane 从左到右按 `--columns C` 列排列。可重复传入 `--column-weight` 与 `--row-weight` 以精确复现比例。全局调整模式按 `z` 进入布局编辑器：上下方向键或 `j`/`k` 选择字段，左右方向键或 `-`/`+` 调整数值，Enter 提交，Escape 取消；提交前实时预览不会修改已接受状态。选中 Pane 后，`{`/`}` 调整所在列宽，`J`/`K` 调整所在行高。

不再支持 `--grid`、`--layout`、`spotlight-wide`、`spotlight-wide2`。保存的 Dashboard 预设使用 `ccuv.dashboard-presets/v2`，不会迁移 v1。未命名的 `dashboard --empty` 保留显式片段并用临时空 Pane 补齐至至少四个，拓扑只控制排列；具名 `--empty` 替换所有预设 Pane，包括时钟。
