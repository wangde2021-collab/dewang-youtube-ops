#!/usr/bin/env python3
"""V7 batch: series follow-up sequels to fix 1000 views -> 0 subs conversion.
17_capsule3 (Part 3 hook) / 18_shinkansen4 / 19_vending3, EN+JA single-language.
Every ending teases tomorrow's exact topic + follow CTA. Visuals: AI originals assets/v7_raw/.
"""
import asyncio, subprocess, sys, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
RAW=ROOT/"assets/v7_raw"; ASSETS=ROOT/"assets/v7"; THUMB=ROOT/"thumbnails/v7"
OUT=ROOT/"output/v7"; TMP=ROOT/"output/v7_tmp"
for d in (ASSETS,THUMB,OUT,TMP): d.mkdir(parents=True,exist_ok=True)
TOPICS=[
 dict(id="17_capsule3", img="17_capsule3.jpg",
  en_cover=["PART 3?!","$1 POD SECRET"], ja_cover=["第3弾？！","1ドルの秘密"],
  en_voice="Part three! This one-dollar pod is smaller than a parking space. But it has a bed, a TV, lights and an alarm clock. Tomorrow: would YOU sleep here? Follow so you don't miss it.",
  ja_voice="第3弾です。この1ドルのポッドは駐車場より小さいんです。でもベッドとテレビと明かりと目覚まし時計が入ってます。明日は、あなたは泊まる？フォローして見逃さないでね。",
  en_subs=[(0.0,2.2,"PART 3?! $1 pod secret"),(2.2,5.5,"Smaller than a parking space"),(5.5,9.0,"Bed. TV. Lights. Alarm clock."),(9.0,12.0,"Tomorrow: would YOU sleep here?"),(12.0,14.8,"Follow. Don't miss part 4")],
  ja_subs=[(0.0,2.2,"第3弾？！1ドルの秘密"),(2.2,5.5,"駐車場より小さいポッド"),(5.5,9.0,"ベッド、テレビ、明かり、目覚まし"),(9.0,12.0,"明日：あなたは泊まる？"),(12.0,14.8,"フォローしてね。第4弾も来ます")]),
 dict(id="18_shinkansen4", img="18_shinkansen4.jpg",
  en_cover=["NEVER LATE?!","PART 2"], ja_cover=["遅れない？！","パート2"],
  en_voice="This train travels 320 kilometers per hour. And it still stops on the exact second. Average delay? Under one minute. Tomorrow: how do they do it? Follow for part two.",
  ja_voice="この電車は時速320キロで走ります。それでも秒単位でぴったり止まります。平均の遅延は1分未満です。明日は、その秘密を大公開。フォローしてパート2を見てね。",
  en_subs=[(0.0,2.2,"320 km/h... on the SECOND?!"),(2.2,5.5,"Stops exactly on time"),(5.5,9.0,"Average delay: under 1 minute"),(9.0,12.0,"Tomorrow: the secret revealed"),(12.0,14.8,"Follow for part 2")],
  ja_subs=[(0.0,2.2,"時速320キロで秒単位？！"),(2.2,5.5,"ぴったり止まります"),(5.5,9.0,"平均の遅延は1分未満"),(9.0,12.0,"明日：その秘密を大公開"),(12.0,14.8,"フォローしてね。パート2来ます")]),
 dict(id="19_vending3", img="19_vending3.jpg",
  en_cover=["HOT PIZZA?!","PART 2"], ja_cover=["ピザ自販機？！","パート2"],
  en_voice="Hot pizza from a vending machine?! In Japan these machines sell hot soup, fresh eggs, and even umbrellas. Tomorrow: the strangest item of all. Follow for part two.",
  ja_voice="熱いピザを売る自販機？！日本では、熱いスープや生卵、傘まで売ってます。明日は、一番びっくりなアイテムを大公開。フォローしてパート2を見てね。",
  en_subs=[(0.0,2.2,"Hot PIZZA from a machine?!"),(2.2,5.5,"Soup. Eggs. Umbrellas. All here."),(5.5,9.0,"Japan sells EVERYTHING"),(9.0,12.0,"Tomorrow: the strangest item"),(12.0,14.8,"Follow for part 2")],
  ja_subs=[(0.0,2.2,"ピザを売る自販機？！"),(2.2,5.5,"スープ、生卵、傘まで全部"),(5.5,9.0,"日本では何でも売ってます"),(9.0,12.0,"明日：一番びっくりなアイテム"),(12.0,14.8,"フォローしてね。パート2来ます")]),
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
            vf=f"scale=1200:2133,zoompan=z='min(zoom+0.002,1.35)':d={int(total*30)}:s=1080x1920:fps=30"
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-loop","1","-i",str(img),"-vf",vf,"-t",f"{total:.2f}","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium",str(silent)])
            muxed=TMP/f"{stem}_mux.mp4"
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",str(silent),"-i",str(vmp3),"-c:v","copy","-c:a","aac","-b:a","128k","-shortest",str(muxed)])
            out=OUT/f"{stem}.mp4"
            run([sys.executable,str(ROOT/"scripts/package_video.py"),str(muxed),"--lang",lang,"--subs",str(srt),"--out",str(out)])
            make_cover(t,lang,THUMB/f"{stem}.png"); print(f"DONE {out} {total:.1f}s voice {dur:.1f}s")
    print("ALL DONE")
if __name__=="__main__": main()
