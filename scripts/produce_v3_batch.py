#!/usr/bin/env python3
"""V3 acceleration batch: 5 stronger-hook Only-in-Japan Shorts, EN + JA.
Shorter (target 15-19s), hook in first 2s, pattern-interrupt structure:
question -> reveal -> escalating fact -> rewatch loop CTA.
Visuals: AI-generated originals in assets/v3_raw/. Voices: edge-tts.
Reuses package_video.py single-language rules + Pillow covers.
Usage: python3 scripts/produce_v3_batch.py
"""
import asyncio, subprocess, sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets/v3_raw"; ASSETS = ROOT / "assets/v3"; THUMB = ROOT / "thumbnails/v3"
OUT = ROOT / "output/v3"; TMP = ROOT / "output/v3_tmp"
for d in (ASSETS, THUMB, OUT, TMP): d.mkdir(parents=True, exist_ok=True)
TOPICS = [
 dict(id="06_shinkansen", img="06_shinkansen.jpg",
   en_title="Japan's bullet trains: 60 years, ZERO deaths?! 🚅",
   ja_title="新幹線60年、死者ゼロの衝撃 🚅",
   en_cover=["60 YEARS.", "ZERO", "DEATHS?!"],
   ja_cover=["60年で死者ゼロ？！", "新幹線"],
   en_voice="Japan's bullet trains have carried 10 BILLION passengers since 1964. With ZERO deaths from crashes. At 320 kilometers per hour. How is that possible?",
   ja_voice="日本の新幹線は1964年から、なんと100億人以上を運んできました。衝突や脱線による死者はゼロです。時速320キロで、です。どうして可能なのでしょうか？",
   en_subs=[(0.0,2.0,"60 years. 10 BILLION passengers."),(2.0,4.5,"ZERO deaths from crashes."),(4.5,8.5,"At 320 km/h. Since 1964."),(8.5,12.5,"No collisions. No derailments."),(12.5,16.0,"How?! Follow for more.")],
   ja_subs=[(0.0,2.0,"60年で100億人以上を運搬"),(2.0,4.5,"衝突・脱線の死者はゼロ"),(4.5,8.5,"時速320キロ、1964年から"),(8.5,12.5,"衝突も脱線もなし"),(12.5,16.0,"どうして？フォローしてね。")]),
 dict(id="07_capsule", img="07_capsule.jpg",
   en_title="Sleep in a POD?! Japan's capsule hotels 🚀",
   ja_title="カプセルホテルに泊まれる？ 🚀",
   en_cover=["SLEEP IN", "A POD?!", "JAPAN 1979"],
   ja_cover=["ポッドで寝る？！", "カプセルホテル"],
   en_voice="In 1979, Japan stuffed a bed, a TV and an alarm clock into a pod. And called it a hotel. Millions still sleep in them today.",
   ja_voice="1979年、日本ではベッドとテレビと目覚まし時計をカプセルに詰め込みました。それをホテルと呼びました。今でも何百万人が泊まっています。",
   en_subs=[(0.0,2.0,"Sleep... in a POD?"),(2.0,5.0,"Japan, 1979: a bed in a capsule"),(5.0,8.5,"TV. Alarm clock. All inside."),(8.5,12.5,"Called a HOTEL."),(12.5,16.0,"Still huge today. Follow.")],
   ja_subs=[(0.0,2.0,"ポッドで寝る？"),(2.0,5.0,"1979年、ベッドはカプセルの中"),(5.0,8.5,"テレビと目覚まし時計入り"),(8.5,12.5,"それがホテルです"),(12.5,16.0,"今も大人気。フォローしてね。")]),
 dict(id="08_noodles", img="08_noodles.jpg",
   en_title="Instant noodles were invented in JAPAN?! 🍜",
   ja_title="インスタントラーメンは日本発明？！ 🍜",
   en_cover=["INVENTED", "IN JAPAN?!", "1958"],
   ja_cover=["日本で発明？！", "1958年"],
   en_voice="Instant noodles? Invented in Japan in 1958, by Momofuku Ando. He watched people queue for hot ramen after the war. And thought: what if ramen, in 3 minutes?",
   ja_voice="インスタントラーメンは1958年、日本の安藤百福氏が発明しました。戦後、熱いラーメンに並ぶ人々を見て思ったのです。3分で作れるラーメンはできないか、と。",
   en_subs=[(0.0,2.0,"Instant noodles: invented where?"),(2.0,5.0,"JAPAN. 1958."),(5.0,9.0,"Momofuku Ando saw ramen queues"),(9.0,13.0,"...and asked: ramen in 3 minutes?"),(13.0,16.5,"Follow for more facts.")],
   ja_subs=[(0.0,2.0,"インスタント麺の発明は？"),(2.0,5.0,"日本です。1958年"),(5.0,9.0,"安藤百福氏はラーメン行列を見て"),(9.0,13.0,"3分で作れる麺を考えました"),(13.0,16.5,"フォローしてね。")]),
 dict(id="09_toilet", img="09_toilet.jpg",
   en_title="Japan's toilets HEATED SEATS?! 🚽",
   ja_title="日本のトイレは温かい？！ 🚽",
   en_cover=["HEATED", "TOILET SEATS?!", "JAPAN"],
   ja_cover=["座ると温かい？！", "日本のトイレ"],
   en_voice="Japan's toilets have heated seats. And washlets. Since 1980. Today, about 80 percent of Japanese homes have one. Would you go back to normal?",
   ja_voice="日本のトイレには温かい便座と洗浄機能があります。1980年からです。今では約80パーセントの家庭にあります。普通のトイレに戻れますか？",
   en_subs=[(0.0,2.0,"A toilet... with a HEATED seat?"),(2.0,5.5,"Japan. Since 1980."),(5.5,9.5,"Washlets in ~80% of homes"),(9.5,13.0,"Could you go back to normal?"),(13.0,16.5,"Follow for more.")],
   ja_subs=[(0.0,2.0,"便座が温かいトイレ？"),(2.0,5.5,"日本では1980年から"),(5.5,9.5,"約80%の家庭に洗浄機能"),(9.5,13.0,"普通のトイレに戻れますか？"),(13.0,16.5,"フォローしてね。")]),
 dict(id="10_pokemon", img="10_pokemon.jpg",
   en_title="Pokémon started in Japan?! 300M copies 🎮",
   ja_title="ポケモンは日本生まれ？3億本 🎮",
   en_cover=["BORN IN", "JAPAN?!", "300M SOLD"],
   ja_cover=["日本生まれ？！", "3億本突破"],
   en_voice="Pokémon was born in Japan in 1996. From a kid who loved catching bugs. Today its games have sold over 300 MILLION copies. The biggest game franchise on Earth.",
   ja_voice="ポケモンは1996年、日本で生まれました。虫取りが大好きだった少年の発想からです。今ではゲームの累計販売本数が3億本を超え、世界最大のゲームシリーズになりました。",
   en_subs=[(0.0,2.0,"Pokémon: born in Japan?!"),(2.0,5.5,"1996. From bug-catching."),(5.5,9.5,"300 MILLION copies sold"),(9.5,13.5,"Biggest game franchise ever"),(13.5,17.0,"Follow for more.")],
   ja_subs=[(0.0,2.0,"ポケモンは日本生まれ？"),(2.0,5.5,"1996年、虫取りから発想"),(5.5,9.5,"累計3億本以上を販売"),(9.5,13.5,"世界最大のゲームシリーズ"),(13.5,17.0,"フォローしてね。")]),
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
    only = sys.argv[1] if len(sys.argv)>1 else None
    for t in TOPICS:
        if only and t["id"]!=only: continue
        img=RAW/t["img"]
        assert img.exists(), f"missing image {img}"
        for lang,voice in (("en","en-US-ChristopherNeural"),("ja","ja-JP-KeitaNeural")):
            stem=f"{t['id']}.{lang}"
            srt=ASSETS/f"{stem}.srt"; write_srt(srt, t[f"{lang}_subs"])
            voice_mp3=TMP/f"{stem}_voice.mp3"
            asyncio.run(tts(t[f"{lang}_voice"], voice, voice_mp3))
            dur=float(json.loads(subprocess.run(["ffprobe","-v","error","-show_format","-of","json",str(voice_mp3)],capture_output=True,text=True).stdout)["format"]["duration"])
            total=max(17.0, dur+1.0)
            silent=TMP/f"{stem}_silent.mp4"
            vf=(f"scale=1200:2133,zoompan=z='min(zoom+0.0012,1.25)':d={int(total*30)}:s=1080x1920:fps=30")
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-loop","1","-i",str(img),
                 "-vf",vf,"-t",f"{total:.2f}","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-preset","medium",str(silent)])
            muxed=TMP/f"{stem}_mux.mp4"
            run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",str(silent),"-i",str(voice_mp3),
                 "-c:v","copy","-c:a","aac","-b:a","128k","-shortest",str(muxed)])
            out=OUT/f"{stem}.mp4"
            run([sys.executable,str(ROOT/"scripts/package_video.py"),str(muxed),"--lang",lang,"--subs",str(srt),"--out",str(out)])
            make_cover(t, lang, THUMB/f"{stem}.png")
            print(f"DONE {out} ({total:.1f}s, voice {dur:.1f}s)", flush=True)
    print("ALL DONE")
if __name__=="__main__":
    main()
