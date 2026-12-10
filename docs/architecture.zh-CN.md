# ccuv 如何实现

本文描述 `ccusage-viz` 当前已经实现的架构，面向维护者与贡献者；普通使用方式请参考 README 和用户文档。

> **状态：**当前架构。[运行时架构设计](superpowers/specs/2026-09-18-runtime-architecture-design.md) 记录设计决策与已经完成的迁移阶段。

[English](architecture.md)

## 核心术语

`ccuv` 明确区分图表类型、运行中的图表实例，以及承载实例的产品外壳。

| 术语 | 含义 |
| --- | --- |
| **Chart Definition** | 某类图表的无状态目录项。它向 bootstrap 提供稳定 ID，并引用彼此分离的配置、数据需求、结果处理、渲染、运行时设置和检查协作者。 |
| **Chart Component** | 一个运行中的图表实例。独立拥有可复用 chart payload 与生命周期状态——generation、Coverage、已接受数据、等待/运行/错误状态、语义模型和渲染内容；它接收已解析的 Host context，但不取得 Host 设置的所有权。 |
| **Host** | 运行并呈现 Component 的产品外壳。Dashboard Host 在 Pane 中承载一个或多个有序 Component；动画保留独立的无 Provider Host。 |
| **Pane** | 一个 Component 在 Dashboard 中的位置与组合上下文。只增加几何、焦点、顺序和 Dashboard 拥有的节奏，不重新定义图表语义。 |
| **Provider** | 将逻辑请求编译为物理查询、执行查询，并返回带 provenance 与数据源特定覆盖契约的规范化数据。`ccusage`、Demo 与命令驱动的 Dataset 数据源都是内置 Provider 实现。 |
| **Empty Pane** | 具有几何与焦点、但没有 Component、Provider、调度、图表数据或汇总贡献的临时 Dashboard Pane 配置。 |

Chart Component 是 Dashboard 承载的最小产品级运行单元。更小的函数和服务仍可在其下复用，但 Host 不会重新实现图表。

Definition 与 Component 的关系类似蓝图与实例：

```text
Timeline Definition
├── create(config A) → Timeline Component A → Dashboard Pane 1
├── create(config B) → Timeline Component B → Dashboard Pane 2
└── create(config C) → Timeline Component C → Dashboard Pane 3
```

即使多个 Component 使用同一 Definition 或共享一次物理 Provider 查询，它们仍拥有彼此独立的运行状态。

## 路由与 Host

路由在初始化图表运行时服务之前识别产品操作：

```text
argv
  → Route
    ├── Help / Version       → 短接
    ├── Focused Chart        → 转换为一个 Pane + Dashboard Host
    ├── Dashboard            → 一个或多个 Pane + Dashboard Host
    ├── Dataset              → 注册/安装管理器或文字列表
    ├── Animation            → 独立的无 Provider Host
    └── Text                 → 不依赖 Provider 的动态文本预设
```

Help、Version 与 Text 不初始化 Provider，不检查图表 TTY 条件，不进入终端输入模式，也不创建执行协调器。Dataset 列表与管理使用 Dataset store 及 Probe/安装流程，不启动图表 Host。

`ccuv chart KIND ...` 是聚焦 Dashboard 适配器：它创建 1×1 Dashboard 和一个已配置 Pane，并默认隐藏 Header、关闭 Summary。启动后完全复用 Dashboard 的焦点、Pane 生命周期、检查视图、命令复制、Controls 和 Refresh/Sampling 调度器，用户也可继续添加 Pane。普通 `ccuv dashboard ...` 的构造与默认值不经过该适配器。

## 图表主链路

图表产品使用四个概念层级：

