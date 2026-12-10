# Dataset 使用者指南

[English](dataset-user-guide.md) · [开发者指南](dataset-developer-guide.zh-CN.md)

Dataset 用于接入 `ccusage` 之外的指标，例如阅读、CI、构建、花费或本地服务活动。ccuv 负责图表和交互，Dataset 可执行程序负责查询自己的数据源。

## Dataset 能做什么，不能做什么

Dataset 可以增加可独立选择的 Metric，并分别声明单位、filter、分组、summary、历史图支持和数据源拥有的 Monitor observation。Dataset 也可以把语义关联的 Metric 放进作者声明的 Metric Group，便于选择和快速切换。因此它适合接入阅读、构建、请求、金额、字节或本地服务活动等外部数据。ccuv 仍负责终端 UI、Dashboard 布局、刷新调度和内置 `ccusage` Token 图；Dataset 不会修改或并入内置 Token 采集。

目前每个 Dataset 都是 ccuv 在每次操作时启动的可执行命令：ccuv 向命令 stdin 写入一份 JSON 请求，从 stdout 读取一份 JSON 响应，然后命令退出。这不是插件系统、持久服务连接或文件导入功能。Dataset 内部可以访问自己的 API、文件、数据库或本地服务，但用户安装/注册的是可执行命令，而不是让 ccuv 直接连接 HTTP endpoint、socket、Python module 或数据文件。

## 开始前先看状态

交互管理器：`ccuv dataset`；只查看文字列表：`ccuv dataset list`。

只有 Dataset 已启用、最近 Probe 成功且所有必需环境变量存在时才是**可使用**。`需要配置` 表示缺少必需变量；`不可用` 表示最近刷新 Probe 失败；`已禁用` 表示不会出现在 Dashboard 选择器中，且不会被刷新。

## 安装或注册

### 本地命令

适合开发中的 Dataset 或机器上已有的工具。命令可有固定参数，ccuv 保存的是 argv，不是 shell 字符串：

```bash
ccuv dataset add-local /absolute/path/to/my-dataset --profile personal
ccuv dataset list
```

命令会立刻执行 Probe。后续 `--dataset` 使用的是 Probe 返回的 Dataset ID，而不是可执行文件名。开发者修改 Probe 后重新运行相同 `add-local` 即可刷新；相同 ID 会替换原本地注册。

也可在管理器中操作：`ccuv dataset` 后按 `+`，选 **Local command**，像在 shell 中一样输入命令，Enter Probe 并注册。这里只用 shell 式规则拆分文本为 argv，不会启动 shell。

### 官方 Dataset

1. 运行 `ccuv dataset`，按 `+`，选 **Browse official datasets**。
2. 用 `j/k` 或方向键选 Dataset，Enter 查看版本、支持图、环境变量和来源详情。
3. 再按 Enter 下载、校验、安装、注册当前平台的 release asset；Escape 返回不安装。

官方目录有签名校验，但某项仍可能因没有当前 OS/arch 的 archive 而不可安装。

### 任意兼容 GitHub 仓库

1. `ccuv dataset`，按 `+`，选 **Install from GitHub**。
2. 输入 `OWNER/REPOSITORY` 或 `https://github.com/OWNER/REPOSITORY`，Enter。
3. ccuv 查找 latest release、当前平台 archive 和 checksum，并展示确认界面。
4. Enter 安装；Escape 编辑或取消。

仓库必须发布兼容的 native archive、checksum 和有效 manifest；缺任一项都会拒绝安装。GitHub 安装不等于官方 Dataset；若该仓库也在官方目录，ccuv 会走官方验证 artifact。

## 管理器完整操作

