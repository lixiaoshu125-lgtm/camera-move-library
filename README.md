# 运镜库（camera-move-library）

**在线看：https://lixiaoshu125-lgtm.github.io/camera-move-library/**（公开版，推送到 main 后由 `.github/workflows/pages.yml` 自动发布，约 1 分钟生效）

把「镜头怎么动」收全、讲清、配上示例和提示词写法：写镜头表、写 AI 视频提示词时直接查。主要给 AI 用：任何账号的 AI 直接抓 `https://lixiaoshu125-lgtm.github.io/camera-move-library/llms.txt` 和 `library.json` 就能用（见 [给AI用.md](给AI用.md)）；人看就开在线版。

- **233 条**（2026-12-10）：风格图鉴原有的 157 条整条搬来，新补 115 条，共 272 条；其中 39 条是重复的（同一个画面效果、只是名字或来源不同），并进了留下的那条（合并表和通用名在 `data/merge.json`，想拆回来把卡号从 merge 里删掉再 build），看板上是 233 条。
- 每条有：中文名、英文名、别名、镜头怎么动、观众什么感觉、适合拍什么和什么片种、常见搭配、容易翻车的地方、怎么认、容易和什么混、中英提示词、适配的模型和各模型的专门写法、示例（示例片 / 外链 / 程序画的示意动画）、来源；用户提过意见的条目挂着原话和日期。
- **16 家视频模型官方怎么控制运镜**（参数、预设 / 指令全表、官方点名的运镜词、推荐句式、限制、出处、查的日期）：`data/models.json`，看板右上「各模型怎么写运镜」。
- 给 AI 用的入口：[给AI用.md](给AI用.md)。

## 比原来的 157 条多了什么

| | 原来（风格图鉴里的运镜） | 现在 |
|---|---|---|
| 条数 | 157 | 272（+115），去掉重复后 233 |
| 每条的内容 | 中文名、一句画面描述、广告里怎么用；提示词只有公司运镜库那 19 条有 | 每条都有中英提示词、别名、翻车点、搭配、怎么认、适配模型 |
| 转场式运镜 | 1 条 | 16 条（甩镜转场、遮挡转场、推入黑、匹配运动、穿越屏幕、穿入眼睛、伪一镜到底…） |
| 界面 / 代码 / 口播后期运镜 | 2 条 | 17 条 + 口播后期 6 条（Ken Burns、2.5D 视差、跟随光标、便当格拉远、跳切放大、关键词急速变焦…） |
| 速度与时间 | 1 条 | 10 条（升格、降格、变速、定格、延时、移动延时、慢门拖影…） |
| 工具自带预设 | 只在公司运镜库的对照表里 | Higgsfield 18 条单独成条；海螺 15 条方括号指令、可灵 / PixVerse / Luma / LTX 预设对到对应条目的「各模型写法」 |
| 无人机 / 稳定器 / 手机招式 | 航拍几条 | 加 DJI 一键短片 6 种、MasterShots、聚焦 / 兴趣点环绕 / 智能跟随、Osmo 旋转拍摄等 21 条 |
| 组合运镜、影视标准术语查漏 | — | 边推近边升、边拉远边升、边推近边摇、环绕推近、对冲运动、车载摇臂、索道、机械臂、主观镜头变体等约 30 条 |
| 模型写法 | 没有 | 16 家，带出处和日期 |
| 用户意见 | 散在 ai-film 技能里 | 按运镜挂到条目上（推镜头、希区柯克变焦、手持、甩镜、固定、跟拍等 11 类，连带细分条目共 42 张卡上能看到） |
| 示意 | 只有示例片 | 界面 / 代码 / 口播后期等 19 条有我们用代码做的示例片（2026-12-08，不花钱，`tools/render_own_previews.py`）；还没示例片的 96 条有程序画的线框示意动画（机位怎么走 + 俯视路线） |

和公司广告运镜库（https://vivago-camera-moves.vercel.app/ ，2026-12-07 取数据核对）对过：它的 19 种运镜、78 个广告片段出处、46 个 Higgsfield 预设对照都在库里（19 种是 `adcam-*`，片段出处在详情页，预设在「各模型写法」里）；它有、我们没收的只有品牌广告片段的视频本身（版权归各品牌，只记了出处链接）和「怎么自动识别运镜」那一页。我们有、它没有的是其余 253 条。