| 层级 | 所属概念 | 具体例子 |
| --- | --- | --- |
| **1. Route** | Route、launch request | `ccuv chart monitor` 把一个 Monitor Pane 转换为聚焦 Dashboard；`ccuv dashboard` 直接描述其 Pane。Route 不拥有运行节奏或 Component 状态。 |
| **2. Query / Data Acquisition** | Config 中的数据范围、Query Intent、Provider、Provider Result | Monitor Config 指定 `by=model` 和 Filters；逻辑规划器结合 Host context 生成 Query Intent；`ccusage` Provider 执行查询并返回规范化累计 records。 |
| **3. Result Processing** | Processor/projector、语义 Chart Model | Monitor processing 使用 Component 保存的 previous snapshot 与 Observer 推导增量、TPM 和时间桶，再投影为 Timeline 或 Ranking Model；历史 processing 独立聚合每日 records。 |
| **4. Rendering** | Chart renderer、Chart Model、Theme、Style、Chart Render、Host composition、Painter | 选中的 Timeline 或 Ranking renderer 消费投影后的 Model。Host 加入 Controls、Header、边框等产品内容并创建完整 Frame；Painter 只比较 Frame 并写入变化行。 |

还有一些概念与这四个阶段正交：

| 概念 | 边界 |
| --- | --- |
| **Chart Definition** | 标识一种展示 Chart 并引用各层协作者的无状态目录元数据；不包含具体会话配置或运行状态。 |
| **Chart Component** | 运行实例，跨 Query、Processing 与 Rendering 独立保存 candidate/accepted 配置、事实、语义结果、generation 和 error。 |
| **Host** | 拥有节奏、输入、取消编排、几何、完整 Frame 组合和终端生命周期。 |
| **Pane** | 一个 Component 在 Dashboard 中的位置与运行上下文：identity、几何、顺序、焦点和 Dashboard 拥有的节奏上下文；不复制 Component 业务状态。 |

因此 Definition 与 Component 更接近蓝图和运行实例，不是简单的 Python 类与对象关系。Monitor 是特殊的实时 runtime/data mode，而不是另一种 Chart Definition：它的时间序列形态使用已注册的 Timeline Chart，ranking 形态使用已注册的 Ranking Chart。

```text
1. Route
2. Query / Data Acquisition
3. Result Processing
4. Rendering
```

### 1. Route

Route 选择产品操作并构造启动请求，不执行查询，也不渲染图表。

### 2. Query 与数据取得

这一层分为三个阶段。

#### 配置准备

```text
Parse → Compose defaults and Presets → Validate → Resolve startup values → Effective configuration
```

这里负责语法、参数冲突、内置/已保存 Preset 加载、未命名 Pane 组合、Pane 所有权规则、固定日期解析和启动诊断。具名 Preset 只接受用户指南明确列出的上下文/拓扑覆盖，不接受追加 Pane。未命名 `--empty` 将显式片段补足到至少四个 Pane；具名 `--empty` 保留声明式配置，但将全部 Pane（包括时钟）替换为空白。校验必须在依赖检查、查询、进入备用屏幕或改变终端输入模式之前完成。

#### 逻辑查询规划

共享的逻辑规划器为每个数据消费者——Dashboard Summary 或 Pane Component——分别产生逻辑请求。它把 owner 已解析的 Host context、可复用 chart payload、Chart Definition 数据需求、generation、trigger 与当前 Coverage 合并为 Provider-neutral scope、缺失区间、所需 resolution 与 dimensions、Provider 选择和执行选项。聚焦 Dashboard 与直接启动的 Dashboard 使用同一个规划器，因此 CLI 入口不同不会造成缺失 Coverage 规划分歧。

Chart Definition 只声明需要什么数据，不构造 `ccusage` 命令，也不自行调用 Provider。

#### 协调与物理执行

执行协调器让 Provider 把逻辑请求编译成物理查询，施加有界并发，并把不可变结果分别交付给每个 owner。

初始优化边界刻意保持狭窄：

- 对严格相同且同时进行的物理查询去重；
- 只在产品已明确证明安全的场景共享 Monitor 原始累计快照；
- Dataset 命令只合并等价的进行中执行。身份遵循规范协议请求，包含数据源/执行上下文、Dataset 与 Metric、请求/图表类型、范围、规范化筛选、分组、分区、适用粒度，以及 V2 Ranking Top 等数据源覆盖字段；不包含仅影响呈现的样式、主题、密度、图例、布局或 Pane 位置。

