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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sou  # noqa: E402  搜索词怎么配、搜不到怎么说（七个库共用的做法，2026-12-22）
sou.LIB = "运镜"

ROOT = Path(__file__).resolve().parents[1]
ONLINE = "https://lixiaoshu125-lgtm.github.io/camera-move-library/"  # 在线版，不用开本机服务，#卡号 直接跳到那张卡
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
            **({"别用": e["pitfalls"][e["pitfalls"].index("别用"):]} if "别用" in (e.get("pitfalls") or "") else {}),
            **({"拿走这个": e["take"][0]["文"]} if e.get("take") else {}), "验过没": e.get("tested_brief") or "没验过",
            "在线看": f"{ONLINE}#{e['id']}"}


def _short(e):  # 单个字只在这里找：名字、别名
    return " ".join([e["name_cn"], e["name_en"], *(e.get("aliases") or [])])


# 筛选：(参数, 字段, 怎么比)；in = 包含（老规矩，「推拉」能对上「推拉 / 变焦」）
FILTERS = (("type", "type", "in"), ("level", "level", "eq"), ("content", "content", "in"), ("genre", "genres", "in"),
           ("model", "native", "eq"), ("intent", "intent", "in"), ("mood", "mood", "eq"))


def _ok(e, arg, v):
    if arg == "model":
        return v in (e.get("native") or []) or (v == "code" and "code" in (e.get("models") or []))  # 只留这个模型有专门叫法 / 按钮的
    key, mode = next((k, m) for a, k, m in FILTERS if a == arg)
    x = e.get(key)
    xs = x if isinstance(x, list) else [x]
    return any((v == str(y)) if mode == "eq" else (v in str(y)) for y in xs if y)


def search(query="", type="", level="", content="", genre="", model="", mood="", has_video=None, limit=20, intent=""):
    L = lib()
    f = {"type": type, "level": level, "content": content, "genre": genre, "model": model, "intent": intent, "mood": mood}
    f = {k: v for k, v in f.items() if v}
    if genre: f["genre"] = sou.fit(genre, L, lambda e: e.get("genres"))
    for arg, v in f.items():  # 筛选词填错：列出能填的
        key, mode = next((k, m) for a, k, m in FILTERS if a == arg)
        if not any(_ok(e, arg, v) for e in L):
            bad = sou.check_filter(arg, v, L, lambda e, k=key: e.get(k), "eq") or {}
            return {"共找到": 0, "列出": [], **bad}
    ws = sou.words(query)
    if not ws and not f and has_video is None:
        return sou.nothing(ws, len(L))
    items = [e for e in L if all(_ok(e, a, v) for a, v in f.items())]
    if has_video is not None:
        items = [e for e in items if ((e.get("example") or {}).get("kind") == "video") == bool(has_video)]
        f["has_video"] = has_video
    fdesc = "、".join(f"{k}={v}" for k, v in f.items())
    info = {}
    got, wh = {}, {}
    if not items:
        info["没找到"] = f"筛选条件（{fdesc}）叠在一起一条都没有；每个单独剩：" + "，".join(
            f"{a}={v} {sum(1 for e in L if _ok(e, a, v))} 条" for a, v in f.items() if a != "has_video")
    elif ws:
        scope = len(items)
        rows, per = sou.rank(items, ws, _hay, _short)
        rows, all_hit = sou.pick(rows, ws)
        n = lambda e: (e["name_cn"] + " " + e["name_en"] + " " + " ".join(e.get("aliases") or [])).lower()
        core = lambda e: " ".join([e.get("summary") or "", e.get("feel") or "", " ".join(e.get("intent") or []), " ".join(e.get("content") or []), e.get("type") or ""]).lower()
        sc = lambda e, g: len(g) * 100 + sum(10 if w in n(e) or sou.is_card(w, e) else 3 if w in core(e) else 1 for w in g) + (2 if e.get("ad_count") else 0) + (1 if e["level"] == "基础" else 0)
        rows = sorted(rows, key=lambda r: -sc(*r))
        wh = {e["id"]: sou.snip(_hay(e), g, [n(e), core(e)]) for e, g in rows}
        items = [e for e, _ in rows]
        got = {e["id"]: g for e, g in rows}
        info.update(sou.notes(ws, per, all_hit, len(rows), scope, f"筛选（{fdesc}）留下的" if fdesc else "运镜库"))
        if not rows:
            info["没找到"] = "没有命中：运镜库里没有和这些词相关的运镜，不要硬套。" + ("（去掉筛选条件再搜试试）" if f else "库是按手法写的（推、拉、环绕……），按目的说的词可能对不上，换成手法词或用 intent 筛选。")
    else:
        items = sorted(items, key=lambda e: (LV.get(e["level"], 9), -(e.get("ad_count") or -1)))
        info["说明"] = f"没填搜索词，下面是筛选条件（{fdesc}）留下的全部，基础的、广告里常用的排前面。"
    limit = max(1, min(int(limit or 20), 80))
    show = items[:limit]
    out = {"共找到": len(items), "总数说明": sou.total_line(len(items), len(show)) if items else "0 条", **info,
           "列出": [{**brief(e), **({"中了": got[e["id"]]} if info.get("注意") else {}), **({"在哪中的": wh[e["id"]]} if wh.get(e["id"]) else {})} for e in show]}
    out["下一步"] = ("挑中后用 get（--get 卡号 / get_move）取提示词、翻车点、模型写法；给用户看就发「在线看」链接。" if items
                  else "库里没有就照实告诉用户没有，别拿不相干的卡顶；list_facets 看有哪些分类。")
    return out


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
            "模型键": {m["key"]: m["name"] for m in models()}, "在线看": ONLINE}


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
    print("；".join(f"{k}：{v}" for k, v in r.items() if k not in ("列出", "下一步", "共找到")))
    for b in r["列出"]:
        print(f"- {b['id']}｜{b['名字']}（{b['英文']}）｜{b['类型']}·{b['级别']}｜{b['示例']}｜验过没：{b['验过没']}\n    {b['怎么动']}" + (f"\n    {b['别用']}" if b.get('别用') else '') + (f"\n    拿走这个：{b['拿走这个']}" if b.get('拿走这个') else ''))


if __name__ == "__main__":
    main()
