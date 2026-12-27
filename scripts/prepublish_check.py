#!/usr/bin/env python3
"""Pre-publish quality gate for YouTube Shorts. Nothing gets published
without passing this AND a human/agent visual review of the frames.

Usage:
  python3 scripts/prepublish_check.py output/clip.mp4 \
      --subs assets/clip.en.srt --thumb thumbnails/clip.png \
      --report-dir output/review/clip
Then view the extracted frames + thumbnail and play the full video.
Re-run with --confirm-visual once reviewed.

Subtitle rule: ONE language per frame. Pass a single-language file
(clip.en.srt OR clip.ja.srt); render separate EN/JA versions instead
of bilingual on-screen text. A cue mixing both languages fails.
Audience mapping: --expect-lang en = Europe/US English version;
--expect-lang ja = Japan Japanese version. Mismatches fail.

Exit codes: 0 = params pass + visual confirmed (OK to publish)
            2 = params pass, visual review still pending
            1 = hard parameter failure
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = []  # (level, item, detail) level: PASS/WARN/FAIL

def add(level, item, detail=""):
    RESULTS.append((level, item, detail))
    print(f"{level:4} {item} {detail}".rstrip())

def run(cmd, timeout=180):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
             "-of", "json", str(path)])
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout else {}

def fps_of(stream):
    for k in ("avg_frame_rate", "r_frame_rate"):
        v = stream.get(k, "")
        if "/" in v:
            n, d = v.split("/", 1)
            try:
                f = float(n) / float(d)
                if f > 0:
                    return f
            except (ValueError, ZeroDivisionError):
                pass
    return 0.0

def check_video(path, expect_audio):
    info = probe(path)
    streams = info.get("streams", [])
    fmt = info.get("format", {})
    vs = next((s for s in streams if s.get("codec_type") == "video"), None)
    aus = [s for s in streams if s.get("codec_type") == "audio"]
    if not vs:
        add("FAIL", "video stream", "none found")
        return None
    dur = float(fmt.get("duration", vs.get("duration", 0)) or 0)
    w, h = vs.get("width", 0), vs.get("height", 0)
    fps = fps_of(vs)
    add("PASS" if vs.get("codec_name") == "h264" else "FAIL",
        "codec", f"{vs.get('codec_name')} (want h264)")
    add("PASS" if vs.get("pix_fmt") == "yuv420p" else "WARN",
        "pix_fmt", f"{vs.get('pix_fmt')} (want yuv420p)")
    ratio_ok = h > 0 and abs(w / h - 9 / 16) < 0.02
    add("PASS" if ratio_ok else "FAIL", "aspect 9:16", f"{w}x{h}")
    if w >= 1080 and h >= 1920:
        add("PASS", "resolution", f"{w}x{h} full master")
    elif w >= 540 and h >= 960:
        add("WARN", "resolution", f"{w}x{h} below 1080x1920 master; upscale with lanczos in packaging")
    else:
        add("FAIL", "resolution", f"{w}x{h} too small")
    add("PASS" if 24 <= fps <= 60 else "WARN", "fps", f"{fps:.2f}")
    if dur <= 0:
        add("FAIL", "duration", "0s")
    elif dur > 180:
        add("FAIL", "duration", f"{dur:.1f}s over Shorts limit")
    elif 10 <= dur <= 60:
        add("PASS", "duration", f"{dur:.1f}s")
    else:
        add("WARN", "duration", f"{dur:.1f}s (target 15-30s for cold-start Shorts)")
    if expect_audio:
        if not aus:
            add("FAIL", "audio stream", "missing (use --no-audio-expect only for silent-by-design clips)")
        else:
            add("PASS", "audio stream", f"{aus[0].get('codec_name')} {aus[0].get('channels')}ch")
            loud = run(["ffmpeg", "-hide_banner", "-i", str(path), "-vn",
                        "-af", "loudnorm=print_format=json", "-f", "null", "-"])
            m = re.search(r'"input_i"\s*:\s*"(-?[\d.]+)"', loud.stderr or "")
            t = re.search(r'"input_tp"\s*:\s*"(-?[\d.]+)"', loud.stderr or "")
            if m:
                i_lufs, tp = float(m.group(1)), float(t.group(1)) if t else 0.0
                if -16 <= i_lufs <= -12 and tp <= -1.0:
                    add("PASS", "loudness", f"{i_lufs:.1f} LUFS, TP {tp:.1f} dBTP (target ~-14 LUFS / <=-1)")
                elif tp > -0.5:
                    add("FAIL", "loudness", f"{i_lufs:.1f} LUFS, TP {tp:.1f} dBTP clipping risk")
                else:
                    add("WARN", "loudness", f"{i_lufs:.1f} LUFS, TP {tp:.1f} dBTP (target ~-14 LUFS / <=-1)")
            else:
                add("WARN", "loudness", "could not measure")
    # black segments (head/tail black frames are a classic crude-cut tell)
    blk = run(["ffmpeg", "-hide_banner", "-i", str(path), "-vf",
               "blackdetect=d=0.8:pix_th=0.10", "-an", "-f", "null", "-"])
    segs = re.findall(r"black_start:([\d.]+).*black_duration:([\d.]+)", blk.stderr or "")
    long_black = [(float(a), float(b)) for a, b in segs if float(b) >= 1.0]
    if long_black:
        add("WARN", "black segments", str(long_black) + " (trim head/tail black)")
    else:
        add("PASS", "black segments", "none >=1s")
    return dur

def parse_srt(text):
    cues, times = [], []
    for m in re.finditer(r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*\n(.*?)(?=\n\s*\n|\Z)", text, re.S):
        g = m.groups()
        s = int(g[0])*3600 + int(g[1])*60 + int(g[2]) + int(g[3])/1000
        e = int(g[4])*3600 + int(g[5])*60 + int(g[6]) + int(g[7])/1000
        times.append((s, e))
        cues.append(m.group(9).strip())
    return times, cues

def check_subs(path, duration, expect_lang=""):
    if not path:
        add("WARN", "subtitle file", "none given; if subs are burned in, visual review must confirm single-language text")
        return
    p = Path(path)
    if not p.exists():
        add("FAIL", "subtitle file", f"{p} not found")
        return
    times, cues = parse_srt(p.read_text(encoding="utf-8", errors="replace"))
    if not times:
        add("FAIL", "subtitles parse", "no cues found (expect .srt/.vtt timing)")
        return
    mono = all(times[i][0] >= times[i-1][1] - 0.01 for i in range(1, len(times)))
    add("PASS" if mono else "FAIL", "subtitle timing", f"{len(times)} cues monotonic={mono}")
    add("FAIL" if any(not c for c in cues) else "PASS", "subtitle text", "empty cue present" if any(not c for c in cues) else "no empty cues")
    joined = "".join(cues)
    has_en = bool(re.search(r"[A-Za-z]{3,}", joined))
    has_ja = bool(re.search(r"[぀-ヿ一-鿿]", joined))
    # Single-language rule: same frame shows one language only.
    def is_en(s):
        return bool(re.search(r"[A-Za-z]{3,}", s)) and not re.search(r"[぀-ヿ一-鿿]", s)
    def is_ja(s):
        return bool(re.search(r"[぀-ヿ]", s)) or bool(re.search(r"[一-鿿]", s) and not re.search(r"[A-Za-z]{3,}", s))
    bilingual = 0
    for c in cues:
        lines = [l.strip() for l in c.splitlines() if l.strip()]
        if any(is_en(l) for l in lines) and any(is_ja(l) for l in lines):
            bilingual += 1
    if bilingual:
        add("FAIL", "subtitle single-language", f"{bilingual} bilingual cue(s); split into separate .en.srt/.ja.srt renders")
    elif has_en and has_ja:
        add("WARN", "subtitle single-language", "file mixes EN/JA across cues; prefer separate single-language files")
    elif has_en or has_ja:
        add("PASS", "subtitle single-language", "EN only" if has_en else "JA only")
    else:
        add("FAIL", "subtitle language", "no EN or JA text found")
    if expect_lang == "en":
        add("PASS" if has_en and not has_ja else "FAIL",
            "audience version EN (Europe/US)",
            "English only" if has_en and not has_ja else f"EN={has_en} JA={has_ja}; EN version must be English-only")
    elif expect_lang == "ja":
        add("PASS" if has_ja and not has_en else "FAIL",
            "audience version JA (Japan)",
            "Japanese only" if has_ja and not has_en else f"EN={has_en} JA={has_ja}; JA version must be Japanese-only")
    long_lines = [c for c in cues if max((len(l) for l in c.splitlines()), default=0) > 34]
    add("WARN" if long_lines else "PASS", "subtitle line length",
        f"{len(long_lines)} cue(s) >34 chars/line may overflow 9:16 safe area")
    if duration and times[-1][1] < duration - 2.5:
        add("WARN", "subtitle coverage", f"last cue ends {times[-1][1]:.1f}s, video {duration:.1f}s")

def check_thumb(path):
    if not path:
        add("WARN", "thumbnail", "none given; visual review must cover cover frame/title text")
        return
    p = Path(path)
    if not p.exists():
        add("FAIL", "thumbnail", f"{p} not found")
        return
    try:
        from PIL import Image
        with Image.open(p) as im:
            w, h = im.size
        size_kb = p.stat().st_size // 1024
        long_edge = max(w, h)
        add("PASS" if long_edge >= 720 else "WARN", "thumbnail size", f"{w}x{h} {size_kb}KB")
        add("FAIL" if size_kb > 2048 else "PASS", "thumbnail file size", f"{size_kb}KB (limit 2MB)")
    except Exception as e:
        add("FAIL", "thumbnail", f"unreadable: {str(e)[:100]}")

def extract_frames(path, duration, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    if not duration or duration <= 0:
        add("FAIL", "frame extraction", "unknown duration")
        return []
    stamps = sorted({0.5, duration*0.25, duration*0.5, duration*0.75, max(0.5, duration-0.5)})
    files = []
    for i, t in enumerate(stamps):
        f = outdir / f"frame_{i:02d}_{t:.1f}s.png"
        r = run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                 "-ss", f"{t:.2f}", "-i", str(path), "-frames:v", "1", str(f)])
        if r.returncode == 0 and f.exists():
            files.append(f)
    add("PASS" if files else "FAIL", "frame extraction", f"{len(files)} frames in {outdir}")
    return files

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video")
    ap.add_argument("--subs", default="")
    ap.add_argument("--thumb", default="")
    ap.add_argument("--report-dir", default="")
    ap.add_argument("--no-audio-expect", action="store_true")
    ap.add_argument("--expect-lang", choices=["en", "ja"], default="",
                    help="en = Europe/US English-only version; ja = Japan Japanese-only version")
    ap.add_argument("--confirm-visual", action="store_true",
                    help="assert reviewer viewed frames + thumbnail and played full video")
    args = ap.parse_args()

    video = Path(args.video)
    if not video.exists():
        print(f"FAIL video not found: {video}")
        return 1
    for t in ("ffmpeg", "ffprobe"):
        if not shutil.which(t):
            print(f"FAIL missing binary {t}")
            return 1
    stem = video.stem
    report_dir = Path(args.report_dir) if args.report_dir else ROOT / "output" / "review" / stem
    report_dir.mkdir(parents=True, exist_ok=True)

    print(f"== prepublish check: {video} ==")
    duration = check_video(video, expect_audio=not args.no_audio_expect)
    check_subs(args.subs, duration, args.expect_lang)
    check_thumb(args.thumb)
    frames = extract_frames(video, duration, report_dir / "frames")

    fails = [r for r in RESULTS if r[0] == "FAIL"]
    warns = [r for r in RESULTS if r[0] == "WARN"]
    visual_ok = bool(args.confirm_visual)
    if fails:
        verdict, code = "NOT READY — fix FAIL items above", 1
    elif not visual_ok:
        verdict, code = "PARAMS OK — VISUAL REVIEW PENDING (view frames/thumbnail, play full video, re-run with --confirm-visual)", 2
    else:
        verdict, code = "READY TO PUBLISH (params pass + visual confirmed)", 0

    lines = [f"# Pre-publish check — {video.name}", "",
             f"Verdict: **{verdict}**", f"Visual confirmed: {visual_ok}",
             f"Fails: {len(fails)}  Warnings: {len(warns)}", "",
             "| Level | Item | Detail |", "|---|---|---|"]
    lines += [f"| {l} | {i} | {d} |" for l, i, d in RESULTS]
    lines += ["", "## Extracted frames (view every one)", ""]
    lines += [f"- `{f}`" for f in frames]
    lines += ["", "## Manual review still required (see PUBLISH_CHECKLIST.md)",
              "- First 3 seconds hook, no black/frozen frames, no watermark/uncleared logo",
              "- Subtitle spelling/natural phrasing; ONE language per frame (no bilingual same-screen); audio sync; ending/CTA present",
              "- Thumbnail readable at small size, no clipped text in Shorts UI safe area", ""]
    (report_dir / "report.md").write_text("\n".join(lines), encoding="utf-8")
    (report_dir / "report.json").write_text(json.dumps(
        {"video": str(video), "verdict": verdict, "visual_confirmed": visual_ok,
         "results": [{"level": l, "item": i, "detail": d} for l, i, d in RESULTS],
         "frames": [str(f) for f in frames]}, indent=2), encoding="utf-8")
    print(f"\n{verdict}")
    print(f"Report: {report_dir / 'report.md'}")
    return code

if __name__ == "__main__":
    sys.exit(main())
