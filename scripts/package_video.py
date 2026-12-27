#!/usr/bin/env python3
"""Package one Shorts master in ONE subtitle language (audience-specific).

Rules (user-set, non-negotiable):
  - Europe/US version: English subtitles ONLY  (--lang en)
  - Japan version:     Japanese subtitles ONLY (--lang ja)
  - Never burn two languages into the same frame. Render separately.

Usage:
  python3 scripts/package_video.py raw/clip.mp4 --lang en \
      --subs assets/clip.en.srt --out output/clip.en.mp4
  python3 scripts/package_video.py raw/clip.mp4 --lang ja \
      --subs assets/clip.ja.srt --out output/clip.ja.mp4

Output spec (templates/package.spec.json): 1080x1920 lanczos upscale,
h264/yuv420p crf18, AAC, loudnorm ~-14 LUFS / TP -1, 0.25s fades,
+faststart. Always follow with scripts/prepublish_check.py --expect-lang.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

EN_RE = re.compile(r"[A-Za-z]{3,}")
JA_RE = re.compile(r"[぀-ヿ一-鿿]")

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:])
        sys.exit(f"FAILED: {' '.join(cmd[:3])} ...")
    return r

def parse_cues(text):
    cues = []
    for m in re.finditer(r"\n(.*?)(?=\n\s*\n|\Z)", "\n" + text + "\n\n", re.S):
        block = m.group(1).strip()
        if "-->" in block:
            cues.append(block.split("-->", 1)[1].strip().split("\n", 1)[-1].strip()
                        if "\n" in block.split("-->", 1)[1] else "")
            # simpler: text lines after the timing line
            lines = block.splitlines()
            txt = "\n".join(l for l in lines if "-->" not in l and not l.strip().isdigit()).strip()
            cues[-1] = txt
    return [c for c in cues if c]

def validate_subs(path, lang):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    cues = parse_cues(text)
    if not cues:
        sys.exit(f"FAIL: no subtitle cues parsed from {path} (expect .srt)")
    bilingual = sum(1 for c in cues if EN_RE.search(c) and JA_RE.search(c)
                    and any(EN_RE.search(l) and JA_RE.search(l) is None for l in c.splitlines()))
    mixed = [c for c in cues
             if any(EN_RE.search(l) for l in c.splitlines())
             and any(JA_RE.search(l) for l in c.splitlines())]
    if mixed:
        sys.exit(f"FAIL: {len(mixed)} bilingual cue(s) in {path}; "
                 "split into single-language .en.srt / .ja.srt first.")
    joined = "".join(cues)
    has_en, has_ja = bool(EN_RE.search(joined)), bool(JA_RE.search(joined))
    if lang == "en" and (not has_en or has_ja):
        sys.exit("FAIL: --lang en requires English-only subtitles (found "
                 f"EN={has_en} JA={has_ja}). Use the .ja.srt with --lang ja.")
    if lang == "ja" and (not has_ja or has_en):
        sys.exit("FAIL: --lang ja requires Japanese-only subtitles (found "
                 f"EN={has_en} JA={has_ja}). Use the .en.srt with --lang en.")
    print(f"OK subtitles: {len(cues)} cues, language={lang} only")

def esc_sub_path(p):
    return str(p).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input")
    ap.add_argument("--lang", choices=["en", "ja"], required=True,
                    help="en = Europe/US English version; ja = Japan Japanese version")
    ap.add_argument("--subs", required=True, help="single-language .srt matching --lang")
    ap.add_argument("--out", default="", help="default: output/<stem>.<lang>.mp4")
    ap.add_argument("--crf", type=int, default=18)
    args = ap.parse_args()

    src = Path(args.input)
    subs = Path(args.subs)
    if not src.exists():
        sys.exit(f"FAIL input not found: {src}")
    if not subs.exists():
        sys.exit(f"FAIL subs not found: {subs}")
    validate_subs(subs, args.lang)

    out = Path(args.out) if args.out else Path("output") / f"{src.stem}.{args.lang}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)

    font = "DejaVu Sans" if args.lang == "en" else "Noto Sans CJK JP"
    style = (f"FontName={font},FontSize=11,Bold=1,PrimaryColour=&HFFFFFF,"
             "OutlineColour=&H80000000,BorderStyle=1,Outline=2,Shadow=1,"
             "Alignment=2,MarginV=78,MarginL=36,MarginR=100")
    vf = (f"fps=30,scale=1080:1920:flags=lanczos,"
          f"subtitles='{esc_sub_path(subs.resolve())}':force_style='{style}',"
          "fade=t=in:st=0:d=0.25,fade=t=out:st=PLACEHOLDER:d=0.25")
    # fade-out start needs duration; probe first
    import json
    info = json.loads(run(["ffprobe", "-v", "error", "-show_format",
                            "-of", "json", str(src)]).stdout)
    dur = float(info["format"]["duration"])
    vf = vf.replace("st=PLACEHOLDER", f"st={max(0.0, dur - 0.25):.2f}")

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src),
           "-vf", vf,
           "-af", "loudnorm=I=-14:TP=-1:LRA=11",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(args.crf),
           "-preset", "slow", "-c:a", "aac", "-b:a", "128k",
           "-movflags", "+faststart", str(out)]
    print(f"Packaging {src} -> {out} (lang={args.lang})")
    run(cmd)
    print(f"OK wrote {out} ({out.stat().st_size // 1024} KB, {dur:.1f}s source)")
    print("Next: python3 scripts/prepublish_check.py "
          f"{out} --subs {subs} --expect-lang {args.lang}")

if __name__ == "__main__":
    main()
