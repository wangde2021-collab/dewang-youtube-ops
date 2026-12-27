#!/usr/bin/env python3
"""V2 batch producer: Only-in-Japan 15s facts Shorts, EN + JA single-language versions.
For each topic: synthesize edge-tts voice, build 1080x1920 motion still (Ken Burns),
burn single-language subs via package_video.py rules, render Pillow cover.
Sources: each fact stated in RESEARCH_V2.md; visuals are AI-generated originals.
Usage: python3 scripts/produce_v2_batch.py
"""
import asyncio, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets/v2_raw"; ASSETS = ROOT / "assets/v2"; THUMB = ROOT / "thumbnails/v2"
OUT = ROOT / "output/v2"; TMP = ROOT / "output/v2_tmp"
for d in (ASSETS, THUMB, OUT, TMP): d.mkdir(parents=True, exist_ok=True)

TOPICS = [
 dict(id="01_vending", img="01_vending.jpg",
   en_title="Japan has 5 million vending machines!",
   ja_title="日本の自動販売機は500万台！",
   en_cover=["5 MILLION", "VENDING", "MACHINES?!"],
   ja_cover=["自動販売機", "500万台？！"],
   en_voice="Did you know? Japan has over 5 million vending machines. That is one for every 23 people. And they sell everything. Hot soup. Umbrellas. Even fresh eggs.",
   ja_voice="知っていましたか？日本には自動販売機が500万台以上あります。なんと23人に1台です。温かいスープ、傘、卵まで売っています。",
   en_subs=[(0.0,2.5,"Did you know?"),(2.5,6.0,"Japan has 5 MILLION vending machines"),(6.0,10.0,"That's 1 for every 23 people"),(10.0,14.5,"Hot soup. Umbrellas. Fresh eggs."),(14.5,18.0,"Only in Japan. Follow for more.")],
   ja_subs=[(0.0,2.5,"知っていましたか？"),(2.5,6.0,"日本の自動販売機は500万台"),(6.0,10.0,"なんと23人に1台です"),(10.0,14.5,"温かいスープ、傘、卵まで売っています"),(14.5,18.0,"日本だけです。フォローしてね。")]),
 dict(id="02_cat", img="02_cat.jpg",
   en_title="A cat runs this Japanese train station",
   ja_title="この駅の駅長は猫です",
   en_cover=["A CAT", "RUNS THIS", "STATION?!"],
   ja_cover=["駅長は猫？！", "日本の駅"],
   en_voice="This cat is a station master in Japan. Her name is Nitama. She greets every passenger, and she even got promoted twice. Only in Japan.",
   ja_voice="この猫は日本の駅長です。名前はにいたま。乗客みんなに挨拶して、なんと2回も昇進しました。",
   en_subs=[(0.0,2.5,"This cat runs a train station"),(2.5,6.0,"Her name is Nitama, station master"),(6.0,10.0,"She greets every passenger"),(10.0,14.0,"And she got promoted TWICE"),(14.0,17.5,"Only in Japan. Follow for more.")],
   ja_subs=[(0.0,2.5,"この猫は駅長です"),(2.5,6.0,"名前はにいたま駅長"),(6.0,10.0,"乗客みんなに挨拶します"),(10.0,14.0,"なんと2回も昇進しました"),(14.0,17.5,"日本だけです。フォローしてね。")]),
 dict(id="03_snow", img="03_snow.jpg",
   en_title="Monkeys that bathe in hot springs? Only in Japan",
   ja_title="温泉に入る猿は日本だけ？",
   en_cover=["MONKEYS", "IN HOT", "SPRINGS?!"],
   ja_cover=["温泉に入る猿？！"],
   en_voice="In Nagano, Japan, snow monkeys bathe in natural hot springs to stay warm. They soak for hours, steam rising, snow falling. Nobody taught them. They just learned.",
   ja_voice="長野県では、ニホンザルが天然温泉に入って暖を取ります。雪が降る中、何時間も浸かります。誰も教えていないのに、自然に覚えたのです。",
   en_subs=[(0.0,2.5,"Monkeys... in hot springs?"),(2.5,6.5,"Snow monkeys in Nagano, Japan"),(6.5,10.5,"They soak for hours to stay warm"),(10.5,14.5,"Nobody taught them"),(14.5,18.5,"Only in Japan. Follow for more.")],
   ja_subs=[(0.0,2.5,"猿が温泉に入る？"),(2.5,6.5,"長野県のニホンザルです"),(6.5,10.5,"何時間も浸かって暖を取ります"),(10.5,14.5,"誰も教えていません"),(14.5,18.5,"日本だけです。フォローしてね。")]),
 dict(id="04_karaoke", img="04_karaoke.jpg",
   en_title="Karaoke was invented in Japan in 1971",
   ja_title="カラオケは1971年に日本で生まれました",
   en_cover=["KARAOKE", "BORN IN", "JAPAN 1971"],
   ja_cover=["カラオケ発祥は日本", "1971年"],
   en_voice="Karaoke was invented in Japan in 1971. A bar owner needed backup music for singers. Today, the whole world sings from that one idea. Only in Japan.",
   ja_voice="カラオケは1971年に日本で生まれました。バーの店主が歌う人の伴奏に困って始めたものです。今では世界中で歌われています。",
   en_subs=[(0.0,2.5,"Karaoke was born in Japan"),(2.5,6.0,"Invented in 1971 by a bar owner"),(6.0,10.0,"He needed backup music for singers"),(10.0,14.5,"Now the whole world sings it"),(14.5,18.5,"Only in Japan. Follow for more.")],
   ja_subs=[(0.0,2.5,"カラオケは日本生まれ"),(2.5,6.0,"1971年にバーの店主が発明"),(6.0,10.0,"歌う人の伴奏が必要でした"),(10.0,14.5,"今では世界中で歌われています"),(14.5,18.5,"日本だけです。フォローしてね。")]),
 dict(id="05_tower", img="05_tower.jpg",
   en_title="Tokyo Tower is taller than the Eiffel Tower",
   ja_title="東京タワーはエッフェル塔より高い",
   en_cover=["TALLER THAN", "EIFFEL?!", "TOKYO TOWER"],
   ja_cover=["エッフェル塔より高い？！", "東京タワー"],
   en_voice="Tokyo Tower is actually taller than the Eiffel Tower. It is 333 meters high, inspired by Paris, but built 9 meters taller. Only in Japan.",
   ja_voice="東京タワーは、実はエッフェル塔より高いんです。高さは333メートル。パリに憧れて作られましたが、9メートル高く建てられました。",
   en_subs=[(0.0,2.5,"Taller than the Eiffel Tower?"),(2.5,6.0,"Tokyo Tower: 333 meters high"),(6.0,10.0,"Inspired by Paris..."),(10.0,14.5,"But built 9 meters taller"),(14.5,18.5,"Only in Japan. Follow for more.")],
   ja_subs=[(0.0,2.5,"エッフェル塔より高い？"),(2.5,6.0,"東京タワーは333メートル"),(6.0,10.0,"パリに憧れて作られましたが"),(10.0,14.5,"9メートル高く建てられました"),(14.5,18.5,"日本だけです。フォローしてね。")]),
]

