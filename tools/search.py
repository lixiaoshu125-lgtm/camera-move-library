"""命令行检索运镜库（不用装任何包）。MCP 插件 mcp/server.py 用的是同一套函数。

  python -I -X utf8 tools/search.py 推近 产品              # 关键词搜（空格分开，都要命中）
  python -I -X utf8 tools/search.py --type 环绕 --model kling
  python -I -X utf8 tools/search.py --content 口播真人 --genre 数字人口播 --limit 30
  python -I -X utf8 tools/search.py --get adcam-push-in      # 取一条的全部内容
  python -I -X utf8 tools/search.py --facets                 # 有哪些分类、各多少条
  python -I -X utf8 tools/search.py --model-info hailuo      # 某个模型官方怎么控制运镜
加 --json 输出 JSON。
"""
import argparse, json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOARD = "http://127.0.0.1:8771/site/index.html"
ONLINE = "https://lixiaoshu125-lgtm.github.io/camera-move-library/"  # 在线版，没开本机看板时发这个
_lib = _models = None
LV = {"基础": 0, "进阶": 1, "组合": 2, "转场": 3, "角度景别": 4}


def lib():
    global _lib
    if _lib is None:
        _lib = json.loads((ROOT / "library.json").read_text(encoding="utf-8"))
    return _lib


def models():
    global _models
    if _models is None:
        p = ROOT / "data" / "models.json"
        _models = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    return _models


def _hay(e):
    return " ".join(str(x) for x in (e["id"], e["name_cn"], e["name_en"], " ".join(e.get("aliases") or []), e.get("summary"),
                    e.get("feel"), e.get("pairs"), e.get("pitfalls"), e.get("ad_use"), e.get("ad_tip"), e.get("type"),
                    " ".join(e.get("content") or []), " ".join(e.get("genres") or []), " ".join(e.get("mood") or []), " ".join(e.get("intent") or []),
                    e.get("prompt_en"), e.get("prompt_cn"), " ".join((e.get("model_notes") or {}).values()), " ".join(v["summary"] for v in e.get("variants") or []))).lower()


def brief(e):
    ex = e.get("example") or {}
    return {"id": e["id"], "名字": e["name_cn"], "英文": e["name_en"], "类型": e["type"], "级别": e["level"],
            "怎么动": e["summary"], "感觉": e["feel"], **({"含几种拍法": [v["name_cn"] for v in e["variants"]]} if e.get("variants") else {}), "适合拍": e.get("content"), "片种": e.get("genres"),
            "用途": e.get("intent"), "怎么做": e.get("how"), "有专门写法的模型": e.get("native"), "示例": {"video": "有示例片", "link": "外链示例"}.get(ex.get("kind"), "只有示意动画"),
            **({"广告里出现次数": e["ad_count"]} if e.get("ad_count") is not None else {}),
            **({"有用户意见": len(e["user_notes"])} if e.get("user_notes") else {}),
            "看板": f"{BOARD}#{e['id']}", "在线看": f"{ONLINE}#{e['id']}"}


def search(query="", type="", level="", content="", genre="", model="", mood="", has_video=None, limit=20, intent=""):
    items = lib()
    if type: items = [e for e in items if type in e["type"]]
    if level: items = [e for e in items if e["level"] == level]
    if content: items = [e for e in items if any(content in c for c in e.get("content") or [])]
    if genre: items = [e for e in items if any(genre in g for g in e.get("genres") or [])]
    if model: items = [e for e in items if model in (e.get("native") or []) or (model == "code" and "code" in (e.get("models") or []))]  # 只留这个模型有专门叫法 / 按钮的；别的模型照通用提示词也能做
    if intent: items = [e for e in items if any(intent in x for x in e.get("intent") or [])]
    if mood: items = [e for e in items if mood in (e.get("mood") or [])]
    if has_video is not None:
        items = [e for e in items if ((e.get("example") or {}).get("kind") == "video") == bool(has_video)]
    words = [w for w in re.split(r"[\s,，、;；/]+", (query or "").lower()) if w]
    if words:
        def sc(e):
            h = _hay(e); n = (e["name_cn"] + " " + e["name_en"] + " " + " ".join(e.get("aliases") or [])).lower()
            if not all(w in h for w in words): return 0
            return sum(10 if w in n else 1 for w in words) + (2 if e.get("ad_count") else 0) + (1 if e["level"] == "基础" else 0)
        ranked = sorted(((sc(e), e) for e in items), key=lambda x: -x[0])
        hit = [e for s, e in ranked if s > 0]
        if not hit:  # 全部命中的没有，就放宽成命中任意一个词
            hit = [e for e in items if any(w in _hay(e) for w in words)]
        items = hit
    else:
        items = sorted(items, key=lambda e: (LV.get(e["level"], 9), -(e.get("ad_count") or -1)))
    limit = max(1, min(int(limit or 20), 80))
    return {"共找到": len(items), "列出": [brief(e) for e in items[:limit]],
            "下一步": "挑中后用 get（--get 卡号 / get_move）取提示词、翻车点、模型写法；给用户看就发「看板」链接。"}