协调器不跨独立 owner 合并日期范围，不合并不同 Filter，不构造字段超集，不延迟 Tick 以收集批次，不复用已完成的过时结果，不协调重叠 Source，也不拥有 Interval 语义。这不妨碍单个 owner 的逻辑规划器按产品契约合并相邻的 Coverage 缺口。

### 3. Result Processing

Provider 通过统一 envelope 返回事实数据：

```text
Normalized Result
├── records
├── provenance
├── resolution
├── Coverage
├── notices
└── provider metadata
```

Result Processing 将事实转换为图表语义。根据 Chart Definition，它可以执行筛选、历史聚合、Monitor 累计计数器求差与回退处理、观察窗口汇总、By、Top、Other 和 Summary 比较。

Query 与 Result Processing 保持分离，因为一份物理结果可以供多个配置不同的 Component 使用。Monitor Component 可以共享原始快照，但各自保留 previous snapshot、Gap、window、generation 和 error。

### 4. Rendering

```text
Semantic Chart Model
  → 内置图表 renderer
  + 声明式 Theme / Style
  → Chart Render
  → Dashboard composition
  → 完整 Frame
  → Terminal Painter
```

Renderer 不查询数据，也不直接写 stdout。Status、Controls、Notices、设置、检查内容和图表正文会被组合为完整逻辑 Frame。Painter 比较完整 Frame，只写入变化的终端行；完整逻辑重绘不代表无条件清屏。

历史图表具有按 kind 区分、由原生适配器与 Custom 适配器共享的表示协议，覆盖 Timeline、Calendar、Stack 和 Ranking。适配器保留各自的领域模型——Custom 测量值在投影与格式化中始终是 `Decimal`——只向 Dashboard Pane 提供协议事实。`SurfaceControls` 是显式的表面契约；调用 Host 不得把它退化为通用的行数参数。Dashboard 拥有的 Header、分隔线和外框行属于 compositor，绝不计入 Pane。

已接受的 Custom 响应始终绑定产生它的查询配置。替换数据查询 pending 时，Host 只能依据已接受 Scope 渲染旧事实；仅显示本地的变更可以重新投影，变更 source、kind、范围、filter、grouping 或 granularity 则渲染 pending 状态。Dashboard Header 会保存每个 Custom summary 响应已接受的 period 与 as-of date，因此比较措辞不会被更新但尚未完成的 Header 设置重标。独立的原生与 Custom Summary Block 会按语义边界并根据 ANSI 与 CJK 显示宽度换行，而非拼接后裁剪。

Plotext 使用进程级全局状态，因此其渲染位于串行 adapter 之后。Query 是当前管线中唯一必须异步执行的阶段：Provider 工作通常耗时数秒，而当前 Processing 与 Rendering 都是毫秒级操作。因此，Processing 保持为同步且隔离的语义转换，Rendering 通过串行 adapter 同步执行。只有后续 profiling 证明渲染明显影响输入响应时，才在不改变 Component 与 Host 语义的前提下把现有渲染边界移入单个串行 worker。

### 呈现与 Scope 契约

图表呈现按顺序包含四种 Density：`minimal`、`compact`、`full`、`detailed`。`chart` 命令可配置初始 Pane density；新插入 Pane 与 Pane 片段默认将 Ranking 设为 `full`，其他图表类型设为 `compact`。内置预设可以显式指定其他密度。Density 属于 Pane 携带的图表配置；Dashboard 不存在全局图表 Density，修改 Dashboard Theme、Style、Header、Summary 或 Layout 也不会改写 Pane 拥有的 Density、Theme、Style、Filters 或分析设置。Density 变化只递增 render revision，不改变 data Generation 或 scheduler 基线。

`minimal` 保留身份、图表和紧凑实时状态，不显示摘要或审计；`compact` 增加当前筛选 Scope 总量和有效 Filter 维度数，不显示比较或审计；`full` 增加适用的周期比较和已观测指标，但不显示被动运行审计页脚；`detailed` 在相同完整内容之外增加 Host 提供的运行审计。Controls 与影响正确理解的 Notice 不依赖 Density。Dashboard 在解析每个 Pane 自身几何后，为其格式化有界局部 Notice 区；Notice 不做全局聚合或去重，也不能占用其他 Pane 的行。

