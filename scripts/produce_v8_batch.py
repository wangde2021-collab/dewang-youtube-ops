#!/usr/bin/env python3
"""V8 batch: sprint sequels for the Jan-4 +10-subs deadline.
20_capsule4 (Part 4: would you sleep here?) / 21_snow2 (snow monkey Part 2) /
22_shinkansen5 (the secret behind on-time). JA main attack + EN test, single-language subs.
Every ending teases tomorrow's exact topic + follow CTA. Visuals: AI originals assets/v8_raw/.
"""
import asyncio, subprocess, sys, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
RAW=ROOT/"assets/v8_raw"; ASSETS=ROOT/"assets/v8"; THUMB=ROOT/"thumbnails/v8"
OUT=ROOT/"output/v8"; TMP=ROOT/"output/v8_tmp"
for d in (ASSETS,THUMB,OUT,TMP): d.mkdir(parents=True,exist_ok=True)
TOPICS=[
 dict(id="20_capsule4", img="20_capsule4.jpg",
  en_cover=["PART 4?!","SLEEP HERE?"], ja_cover=["第4弾？！","泊まる？"],
  en_voice="Part four! One dollar. Smaller than a parking space. A bed, a TV, and your own tiny world. Would YOU sleep here? Tell me in the comments. Tomorrow: the snow monkeys are back. Follow so you don't miss it.",
  ja_voice="第4弾です。1ドルで、駐車場より小さいスペース。ベッドとテレビと、あなただけの小さな世界。あなたは泊まりますか？コメントで教えてね。明日は雪猿が戻ってきます。フォローして見逃さないでね。",
  en_subs=[(0.0,2.2,"PART 4?! Would YOU sleep here?"),(2.2,5.5,"$1. Smaller than a parking space"),(5.5,9.0,"Bed, TV, your own tiny world"),(9.0,12.5,"Would YOU sleep here? Comment!"),(12.5,15.5,"Tomorrow: snow monkeys return")],
  ja_subs=[(0.0,2.2,"第4弾？！あなたは泊まる？"),(2.2,5.5,"1ドル。駐車場より小さい"),(5.5,9.0,"ベッド、テレビ、小さな世界"),(9.0,12.5,"あなたは泊まる？コメントで教えて"),(12.5,15.5,"明日：雪猿が戻ってきます")]),
 dict(id="21_snow2", img="21_snow2.jpg",
  en_cover=["MONKEYS BATHE?!","PART 2"], ja_cover=["温泉の猿？！","パート2"],
  en_voice="These monkeys bathe in hot springs while snow falls around them. In Japan, winter means onsen time — even for monkeys. Tomorrow: the secret behind the bullet train's perfect timing. Follow for part two.",
  ja_voice="雪が降る中、温泉に入る猿たち。日本では冬といえば温泉です。猿も同じなんです。明日は、新幹線が秒単位で止まる秘密を大公開。フォローしてパート2を見てね。",
  en_subs=[(0.0,2.2,"Monkeys BATHE in snow?! Part 2"),(2.2,5.5,"Hot springs. Falling snow."),(5.5,9.0,"Winter means onsen in Japan"),(9.0,12.5,"Tomorrow: the train's secret"),(12.5,15.5,"Follow for part 2")],
  ja_subs=[(0.0,2.2,"雪の中、温泉の猿？！パート2"),(2.2,5.5,"熱い温泉と、降る雪"),(5.5,9.0,"冬は温泉の季節です"),(9.0,12.5,"明日：電車の秘密を大公開"),(12.5,15.5,"フォローしてね。パート2来ます")]),
 dict(id="22_shinkansen5", img="22_shinkansen5.jpg",
  en_cover=["THE SECRET?!","NEVER LATE"], ja_cover=["秘密？！","遅れない理由"],
  en_voice="How does a train at 320 kilometers per hour stop on the exact second? Cleaners have 7 minutes. Drivers follow a perfect plan. Tomorrow: vending machines sell what?! Follow so you don't miss it.",
  ja_voice="時速320キロの電車が、どうして秒単位で止まれるのでしょうか。清掃は7分間。運転士は完璧な計画に沿って走ります。明日は、自販機が売る驚きの商品を大公開。フォローして見逃さないでね。",
  en_subs=[(0.0,2.2,"The SECRET?! Never late"),(2.2,5.5,"320 km/h... exact second"),(5.5,9.0,"7-minute clean. Perfect plan."),(9.0,12.5,"Tomorrow: vending surprises"),(12.5,15.5,"Follow. Don't miss it")],
  ja_subs=[(0.0,2.2,"秘密？！遅れない理由"),(2.2,5.5,"時速320キロ、秒単位で停止"),(5.5,9.0,"清掃は7分。完璧な計画"),(9.0,12.5,"明日：自販機の驚き商品"),(12.5,15.5,"フォローしてね。見逃さないで")]),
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
            total=max(16.0,min(19.0,dur+1.2)); silent=TMP/f"{stem}_silent.mp4"
            vf=f"scale=1200:2133,zoompan=z='min(zoom+0.002,1.35)':d={int(total*30)}:s=1080x1920:fps=30"
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-loop","1","-i",str(img),"-vf",vf,"-t",f"{total:.2f}","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium",str(silent)])
            muxed=TMP/f"{stem}_mux.mp4"
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",str(silent),"-i",str(vmp3),"-c:v","copy","-c:a","aac","-b:a","128k","-shortest",str(muxed)])
            out=OUT/f"{stem}.mp4"
            run([sys.executable,str(ROOT/"scripts/package_video.py"),str(muxed),"--lang",lang,"--subs",str(srt),"--out",str(out)])
            make_cover(t,lang,THUMB/f"{stem}.png"); print(f"DONE {out} {total:.1f}s voice {dur:.1f}s")
    print("ALL DONE")
if __name__=="__main__": main()
