"""把公司广告运镜库（data.json，19 种）和风格图鉴里 HyperFrames 那 1 条运镜转成本库格式 → data/entries/adcam.json
用法：python -I -X utf8 tools/convert_adcam.py   （公司站更新后：先把新的 data.json 存到 research/内部/，改下面 SRC 再跑）
手写的补充（类型、适用内容、片种、翻车点、示意动画）在 EXTRA 里。"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "research" / "内部" / "vivago-data-2026-12-07.json"  # 公司内部原始数据只留本机，不进仓库；没有就从公司运镜库 /data.json 再取一份
ATLAS = ROOT / "research" / "atlas-157-原样.json"
URL = "https://vivago-camera-moves.vercel.app/"
ALL = ["seedance", "kling", "veo", "runway", "hailuo", "wan", "sora", "luma", "higgsfield"]
# id: (type, level, content, genres, pitfalls, rig, models)
EXTRA = {
 "static": ("固定", "基础", ["口播真人", "产品特写", "界面录屏"], ["数字人口播", "产品广告", "发布片", "科普短视频"],
   "不写「镜头完全不动」模型常自己加慢推或漂移；整条片全是固定会显得呆，要靠主体动作和剪辑给节奏。", {"preset": "static"}, ALL),
 "pan": ("摇（横摇、俯仰）", "基础", ["风景城市", "建筑空间", "人物/时尚"], ["品牌片", "产品广告", "旅拍纪录"],
   "模型容易把摇做成横移（机位跟着走）；要写「机位不动，只转机身」，并写清从哪摇到哪、停在什么上。", {"preset": "pan"}, ALL),
 "tilt": ("摇（横摇、俯仰）", "基础", ["人物/时尚", "建筑空间", "产品特写"], ["产品广告", "品牌片", "MV与时尚片"],
   "容易被做成升降（机位上下移）；上摇人物时脸和服装细节中途容易变，幅度别太大。", {"preset": "tilt"}, ALL),
 "push_in": ("推拉", "基础", ["人物/时尚", "产品特写", "口播真人", "美食饮品"], ["产品广告", "发布片", "数字人口播", "品牌片"],
   "只写 push in 模型会一路推到头肩大特写，要写明推到什么景别为止；每个镜头都推就没重点；推到很近的脸，长相容易走样。", {"preset": "dolly", "from": 7, "to": 3.2}, ALL),
 "pull_out": ("推拉", "基础", ["风景城市", "产品特写", "人物/时尚"], ["产品广告", "发布片", "品牌片"],
   "拉出来露出的环境是模型现编的，首帧里没有的东西容易乱；要么给尾帧，要么在提示词里写清拉出来看到什么。", {"preset": "dolly", "from": 2.8, "to": 8}, ALL),
 "truck": ("横移", "基础", ["产品特写", "风景城市", "人物/时尚", "美食饮品"], ["产品广告", "品牌片", "发布片"],
   "容易被做成摇；要写「机位横向平移，前景比背景移得快」，画面里得有前景物才看得出视差。", {"preset": "truck"}, ALL),
 "pedestal": ("升降", "基础", ["建筑空间", "风景城市", "人物/时尚", "产品特写"], ["品牌片", "产品广告", "发布片"],
   "容易和上下摇混；升起来以后露出的远处是模型现编的，大幅上升时主体容易变形或消失。", {"preset": "crane", "from": 0.8, "to": 5}, ALL),
 "orbit": ("环绕", "基础", ["产品特写", "人物/时尚", "汽车交通"], ["产品广告", "发布片", "MV与时尚片"],
   "绕到背面时模型要现编背面，人脸、产品 logo 容易变；写清绕多少度（四分之一圈、半圈），别默认一整圈。", {"preset": "orbit"}, ALL),
 "follow": ("跟拍", "基础", ["人物/时尚", "动作运动", "汽车交通"], ["产品广告", "品牌片", "MV与时尚片", "旅拍纪录"],
   "主体走路时脚步容易滑、背景循环；写清跟在身后、身侧还是前面倒退着拍，以及保持什么景别。", {"preset": "follow"}, ALL),
 "handheld": ("手持与稳定器", "基础", ["口播真人", "人物/时尚", "美食饮品"], ["数字人口播", "产品广告", "剧情短片"],
   "提示词写手持，模型往往只晃几个像素看不出来；口播片在后期加跟脸的轻微晃动更可控。晃太大又像地震。", {"preset": "handheld"}, ALL),
 "zoom": ("变焦", "基础", ["人物/时尚", "产品特写", "口播真人"], ["产品广告", "数字人口播", "科普短视频"],
   "模型常把变焦做成推轨（带视差）；要「没有视差的等比放大」，后期在画面上直接缩放最稳。", {"preset": "zoom"}, ALL + ["code"]),
 "crash_zoom": ("变焦", "进阶", ["人物/时尚", "产品特写", "口播真人"], ["产品广告", "数字人口播", "MV与时尚片"],
   "急推到很近的脸，长相容易走样；模型常做得不够快，后期在画面上做（0.2–0.3 秒放大加运动模糊）更准，要卡在鼓点上。", {"preset": "zoom", "fov_from": 45, "fov_to": 14, "ease": "snap", "dur": 1.2}, ALL + ["code"]),
 "dolly_zoom": ("滑动变焦", "进阶", ["人物/时尚", "奇幻科幻", "对话剧情"], ["剧情短片", "产品广告", "发布片"],
   "模型常只做成普通推近；变焦过程中色调、发色可能变。只在「意识到了什么」那一下用，一条片子一次。", {"preset": "dollyzoom"}, ["seedance", "kling", "veo", "runway", "higgsfield", "code"]),
 "whip_pan": ("甩与急动", "进阶", ["人物/时尚", "动作运动", "产品特写"], ["产品广告", "MV与时尚片", "发布片"],
   "模型做的甩常不够快、没有拖影；当转场用时，两段各出一半甩动，再在剪辑里拿模糊帧接起来更稳。", {"preset": "whip"}, ALL + ["code"]),
 "roll": ("旋转翻滚", "进阶", ["动作运动", "奇幻科幻", "人物/时尚"], ["MV与时尚片", "产品广告", "发布片"],
   "转太多观众会晕；模型容易把画面转动做成主体自己在转，要写「镜头绕镜头轴滚转，地平线跟着倾斜」。", {"preset": "roll", "from": 0, "to": 90}, ["seedance", "kling", "veo", "runway", "hailuo", "higgsfield", "code"]),
 "fpv": ("航拍与FPV", "进阶", ["风景城市", "建筑空间", "汽车交通", "动作运动"], ["发布片", "品牌片", "旅拍纪录"],
   "高速穿越时画面细节容易糊、建筑会变形；路线要写清（从哪穿过什么、最后停在哪），不然模型乱飞。", {"preset": "flythrough"}, ALL),
 "drone": ("航拍与FPV", "基础", ["风景城市", "建筑空间", "汽车交通"], ["品牌片", "旅拍纪录", "发布片"],
   "容易飞成漫无目的的漂；写清高度、方向（前飞、后拉升起、俯视），以及画面里的主体是什么。", {"preset": "drone"}, ALL),
 "turntable": ("主体转动", "基础", ["产品特写", "美食饮品"], ["产品广告", "发布片"],
   "模型常做成镜头绕着转（背景也在动）；要写「镜头锁死，产品自己在转台上匀速转」。转到背面时 logo 和细节容易变，先出产品多角度图更稳。", {"preset": "turntable"}, ALL + ["code"]),
 "screen_zoom": ("界面与代码运镜", "基础", ["界面录屏"], ["发布片", "科普短视频", "产品广告"],
   "不要用视频模型做，界面文字会糊；用代码或剪辑软件在录屏上做缩放平移。放大后文字要够大，停留够看清再移走。",
   {"keys": [{"t": 0, "pos": [0, 1.5, 7], "look": [0, 1.2, 0]}, {"t": 0.5, "pos": [0.5, 1.5, 3], "look": [0.5, 1.4, 0]}, {"t": 1, "pos": [-0.4, 1.0, 3], "look": [-0.4, 1.0, 0]}]}, ["code"]),
}
d = json.loads(SRC.read_text(encoding="utf-8"))
atlas = {i["id"]: i for i in json.loads(ATLAS.read_text(encoding="utf-8"))}
presets = {}
for p in d["hf"]["presets"]:
    presets.setdefault(p["move"], []).append(p)
out = []
for m in d["moves"]:
    aid = "adcam-" + m["id"].replace("_", "-")
    a = atlas[aid]
    ty, lv, content, genres, pit, rig, models = EXTRA[m["id"]]
    notes = {}
    if presets.get(m["id"]):
        notes["higgsfield"] = "预设：" + "；".join(f"{p['name']}（{p['prompt']}）" for p in presets[m["id"]])
    if "code" in models and m["id"] != "screen_zoom":
        notes["code"] = "后期在成片画面上做缩放 / 旋转 / 模糊也能做出来，比让模型生成更可控。"
    if m["id"] == "screen_zoom":
        notes["code"] = "用代码（网页逐帧渲染）或剪辑软件在录屏上做缩放平移，见 ai-film-compose 技能。"
    clips = [c for c in d.get("clips", []) if c.get("move") == m["id"]]
    ex = {"kind": "video", "video": a["media"]["video"], "poster": a["media"]["poster"],
          "note": a.get("preview_note") or "我们做的示意动画", "url": URL + "#/moves"}
    alias = [x.strip() for x in m.get("alias", "").replace("（", "、").replace("）", "").split("、") if x.strip()]
    alias += [x.strip() for x in m["en"].split("/")]
    out.append({
        "id": aid, "name_cn": m["zh"], "name_en": m["en"], "aliases": alias,
        "type": ty, "level": lv, "summary": m["define"], "feel": m.get("emotion", "") + "。" + m.get("why", ""),
        "content": content, "genres": genres, "mood": m.get("mood") or [],
        "pairs": m.get("pair", ""), "pitfalls": pit, "spot": m.get("how", ""), "confuse": m.get("confuse", ""),
        "prompt_cn": m["prompt_zh"], "prompt_en": m["prompt_en"], "prompt_line": m.get("prompt_line", ""),
        "numbers": "", "models": models, "model_notes": notes, "example": ex, "rig": rig,
        "ad_use": m.get("use", ""), "ad_tip": a.get("ad_tip_cn", ""), "avatar_how": a.get("avatar_how_cn", ""),
        "ad_count": m.get("n", 0),
        "ad_clips": [{"subject": c.get("subject"), "desc": c.get("desc"), "brand": (c.get("source") or {}).get("brand"),
                      "t": f"{c.get('t0')}–{c.get('t1')} 秒", "url": (c.get("source") or {}).get("link")} for c in clips],
        "sources": [{"name": "公司广告运镜库（Vivago，内部）", "url": URL, "date": "2026-12-07"}],
        "user_notes": [], "related": [], "origin": "adcam",
    })
h = atlas["hf-camera-dolly-zoom"]
out.append({
    "id": "hf-camera-dolly-zoom", "name_cn": "滑动变焦（代码版）", "name_en": "Dolly Zoom (HyperFrames block)",
    "aliases": ["希区柯克变焦", "眩晕镜头", "vertigo shot", "zolly", "代码滑动变焦"],
    "type": "界面与代码运镜", "level": "进阶", "summary": h["look_cn"], "feel": "眩晕、突然意识到什么。",
    "content": ["界面录屏", "动画"], "genres": ["发布片", "科普短视频"], "mood": ["炫技眩晕"],
    "pairs": "放在发布片的转折点，前后接固定镜头。", "pitfalls": "要有分层的前景和背景才看得出透视拉伸；平面界面上做出来只像普通缩放。",
    "spot": "主体大小不变，背景在变大或变小。", "confuse": "普通缩放。",
    "prompt_cn": "主体层保持大小不变，背景层在 2 秒内从 100% 放大到 160%，同时加轻微透视拉伸，做出滑动变焦的感觉。",
    "prompt_en": "Keep the subject layer at constant size while the background layer scales from 100% to 160% over 2s with slight perspective stretch, a dolly-zoom (vertigo) effect.",
    "numbers": "", "models": ["code"], "model_notes": {"code": "HyperFrames 官方模板块 camera-dolly-zoom（HTML + GSAP），照模板改素材。"},
    "example": {"kind": "video", "video": h["media"]["video"], "poster": h["media"]["poster"], "note": "HyperFrames 官方预览（Apache-2.0）", "url": h["upstream_url"]},
    "rig": {"preset": "dollyzoom"}, "ad_tip": h["ad_tip_cn"],
    "sources": [{"name": "HyperFrames 官方模板库（HeyGen，Apache-2.0）", "url": h["upstream_url"], "date": "2026-12-07"}],
    "user_notes": [], "related": ["adcam-dolly-zoom", "seedcam-cam05-dollyzoom"], "origin": "hfreg",
})
(ROOT / "data" / "entries" / "adcam.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "条 → data/entries/adcam.json")