按选定时区（省略时使用系统时区）解析的时间范围，以及 Agent/Model/Project Filters 共同定义一个内置图表 Summary Scope。原生 Dashboard Header 仍有独立的机器本地日期路径，详见[时区限制](known-issues.zh-CN.md#dashboard-token-header-可能与选定时区不一致)。筛选先于 Summary 计算；By、Top、Other 是后续投影，不改变 Summary 总量或比较值。Ranking 在隐藏 Other 时把 `Top N · 占总量 X%` 元数据放入标题；显示 Other 时图表覆盖完整筛选 Scope，因此省略占比。Dashboard Header Summary 是拥有未筛选数据与 Coverage 的独立 owner，不是 Pane 状态投影。

固定范围——包括启动时解析结束日期的单独 Since——会保留两个解析后的边界，且不推断范围外的比较 Coverage。对于滚动范围，Historical Component 拥有已接受事实、比较 Coverage、缺失区间、补充请求 pending/error 状态和同 generation 合并。持续 Host 先把适用但未覆盖的比较渲染为 `??`，再只调度缺失区间；相邻缺口可以合并，彼此分离的基线保持独立物理请求。成功但为空的已覆盖区间是数值零。补充请求失败时保留 `??` 并添加局部 Notice。聚焦历史图表通过 Dashboard 生命周期持续刷新。

## 运行时状态

Host 与 Component 通过 Action 和 Effect 协作：

```text
Action → reduce(state, action) → new state + effects
```

Action 包括 Tick、手动刷新、Resize、输入、设置变化、查询成功、查询失败和防抖到期。Effect 包括异步提交查询、安排防抖、重建调度器、复制、重绘和退出。已接受的查询 completion 会同步处理为语义模型，再通过 Plotext 串行 adapter 同步渲染，之后才组合完整 Frame。

每个拥有数据的 Component 都维护独立的生命周期 envelope：

```text
Component State
├── candidate chart payload + resolved Host context
├── accepted data
├── data generation + processing/render revision
├── Coverage
├── active operation + subscription
├── debounce handle
├── pending trigger
├── observer
├── accepted success time
└── last error
```

### 运行时身份与结果接受

四种身份分别表达产品所有权、数据意图、逻辑执行和共享物理工作，不能相互替代：

| 身份 | 含义 | 设置者 | 变化时机 |
| --- | --- | --- | --- |
| **Owner ID** | 结果属于哪个 Component 或其他数据 owner | Host 在创建 owner 时设置 | owner 终止并创建新 owner 时变化；移动或重新配置 Pane 不改变它 |
| **Generation** | owner 当前数据意图的版本 | 已提交配置需要 accepted facts 与 Coverage 尚不能满足的数据时，由 Component 更新 | 数据需求变化时递增；重绘、本地重新处理、周期刷新和手动刷新不改变它 |
| **Operation ID** | 一个 owner 的某一次逻辑执行 | Lifecycle coordinator 真正提交工作时分配 | 每次 Startup、Periodic、Manual、Configuration 或重试提交都变化，同一 Generation 内也不复用 |
| **Subscription ID** | 一个 owner 对某项 in-flight 物理查询的一次需求 | Execution coordinator 将 operation 挂接到物理工作时分配 | 每次挂接或重新挂接都变化，即使可以复用已有物理查询 |

只有 Owner ID 与当前 owner 匹配、Generation 与当前数据意图匹配、Operation ID 仍是当前 active operation，且 Subscription 尚未 detach 时，completion 才能修改 Component 状态。进入 stopping 后拒绝所有 completion。被拒绝的 completion 不更新数据、Coverage、error、加载占位、pending intent，也不能清除更新的 active operation。

Generation 不是查询计数器。例如，同一配置的一次周期刷新与稍后的手动刷新使用同一 Generation，但各自获得不同 Operation ID，从而防止迟到的周期 completion 被误认为当前手动 operation。相反，修改 Theme 时事实仍然有效，因此 Generation 与当前 subscription 均不变化；把日期范围扩大到 accepted Coverage 之外时，Generation 递增、过时工作 detach，受影响的数值显示 `??`。

Subscription 与物理查询相互独立。两个 Pane 请求相同物理数据时，各自拥有 Owner、Generation、Operation 和 Subscription，Coordinator 可以只执行一次物理查询。某个 Pane 修改配置时只 detach 自己的 Subscription；只有最后一个 subscriber detach 后，Coordinator 才尝试取消物理工作。稍后的手动请求可以用新的 Operation 与 Subscription 挂接到仍可安全复用的物理查询，但旧 subscription 永远不会重新有效。

数据相关调整立即递增 Generation，并 detach 过时 effect。数据及 Coverage 只为当前 Generation 原子接受；过时 success 与 failure 都不更新状态。Theme/Style、viewport 与仅 transient 的变化递增独立的 render revision。可以由 accepted facts 计算的变化只递增 processing/render revision，不改变 data Generation。本次重构不引入已完成结果缓存。

主动 detach 不是业务错误。配置替换、owner 删除和 shutdown 都应抑制已 detach 的 completion。Shutdown detach 所有 subscription，清除 pending 与 debounce 状态，拒绝后续所有 completion，再按顺序关闭 runtime 与终端资源。

Refresh、Sampling、debounce、手动刷新和已提交配置工作保持为可区分的触发来源。固定调度基线不因查询耗时、成功、失败或手动刷新而移动。慢 Component 不会为同一 generation 重叠执行同一管线阶段；等价的等待机会只在各自 trigger kind 内合并。

异步 Query worker 通过一条串行 runtime queue 返回不可变 completion action。只有 runtime owner 可以修改状态、同步处理已接受事实、串行渲染图表、组合 Frame 与绘制。Render revision 仍用于区分连续可见状态，但没有性能数据时不引入 render worker 或 render completion queue。关闭时依次停止接纳新工作、分离或取消工作、抑制延迟 completion、停止绘制，最后恢复终端状态。


## 内置能力 Registry

实现使用私有、静态的内置能力 Registry：

- Provider Registry
- Chart Registry
- Theme Registry
- Style Registry

Registry 显式注册能力、拒绝重复 ID、保持确定性顺序，并在解析或运行前冻结。只有应用 bootstrap 会组合生产 Registry。

这些 Registry 是用于组合当前内置应用的私有依赖倒置接缝，不是公开 API。

### Provider

初始内置 Provider：

- `ccusage`：封装查询规划、安全子进程执行、Schema 校验和规范化；
- Demo：提供确定性的进程内记录，不检查外部依赖；
- Dataset command：静态子进程适配器，同时支持遗留 `ccuv.custom/v1` 单一可相加历史指标，以及当前 `ccuv.custom/v2` 多 Metric 协议，包括数据源拥有的值、历史 Ranking 和 Monitor observation。它向 stdin 写入一次请求，校验一份 stdout 响应，并保留有界 stderr 诊断。

Dataset adapter 不是公开的进程内插件 Registry，也不是直接的文件/HTTP/Python 扩展点。Dataset 发现与安装最终解析为已注册的可执行命令；执行层不做已完成结果缓存、范围并集、重叠合并或批处理。命令提供协议事实与 capability；共用处理链仅保留各 Metric 的 aggregation 和图表契约允许的本地投影与呈现行为。Provider 代码不导入图表或展示代码。图表代码不调用 Provider，也不读取外部存储。详见[自定义命令协议](custom-command-protocol.zh-CN.md)。

### Chart

每种内置图表拥有一个 Definition，并可创建任意数量的 Component。Bootstrap 使用彼此狭窄的分层协作者组装 Definition：配置描述、数据需求描述、processor/projector、renderer、运行时设置描述和检查描述。Query、processing 与 presentation 只导入自身需要的协作者 contract，不导入完整 Definition。

### Theme 与 Style

Theme 与 Style 是声明式展示能力。Theme 提供语义颜色角色与调色板，Style 描述兼容的视觉语法。两者都不读取 Provider 数据、不改变 Data Scope、不发起查询、不控制 TUI 生命周期，也不写入终端。

## Animation Host

Animation 是独立资源类型，不是 Chart 变体，也不是所有图表默认经过的后处理阶段。ccuv 在运行时从
`term-animate` 的 curated catalog 发现当前 Host 可用的效果，并使用 catalog 全局唯一的 effect ID 作为选择键。
库会声明效果可嵌入的位置；ccuv 分别为独立动画、Dashboard 动画 Pane 和 Monitor 附件应用这项声明。

`term-animate` 保持纯投影依赖。ccuv 负责终端生命周期、输入、viewport 分配、session 时钟、重绘 deadline、
裁剪和清理，而具名主题仍由动画库负责。它只向声明支持状态的效果传递 active/idle。动画 Pane 不拥有 Provider、
查询运行时、scheduler 或 lifecycle operation。

Monitor 附件只属于其所在的 Monitor Pane；`ranking`、`ranking-dot` 和 `list` 默认启用 `mole-cat`，`line` 和 `cumulative-bars` 默认关闭。启动默认值与运行时进入样式共用 `is_monitor_ranking_style()` 的语义。用户可在 Advanced 控制中切换或关闭附件。内置 Monitor 等待可比较的已接受 interval，并使用已接受的 Token 增量决定 active/idle；Custom Monitor 则使用最新已接受的数据源 observation total，不合成 Token 增量。附件 deadline 只重绘当前 Frame，绝不会发起查询。启用的附件使用 `classic` 主题；高级控制会循环
全部动画库声明为 Monitor 可用的效果，随后进入 ccuv 本地的`无`。这个临时`无`状态不属于 catalog、不创建 provider
工作，也不能用于独立动画或 Dashboard 动画 Pane。

Chart Component 需要 Query 与 Result Processing；动画投影不需要。两者共享终端 Frame 与 Painter 基础设施来组合输出，
但 Animation 不会变成 Chart Component，也不会扩大 chart/provider 的依赖方向。

## Dashboard 组合与持久化

`dashboard.py` 声明内置启动模板；`CLOCK_DASHBOARD_PANELS` 是 `wide-clock`、`narrow-clock` 及 `all` 前导子集共用的四图组合。时钟是独立数字 Animation Pane，包含受信任本地时间状态命令 Overlay。推荐预设选择内容与比例；`all` 是可编辑画廊，不是独立渲染模式。

拓扑使用 `columns` 与前导全宽 `spotlight` Pane 数量；`z` 事务式编辑二者，保留组合、owner 身份与已接受事实。行/列权重向量与新 band 数量兼容时继续保留。Resize 改变 renderer 空间，不改变数据范围，也不自动改变拓扑。

`dashboard_state.py` 提供撤销/重做和 `presets/` 序列化边界共用的声明式状态。用户预设采用 `ccuv.dashboard-presets/v2`；加载会解析已安装 Dataset 引用，并可能执行受信任本地 Dataset 或 Overlay 命令。配置包含 Overlay 来源/显示设置与偏移、附件选择、拓扑和权重；查询结果、观测、凭据、焦点、播放时钟、草稿和有界命令结果历史不持久化。已保存的未知展示样式会校验失败，不会静默迁移。

## 依赖方向

```text
CLI / TUI Driver
       ↓
Bootstrap and use cases
       ↓
Runtime engine
   ↙    ↓     ↘
Config Query Presentation
   ↘    ↓     ↙
       Core
       ↑
Capability contracts
       ↑
Built-in implementations
```

规则：

- Core 只导入标准库。
- Configuration 依赖 Core 值与能力 ID，不依赖 TUI 或 Provider adapter。
- Query 依赖 Core 与 Provider contract，不依赖 CLI、TUI 或 rendering。
- Presentation 依赖 Core 与 chart/theme/style contract，不依赖 Provider adapter。
- Built-in 实现 capability contract。
- Bootstrap 是唯一允许导入所有 built-in 的生产 composition root。
- library module 不导入 CLI parsing。
- Dashboard 不导入 Standalone 私有函数。
- Provider 不导入 Chart；Chart 不导入 Provider。

Import-boundary 测试强制执行这些规则。
