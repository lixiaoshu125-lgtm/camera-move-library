"""合库：data/entries/*.json → library.json + site/library.js，并检查字段。
用法：python -I -X utf8 tools/build.py
还会合进：data/user_notes.json（用户意见，按卡号挂）、data/overrides.json（对某条的手工修正）、data/tested.json（验过没 / 拿走这个 / 考出来的别用，按卡号挂）、data/models.json（各模型运镜写法）。
"""
import json, re, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sou  # noqa: E402  总表：通用名、片种（原件在 repos\\ziyuanku-zongbiao，2026-12-31）

ROOT = Path(__file__).resolve().parents[1]
ONLINE = "https://lixiaoshu125-lgtm.github.io/camera-move-library/"  # 在线版（GitHub Pages）
TYPES = ["固定", "推拉", "摇（左右、上下）", "横移", "跟拍", "升降", "环绕", "变焦", "希区柯克变焦", "旋转翻滚", "甩与急动",
         "手持与稳定器", "航拍与FPV", "穿越", "主体转动", "焦点与景深", "速度与时间", "第一人称与装机", "组合与一镜到底",
         "转场式运镜", "界面与代码运镜", "景别", "角度机位", "镜头焦段与构图", "分镜范例"]
TYPE_FIX = {"滑动变焦": "希区柯克变焦", "摇（横摇、俯仰）": "摇（左右、上下）", "摇": "摇（左右、上下）", "摇(横摇、俯仰)": "摇（左右、上下）", "航拍与 FPV": "航拍与FPV", "航拍": "航拍与FPV"}
LEVELS = ["基础", "进阶", "组合", "转场", "角度景别"]
CONTENT = ["人物/时尚", "产品特写", "美食饮品", "汽车交通", "风景城市", "建筑空间", "奇幻科幻", "动作运动", "动画", "界面录屏", "口播真人", "对话剧情"]
GENRES = ["产品广告", "发布片", "数字人口播", "科普短视频", "品牌片", "剧情短片", "MV与时尚片", "旅拍纪录"]
INTENTS = ["开场抓眼球", "展示产品细节", "交代环境和场面", "突出人物和情绪", "跟着动作走、有速度感", "揭晓、反转", "镜头之间转场", "结尾收住", "口播画面不呆板", "显得巨大（尺度感）", "显得小巧、像模型"]
HOWS = ["写提示词，各家模型都能试", "有模型带现成按钮 / 预设", "代码 / 后期也能做", "只用代码 / 后期做"]
BUTTON = {"higgsfield", "pixverse", "hailuo", "ltx", "luma"}  # 界面上有运镜按钮 / 预设 / 方括号指令的模型
MOODS = ["稳定克制", "高级舒缓", "沉浸代入", "紧张冲击", "真实随性", "炫技眩晕"]
REQUIRED = ["id", "name_cn", "name_en", "aliases", "type", "level", "summary", "feel", "content", "genres", "pairs",
            "pitfalls", "prompt_cn", "prompt_en", "models", "example", "sources"]


