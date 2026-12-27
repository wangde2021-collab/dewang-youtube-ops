#!/usr/bin/env python3
"""Video dev-environment self-check. Run: python3 scripts/check_env.py
Checks binaries, Python libs, fonts, Douyin extractor, and a tiny
ffmpeg/moviepy/playwright/edge-tts smoke test. Writes only to /tmp."""
import importlib.metadata as md
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAIL = []

def ok(name, detail=""):
    print(f"OK   {name} {detail}".rstrip())

def bad(name, detail=""):
    print(f"FAIL {name} {detail}".rstrip())
    FAIL.append(name)

def run(cmd, timeout=120):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

# --- binaries ---
for tool in ["ffmpeg", "ffprobe", "yt-dlp", "git", "node"]:
    p = shutil.which(tool)
    if p:
        try:
            v = run([tool, "--version"]).stdout.splitlines()[0][:60]
        except Exception:
            v = ""
        ok(f"binary {tool}", f"({v})")
    else:
        bad(f"binary {tool} not found")

if shutil.which("chromium") or Path("/usr/bin/chromium").exists():
    ok("binary chromium", f"({run(['/usr/bin/chromium', '--version']).stdout.strip()})")
else:
    bad("binary chromium not found")

# --- python libs ---
for dist, imp in [("moviepy", "moviepy"), ("opencv-python-headless", "cv2"),
                  ("pillow", "PIL"), ("playwright", "playwright"),
                  ("yt-dlp", "yt_dlp"), ("openai", "openai"),
                  ("requests", "requests"), ("edge-tts", "edge_tts"),
                  ("python-dotenv", "dotenv")]:
    try:
        __import__(imp)
        ok(f"python {dist}", md.version(dist))
    except Exception as e:
        bad(f"python {dist}", str(e)[:80])

# --- fonts (EN/JP/ZH subtitles & thumbnails) ---
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
FONT_TTC = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
try:
    fjp = ImageFont.truetype(FONT_TTC, 40, index=0)  # JP
    fsc = ImageFont.truetype(FONT_TTC, 40, index=2)  # SC
    im = Image.new("RGB", (900, 180), "white")
    d = ImageDraw.Draw(im)
    d.text((10, 10), "レベル挑戦！", fill="black", font=fjp)
    d.text((10, 90), "通关挑战", fill="black", font=fsc)
    ok("fonts JP/SC bold (.ttc idx 0/2) render")
except Exception as e:
    bad("fonts JP/SC bold", str(e)[:80])

# --- Douyin extractor present ---
ext = run(["yt-dlp", "--list-extractors"]).stdout
if "\nDouyin\n" in "\n" + ext:
    ok("yt-dlp Douyin extractor")
else:
    bad("yt-dlp Douyin extractor missing")

# --- .env present, perms 600, key name only ---
envp = ROOT / ".env"
if envp.exists():
    mode = oct(envp.stat().st_mode & 0o777)
    names = [l.split("=", 1)[0] for l in envp.read_text().splitlines() if "=" in l]
    ok(".env", f"keys={names} mode={mode}")
    if mode != "0o600":
        print("WARN .env mode should be 600; run: chmod 600 .env")
else:
    bad(".env missing", "(see .env.example)")

# --- smoke: ffmpeg -> moviepy -> playwright -> edge-tts (tmp only) ---
tmp = Path(tempfile.mkdtemp(prefix="envcheck_"))
try:
    vid = tmp / "s.mp4"
    r = run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
             "-i", "color=c=black:s=540x960:d=1:r=30", "-c:v", "libx264",
             "-pix_fmt", "yuv420p", str(vid)])
    if r.returncode == 0 and vid.exists():
        ok("ffmpeg encode (540x960 h264)")
    else:
        bad("ffmpeg encode", r.stderr[-120:])
    try:
        from moviepy import VideoFileClip
        c = VideoFileClip(str(vid))
        c.subclipped(0, 0.5).write_videofile(str(tmp / "o.mp4"), logger=None)
        c.close()
        ok("moviepy read/write")
    except Exception as e:
        bad("moviepy read/write", str(e)[:120])
    try:
        import asyncio
        from playwright.async_api import async_playwright
        async def _shot():
            async with async_playwright() as p:
                b = await p.chromium.launch(executable_path="/usr/bin/chromium",
                                             args=["--no-sandbox", "--disable-dev-shm-usage"])
                pg = await b.new_page(viewport={"width": 540, "height": 960})
                await pg.set_content("<h1>env check</h1>")
                await pg.screenshot(path=str(tmp / "shot.png"))
                await b.close()
        asyncio.run(_shot())
        ok("playwright + system Chromium")
    except Exception as e:
        bad("playwright + system Chromium", str(e)[:120])
    try:
        mp3 = tmp / "t.mp3"
        r = run(["edge-tts", "--voice", "en-US-AriaNeural", "--text",
                 "Environment check.", "--write-media", str(mp3)], timeout=90)
        if mp3.exists() and mp3.stat().st_size > 0:
            ok("edge-tts synth")
        else:
            bad("edge-tts synth", (r.stderr or r.stdout)[-120:])
    except Exception as e:
        bad("edge-tts synth", str(e)[:120])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print()
if FAIL:
    print(f"FAILED: {FAIL}")
    sys.exit(1)
print("ALL CHECKS PASSED")
