"""给「用代码 / 后期做」的运镜渲染我们自己写的示意动画当示例片（网页逐帧截图，不花钱）。
用法：python -I -X utf8 tools/render_own_previews.py [--force] [卡号 ...]
要装：playwright（用本机 Chrome）和 ffmpeg。页面 tools/own_previews/demos.html 里每个卡号一个 {init, frame}，
按 24 帧/秒调 render(t) 截图，压成 6 秒 480 宽的 site/media/<卡号>.mp4 和 .jpg。
渲染完跑 tools/build.py：build 看到 site/media/ 里有这个卡号的片子，就把它当示例片挂上（见 build.py 的「自做示例」）。
"""
import subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "site" / "media"
HTML = ROOT / "tools" / "own_previews" / "demos.html"
FPS, CLIP = 24, 6.0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    force = "--force" in sys.argv
    want = [a for a in sys.argv[1:] if not a.startswith("--")]
    with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", args=["--mute-audio"])
        page = browser.new_page(viewport={"width": 960, "height": 540})
        page.goto(HTML.as_uri())
        ids = want or page.evaluate("window.DEMO_IDS")
        for sid in ids:
            if not force and (MEDIA / f"{sid}.mp4").exists():
                continue
            page.evaluate("id => { window.DEMO = id; }", sid)
            frames = Path(td) / sid
            frames.mkdir()
            for i in range(int(CLIP * FPS)):
                page.evaluate(f"render({i / FPS})")
                page.screenshot(path=str(frames / f"{i:04d}.jpg"), type="jpeg", quality=88,
                                clip={"x": 0, "y": 0, "width": 960, "height": 540})
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(frames / "%04d.jpg"),
                            "-vf", "scale=480:-2:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "28",
                            "-preset", "slow", "-movflags", "+faststart", str(MEDIA / f"{sid}.mp4")], check=True)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(frames / f"{int(FPS * 3.2):04d}.jpg"),
                            "-vf", "scale=480:-2", "-q:v", "4", str(MEDIA / f"{sid}.jpg")], check=True)
            print("做好", sid, flush=True)
        errs = page.evaluate("window.__errs || []")
        browser.close()


if __name__ == "__main__":
    main()