## 来源（条目 14 处 + 模型官方文档 16 家）

| 来源 | 条数 | 说明 |
|---|---|---|
| [Seedance 2.5 运镜库](https://github.com/sirioberati/ai-filmmaking-camera-control-seedance-2-5)（sirioberati，MIT） | 137 | 每条有三维预演片当示例；经风格图鉴搬来 |
| [公司广告运镜库](https://vivago-camera-moves.vercel.app/)（Vivago，内部） | 19 | 广告里最常用的 19 种 + Higgsfield 预设对照；示例借用上面同种运镜的预演片 |
| [HyperFrames 官方模板库](https://github.com/heygen-com/hyperframes)（Apache-2.0） | 1 | 代码版希区柯克变焦 |
| StudioBinder、No Film School、Wikipedia（Cinematic techniques）、Epidemic Sound、Wolfcrow | 58 条里的一部分 | 影视标准术语、组合运镜、转场式运镜；查不到单一出处的标了「通用影视术语」 |
| Higgsfield Camera Controls / Cinema Studio 官网 | 18 | 只有预设名是官方的，说明是按名字和常规拍法写的，条目里注明了 |
| DJI Osmo 官方 FAQ、DroneXL / Heliguy / Digital Camera World 的 DJI 评测 | 14 | 一键短片等；DJI 官网功能页没抓到，出处是第三方评测 |
| 通用做法（界面、代码、口播后期） | 约 25 | 没有单一出处 |
| 16 家模型的官方文档 | — | 可灵、Seedance、海螺、万相、Vidu、PixVerse、混元、Veo、Sora、Runway、Luma、Pika、Higgsfield、Midjourney、Grok、LTX；逐家出处在 `data/models.json` |

各模型调研里把握低的（照实写在每家的 `confidence` 里）：PixVerse 的预设枚举和 LTX 的 camera_motion 来自第三方转述；可灵 API 的 camera_control 只查到 2024 年旧说明；Pika 没有官方运镜说明；Luma 的预设名是 Ray2 时期的。Sora 2 的 API 调研时查到已于 2026-09-24 关停，所以条目的适配模型里不列它。

新补的 115 条是便宜模型的子代理联网整理的，结构和取值过了脚本检查，文字我只抽查过；别名、搭配、「模型上容易怎样」这些多是按行业常识写的，没有逐条实测。用的时候发现不对，直接改条目。

## 第一次用（新电脑 / 新账号）

不用装任何包，只要 Python 3。

```powershell
python -I -X utf8 C:\Users\langh\repos\camera-move-library\tools\serve.py
```

浏览器开 `http://127.0.0.1:8771/site/index.html`。顶上「我想要……」按目的挑（开场、展示产品、转场、结尾……）；左栏按运动类型、级别、适合拍什么、片种、情绪、怎么做出来、哪家模型有专门写法、有没有示例片筛；卡片上直接复制提示词；顶上搜索（按 `/` 聚焦）；点卡片看详情，← → 翻卡；右上「各模型怎么写运镜」看 16 家模型。

给 AI 用（详见 [给AI用.md](给AI用.md)）：最省事是让 AI 直接抓在线的 `llms.txt` / `library.json`；本机还可以用命令行检索，或者装成 MCP 插件（可选）：

```powershell
claude mcp add --scope user camera-move-library -- python -I -X utf8 C:\Users\langh\repos\camera-move-library\mcp\server.py
```

```powershell
python -I -X utf8 C:\Users\langh\repos\camera-move-library\tools\search.py 推近 产品 --model kling
```

或者让 AI 直接读 `library.json` 和 `data/models.json`。

## 目录

| 什么 | 在哪 |
|---|---|
| 全部条目（合好的，AI 和看板都读它） | `library.json`（`tools/build.py` 生成，不要手改） |
| 条目源文件（要改改这里） | `data/entries/*.json`，格式见 `data/SCHEMA.md` |
| 各模型运镜写法 | `data/models.json` |
| 用户意见（按卡号挂） | `data/user_notes.json`；出处全文在本机 `research/内部/ai-film-运镜叫法和用户意见.md`（内部资料，不进仓库） |
| 同一种运镜的总条目和细分条目对照 | `data/twins.json`（互挂「相近的运镜」，用户意见从总条目带到细分条目） |
| 模型指令 / 预设对到条目 | `data/model_map.json` |
| 不收的卡号（重复的） | `data/skip.json` |
| 看板 | `site/index.html`、`site/rig.js`（示意动画）、`site/media/`（示例片，约 7 MB） |
| 命令行检索 / MCP 插件 | `tools/search.py`、`mcp/server.py` |
| 缺示例片的清单和报价 | `缺示例清单.md`（`tools/missing_examples.py` 生成） |
| 自做示例片（代码示意动画） | `tools/own_previews/demos.html`（每个卡号一段动画）、`tools/render_own_previews.py`（要 playwright + ffmpeg；渲染到 `site/media/`，build 自动挂上） |
| 调研原件 | `research/`（风格图鉴 157 条原样、模型调研两份）；`research/内部/` 是公司运镜库原始数据和用户原话全文，只在本机、不进仓库 |
| 在线版给 AI 读的文件 | `site/llms.txt`、`site/library.json`、`site/models.json`（build 生成） |
| 做到哪了 | `进度.md` |

## 继续加条目

1. 在 `data/entries/` 里加一个 JSON 文件（或往现有文件里加），照 `data/SCHEMA.md` 写；卡号用 `cm-` 开头。可以派子代理联网整理，把 SCHEMA.md 和 `research/已有条目名单.txt` 给它查重。
2. 没有示例片的写 `rig`（示意动画，预设见 `site/rig.js` 开头）；有示例片的放 `site/media/<卡号>.mp4` 和 `.jpg`，`example.kind` 写 `video`。
3. `python -I -X utf8 tools/build.py`，看输出的「问题 0 条」（明细在 `data/build-problems.txt`）；刷新看板看一眼；`python -I -X utf8 tools/missing_examples.py` 更新缺示例清单；提交并推送（推到 main 后在线版自动更新）。
4. 公司运镜库更新了：把新的 `data.json` 存进 `research/内部/`，改 `tools/convert_adcam.py` 里的文件名重跑。
5. 用户对某种运镜提了意见：写进 `data/user_notes.json` 对应卡号下（带日期、原话、哪条片子；只针对一条结果的照原样记，不写成规则），重跑 build。
6. 看到别人的片子用了某种运镜（有成片、最好有公开提示词）：写进 `data/film_refs.json`（格式见 `data/SCHEMA.md`「片例」），写清第几秒、成片看到了什么、原提示词大意，没出来的照实写，标「自家没试过」。
7. 模型出了新版本或换了写法：改 `data/models.json`（带出处和日期）和 `data/model_map.json`。

## 规矩

- 生成任何视频前（包括补示例片的小样）先报哪几段、怎么做、多少钱，等用户明确同意。这个库到现在没有生成过任何视频。
- 示例片是三维预演片或借用的同类示例，只看镜头怎么动，不是成片样子。
- 仓库和在线版是公开的（用户 2026-12-08 定：主要给 AI 用，为方便看做成 GitHub Pages，是不是插件不重要）。公司运镜库那 19 条的词条、提示词和广告片段的出处链接在里面（和风格图鉴公开版一样的处理）；品牌广告片段的视频不收，公司运镜库的原始数据和用户原话全文只留本机 `research/内部/`。
- 示例片的许可：Seedance 运镜库的三维预演片 MIT（sirioberati），HyperFrames 预览 Apache-2.0（HeyGen），标「代码示意」的是我们自己做的。

## 当初的任务（2026-12-07）

照「视频风格图鉴」的做法做一个独立的运镜库资源站：157 条搬来再查缺补漏；补影视标准术语、各模型官方运镜写法、公开教程里的条目；每条有中英名、别名、说明、适用、搭配和翻车点、中英提示词、适配模型、示例、来源；本地看板能按运动类型、适用内容、适配模型筛选和搜索；有给 AI 用的检索工具；没有示例视频的不自己生成，列清单报价交用户决定；本地做完再问要不要公开（2026-12-08 用户定了公开，见上面「规矩」）。
