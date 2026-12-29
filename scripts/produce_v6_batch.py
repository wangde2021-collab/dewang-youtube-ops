#!/usr/bin/env python3
"""V6 batch: winner-topic sequels with stronger hooks (capsule 750 views, shinkansen 200, vending 60).
14_capsule2 / 15_vending2 / 16_shinkansen3, EN+JA single-language, 15-18s, 1s hook + loop CTA.
Visuals: AI originals assets/v6_raw/. Reuses package_video.py (same pipeline as V5).
"""
import asyncio, subprocess, sys, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
RAW=ROOT/"assets/v6_raw"; ASSETS=ROOT/"assets/v6"; THUMB=ROOT/"thumbnails/v6"
OUT=ROOT/"output/v6"; TMP=ROOT/"output/v6_tmp"
for d in (ASSETS,THUMB,OUT,TMP): d.mkdir(parents=True,exist_ok=True)
TOPICS=[
 dict(id="14_capsule2", img="14_capsule2.jpg",
  en_cover=["SLEEP HERE?!","$1 HOTEL POD"], ja_cover=["ここで寝る？！","1ドルのホテル"],
  en_voice="Sleep in a capsule for one dollar? In Japan this tiny pod is a full hotel room. TV, lights, alarm clock, all inside. Would you sleep here? Follow for part two.",
  ja_voice="カプセルで寝ると一ドル？日本では、この小さなポッドがホテルの部屋です。テレビと明かりと目覚まし時計、全部入ってます。泊まってみたいですか？フォローしてね、続きも来ます。",
  en_subs=[(0.0,2.2,"$1 hotel... in a POD?!"),(2.2,5.5,"This tiny pod IS the room"),(5.5,9.0,"TV. Lights. Alarm clock. Inside."),(9.0,12.0,"Would YOU sleep here?"),(12.0,14.5,"Follow for part 2")],
  ja_subs=[(0.0,2.2,"ポッドで一ドル？！"),(2.2,5.5,"この小さなポッドが部屋です"),(5.5,9.0,"テレビ、明かり、目覚まし時計入り"),(9.0,12.0,"あなたは泊まる？"),(12.0,14.5,"フォローしてね。続きも来ます")]),
 dict(id="15_vending2", img="15_vending2.jpg",
  en_cover=["HOT PIZZA?!","FROM A MACHINE"], ja_cover=["ピザを売る自販機？！","日本だけ"],
  en_voice="This vending machine sells hot pizza?! In Japan, machines sell everything. Hot soup, fresh eggs, even umbrellas. Which one surprises you most? Follow for more.",
  ja_voice="この自販機、ピザを売ってる？！日本では何でも売ってます。熱いスープ、生卵、傘まで。どれが一番びっくりですか？フォローしてね。",
  en_subs=[(0.0,2.2,"Hot PIZZA?! From a machine"),(2.2,5.5,"In Japan, machines sell EVERYTHING"),(5.5,9.0,"Hot soup. Fresh eggs. Umbrellas."),(9.0,12.0,"Which surprises you most?"),(12.0,14.5,"Follow for more")],
  ja_subs=[(0.0,2.2,"ピザを売る自販機？！"),(2.2,5.5,"日本では何でも売ってます"),(5.5,9.0,"熱いスープ、生卵、傘まで"),(9.0,12.0,"どれが一番びっくり？"),(12.0,14.5,"フォローしてね")]),
 dict(id="16_shinkansen3", img="16_shinkansen3.jpg",
  en_cover=["320 KM/H?!","NEVER LATE"], ja_cover=["時速320キロ？！","遅れない電車"],
  en_voice="320 kilometers per hour, and it stops on time. Every single day. Japan's bullet train runs like clockwork. Miss it? Another comes in minutes. Follow for more.",
  ja_voice="時速320キロで、毎日ぴったり止まります。新幹線は時計のように正確です。逃しても、数分で次の電車が来ます。フォローしてね。",
  en_subs=[(0.0,2.2,"320 km/h... NEVER late?!"),(2.2,5.5,"Stops on time. Every day."),(5.5,9.0,"Runs like clockwork"),(9.0,12.0,"Miss it? Next in minutes"),(12.0,14.5,"Follow for more")],
  ja_subs=[(0.0,2.2,"時速320キロで遅れない？！"),(2.2,5.5,"毎日ぴったり止まります"),(5.5,9.0,"時計のように正確"),(9.0,12.0,"逃しても数分で次の電車"),(12.0,14.5,"フォローしてね")]),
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
