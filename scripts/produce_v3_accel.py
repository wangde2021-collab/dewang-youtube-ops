#!/usr/bin/env python3
"""V3 加速批次: Only-in-Japan 冷知识, 前2秒数字钩子, 15-19s, EN+JA 单语言。
复用 V2 原创图(06新图后续生成则优先), 不搬运。数字钩子置于首句与上部大字。
事实来源见 RESEARCH_V3.md。
"""
import asyncio, subprocess, sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT/"assets/v3_raw"; ASSETS = ROOT/"assets/v3"; THUMB = ROOT/"thumbnails/v3"
OUT = ROOT/"output/v3"; TMP = ROOT/"output/v3_tmp"
for d in (ASSETS,THUMB,OUT,TMP): d.mkdir(parents=True,exist_ok=True)
TOPICS=[
 dict(id="06_shinkansen", img="06_shinkansen.jpg",
  en_title="Japan's trains are never late?! 🚅", ja_title="日本の電車は遅れない？！🚅",
  en_cover=["0 DELAYS?!","SHINKANSEN"], ja_cover=["遅延ゼロ？！","新幹線"],
  en_voice="Japan's bullet trains average less than one minute of delay per year. Less than one minute. In a whole year.",
  ja_voice="日本の新幹線、1年間の遅れはなんと1分未満。1年で、です。",
  en_subs=[(0.0,3.0,"Less than 1 minute late... in a YEAR?!"),(3.0,7.0,"Japan's bullet trains, on average"),(7.0,11.0,"Snow, rain, typhoons — they still run"),(11.0,15.0,"Only in Japan. Follow for more.")],
  ja_subs=[(0.0,3.0,"遅れは1年で1分未満？！"),(3.0,7.0,"日本の新幹線の平均遅延"),(7.0,11.0,"雪でも台風でも走ります"),(11.0,15.0,"日本だけです。フォローしてね。")]),
 dict(id="07_tattoo", img="03_snow.jpg",
  en_title="Why Japan banned tattoos for 300 years?!", ja_title="日本で入れ墨が禁じられた理由は？",
  en_cover=["BANNED FOR","300 YEARS?!"], ja_cover=["300年禁止？！","入れ墨"],
  en_voice="Japan banned tattoos for over 300 years. The reason? They were linked to criminals. Now even tourists get turned away from onsens.",
  ja_voice="日本では300年以上、入れ墨が禁じられていました。犯罪者と結びつけられたからです。今も温泉で断られる観光客がいます。",
  en_subs=[(0.0,3.0,"Banned for 300 years?!"),(3.0,7.0,"Tattoos were linked to criminals"),(7.0,11.5,"Even tourists get turned away today"),(11.5,15.0,"Only in Japan. Follow for more.")],
  ja_subs=[(0.0,3.0,"300年も禁止？！"),(3.0,7.0,"入れ墨は犯罪者の印とされました"),(7.0,11.5,"今も温泉で断られる観光客がいます"),(11.5,15.0,"日本だけです。フォローしてね。")]),
 dict(id="08_snow", img="03_snow.jpg",
  en_title="Snow monkeys soak for hours in Japan 🐒", ja_title="猿が温泉に入るのは日本だけ？🐒",
  en_cover=["MONKEYS","IN ONSEN?!"], ja_cover=["温泉に入る猿？！"],
  en_voice="Snow monkeys in Nagano soak in hot springs for hours. Steam rising. Snow falling. Nobody taught them. They figured it out.",
  ja_voice="長野のニホンザルは、何時間も温泉に浸かります。湯気と雪の中で。誰も教えていません。自分で覚えたんです。",
  en_subs=[(0.0,3.0,"Monkeys bathing in hot springs?!"),(3.0,7.0,"Snow monkeys in Nagano, Japan"),(7.0,11.5,"Nobody taught them. They figured it out."),(11.5,15.0,"Only in Japan. Follow for more.")],
  ja_subs=[(0.0,3.0,"温泉に入る猿？！"),(3.0,7.0,"長野のニホンザルです"),(7.0,11.5,"誰も教えていません。自分で覚えました。"),(11.5,15.0,"日本だけです。フォローしてね。")]),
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
    if r.returncode!=0: print(r.stderr[-2500:]); sys.exit(f"FAILED {' '.join(map(str,cmd[:4]))}")
def make_cover(topic,lang,out):
    from PIL import Image,ImageDraw,ImageFont
    src=Image.open(RAW/topic["img"]).convert("RGB")
    W,H=1080,1920
    scale=max(W/src.width,H/src.height)
    src=src.resize((int(src.width*scale)+1,int(src.height*scale)+1),Image.LANCZOS)
    x=(src.width-W)//2; y=(src.height-H)//2
    im=src.crop((x,y,x+W,y+H)).convert("RGBA")
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.rectangle([0,0,W,560],fill=(10,10,20,170))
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
        w=d.textlength(ln,font=f)
        d.text(((W-w)/2,y),ln,font=f,fill=(255,215,0,255),stroke_width=6,stroke_fill=(0,0,0,255))
        y+=size+28
    im.convert("RGB").save(out,quality=88); print(f"cover {out}")
def main():
    for t in TOPICS:
        img=RAW/t["img"]; assert img.exists(), t["img"]
        for lang,voice in (("en","en-US-ChristopherNeural"),("ja","ja-JP-KeitaNeural")):
            stem=f"{t['id']}.{lang}"
            srt=ASSETS/f"{stem}.srt"; write_srt(srt,t[f"{lang}_subs"])
            vmp3=TMP/f"{stem}_voice.mp3"
            asyncio.run(tts(t[f"{lang}_voice"],voice,vmp3))
            dur=float(json.loads(subprocess.run(["ffprobe","-v","error","-show_format","-of","json",str(vmp3)],capture_output=True,text=True).stdout)["format"]["duration"])
            total=max(15.0,min(19.0,dur+1.2))
            silent=TMP/f"{stem}_silent.mp4"
            vf=f"scale=1200:2133,zoompan=z='min(zoom+0.0015,1.3)':d={int(total*30)}:s=1080x1920:fps=30"
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-loop","1","-i",str(img),"-vf",vf,"-t",f"{total:.2f}","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium",str(silent)])
            muxed=TMP/f"{stem}_mux.mp4"
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",str(silent),"-i",str(vmp3),"-c:v","copy","-c:a","aac","-b:a","128k","-shortest",str(muxed)])
            out=OUT/f"{stem}.mp4"
            run([sys.executable,str(ROOT/"scripts/package_video.py"),str(muxed),"--lang",lang,"--subs",str(srt),"--out",str(out)])
            make_cover(t,lang,THUMB/f"{stem}.png")
            print(f"DONE {out} {total:.1f}s voice {dur:.1f}s")
    print("ALL DONE")
if __name__=="__main__": main()
