"""列出没有示例片的运镜，按「用视频模型出」和「用代码 / 后期做」分开，算好几档价格 → 缺示例清单.md
用法：python -I -X utf8 tools/missing_examples.py
价格是 WaveSpeed 模型页 2026-12-07 的标价（按秒计费；页面上另有九折价），动手前再到模型页核一遍。
这个脚本只出清单，不生成任何视频：生成前要先把清单给用户，等用户明确同意。
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEC = 5
FRAME = 0.14  # 首帧图：google/nano-banana-pro 约 0.14 美元 / 张（ai-film-generate 技能里记的）
TIERS = [  # (名字, 模型, 每秒美元, 说明)
    ("最便宜", "alibaba/wan-3.0/image-to-video 480p", 0.05, "首帧 / 首尾帧，无声够用；中间过程不太受控"),
    ("中档", "alibaba/wan-3.0/image-to-video 720p", 0.10, "同上，清楚一些"),
    ("中档", "minimax/h3/image-to-video 768p", 0.10, "镜头多的片子默认用它；对现实反应差"),
    ("较贵", "bytedance/seedance-2.5-flash/image-to-video 720p", 0.24, "运镜听话程度接近 Seedance 2.5"),
    ("最贵", "bytedance/seedance-2.5/image-to-video 720p", 0.36, "运镜最听话；复杂的组合、转场只有它稳"),
]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    L = json.loads((ROOT / "library.json").read_text(encoding="utf-8"))
    miss = [e for e in L if (e.get("example") or {}).get("kind") != "video"]
    code = [e for e in miss if set(e.get("models") or []) <= {"code"} or e["type"] == "界面与代码运镜"]
    video = [e for e in miss if e not in code]
    hard = [e for e in video if e["level"] in ("组合", "转场") or e["type"] in ("转场式运镜", "组合与一镜到底", "速度与时间")]
    easy = [e for e in video if e not in hard]
    n = len(video)
    out = [f"# 缺示例的运镜清单（{len(miss)} 条）", "",
           f"库里 {len(L)} 条，{len(L) - len(miss)} 条有示例片；下面 {len(miss)} 条现在只有程序画的线框示意动画（其中一部分另有外链）。",
           "**还没生成任何视频。** 要不要出、出哪些、用哪一档，等用户定。", "",
           f"- 要用视频模型出的：**{n} 条**（单一运镜 {len(easy)} 条 + 组合 / 转场 / 变速类 {len(hard)} 条）",
           f"- 用代码或后期就能做、不花钱的：**{len(code)} 条**（界面运镜、口播后期运镜等，本机逐帧渲染）", "",
           f"## 报价（每条 {SEC} 秒、每条先出一张首帧图约 {FRAME} 美元；WaveSpeed 模型页 2026-12-07 标价，按秒计费）", "",
           f"| 档 | 模型 | 每条视频 | {n} 条全出（含首帧图） | 只出单一运镜 {len(easy)} 条 | 说明 |", "|---|---|---|---|---|---|"]
    for name, model, rate, note in TIERS:
        per = rate * SEC
        out.append(f"| {name} | `{model}` | {per:.2f} 美元 | {n * (per + FRAME):.0f} 美元 | {len(easy) * (per + FRAME):.0f} 美元 | {note} |")
    mix = len(easy) * (0.05 * SEC + FRAME) + len(hard) * (0.36 * SEC + FRAME)
    out += ["", f"**建议的搭法**：单一运镜 {len(easy)} 条用 Wan 3.0 480p，组合 / 转场 / 变速 {len(hard)} 条用 Seedance 2.5 720p，合计约 **{mix:.0f} 美元**"
            f"（{len(easy)} × {0.05 * SEC + FRAME:.2f} + {len(hard)} × {0.36 * SEC + FRAME:.2f}）。重出没算在内，按三成重出留余量约 {mix * 1.3:.0f} 美元。",
            "先挑 3–4 条出小样看效果再决定整批，小样也要先报价等同意。", "",
            "注意：转场式运镜一条示例其实是两个镜头接起来，可能要出两段再剪；变速、定格、慢门这类一半靠后期。",
            "Higgsfield 预设那批（卡号 cm-hf-*）在 Higgsfield 官网有预设页（看板里有外链），不一定要自己出。", "",
            f"## 一、要用视频模型出的（{n} 条）", "", "| 卡号 | 名字 | 类型 | 级别 | 现在有什么 |", "|---|---|---|---|---|"]
    for e in sorted(video, key=lambda e: (e in hard, e["type"], e["id"])):
        ex = e["example"]
        out.append(f"| {e['id']} | {e['name_cn']} | {e['type']} | {e['level']} | {'外链 + 示意动画' if ex.get('kind') == 'link' else '示意动画'} |")
    out += ["", f"## 二、用代码 / 后期做、不花钱的（{len(code)} 条）", "", "| 卡号 | 名字 | 类型 |", "|---|---|---|"]
    out += [f"| {e['id']} | {e['name_cn']} | {e['type']} |" for e in sorted(code, key=lambda e: (e["type"], e["id"]))]
    (ROOT / "缺示例清单.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"缺示例 {len(miss)} 条：视频模型 {n}（单一 {len(easy)} / 组合转场 {len(hard)}），代码 {len(code)}")
    for name, model, rate, _ in TIERS:
        print(f"  {model}: 全出 {n * (rate * SEC + FRAME):.0f} 美元")
    print(f"  建议搭法约 {mix:.0f} 美元")


if __name__ == "__main__":
    main()
