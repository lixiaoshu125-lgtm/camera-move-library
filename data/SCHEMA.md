# 条目格式（data/entries/*.json）

每个文件是一个 JSON 数组，每个元素一条运镜。`tools/build.py` 把所有文件合成 `library.json`，并检查必填字段。

```jsonc
{
  "id": "cm-push-in",              // 新条目用 cm- 开头，小写英文加连字符；从风格图鉴搬来的保留原卡号（seedcam-* / adcam-* / hf-*）
  "name_cn": "推镜头",
  "name_en": "Push in / Dolly in",
  "aliases": ["推", "前推", "慢推", "dolly in", "track in"],   // 中英别名、行话、各模型里的叫法都放这里，搜索靠它
  "type": "推拉",                  // 运动类型，只能从下面「运动类型」里选一个
  "level": "基础",                 // 基础 / 进阶 / 组合 / 转场 / 角度景别（不是运动，只是机位和景别）
  "summary": "摄影机整体往前移动、靠近主体，景别从大变小。",      // 镜头怎么动
  "feel": "替观众往前凑：专注、逐渐投入、情绪升温。",              // 观众什么感觉
  "content": ["人物/时尚", "产品特写"],   // 适合拍什么，从「适用内容」里选 1–4 个
  "genres": ["产品广告", "发布片"],       // 适合什么片种，从「片种」里选 1–4 个
  "mood": ["高级舒缓", "沉浸代入"],       // 从「情绪」里选 1–2 个
  "pairs": "常接特写或产品 logo；和浅景深、慢动作一起用显得高级。",   // 常见搭配
  "pitfalls": "只写 push in 模型会一路推到大特写，要写明推到什么景别为止；每个镜头都推就没重点。",  // 容易翻车的地方
  "spot": "近处的东西变大得比远处快（有视差）。",     // 怎么认（可空）
  "confuse": "变焦推（整张画面等比放大，没有视差）。", // 容易和什么混（可空）
  "prompt_cn": "镜头缓慢向前推进，从中景推到胸口以上近景后停住，背景透视随之变化。",
  "prompt_en": "Slow dolly in toward [subject], from a medium shot to a medium close-up, then hold; the camera physically moves forward with natural parallax in the background.",
  "numbers": "50mm，中景到中近景，4–8 秒，0.15–0.4 m/s，两头各留一拍。",   // 镜头参数（可空）
  "models": ["seedance", "kling", "veo", "runway", "hailuo", "wan", "sora", "luma", "pika", "pixverse", "vidu", "higgsfield", "code"],
                                   // 官方资料里出现过这个运镜词 / 预设的模型（不是「只有这些能做」：运镜名是通用叫法，任何视频模型都能照提示词写）；键名见 data/models.json；"code" = 用代码 / 后期在画面上做
  "model_notes": {"hailuo": "导演模式写 [Push in]", "higgsfield": "预设 Dolly In / Super Dolly In / Double Dolly"},  // 某个模型的专门写法或参数（可空）
  "example": {"kind": "video", "video": "media/seedcam-cam03-pushin.mp4", "poster": "media/seedcam-cam03-pushin.jpg",
              "note": "Seedance 2.5 运镜库的三维预演片（MIT）", "url": ""},
                                   // kind: video（本地示例片）/ link（只有外链，写 url）/ diagram（只有程序画的示意动画）
  "rig": {"preset": "dolly", "from": 6, "to": 3},   // 示意动画的机位写法，见下面「示意动画」；有它看板就能画出镜头怎么动
  "sources": [{"name": "公司广告运镜库", "url": "https://vivago-camera-moves.vercel.app/", "date": "2026-12-07"}],
  "user_notes": ["2026-11-25 用户：……"],   // 用户对这种运镜提过的意见，带日期和原话；没有就空数组
  "related": ["adcam-zoom", "cm-dolly-out"], // 相近或容易混的条目卡号
  "origin": "adcam",               // seedcam / adcam / hfreg / new
  "ad_count": 10                   // 公司运镜库 78 个广告片段里出现几次（只有 adcam 有）
}
```

必填：id、name_cn、name_en、aliases、type、level、summary、feel、content、genres、pairs、pitfalls、prompt_cn、prompt_en、models、example、sources。

## 运动类型（type）
固定｜推拉｜摇（横摇、俯仰）｜横移｜跟拍｜升降｜环绕｜变焦｜滑动变焦｜旋转翻滚｜甩与急动｜手持与稳定器｜航拍与FPV｜穿越｜主体转动｜焦点与景深｜速度与时间｜第一人称与装机｜组合与一镜到底｜转场式运镜｜界面与代码运镜｜景别｜角度机位｜镜头焦段与构图

（后三个不是运动：景别、机位高低角度、焦段构图。搬来的 44 条「角度构图」放这里，写镜头表「景别」「机位」栏时查。）