| 操作 | 按键 | 会发生什么 |
| --- | --- | --- |
| 选择 | `j` / `k` 或方向键 | 移动当前注册项。 |
| 详情 | Enter | 查看 Metric、支持图、环境变量、来源、版本；Enter/Esc 返回。 |
| 添加 | `+` | 选择官方、GitHub 或本地命令。 |
| 刷新 | `r` | 对每一个启用的 Dataset 重跑 Probe、更新安全元数据，并检查官方/GitHub 受管理 Dataset 的新 Release；完成提示会报告不可用和可升级数量。Dashboard 选择器使用已注册的成功 Probe 快照，不阻塞等待新 Probe；Custom Monitor 仍会在采样前执行新的 runtime Probe。 |
| 启用/禁用 | `d` | 切换当前项能否用于 Dashboard 和刷新。 |
| 删除 | `x` | 确认后删除。本地只删除 ccuv 注册；官方/GitHub 还删除受管理安装文件。 |
| 升级当前 | `u` | 当前选中 Dataset 已检测到新 Release 时，确认并只升级这一项。 |
| 升级全部 | `U` | 确认并升级所有已检测到新 Release 的 Dataset，单项失败不会阻断其余升级。列表和详情都会展示当前与候选版本。 |
| 帮助 | `h` | 查看当前管理器控制和配置说明。 |
| 退出 | Ctrl-C | 关闭管理器。 |

必需变量要在启动 ccuv 的环境中设置，例如：

```bash
export EXAMPLE_ACTIVITY_TOKEN='...'
ccuv dataset
```

管理器只展示变量名和 Dataset 提供的设置说明，绝不会显示或保存值。改完环境变量后重启 ccuv 并按 `r`。

## 在 standalone 中使用

先选 Metric 声明过的图类型。`--dataset` 是注册 ID；多 Metric Dataset 没有 default Metric 时必须给 `--metric`，想选择非默认 Metric 时也要给。

```bash
ccuv chart timeline --dataset example-activity --metric events
ccuv chart ranking --dataset example-activity --metric events --period 30d
ccuv chart monitor --dataset router --metric tokens
```

通过 `ccuv dataset` 的详情查看每个 Metric 支持哪些图。历史 Metric 可以支持 Timeline、Calendar、Stack、Ranking 的任意组合；只有声明 Monitor capability 的 Metric 才能运行 Monitor。

Custom Timeline 与 Stack 的纵轴遵循 Ranking 相同的 Metric 格式策略：`sum_format: "number"` 默认使用 K/M/B 紧凑标签，不依赖单位 ID；`duration-minute` / `duration-second` 则显示自然时长。数值精度遵循 Unit 声明，轴标签不重复附加单位名称，以保留绘图空间。单条 total 序列使用主题的第一个分类色，不改变分组序列的稳定配色。Metric 标题仍由 Dataset 提供（例如 Router Token 数），不会替换成内置图身份。Pane 摘要以及按终端显示宽度换行的本地化警告会在绘图前预留高度，使日期轴保持在可用图表区域内。

当 Dataset 声明 Metric Group 时，交互式 Dataset 选择器会显示本地化的 Group 标题，并把成员 Metric 缩进到标题下；空 Group 不显示。未加入 Group 的 Metric 仍在所有 Group 后平铺显示。未声明 Group 的 Dataset 保持原有平铺选择器。窄选择器中向上导航会先显示被裁掉的组标题，再让选择回绕，以保留当前 Metric 的上下文。

在已选中的 Custom 图 Pane 内，`m` 和 `M` 会在当前 Group 中支持当前图表类型的 Metric 间前后循环。ccuv 会保留兼容查询选择，而不是盲目应用全部目标启动默认值；按目标 capability 规范化分区/分组，并可针对目标报告的不支持周期、分区、分组、非 Ranking 粒度、filter 或 Top 使用目标 defaults/capability 重试。仅目标响应成功后提交切换；等待期间仍选中已接受 Metric 并保留事实，最终失败会回滚到此前图或 Monitor 并显示错误。

Custom 历史 Pane 的 `p` / `P` 只会在所选 Metric 与图表类型非空、有序的 `periods` 声明中循环。省略 `periods` 时，ccuv 使用通用周期序列，Dataset 可在运行时拒绝请求。准确的声明可以避免用户进入已知不支持的周期。如果同一图表的不同 grouping 受不同源端限制，Dataset 必须声明所有已公开 grouping 都有效的周期交集，或把它们建模为独立 capability。