def fmt(t):
    h=int(t//3600); m=int(t%3600//60); s=int(t%60); ms=int(round((t-int(t))*1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def write_srt(path, cues):
    lines=[]
    for i,(a,b,txt) in enumerate(cues,1):
        lines += [str(i), f"{fmt(a)} --> {fmt(b)}", txt, ""]
    Path(path).write_text("\n".join(lines), encoding="utf-8")

async def tts(text, voice, out):
    import edge_tts
    await edge_tts.Communicate(text, voice).save(str(out))

def run(cmd):
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode!=0:
        print(r.stderr[-2500:]); sys.exit(f"FAILED {' '.join(cmd[:3])}")

def make_cover(topic, lang, out):
    from PIL import Image, ImageDraw, ImageFont
    src=Image.open(RAW/topic["img"]).convert("RGB")
    W,H=1080,1920
    # cover-crop to 9:16
    tw,th=W,H; scale=max(tw/src.width, th/src.height)
    src=src.resize((int(src.width*scale)+1,int(src.height*scale)+1), Image.LANCZOS)
    x=(src.width-tw)//2; y=(src.height-th)//2
    im=src.crop((x,y,x+tw,y+th)).convert("RGBA")
    overlay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(overlay)
    d.rectangle([0,0,W,560],fill=(10,10,20,170))
    im=Image.alpha_composite(im,overlay); d=ImageDraw.Draw(im)
    lines=topic["en_cover"] if lang=="en" else topic["ja_cover"]
    font_path="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if lang=="en" else "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
    y=70
    for ln in lines:
        size=120 if lang=="en" else 105
        while size>40:
            try: f=ImageFont.truetype(font_path,size,index=0)
            except Exception: f=ImageFont.truetype(font_path,size)
            if d.textlength(ln,font=f)<=W-120: break
            size-=10
        w=d.textlength(ln,font=f)
        d.text(((W-w)/2,y),ln,font=f,fill=(255,215,0,255),stroke_width=6,stroke_fill=(0,0,0,255))
        y+=size+28
    im.convert("RGB").save(out,quality=88)
    print(f"cover {out}")

def main():
    for t in TOPICS:
        img=RAW/t["img"]
        assert img.exists(), f"missing image {img}"
        for lang,voice in (("en","en-US-ChristopherNeural"),("ja","ja-JP-KeitaNeural")):
            stem=f"{t['id']}.{lang}"
            srt=ASSETS/f"{stem}.srt"; write_srt(srt, t[f"{lang}_subs"])
            voice_mp3=TMP/f"{stem}_voice.mp3"
            asyncio.run(tts(t[f"{lang}_voice"], voice, voice_mp3))
            # probe voice duration, pad video to max(18, voice+0.8)
            import json
            dur=float(json.loads(subprocess.run(["ffprobe","-v","error","-show_format","-of","json",str(voice_mp3)],capture_output=True,text=True).stdout)["format"]["duration"])
            total=max(18.0, dur+1.0)
            silent=TMP/f"{stem}_silent.mp4"
            # Ken Burns zoompan on still, 1080x1920
            vf=(f"scale=1200:2133,zoompan=z='min(zoom+0.0012,1.25)':d={int(total*30)}:s=1080x1920:fps=30")
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-loop","1","-i",str(img),
                 "-vf",vf,"-t",f"{total:.2f}","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium",str(silent)])
            muxed=TMP/f"{stem}_mux.mp4"
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",str(silent),"-i",str(voice_mp3),
                 "-c:v","copy","-c:a","aac","-b:a","128k","-shortest",str(muxed)])
            out=OUT/f"{stem}.mp4"
            run([sys.executable,str(ROOT/"scripts/package_video.py"),str(muxed),"--lang",lang,"--subs",str(srt),"--out",str(out)])
            make_cover(t, lang, THUMB/f"{stem}.png")
            print(f"DONE {out} ({total:.1f}s, voice {dur:.1f}s)")
    print("ALL DONE")

if __name__=="__main__":
    main()
