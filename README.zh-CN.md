# ccusage-viz

[English](README.md) · [使用指南](docs/usage.zh-CN.md) · [自定义命令协议](docs/custom-command-protocol.zh-CN.md) · [设计哲学](docs/design-philosophy.zh-CN.md) · [架构](docs/architecture.zh-CN.md) · [版本管理](docs/versioning.zh-CN.md)

[![PyPI](https://img.shields.io/pypi/v/ccusage-viz.svg)](https://pypi.org/project/ccusage-viz/) [![Python](https://img.shields.io/pypi/pyversions/ccusage-viz.svg)](https://pypi.org/project/ccusage-viz/) [![License: GPL v3](https://img.shields.io/badge/License-GPL%20v3-blue.svg)](LICENSE) [![CI](https://github.com/Cookie-HOO/ccusage-viz/actions/workflows/ci.yml/badge.svg)](https://github.com/Cookie-HOO/ccusage-viz/actions/workflows/ci.yml)

> **Alpha · 0.4.3** — 在 1.0 前接口仍可能变化。当前方向请见[路线图](docs/roadmap.zh-CN.md)。

`ccusage-viz` 是面向 [`ccusage`](https://github.com/ryoppippi/ccusage) Token
数据的独立、非官方终端可视化工具。它把 `ccusage` 命令输出转换为交互式终端图表，
不会额外创建用量数据库。目前真实数据主要依赖 `ccusage`；本项目需要 `ccusage`，且**不内置**它。

## 快速开始

```bash
uv tool install ccusage-viz
ccuv dashboard
```

## 让 AI Agent 帮你安装

把下面这句话交给你的 Agent 即可：

> 帮我安装 https://github.com/Cookie-HOO/ccusage-viz。先询问我是否需要统计
> DeepSeek Harness（DSH）或 WorkBuddy 的 Token 用量，再配置对应后端，
> 让我以后直接运行 `ccuv dashboard`，无需额外参数。

**给安装 Agent 的操作指引：**

1. 检查平台、Python 3.11–3.13，以及已有 ccuv / 后端安装。
   根据最终选择的安装路径按需准备缺失环境，使用适合用户平台的方式，修改环境前取得同意。
   Python 是运行依赖；uv 是推荐安装工具，并非运行必需。
   只有缺少官方 ccusage、需要安装它时才需要 npm；已有可用后端或选择预编译增强版时，
   不要为此额外安装 npm。前置工具由 Agent 处理，这里不限定 uv / npm 自身的安装命令。
2. **必须询问用户是否需要 DSH 或 WorkBuddy，即使已安装官方 ccusage。**
   需要任意一个就推荐 `enhanced`；不需要就用 `official`。不确定时默认官方，
   已有保存的选择则保留现状（可通过 `ccuv backend` 查看）。不根据语言、地区或日志目录推断。
3. 说明增强版是未获官方背书的非官方发行版，上游更新经过验证后同步，可能晚于官方。
   安装或切换前取得用户同意，不覆盖、不卸载已有官方版。
4. 优先用 `uv tool install ccusage-viz` 安装（或使用下文的 pip 方式）。
   **用户确认后**，执行其中一条命令：
   ```bash
   ccuv backend setup --backend official --yes
   ccuv backend setup --backend enhanced --yes
   ```
   `--yes` 授权安装并保存明确指定的后端，不能代替对用户的询问；失败时不能静默换版。
5. 用 `ccuv --version`、`ccuv backend` 和 `ccuv chart timeline --help` 验证。
   状态命令本身成功不代表后端可用，显示不可用时应报告失败。
   不假设用户已有用量日志，不无人值守启动交互 Dashboard。
6. 告诉用户以后直接运行 `ccuv dashboard`；需要切换时使用 `ccuv backend setup`。

自己安装也可以：运行 `ccuv backend setup`，会询问同样的问题。

## 支持的 Agent

Agent 覆盖范围跟随 `ccusage`。其当前支持的 Agent 包括 Claude Code、Codex、OpenCode、Amp、
Droid、Codebuff、Hermes Agent、pi-agent、Goose、OpenClaw、Kilo、Kimi、Qwen、GitHub Copilot CLI、
Gemini CLI、Antigravity、Grok Build CLI 和 ZCode。完整且最新的列表，以及安装和各数据源的细节，
请参阅 [ccusage 支持列表](https://ccusage.com/)。

## 产品边界

ccusage-viz 可视化内置的 **Token 消耗** 与由其直接推导的指标，例如观测到的
每分钟 Token 数（TPM）。它不内置会话分析、调用次数、耗时指标、成本、定价、余额、
额度、配额或其他非 Token 的账户分析。注册的
[Dataset](docs/dataset-user-guide.zh-CN.md) 可以独立加入由外部数据源拥有语义的指标，例如阅读、CI、构建、金额、字节或本地服务活动，且不会改变 ccusage 的 Token 采集。

历史日期范围默认使用本地 IANA 时区，可通过 `--timezone AREA/LOCATION` 指定；
复制命令会保留解析后的时区，custom Dataset 请求也会显式携带它。
原生 Dashboard Header 的时区对齐仍有限制，参阅[已知问题](docs/known-issues.zh-CN.md)。

> 本项目与 `ccusage` 项目及其维护者没有隶属关系，也未获得其背书。

## 交互帮助

Dashboard 提供与当前界面对应的帮助：按 `h` 查看当前可用控制；在图表浏览模式中按 `c` 显示或隐藏控制栏。编辑 Overlay 文本或命令时，请使用 `Ctrl-H`，这样字面量 `h` 仍可输入草稿。

## Dashboard

`dashboard` 将彼此独立配置的图表组合在同一终端中。未提供位置预设时默认使用 `wide-clock`：

> [!TIP]
> 若要在不创建默认 ccusage Pane 或请求的情况下启动，请使用 `ccuv dashboard --empty`。
> 它会保留显式 `--pane` 片段，并用临时 `empty` Pane 补齐至至少四个 Pane；
> `--columns` 和 `--spotlight` 只控制拓扑。可以交互替换临时 Pane。
> 具名预设的 `--empty` 则会替换每个 Pane，包括时钟。

```bash
ccuv dashboard
```

### 内置预设

| 预设 | 命令 | 默认排列 | 预览 |
| --- | --- | --- | --- |
| `single` | `ccuv dashboard single` | 单个实时模拟时钟，无文字叠层和 Dashboard 边框。 | - |
| 【推荐-宽终端】 `wide-clock` **（未指定预设时的默认值）** | `ccuv dashboard wide-clock` | 带时间状态叠层的数字时钟，下面依次是 14 天 Timeline、项目 Ranking、Monitor 累计柱和 Monitor 排名，按两列排列。 | <img src="docs/assets/readme/dashboard-wide-clock.png" alt="预览" width="180"> |
| 【推荐-侧边栏】 `narrow-clock` | `ccuv dashboard narrow-clock` | 相同时钟和四个图表 Pane 按单列排列，行权重为 `1:9:5:5:5`。 | <img src="docs/assets/readme/dashboard-narrow-clock.png" alt="预览" width="180"> |
| `wide` | `ccuv dashboard wide` | 均衡的双列纯数据总览。 | <img src="docs/assets/readme/dashboard-wide.png" alt="预览" width="180"> |
| `narrow` | `ccuv dashboard narrow` | 推荐用于窄终端中的紧凑总览。纵向聚焦。 | <img src="docs/assets/readme/dashboard-narrow.png" alt="预览" width="180"> |
| `all` | `ccuv dashboard all` | 完整样式画廊，包含整套 `narrow-clock` 组合及其他图表示例；可删除、替换或重排 Pane 来生成自己的 Dashboard。 | <img src="docs/assets/readme/dashboard-all.png" alt="预览" width="180"> |

> 时钟/画廊截图尚待按新默认值重新生成；以上命令与排列说明为当前准确配置。

### 灵活的 Dashboard 拓扑

预设决定 Pane 内容与显示，拓扑独立决定当前有序 Pane 的空间排列。前 `--spotlight N` 个 Pane
从上到下各占一整行，其余 Pane 从左到右按 `--columns C` 列排列：

```bash
ccuv dashboard wide --columns 3 --spotlight 1
```

在 Dashboard 全局调整模式按 `z` 即可实时预览和编辑两个值：上下方向键或 `j`/`k` 选择字段，
左右方向键或 `-`/`+` 调整数值，Enter 整体提交，Escape 取消。选中 Pane 后，`{`/`}` 调整共享列宽，
`J`/`K` 调整所在行高。不再支持旧的 `--grid`、`--layout`、`spotlight-wide` 和
`spotlight-wide2` 接口。

### 你的 Dashboard 预设

在 Dashboard 浏览模式中，按 `Ctrl-S` 可将当前 Dashboard 以名字保存，按 `P` 打开全屏预设管理器。管理器同时列出内置预设和你的预设；用方向键或 `j`/`k` 选择，按 `Enter` 加载，按 `s` 保存，按 `x` 删除选中的用户预设。内置预设可加载但不能删除。用与内置预设相同的名字保存用户预设会有意覆盖它；删除该用户预设即可重新显示内置预设。覆盖已有用户预设时，会要求选择覆盖或放弃。

预设名必须匹配 `^[a-z][a-z0-9-]*$`。保存后的预设可以在新终端中通过 `ccuv dashboard <name>` 启动。具名启动不接受大多数配置覆盖；只允许同时使用 `--demo`、`--lang`、`--empty`、`--ccusage-bin`、`--timezone`、`--columns`、`--spotlight` 及重复的 `--column-weight` / `--row-weight`，不允许 `--pane`。例如：

```bash
ccuv dashboard weekly-review
ccuv dashboard weekly-review --demo --lang zh
ccuv dashboard weekly-review --empty
ccuv dashboard weekly-review --ccusage-bin /opt/bin/ccusage
```

具名预设的 `--empty` 会保留布局、权重、显示设置、刷新/采样节奏、时区、demo 和进程设置及其他安全的 ccuv 配置，但仅在内存中将每个 Pane 替换为空白 Pane；绝不会修改已保存的预设。原有未命名的 `ccuv dashboard --empty` 仍可用于临时组合新的 Dashboard。启用 demo 的预设加载后仍会启用 demo；Dashboard 目前没有运行时关闭 demo 的控制。

预设会持久化声明式 Dashboard 配置，包括语言、时区、`ccusage-bin`、已安装 Dataset 的引用、本地命令 argv 和可执行 Overlay 命令，但不会保存查询结果、环境变量、凭据或 UI/运行时状态。显式传入的 `--lang` 会覆盖预设语言。预设属于可信的用户本地自动化配置：加载预设会执行其中包含的命令，因此只能加载你信任的预设。预设保存在 ccuv 的私有状态目录 `dashboard-presets/presets.json`：macOS 为 `~/Library/Application Support/ccuv`，Windows 为 `%LOCALAPPDATA%/ccuv`，其他系统为 `${XDG_STATE_HOME:-~/.local/state}/ccuv`。保存格式已升级为 `ccuv.dashboard-presets/v2`：旧 v1 不会迁移或加载；首次保存新预设时，ccuv 会把原 v1 文件归档为私有备份，再创建 v2 集合。损坏 JSON 与未知 schema 仍受保护、不会被覆盖。缺少已安装 Dataset 不会使有效 v2 预设不可加载，受影响 Pane 会报告不可用的数据源。

> [!TIP]
> Dashboard 会协调 Pane 查询：多个 Pane 刷新时，相同的进行中 Provider 请求会被共享，避免重复工作。

## 聚焦图表视图

`ccuv chart KIND ...` 是聚焦单 Pane Dashboard 的快捷入口：它以指定图表启动，隐藏 Dashboard header 和全局 summary，之后完全使用 Dashboard 的 Pane 控制与生命周期。你可以保持单 Pane、替换 Pane，或扩展为多 Pane Dashboard。

| 分类 | 视图 | 命令 | 适用场景 | 预览 |
| --- | --- | --- | --- | --- |
| 时间趋势 `timeline` | 时间趋势 — 14 天 | `ccuv chart timeline` | 按模型、Agent 或项目分组查看近期每日 Token 趋势。 | <img src="docs/assets/readme/standalone-timeline-14d.png" alt="预览" width="180"> |
| 时间趋势 `timeline` | 时间趋势 — 13 个月 | `ccuv chart timeline --period 13mo` | 以更粗的时间尺度查看长期变化。 | <img src="docs/assets/readme/standalone-timeline-13mo.png" alt="预览" width="180"> |
| 活跃日历 `calendar` | 活跃日历 | `ccuv chart calendar` | 在较长范围内查看活跃日期、连续天数和用量集中的位置。 | <img src="docs/assets/readme/standalone-calendar.png" alt="预览" width="180"> |
| 分组构成 `stack` | 分组构成 — 构成 | `ccuv chart stack` | 查看输入、输出和缓存 Token 随时间的总体构成。 | <img src="docs/assets/readme/standalone-stack-composition.png" alt="预览" width="180"> |
| 分组构成 `stack` | 分组构成 — 缓存拆分 | `ccuv chart stack --cache split` | 比较缓存读取与缓存创建随时间的变化。 | <img src="docs/assets/readme/standalone-stack-cache-split.png" alt="预览" width="180"> |
| 累计排名 `ranking` | 累计排名 | `ccuv chart ranking --by project` | 找出指定范围内 Token 使用量最高的项目、模型或 Agent。 | <img src="docs/assets/readme/standalone-ranking.png" alt="预览" width="180"> |
| 终端动画 `animate` | 动画画廊 | `ccuv animate --gallery` | 无需 Provider 的纯呈现动画；可选指定初始样式，例如 `ccuv animate digital-clock --gallery`。`m` 打开本地样式和主题控制。 | <img src="docs/assets/readme/standalone-animation-gallery.gif" alt="预览" width="180"> |
| 监测 `monitor` | 排名 | `ccuv chart monitor` | 默认展示观测窗口排名，并启用 Mole Cat 附件动画；需要滚动窗口趋势时使用 `--style line`。 | <img src="docs/assets/readme/standalone-monitor-ranking.png" alt="预览" width="180"> |
| 监测 `monitor` | 累计柱 | `ccuv chart monitor --style cumulative-bars` | 查看本地自然日内保留的 Token 增量。按 `w` 切换今天/昨天，按 `g` 切换每小时/半小时桶；未观测时段与已观测零值保持区分。 | <img src="docs/assets/readme/standalone-monitor-cumulative-bars.png" alt="预览" width="180"> |
| 监测 `monitor` | 项目排名 | `ccuv chart monitor --by project` | 在观测窗口内对项目排名。 | <img src="docs/assets/readme/standalone-monitor-ranking.png" alt="预览" width="180"> |
| 监测 `monitor` | 列表 | `ccuv chart monitor --style list` | 在观测结果旁展示进程和条目详情。 | <img src="docs/assets/readme/standalone-monitor-list.png" alt="预览" width="180"> |
| 监测 `monitor` | 动画附件 | `ranking`、`ranking-dot` 或 `list` 默认启用；依次按 `m`、`a`、`s` 可调整 | ranking/list 数据下方默认展示 Mole Cat 动画。`s`/`S` 循环适用效果和 ccuv 本地的 `无`；`t`/`T` 仅调整附件主题。它会等待可比较的已接受 interval，且绝不会触发额外用量查询。 | <img src="docs/assets/readme/standalone-monitor-animation.gif" alt="预览" width="180"> |

> [!TIP]
> 项目 Ranking 默认使用保守的 **Name** 聚合：无歧义的 Claude–Codex 配对会成为一个图表项目。先按 `m` 进入 Pane 调整，再按 `v`
> 打开数据视图，可看到聚合前的安全来源行；相同且非空的 `merge_group` 表示这些行会相加为同一个图表项目。
> 项目视图使用保守的跨 Agent Name 聚合；没有 `--project-aggregation` CLI 参数。

> [!TIP]
> 想将多个聚焦图表一同查看？可以从聚焦图表会话添加 Pane，或直接组合自定义 Dashboard，并自行选择列数和聚焦数量。参阅[使用指南](docs/usage.zh-CN.md)。

命令、筛选、控制、样式和数据语义请参阅[使用指南](docs/usage.zh-CN.md)。
[架构文档](docs/architecture.zh-CN.md)面向维护者。

## 安装、更新与卸载

需要 Python 3.11–3.13。`ccuv` 是 `ccusage-viz` 的短别名；两个已安装命令行为相同。

### 从 uv 安装

安装隔离的命令行工具：

```bash
uv tool install ccusage-viz
ccuv --version
```

更新或卸载：

```bash
uv tool upgrade ccusage-viz
uv tool uninstall ccusage-viz
```

### 从 pip 安装

在已激活的虚拟环境中安装或更新：

```bash
python -m pip install --upgrade ccusage-viz
ccuv --version
```

从该环境卸载：

```bash
python -m pip uninstall ccusage-viz
```

### 从源码安装

克隆仓库并安装可编辑工具：

```bash
git clone https://github.com/Cookie-HOO/ccusage-viz.git
cd ccusage-viz
uv sync --all-groups
uv tool install -e .
ccuv --help
```

拉取新版源码后，重新安装或卸载可编辑工具：

```bash
uv tool install --reinstall -e .
uv tool uninstall ccusage-viz
```

### 缺少 `ccusage`？

使用后端管理入口：

```bash
ccuv backend        # 只读查看当前后端、位置和版本
ccuv backend setup  # 选择、按需安装，并保存默认后端
```

配置时先询问是否需要 DSH 或 WorkBuddy。Enter / 不确定会保留已有选择，否则默认官方；
安装和保存还需单独输入 `y` 确认。Ctrl-C 或 EOF 取消，不改变已有选择。
官方版通过 `npm install -g ccusage` 安装，需要 npm；增强版下载并校验 GitHub Release，
安装在 ccuv 私有工具目录，不覆盖官方命令、不修改 PATH，需要能访问 GitHub。

没有后端时，交互式真实数据启动会复用上述配置流程。两版都在 PATH 且未保存选择时，
交互运行会询问，非交互解析默认官方。已选择的后端失效时不会静默换版，请用 setup 修复或切换。
Demo、空或仅 Dataset 的 Dashboard、帮助以及显式 `--ccusage-bin` 不触发安装配置。
非交互配置必须同时提供 `--backend official|enhanced --yes`。

选择保存在 ccuv 私有状态根目录的 `backend.json`（与 Dashboard 预设使用相同的平台根目录）。
官方使用当前 PATH 上的 `ccusage`，增强版保存绝对路径。普通预设与复制的图表命令跟随全局选择，
自定义可执行路径仍固定。为兼容历史预设，保存的 `ccusage-bin` 为 `ccusage` 时表示跟随全局，
即使当时曾显式指定这个默认名称。

## 扩展数据来源

ccuv 的核心仍是由 `ccusage` 提供的 Token 统计。需要额外覆盖时，可以选择两条彼此独立的扩展路径。

### 统计 DSH 与 WorkBuddy Token

ccuv 默认使用官方 `ccusage`。官方 v20.0.46 尚无 DSH / WorkBuddy 专用 adapter。
需要覆盖这两个来源时：

```bash
ccuv backend setup  # 回答需要 DSH / WorkBuddy
ccuv dashboard      # 后续无需 --ccusage-bin
```

这会选择非官方 [`Cookie-HOO/my-ccusage`](https://github.com/Cookie-HOO/my-ccusage)
发行版；上游更新经过兼容性验证后主动同步，可能晚于官方。WorkBuddy 支持统一日统计和
项目/会话归属，不覆盖全部专用报表命令。ccuv 本身仍不包含这两个 collector。

托管增强版支持 macOS / Linux x64、ARM64，以及 Windows x64。
下载和验证设置了限制；Release SHA-256 校验用于检测损坏，并非独立的发布者身份认证。
ccuv 不会执行远程安装脚本，也可复用 PATH 中已有的 `my-ccusage`。
本轮不管理后端更新与卸载；官方版更新仍用 npm，增强版可从 GitHub 获取手动发行版。
高级场景仍可通过 `--ccusage-bin PATH` 临时覆盖。

### 使用 Dataset 监控任意指标

Dataset 可以加入由外部来源拥有语义的指标，例如 CI、构建、金额、字节、阅读或本地服务活动，
且不会改变 ccusage Token 采集。Dataset 是一个可执行命令：ccuv 向 stdin 发送 JSON 请求，
从 stdout 读取经过验证的 JSON 响应，再把声明的 Metric 渲染为聚焦图表或 Dashboard Pane。

可以在 `ccuv dataset` 中浏览带签名的官方目录、输入 `OWNER/REPOSITORY` 安装兼容的 GitHub
Release，或注册本地可执行程序：

```bash
ccuv dataset add-local /absolute/path/to/my-dataset --profile personal
ccuv dataset list
ccuv chart timeline --dataset example-activity --metric events
```

安装、升级、Dashboard 选择与排错请见 [Dataset 使用者指南](docs/dataset-user-guide.zh-CN.md)。
Dataset 作者请从 [Dataset 开发者指南](docs/dataset-developer-guide.zh-CN.md)和
[自定义命令协议](docs/custom-command-protocol.zh-CN.md)开始。

## 延伸阅读

`ccusage-viz` 只关注 Token 且无状态：不会分析 Agent 对话内容，不会保存用量数据库，
也不会计算费用、额度、QPM 或速率限制指标。仅为 Codex 项目归因，它可能读取匹配本地 session 的
`session_meta.cwd`；不会保存或显示 session 日志内容。以下文档回答更深入的问题：

| 类型 | 文档 | 可以回答什么问题 |
| --- | --- | --- |
| 使用说明 | [使用指南](docs/usage.zh-CN.md) | 如何安装、配置、组合和调整图表与 Dashboard？ |
| 使用说明 | [Dataset 使用者指南](docs/dataset-user-guide.zh-CN.md) | 如何安装、管理、选择和使用本地、官方或 GitHub Dataset？ |
| 扩展开发 | [自定义命令协议](docs/custom-command-protocol.zh-CN.md) | 如何通过命令接入可相加的历史数据集、使用空白 Dashboard Pane，以及实现 JSON 契约？ |
| 扩展开发 | [Dataset 开发者指南](docs/dataset-developer-guide.zh-CN.md) | 如何开发、在本地测试、实现 Probe/查询、打包并发布 Dataset？ |
| 项目参考 | [设计哲学](docs/design-philosophy.zh-CN.md) | 哪些产品边界、配置归属和呈现原则是刻意的设计？ |
| 项目参考 | [架构](docs/architecture.zh-CN.md) | 为维护者说明 CLI 路由、Host、Pane、Provider、处理和渲染如何组织。 |
| 项目参考 | [路线图](docs/roadmap.zh-CN.md) | 计划、延后事项和反馈方向是什么？ |
| 项目参考 | [已知问题](docs/known-issues.zh-CN.md) | 已识别哪些间歇性 `ccusage` 问题，以及如何安全恢复？ |

可通过[Bug 报告表单](https://github.com/Cookie-HOO/ccusage-viz/issues/new?template=bug_report.yml)提交可复现问题，或通过[功能请求表单](https://github.com/Cookie-HOO/ccusage-viz/issues/new?template=feature_request.yml)提出改进建议。

本项目采用[GNU 通用公共许可证第 3 版（仅限 GPLv3）](LICENSE)。