Dataset 可建议初始 period、group、Top N、Other、style、theme、Ranking 标签颜色模式和 Monitor 本地显示范围，但只是建议。显式参数优先：

```bash
ccuv chart timeline --dataset example-activity --metric events \
  --period 30d --group-by project --top 3 --filter category=work \
  --style points --theme classic
```

Custom Dataset 使用 `--group-by`，不是内置图的 `--by`；只有 Dataset 已返回对应运行时 option 时才可使用可重复的 `--filter ID=OPTION`。带 `--dataset` 时不能同时用内置 `--agent`、`--model`、`--project`、`--cache`。无效 Dataset default 只会忽略对应字段，不会阻止图表打开。同一查询刷新失败可保留已接受图并显示错误；查询变更会立即显示候选标题/范围和“查询中”状态，不显示旧事实，失败后只保留候选/错误。关联 Metric 切换是独立事务，最终失败会回滚。

### Ranking 标签颜色与 V2 分段（ccuv 0.4.1+）

```bash
ccuv chart ranking --dataset example-activity --metric events \
  --label-color band --legend below-title
```

`--label-color` 接受 `change`（默认）、`increase`、`decrease`、`direction`、`band`、`none`。前四种依据数值变化，`band` 使用当前 V2 Ranking 响应的 `data.bands` / 条目 `band_id`，`none` 不额外着色。刷新差值（包括零）优先于上一周期比较；连续相同值显示中性 `-`，不触发变化高亮，但仍保留 Band 着色。排序、数值、箭头和搜索高亮不受影响。

分段是可选响应事实，不是 Dataset RGB 配色。ccuv 0.4.2 起，Metric 可以另外用 `defaults.ranking.label_color_mode` 建议初始模式（例如 `band`），但仅返回分段绝不会自动启用着色。显式 `--label-color none` 可关闭该建议；任意显式 CLI 模式、已保存 preset 的模式或后续 Advanced `C` 选择均优先。同 Group Metric 成功切换时，仅在没有显式用户选择的情况下应用目标声明的模式；省略时继承模式回到 `change`，切换失败保留旧模式。替换 Pane 的图表类型会创建新 Pane 并使用自身启动默认值。只有当前实际出现且具名的分段生成图例；无名分段仍可着色，未分类和 Other 保持普通样式。Ranking 的 `--legend` 只接受 `below-title` / `hidden`：默认 `below-title` 使用独立图例行，`hidden` 只隐藏图例，不关闭着色。Advanced 页用 `C` 切换可用模式、`l` 切换图例；这些本地设置不查询，支持撤销/重做并随 preset 保存。Advanced 页 `%` 同时控制组和条目占比，包括 `list`；显式切换前保留 Dataset 的默认值。`C` 只在已接受响应包含分段时提供 `band`，但显式指定或已保存的 `band` 在分段缺失时仍保留，显示普通标签且无图例。图例独立放在各组标题下或平铺图主标题下，搜索和滚动不会改变它。`l` 仅在 `band` 模式且已接受投影有实际使用的具名分段时提供；隐藏时仍可用，方便重新显示。主题颜色耗尽后重复，高度允许时最多两行。

