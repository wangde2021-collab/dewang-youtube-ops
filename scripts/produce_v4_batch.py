#!/usr/bin/env python3
"""V4 batch: baggage + sushi, EN+JA single-language, 15-18s, hook first 2s.
Visuals: AI originals assets/v4_raw/. Reuses package_video.py.
"""
import asyncio, subprocess, sys, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
RAW=ROOT/"assets/v4_raw"; ASSETS=ROOT/"assets/v4"; THUMB=ROOT/"thumbnails/v4"
OUT=ROOT/"output/v4"; TMP=ROOT/"output/v4_tmp"
for d in (ASSETS,THUMB,OUT,TMP): d.mkdir(parents=True,exist_ok=True)
TOPICS=[
 dict(id="11_baggage", img="11_baggage.jpg",
  en_title="Japan's airports NEVER lose your bag?! ✈️", ja_title="日本の空港で荷物が消えない？！✈️",
  en_cover=["NEVER LOSES","YOUR BAG?!"], ja_cover=["荷物が消えない？！","日本の空港"],
  en_voice="Japan's airports almost never lose your luggage. Bags arrive in minutes. Wrapped, stacked, perfect. Even after thousands of flights.",
  ja_voice="日本の空港では、荷物がほとんど無くなりません。数分で届いて、きれいに並んでいます。何千便を運んでも、です。",
  en_subs=[(0.0,2.5,"Japan NEVER loses your bag?!"),(2.5,6.0,"Arrives in minutes. Wrapped. Stacked."),(6.0,10.0,"Thousands of flights. Almost zero lost."),(10.0,14.0,"Only in Japan. Follow for more.")],
  ja_subs=[(0.0,2.5,"荷物が消えない国？！"),(2.5,6.0,"数分で到着、きれいに並んでいます"),(6.0,10.0,"何千便でも紛失はほぼゼロ"),(10.0,14.0,"日本だけです。フォローしてね。")]),
 dict(id="12_sushi", img="12_sushi.jpg",
  en_title="Sushi on a conveyor belt?! Japan 🍣", ja_title="寿司がベルトで流れてくる？！🍣",
  en_cover=["SUSHI ON A","BELT?!"], ja_cover=["寿司がベルトで？！"],
  en_voice="In Japan, sushi rides a conveyor belt. Pick a plate. Eat. The bill counts the plates. Simple. Genius. Only in Japan.",
  ja_voice="日本では、寿司がベルトに乗って流れてきます。好きな皿を選んで食べる。会計は皿の数です。シンプルで天才的です。",
  en_subs=[(0.0,2.5,"Sushi... on a BELT?!"),(2.5,6.0,"Pick a plate. Eat it. Repeat."),(6.0,10.0,"Your bill = number of plates"),(10.0,14.0,"Only in Japan. Follow for more.")],
  ja_subs=[(0.0,2.5,"寿司がベルトで流れてくる？！"),(2.5,6.0,"好きな皿を選んで食べる"),(6.0,10.0,"会計は皿の数だけ"),(10.0,14.0,"日本だけです。フォローしてね。")]),
]
def fmt(t):
    h=int(t//3600); m=int(t%3600//60); s=int(t%60); ms=int(round((t-int(t))*1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
def write_srt(path,cues):
    lines=[]
    for i,(a,b,txt) in enumerate(cues,1): lines+=[str(i),f"{fmt(a)} --> {fmt(b)}",txt,""]
    Path(path).write_text("\n".join(lines),encoding="utf-8")
async def tts(text,voice,out):
    import edge_tts
    await edge_tts.Communicate(text,voice).save(str(out))
def run(cmd):
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode!=0: print(r.stderr[-2500:]); sys.exit("FAILED "+" ".join(map(str,cmd[:4])))
def make_cover(topic,lang,out):
    from PIL import Image,ImageDraw,ImageFont
    src=Image.open(RAW/topic["img"]).convert("RGB"); W,H=1080,1920
    scale=max(W/src.width,H/src.height); src=src.resize((int(src.width*scale)+1,int(src.height*scale)+1),Image.LANCZOS)
    x=(src.width-W)//2; y=(src.height-H)//2; im=src.crop((x,y,x+W,y+H)).convert("RGBA")
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov); d.rectangle([0,0,W,560],fill=(10,10,20,170))
    im=Image.alpha_composite(im,ov); d=ImageDraw.Draw(im)
    lines=topic["en_cover"] if lang=="en" else topic["ja_cover"]
    fp="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if lang=="en" else "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
    y=70
    for ln in lines:
        size=120 if lang=="en" else 105
        while size>40:
            try: f=ImageFont.truetype(fp,size,index=0)
            except Exception: f=ImageFont.truetype(fp,size)
            if d.textlength(ln,font=f)<=W-120: break
            size-=10
        w=d.textlength(ln,font=f); d.text(((W-w)/2,y),ln,font=f,fill=(255,215,0,255),stroke_width=6,stroke_fill=(0,0,0,255)); y+=size+28
    im.convert("RGB").save(out,quality=88); print(f"cover {out}")
def main():
    for t in TOPICS:
        img=RAW/t["img"]; assert img.exists(), img
        for lang,voice in (("en","en-US-ChristopherNeural"),("ja","ja-JP-KeitaNeural")):
            stem=f"{t['id']}.{lang}"; srt=ASSETS/f"{stem}.srt"; write_srt(srt,t[f"{lang}_subs"])
            vmp3=TMP/f"{stem}_voice.mp3"; asyncio.run(tts(t[f"{lang}_voice"],voice,vmp3))
            dur=float(json.loads(subprocess.run(["ffprobe","-v","error","-show_format","-of","json",str(vmp3)],capture_output=True,text=True).stdout)["format"]["duration"])
            total=max(15.0,min(18.0,dur+1.2)); silent=TMP/f"{stem}_silent.mp4"
            vf=f"scale=1200:2133,zoompan=z='min(zoom+0.0015,1.3)':d={int(total*30)}:s=1080x1920:fps=30"
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-loop","1","-i",str(img),"-vf",vf,"-t",f"{total:.2f}","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium",str(silent)])
            muxed=TMP/f"{stem}_mux.mp4"
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",str(silent),"-i",str(vmp3),"-c:v","copy","-c:a","aac","-b:a","128k","-shortest",str(muxed)])
            out=OUT/f"{stem}.mp4"
            run([sys.executable,str(ROOT/"scripts/package_video.py"),str(muxed),"--lang",lang,"--subs",str(srt),"--out",str(out)])
            make_cover(t,lang,THUMB/f"{stem}.png"); print(f"DONE {out} {total:.1f}s voice {dur:.1f}s")
    print("ALL DONE")
if __name__=="__main__": main()