def get(id):
    e = next((x for x in lib() if x["id"] == id), None)
    if not e:  # 被并进主条目的旧卡号
        e = next((x for x in lib() if any(v["id"] == id for v in x.get("variants") or [])), None)
    if not e:
        c = [x for x in lib() if id.lower() in x["id"].lower() or id in x["name_cn"] or id.lower() in x["name_en"].lower()
             or any(id.lower() == a.lower() for a in x.get("aliases") or [])]
        exact = [x for x in c if id in (x['name_cn'], x['name_en'])]
        if len(c) == 1 or exact: e = (exact or c)[0]
        else: return {"错误": f"没有卡号 {id}", "可能是": [f"{x['id']} {x['name_cn']}" for x in c[:12]]}
    out = {k: v for k, v in e.items() if k not in ("rig", "src_file")}
    by = {x["id"]: x for x in lib()}
    out["related"] = [f"{r} {by[r]['name_cn']}" for r in e.get("related") or [] if r in by]
    out["看板"] = f"{BOARD}#{e['id']}"
    out["在线看"] = f"{ONLINE}#{e['id']}"
    out["用的规矩"] = ("1) 一个镜头只写一种主运镜，运镜单独一句，写明起止景别 / 幅度 / 速度和停在哪；"
                    "2) 先按这一刻的情绪选运镜，全片要有变化；3) 生成任何视频前先报哪几段、怎么做、多少钱，等用户明确同意；"
                    "4) 示例片只用来看镜头怎么动，不照搬画面内容。")
    return out


def facets():
    L = lib()
    return {"总数": len(L), "按运动类型": Counter(e["type"] for e in L).most_common(),
            "按级别": Counter(e["level"] for e in L).most_common(),
            "按适合拍什么": Counter(c for e in L for c in e.get("content") or []).most_common(),
            "按片种": Counter(g for e in L for g in e.get("genres") or []).most_common(),
            "按用途": Counter(m for e in L for m in e.get("intent") or []).most_common(),
            "按怎么做": Counter(m for e in L for m in e.get("how") or []).most_common(),
            "按哪家模型有专门写法": Counter(m for e in L for m in e.get("native") or []).most_common(),
            "按情绪": Counter(m for e in L for m in e.get("mood") or []).most_common(),
            "按示例": Counter((e.get("example") or {}).get("kind") for e in L).most_common(),
            "模型键": {m["key"]: m["name"] for m in models()}, "看板": BOARD}


def model_info(key=""):
    M = models()
    if not key:
        return [{"key": m["key"], "名字": m["name"], "最新版本": m.get("latest_version"), "怎么控运镜": m.get("control"),
                 "把握": m.get("confidence")} for m in M]
    m = next((x for x in M if x["key"] == key or key.lower() in x["name"].lower()), None)
    return m or {"错误": f"没有模型 {key}", "有的键": [x["key"] for x in M]}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="检索运镜库")
    ap.add_argument("query", nargs="*"); ap.add_argument("--type", default=""); ap.add_argument("--level", default="")
    ap.add_argument("--content", default=""); ap.add_argument("--genre", default=""); ap.add_argument("--model", default="")
    ap.add_argument("--mood", default=""); ap.add_argument("--intent", default=""); ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--get"); ap.add_argument("--facets", action="store_true"); ap.add_argument("--model-info", nargs="?", const="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.get: r = get(a.get)
    elif a.facets: r = facets()
    elif a.model_info is not None: r = model_info(a.model_info)
    else: r = search(" ".join(a.query), a.type, a.level, a.content, a.genre, a.model, a.mood, None, a.limit, a.intent)
    if a.json or not (isinstance(r, dict) and "列出" in r):
        print(json.dumps(r, ensure_ascii=False, indent=1)); return
    print(f"共找到 {r['共找到']} 条")
    for b in r["列出"]:
        print(f"- {b['id']}｜{b['名字']}（{b['英文']}）｜{b['类型']}·{b['级别']}｜{b['示例']}\n    {b['怎么动']}")


if __name__ == "__main__":
    main()