没有 Dataset 自带的 `display` 时，fallback 数值（包括 Other）遵循 Metric 的 `sum_format`：默认 `number` 使用十进制 K/M/B 并保留单位，`duration-minute` / `duration-second` 生成本地化的小时/分钟/秒文本；Dataset 自带显示文本保持不变。旧版 ccuv 可以正常显示 Ranking，但可能忽略分段着色。Dataset 作者应遵循[开发者指南](dataset-developer-guide.zh-CN.md#ranking-分类事实)。

## 在 Dashboard 中使用

### 交互方式

1. 用 `ccuv dashboard --empty` 启动干净布局，或打开普通 Dashboard。
2. 双击 Empty Pane 选中，再按 `r` 选择类型。
3. 选择 **Dataset**，选一个可使用的注册项；多 Metric 时选 Metric。声明了 Metric Group 时，Metric 会缩进显示在对应 Group 标题下。
4. 从该 Metric 支持的 chart kinds 中选一种。
5. ccuv 使用已注册 Probe 快照完成选择、应用有效首屏建议、再查询 Pane；Custom Monitor 会先执行新的 runtime Probe。配置或源端错误会显示在 Pane，不会用零覆盖数据。

`r` 也可通过同一选择器替换已有 Pane。选择 **Local command** 会打开高级 Dataset ID/命令表单；Dataset 选择不会显示命令路径。动画 Advanced 页的 `e` 是独立的 Overlay 编辑器，不是 Dataset 数据源编辑器。

无名称的 `dashboard --empty` 保留显式 Pane，再补入 Empty Pane 直到至少四个（更多时不截断）；`--columns` / `--spotlight` 控制位置，`--column-weight` / `--row-weight` 控制权重，不添加时钟。具名 `dashboard NAME --empty` 则替换全部 Pane（包括时钟/动画），在内存中保留预设 Pane 数和其他配置，不改写保存的预设。具名启动仅允许 `--demo`、`--lang`、`--empty`、`--ccusage-bin`、`--timezone` 和上述四个拓扑/权重选项作为附加覆盖。

之后可在 Pane 调整 period、group、Dataset 本次响应提供的 filter、Top、Other、style、theme、Monitor 本地显示范围。这些是当前运行本地状态，不会修改 Dataset 或注册。

### CLI 声明 Pane

```bash
ccuv dashboard --empty --columns 2 --spotlight 0 \
  --pane 'chart timeline --dataset example-activity --metric events' \
  --pane 'chart ranking --dataset example-activity --metric events --period 30d' \
  --pane 'empty' \
  --pane 'chart monitor --dataset router --metric tokens'
```

每个 `--pane` 都是正常 chart fragment。Metric capability 仍限制 ccuv 实际会发送的请求；CLI 参数仍会覆盖 Dataset default。Preset 会保留 Custom Ranking 的条目间距和 Monitor 附件；共享同一 Dataset ID 的 Pane 必须解析为相同命令，ccuv 会拒绝含混的来源命令，而不是静默选择其一。

## 保存、迁移与排错

Dashboard preset 会保存 Dataset ID、图表配置、本地命令 Dataset 的 argv 和命令驱动 Overlay，但不会保存查询结果、环境变量或凭据。因此 preset 属于可信的本地自动化配置：加载它会执行其中保存的命令，只能保存和加载你信任的 preset。若需要在其他机器复用，建议发布 GitHub 或官方 Dataset。

| 现象 | 检查方法 |
| --- | --- |
| `Dataset ... is not installed` | `ccuv dataset` 添加/注册，并使用 Probe 返回的 ID。 |
| `需要配置` | 详情中查看必需变量，设置后重启 ccuv 并按 `r`。 |
| GitHub 无法安装 | repo 需要 latest 非 draft release、平台 `.tar.gz`、checksum 和有效 manifest。 |
| Metric 或图类型不能选择 | Probe 没声明 capability；换支持的 Metric/kind 或联系开发者。 |
| filter/group 失败 | capability 可能变了；按 `r` 刷新后选择声明过的值。 |
| Monitor 时间范围似乎不对 | Dataset 的 `window_seconds` 是事实窗口；本地 `window` 控制仅改变 ccuv 显示多少已接受历史。 |
| 请求失败后仍显示旧图 | 同一查询刷新失败会保留最后接受的图；变化后的查询只显示候选/错误，不混用旧选择的数据。 |
| Dashboard 选择 Dataset 后显示“不可用” | 新 Probe 发现没有可选 Metric/chart capability，或 Dataset 响应无效。用 `ccuv dataset` 检查 Dataset，修复配置后重试。 |
| Dashboard 拒绝 Dataset 命令冲突 | 同一 Dataset ID 的 Pane 必须使用等价 argv（指向同一文件的绝对路径别名可接受）。替换或移除冲突 Pane。 |
