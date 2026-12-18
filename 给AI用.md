# 给 AI 用：运镜库

写给 Claude（或别的 AI 助手）。在线版 https://lixiaoshu125-lgtm.github.io/camera-move-library/ ，仓库 https://github.com/lixiaoshu125-lgtm/camera-move-library （本机 `C:\Users\langh\repos\camera-move-library`）。下面几种读法结果一样，哪种能用就用哪种：

1. **直接抓在线文件**（任何能联网的 AI、任何账号都行）：`https://lixiaoshu125-lgtm.github.io/camera-move-library/llms.txt`（说明 + 全部条目的索引）、`https://lixiaoshu125-lgtm.github.io/camera-move-library/library.json`（全部条目）、`https://lixiaoshu125-lgtm.github.io/camera-move-library/models.json`（各模型运镜写法）。
2. **本机有仓库时读文件**：`library.json`、`data/models.json`；字段含义见 `data/SCHEMA.md`。
3. **命令行**：`python -I -X utf8 tools/search.py 关键词 [--type 环绕] [--intent 开场] [--content 产品特写] [--model kling（只留可灵有专门写法的）] [--genre 发布片]`；`--get 卡号` 取全文；`--facets` 看分类；`--model-info hailuo` 看某个模型官方怎么控运镜。
4. **MCP 插件**（可选，`mcp/server.py`，工具 `search_moves`、`get_move`、`list_facets`、`model_camera_guide`）：不装也不影响上面几种。

## 什么时候用
- 写镜头表 / 镜头卡的「运镜」「机位和构图」「和上一镜的关系」栏（ai-film-shotlist 技能）。
- 写视频提示词里镜头怎么动（ai-film-generate 技能）。
- 拆参考片时判断原片用的是哪种运镜：看条目的「怎么认」（spot）和「容易和什么混」（confuse）。
- 换模型、或某个运镜模型做不出来时：`model_camera_guide` 查那个模型官方认什么写法、有没有运镜参数或预设。

## 怎么挑
1. 先定这一刻要什么情绪（稳定克制 / 高级舒缓 / 沉浸代入 / 紧张冲击 / 真实随性 / 炫技眩晕），再按内容（产品特写、口播真人…）和片种搜：`search_moves(mood=…, content=…, genre=…)`。不给关键词时，基础的、广告里最常用的排前面。
2. 一条片子的运镜要有变化：不是每条都固定，也不是同一种用到底；固定镜头也要写明是有意固定。希区柯克变焦这类抓眼的只放在「意识到了什么」的那一下。
3. 给用户挑时发在线链接（`https://lixiaoshu125-lgtm.github.io/camera-move-library/#卡号`；本机看板是 `http://127.0.0.1:8771/site/index.html#卡号`，要先 `python -I -X utf8 tools/serve.py`），让用户看示例片，不要只给文字描述。

## 怎么写进提示词
- 取 `get_move(id)` 的 `prompt_cn` / `prompt_en`，把【主体】/ [subject] 换成画面主体；有 `prompt_line`（套用句）的更短，可直接拼。
- **一个镜头只写一种主运镜，运镜单独一句**，写明起止景别或幅度、速度、停在哪（只写 push in，模型会一路推到大特写）。
- 看 `pitfalls`（容易翻车的地方）和 `user_notes`（用户提过的意见、我们在片子里试出来的；标了「只来自一条片子」的不要当规则）。
- 看 `film_refs`（别人片子里的用法）：别人出的片里第几秒用了这种运镜、成片做没做到、原提示词大意。都是我们自己没试过的，只当参考；成片没做到的那几条正好说明哪种写法不保险。
- 看 `models` 和 `model_notes`：这条运镜哪些模型靠文字能做、哪个模型有专门的预设或指令（如海螺的 `[Push in]`、Higgsfield 的预设名）。`models` 里只有 `seedance` 的多段调度条目，原库是用三维预演片当参考视频出的，只写文字不稳。`code` = 用代码或后期在画面上做（界面放大、跳切放大、变速、转场拼接），不要交给视频模型。
- 条目的 `type` 是「景别」「角度机位」「镜头焦段与构图」的不是运动，是镜头表里「景别」「机位」栏的写法。

## 规矩
- **生成任何视频之前**（包括几美元的小样）先说出哪几段、怎么做、多少钱，等用户明确同意。
- 示例片只用来看镜头怎么动（多数是胶囊人的三维预演片，或借用的同类示例），不是成片样子，不照搬画面内容。
- 看板上标「示意动画」的是程序画的线框图，只表示机位怎么走。
- 标「代码示意」的示例片是我们用代码做的（虚构人物和界面），演示界面运镜、口播后期运镜怎么动；这类运镜本来就该用代码或剪辑做，不交给视频模型。
- `data/models.json` 里各模型的说法都带出处和查的日期（2026-12-07），「把握」写低的（Pika、PixVerse 等）用之前点出处再核一遍；官方页面会变。

## 卡号不能换（2026-12-13 用户定）
别的库（组合效果库、以后的分镜模板库）和做过的片子都按卡号引用这里的卡，卡号一换，那边就全断了。
- **卡号只增不改**：改名、改内容、重新分类、改数据结构，都不动已有卡号。
- **合并重复**：留下的那张用原卡号；被并掉的旧卡号要还能查到，并指向留下的那张。现在就是这么做的：合并表在 `data/merge.json`，旧卡号查询时自动转到主卡。
- **不要了的卡**：在条目上标停用（写原因和替代卡号），不从数据里删；看板可以不显示，但按卡号还要查得到。
- **大调整前后对一遍**：动手前存一份全部卡号清单，改完逐个查，旧卡号全都还查得到才算改完。
- 用户原话：「把分镜资源库的卡号对应上原本的资源库……原本的资源库在进行大规模的调整的时候，不要把卡号全部都换了。」

## 加条目 / 改条目
见 README.md「继续加条目」。改完跑 `python -I -X utf8 tools/build.py`，看 `data/build-problems.txt` 是空的，再提交。