## 适用内容（content）
人物/时尚｜产品特写｜美食饮品｜汽车交通｜风景城市｜建筑空间｜奇幻科幻｜动作运动｜动画｜界面录屏｜口播真人｜对话剧情

## 片种（genres）
产品广告｜发布片｜数字人口播｜科普短视频｜品牌片｜剧情短片｜MV与时尚片｜旅拍纪录

## 情绪（mood）
稳定克制｜高级舒缓｜沉浸代入｜紧张冲击｜真实随性｜炫技眩晕

## 示意动画（rig）
看板里有一个小的三维线框舞台（主体胶囊、地面网格、背景柱子），按 rig 把虚拟摄影机动起来，标「示意动画」。写法二选一：

- 预设：`{"preset": "<名字>", ...参数}`，预设名和参数见 `site/rig.js` 顶部的表。
- 关键帧：`{"keys": [{"t":0,"pos":[x,y,z],"look":[x,y,z],"fov":40,"roll":0}, {"t":1,...}], "ease":"inout"}`
  坐标：主体站在原点，身高约 1.7，y 向上，摄影机默认在 z 正方向看向主体；t 从 0 到 1；fov 是竖向视角（度），roll 是画面倾斜（度）。
  可选 `"subject":"walk"`（主体沿 x 方向走）、`"subject":"spin"`（主体原地转）、`"subject":"car"`（主体沿 z 负方向快速前进）。

## build 自动加的字段（不用手写）

- `intent`：用途，给不懂运镜的人按目的挑。取值：开场抓眼球、展示产品细节、交代环境和场面、突出人物和情绪、跟着动作走、有速度感、揭晓、反转、镜头之间转场、结尾收住、口播画面不呆板、显得巨大（尺度感）、显得小巧、像模型（后两个 2026-12-10 加，和尺度感对照页互相挂链接）。来自 `data/intents.json`（卡号 → 1–3 个标签）；加新条目时在那里补一行。
- `how`：怎么做出来。「写提示词，各家模型都能试」「有模型带现成按钮 / 预设」「代码 / 后期也能做」「只用代码 / 后期做」。
- `native`：有专门叫法 / 按钮的模型（= `model_notes` 里有的模型）。看板上「哪家模型有专门写法」筛的就是它。

2026-12-08 用户意见（原话大意）：「适配模型的分类并不对，大部分运镜来自 Seedance 官方，但只要知道运镜名称就可以通过其他模型实现；我的目的是给不太懂运镜的人使用。」所以看板不再有「适配模型」筛选，改成上面三个字段。
- `variants`：并进来的几种拍法（每个有 id、name_cn、name_en、summary、pitfalls、prompt_cn、prompt_en，有片子的带 example）。来自 `data/merge.json`：键是主条目，`merge` 里的卡号并进去，`name_cn` / `name_en` 是改成通用叫法的名字（旧名自动进 aliases）。旧卡号在看板和 `--get` 里都会跳到主条目；对照表在 `site/redirect.json`。

2026-12-10 用户意见（原话大意）：「看了 30 多个，好多名称不一样但运镜效果很相近或一样，需要精简，命名尽量和通用的名称对应上。」第一轮我理解错了，把同一类的各种拍法都并了（272 → 155）。用户纠正（2026-12-10 原话大意）：「如果只是推镜头有很多种，我直接在分类里就可以选。我的意思是有许多名字不一样，但画面效果是一样的，一个效果出现了两次，而且是不同的名字。我让你精简的是这一类。」现在的尺度：只并画面效果一样、重复出现的条目（272 → 233；用户又说「那些你不确定的就不要并了」，拿不准的 16 条拆回去了）；同类的不同拍法各留一张卡。

## 片例（film_refs，2026-12-17 加）

别人出的片里用到这种运镜的地方，我们自己没试过。数据在 `data/film_refs.json`，不写在条目里：`_films` 放片子的共同信息（片名、模型、画风、出处），其余键是卡号，每条片例一行：

```jsonc
{"film": "qingman",            // _films 里的键
 "time": "约 3.0–4.25 秒",      // 片子里第几秒（抽帧核对的写明误差）
 "seen": "成片里看到了什么",      // 只写看到的；没出来的照实写没出来，拿不准写拿不准
 "prompt_gist": "原提示词大意",   // 一句话大意，不整段照抄（仓库是公开的）
 "how_to": "要借时怎么写",        // 推测的地方写「没试过」
 "status": "博主出片做出来了 / 部分做到 / 没做到 / 拿不准，自家没试过"}
```

build 合库时按片子分组挂到条目的 `film_refs`：`[{film, name, model, style, url, refs: [上面那些]}]`；被合并的旧卡号会转到主卡。只来自一条片子，不要当成规则。第一批来自《请慢一点》（可灵 4.5 文生视频，二维手绘动画）。