def load(name, default):
    p = ROOT / "data" / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def main():
    models = load("models.json", [])
    mkeys = {m["key"] for m in models} | {"code"}
    notes = load("user_notes.json", {})
    over = load("overrides.json", {})
    tested = load("tested.json", {})
    skip = set(load("skip.json", []))
    items, seen, problems = [], {}, []
    for f in sorted((ROOT / "data" / "entries").glob("*.json")):
        try:
            arr = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            problems.append(f"{f.name}: 不是合法 JSON（{e}）"); continue
        for e in arr:
            i = e.get("id")
            if not i or i in skip:
                continue
            if i in seen:
                problems.append(f"{i}: 卡号重复（{seen[i]} 和 {f.name}），后一个没收"); continue
            seen[i] = f.name
            e.update(over.get(i, {}))
            e["type"] = TYPE_FIX.get(e.get("type"), e.get("type"))
            for k in REQUIRED:
                if e.get(k) in (None, "", []) and k not in ("aliases",):
                    problems.append(f"{i}: 缺 {k}")
            if e.get("type") not in TYPES: problems.append(f"{i}: type 不在列表里：{e.get('type')}")
            if e.get("level") not in LEVELS: problems.append(f"{i}: level 不在列表里：{e.get('level')}")
            for k, allowed in (("content", CONTENT), ("genres", GENRES), ("mood", MOODS)):
                bad = [x for x in e.get(k) or [] if x not in allowed]
                if bad:
                    problems.append(f"{i}: {k} 里有列表外的值 {bad}（已去掉）")
                    e[k] = [x for x in e[k] if x in allowed]
            if models:
                bad = [x for x in e.get("models") or [] if x not in mkeys]
                if bad:
                    problems.append(f"{i}: models 里有不认识的键 {bad}（已去掉）")
                    e["models"] = [x for x in e["models"] if x in mkeys]
            ex = e.get("example") or {}
            # 自做示例：tools/render_own_previews.py 渲染过的卡号，site/media/ 里有同名片子，就当示例片挂上
            if ex.get("kind") != "video" and (ROOT / "site" / "media" / f"{i}.mp4").is_file():
                ex = e["example"] = {"kind": "video", "video": f"media/{i}.mp4", "poster": f"media/{i}.jpg", "badge": "代码示意",
                                     "note": "我们用代码做的示意动画（虚构的人物和界面，只看画面怎么动，不是成片）。源文件 tools/own_previews/demos.html",
                                     "url": ex.get("url", "")}
            if ex.get("kind") == "video":
                for k in ("video", "poster"):
                    if not (ROOT / "site" / ex.get(k, "")).is_file():
                        problems.append(f"{i}: 示例文件不存在 {ex.get(k)}")
            if ex.get("kind") != "video" and not e.get("rig"):
                problems.append(f"{i}: 没有示例视频也没有 rig（示意动画）")
            e.setdefault("user_notes", []); e.setdefault("related", []); e.setdefault("mood", [])
            e.setdefault("model_notes", {}); e.setdefault("origin", "new")
            e["user_notes"] = list(dict.fromkeys(e["user_notes"] + notes.get(i, [])))
            tk = tested.get(i, {})  # 验过没：没有记录的一律写「没验过」，不把「没人点」当成验过
            e["take"] = tk.get("take", []); e["tested"] = tk.get("tested", []); e["tested_brief"] = tk.get("brief") or "没验过"
            if tk.get("avoid") and tk["avoid"] not in e["pitfalls"]: e["pitfalls"] = e["pitfalls"].rstrip() + " " + tk["avoid"]
            e["src_file"] = f.name
            # Sora 2 的 API 调研时查到已于 2026-09-24 关停（见 data/models.json），条目上不再列它
            e["models"] = [m for m in e.get("models") or [] if m != "sora"]
            items.append(e)
    ids = {e["id"] for e in items}
    by = {e["id"]: e for e in items}
    for head, subs in load("twins.json", {}).items():
        if head.startswith("_") or head not in by: continue
        subs = [x for x in subs if x in by]
        by[head]["related"] = list(dict.fromkeys(by[head]["related"] + subs))
        for x in subs:
            by[x]["related"] = list(dict.fromkeys([head] + by[x]["related"] + [y for y in subs if y != x][:2]))
            by[x]["user_notes"] = list(dict.fromkeys(by[x]["user_notes"] + [f"（记在「{by[head]['name_cn']}」上的）" + n for n in notes.get(head, [])]))
    twins = load("twins.json", {})
    for head, mp in load("model_map.json", {}).items():
        if head.startswith("_"): continue
        for i in [head] + twins.get(head, []):
            e = by.get(i)
            if not e or (e["models"] == ["seedance"] and i != head) or e["models"] == ["code"]: continue  # 只认参考视频的多段调度、纯代码条目不加
            for k, v in mp.items():
                if k not in e["models"]: e["models"].append(k)
                old = e["model_notes"].get(k)
                if not old: e["model_notes"][k] = v
                elif v not in old: e["model_notes"][k] = v + "；" + old
    # 合并：效果一样或很相近的并成一条（data/merge.json），被并的变成主条目的 variants（几种拍法），名字改成通用叫法
    redirect = {}
    for head, cfg in load("merge.json", {}).items():
        if head.startswith("_"): continue
        c = by.get(head)
        if not c: problems.append(f"merge.json: 没有主条目 {head}"); continue
        old = [c["name_cn"], c["name_en"]]
        c["name_cn"] = cfg.get("name_cn", c["name_cn"]); c["name_en"] = cfg.get("name_en", c["name_en"])
        al = old + list(c.get("aliases") or [])
        c["variants"] = []
        for m in cfg.get("merge", []):
            v = by.get(m)
            if not v or m in redirect: problems.append(f"merge.json: {head} 要并的 {m} 不存在或已被并"); continue
            redirect[m] = head
            vx = v.get("example") or {}
            c["variants"].append({"id": m, "name_cn": v["name_cn"], "name_en": v["name_en"], "summary": v["summary"],
                                  "feel": v.get("feel", ""), "pitfalls": v.get("pitfalls", ""), "numbers": v.get("numbers", ""),
                                  "prompt_cn": v["prompt_cn"], "prompt_en": v["prompt_en"],
                                  **{k: v[k] for k in ("pairs", "ad_tip") if v.get(k)},
                                  **({"example": vx} if vx.get("kind") == "video" else {})})
            al += [v["name_cn"], v["name_en"]] + list(v.get("aliases") or [])
            for k in ("content", "genres", "mood", "models"):
                c[k] = list(dict.fromkeys((c.get(k) or []) + (v.get(k) or [])))
            for k, t in (v.get("model_notes") or {}).items(): c["model_notes"].setdefault(k, t)
            c["user_notes"] = list(dict.fromkeys(c["user_notes"] + [n for n in v["user_notes"] if not n.startswith("（记在「")]))
            c["related"] = c["related"] + v["related"]
            c["sources"] = c["sources"] + [s for s in v.get("sources") or [] if s not in c["sources"]]
            if not c.get("ad_count") and v.get("ad_count"): c["ad_count"] = v["ad_count"]
        # 主条目自己没有示例片、拍法里有，就拿第一条拍法的片子当主示例
        if (c.get("example") or {}).get("kind") != "video":
            for v in c["variants"]:
                if v.get("example"):
                    c["example"] = {**v["example"], "note": f"示例是其中一种拍法「{v['name_cn']}」的片子。" + (v["example"].get("note") or "")}; break
        seen, out = {c["name_cn"].lower(), c["name_en"].lower()}, []
        for a in al:
            if a and a.lower() not in seen: seen.add(a.lower()); out.append(a)
        c["aliases"] = out
        if not c["variants"]: del c["variants"]
    items = [e for e in items if e["id"] not in redirect]
    ids = {e["id"] for e in items}
    # 片例：别人出片验证过的用法（data/film_refs.json，按卡号挂；片子的共同信息在 _films 里）
    fr = load("film_refs.json", {})
    films = fr.get("_films", {})
    for i, refs in fr.items():
        if i.startswith("_"): continue
        e = by.get(redirect.get(i, i))
        if not e: problems.append(f"film_refs.json: 没有卡号 {i}"); continue
        for r in refs:
            f = films.get(r.get("film"))
            if not f: problems.append(f"film_refs.json: {i} 的片子 {r.get('film')} 不在 _films 里"); continue
            g = next((x for x in e.setdefault("film_refs", []) if x["film"] == r["film"]), None)
            if not g:
                g = {"film": r["film"], **{k: f[k] for k in ("name", "model", "style", "url") if k in f}, "refs": []}
                e["film_refs"].append(g)
            g["refs"].append({k: v for k, v in r.items() if k != "film"})
    intents = load("intents.json", {})
    for e in items:
        e["related"] = list(dict.fromkeys(redirect.get(r, r) for r in e["related"]))
        e["related"] = [r for r in e["related"] if r in ids and r != e["id"]][:8]
        # 用途（给不懂运镜的人按目的挑）
        e["intent"] = [x for x in intents.get(e["id"], []) if x in INTENTS]
        if not e["intent"]: problems.append(f"{e['id']}: data/intents.json 里没有用途标签")
        # 怎么做出来：运镜名是通用叫法，不是哪个模型专有的。models 只表示「官方资料里出现过这个词 / 预设的模型」
        ms, mn = e.get("models") or [], e.get("model_notes") or {}
        video = [m for m in ms if m != "code"]
        e["native"] = [k for k in mn if k not in ("code", "sora")]   # 有专门叫法 / 按钮的模型
        how = []
        if video: how.append(HOWS[0])
        if any(k in BUTTON or "预设" in v for k, v in mn.items() if k != "code"): how.append(HOWS[1])
        if "code" in ms: how.append(HOWS[2] if video else HOWS[3])
        e["how"] = how
    problems += sou.unify("运镜", items)
    (ROOT / "library.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    meta = {"total": len(items), "types": TYPES, "content": CONTENT, "genres": list(dict.fromkeys(map(sou.genre, GENRES))), "moods": MOODS, "levels": LEVELS, "intents": INTENTS, "hows": HOWS, "redirect": redirect,
            "built": __import__("datetime").date.today().isoformat()}
    (ROOT / "site" / "library.js").write_text(
        "window.LIB=" + json.dumps(items, ensure_ascii=False) + ";\nwindow.MODELS=" + json.dumps(models, ensure_ascii=False)
        + ";\nwindow.META=" + json.dumps(meta, ensure_ascii=False) + ";\n", encoding="utf-8")
    # 在线版给 AI 读的文件：整库 JSON、模型写法 JSON、llms.txt（说明怎么读）
    (ROOT / "site" / "library.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
    (ROOT / "site" / "models.json").write_text(json.dumps(models, ensure_ascii=False), encoding="utf-8")
    (ROOT / "site" / ".nojekyll").write_text("", encoding="utf-8")
    guide = (ROOT / "给AI用.md").read_text(encoding="utf-8")
    index = "\n".join(f"- {e['id']}｜{e['name_cn']}｜{e['name_en']}｜{e['type']}｜{'、'.join(e['intent'])}｜{e['summary']}｜验过没：{e['tested_brief']}" for e in items)
    (ROOT / "site" / "llms.txt").write_text(
        f"# 运镜库（camera-move-library）\n\n{len(items)} 种运镜（镜头怎么动）：每条有中英名、别名、怎么动、观众感觉、适用内容和片种、搭配、容易翻车的地方、"
        f"中英提示词、用途（intent）、怎么做出来（how）、各模型的专门写法（model_notes）、示例、来源。运镜名是通用叫法，任何视频模型都能照提示词写，不限于列出来的模型。给写镜头表和写 AI 视频提示词用。更新于 {meta['built']}。\n\n"
        f"## 怎么读（AI 直接抓下面的地址）\n- 全部条目（JSON 数组，约 1 MB）：{ONLINE}library.json\n- 各视频模型官方怎么控制运镜（JSON）：{ONLINE}models.json\n"
        f"- 某一条的网页：{ONLINE}#卡号\n- 示例片：{ONLINE} 加条目里 example.video 的路径\n- 字段说明：https://github.com/lixiaoshu125-lgtm/camera-move-library/blob/main/data/SCHEMA.md\n\n"
        f"## 用法\n\n{guide}\n\n## 条目索引（卡号｜中文名｜英文名｜类型｜用途｜怎么动｜验过没）\n\n{index}\n", encoding="utf-8")
    (ROOT / "site" / "redirect.json").write_text(json.dumps(redirect, ensure_ascii=False), encoding="utf-8")
    print(f"共 {len(items)} 条（另有 {len(redirect)} 条重复的并进了留下的那条）")
    print("按来源：", dict(Counter(e["origin"] for e in items)))
    print("按类型：", dict(Counter(e["type"] for e in items).most_common()))
    print("示例：", dict(Counter((e.get('example') or {}).get('kind') for e in items)))
    (ROOT / "data" / "build-problems.txt").write_text("\n".join(problems), encoding="utf-8")
    print(f"问题 {len(problems)} 条（全文在 data/build-problems.txt）")
    for p in problems[:25]: print("  -", p)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
