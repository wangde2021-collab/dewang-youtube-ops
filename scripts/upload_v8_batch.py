#!/usr/bin/env python3
"""V8 uploads: sprint sequels EN/JA. JA first (main attack), EN same day evening.
Uses token_v6.json (full youtube scope). Ledger append-safe; never recreates a video.
Schedule (revised 2026-12-30): capsule4 -> 2027-01-04 (before deadline verdict),
snow2 -> 2027-01-05, shinkansen5 -> 2027-01-06. JA 10:00Z=19:00 JST, EN 23:00Z=18:00 ET.
"""
import json, sys
from pathlib import Path
import importlib.util
ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('up3', ROOT/'scripts/upload_v3_batch.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.TOKEN_FILE=ROOT/'token_v6.json'
LEDGER=ROOT/'output/v8/UPLOAD_RESULTS_V8.json'
m.LEDGER=LEDGER
V8=[
 dict(file='20_capsule4.ja.mp4', lang='ja', title="第4弾？！1ドルで泊まる？ 🚀", desc="駐車場より小さいポッドにベッドとテレビ。あなたは泊まりますか？コメントで教えてね。\n\n👉 シリーズ第4弾。前回は1000回再生突破！\n👉 毎日「日本だけ？！」な発見を投稿中。フォローして続きを見てね。\n#Shorts #カプセルホテル #日本", tags=['カプセルホテル','日本','shorts']),
 dict(file='20_capsule4.en.mp4', lang='en', title="Part 4?! Would YOU sleep here? 🚀", desc="One dollar. Smaller than a parking space. A bed, a TV, your own tiny world. Would YOU sleep here? Comment below!\n\n👉 Part 4 of the series. The first capsule video passed 1,000 views!\n👉 A new 'Only in Japan?!' fact every day. Follow for the next one.\n#Shorts #capsulehotel #japanfacts", tags=['capsule hotel','japan','shorts']),
 dict(file='21_snow2.ja.mp4', lang='ja', title="雪の中、温泉の猿？！パート2 🐒", desc="雪が降る中、温泉に入る猿たち。日本では冬といえば温泉です。\n\n👉 毎日「日本だけ？！」な発見を投稿中。フォローしてパート2を見てね。\n#Shorts #雪猿 #日本", tags=['雪猿','温泉','日本','shorts']),
 dict(file='21_snow2.en.mp4', lang='en', title="Monkeys BATHE in snow?! Part 2 🐒", desc="Hot springs. Falling snow. In Japan, winter means onsen time — even for monkeys.\n\n👉 A new 'Only in Japan?!' fact every day. Follow for part 2.\n#Shorts #snowmonkey #japanfacts", tags=['snow monkey','onsen','japan facts','shorts']),
 dict(file='22_shinkansen5.ja.mp4', lang='ja', title="秘密？！新幹線が遅れない理由 🚅", desc="時速320キロでも秒単位で止まる理由とは？清掃は7分、計画は完璧です。\n\n👉 毎日「日本だけ？！」な発見を投稿中。フォローして続きを見てね。\n#Shorts #新幹線 #日本", tags=['新幹線','日本','shorts']),
 dict(file='22_shinkansen5.en.mp4', lang='en', title="The SECRET?! Why trains are never late 🚅", desc="320 km/h and it stops on the exact second. A 7-minute clean. A perfect plan. That's the secret.\n\n👉 A new 'Only in Japan?!' fact every day. Follow for the next one.\n#Shorts #shinkansen #japanfacts", tags=['shinkansen','japan facts','shorts']),
]
SCHED={'20_capsule4.ja.mp4':'2027-01-04T10:00:00Z','20_capsule4.en.mp4':'2027-01-04T23:00:00Z',
'21_snow2.ja.mp4':'2027-01-05T10:00:00Z','21_snow2.en.mp4':'2027-01-05T23:00:00Z',
'22_shinkansen5.ja.mp4':'2027-01-06T10:00:00Z','22_shinkansen5.en.mp4':'2027-01-06T23:00:00Z'}
def main():
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    s=requests.Session(); retry=Retry(total=3,connect=3,read=3,backoff_factor=1,status_forcelist=(500,502,503,504),allowed_methods=frozenset(['GET'])); s.mount('https://',HTTPAdapter(max_retries=retry))
    t=m.ensure_fresh(s,m.load_token()); cid=m.verify_channel(s,t); print('Channel',cid,flush=True)
    led=json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    for e in V8:
        f=e['file']
        if led.get(f,{}).get('video_id'): print('skip',f,led[f]['video_id']); continue
        pub=SCHED[f]; entry={**e,'video_path':str(ROOT/'output/v8'/f),'thumbnail_path':str(ROOT/'thumbnails/v8'/Path(f).with_suffix('.png')),'publish_at_utc':pub,'requested_privacy':'private'}
        led[f]=entry; LEDGER.parent.mkdir(parents=True,exist_ok=True); m.atomic_write(LEDGER,json.dumps(led,ensure_ascii=False,indent=2)+'\n')
        print(f"Uploading {f} -> {pub}",flush=True)
        try:
            t=m.ensure_fresh(s,t); vid=m.insert_video(s,t,entry); led[f]['video_id']=vid; m.atomic_write(LEDGER,json.dumps(led,ensure_ascii=False,indent=2)+'\n'); print(' id https://youtu.be/'+vid,flush=True)
            ok,st=m.wait_processing(s,t,vid); led[f]['processing_status']=st; print(' processing',st,ok,flush=True)
            if ok and Path(entry['thumbnail_path']).exists(): led[f]['thumbnail_status']=m.set_thumb(s,t,vid,entry['thumbnail_path']); print(' thumb',led[f]['thumbnail_status'],flush=True)
            v=m.get_video(s,t,vid); led[f]['api_privacy']=v.get('status',{}).get('privacyStatus'); led[f]['api_publishAt']=v.get('status',{}).get('publishAt')
        except Exception as exc:
            led[f]['error']=str(exc)[:500]; print(' FAILED',exc,flush=True)
        m.atomic_write(LEDGER,json.dumps(led,ensure_ascii=False,indent=2)+'\n')
    print('DONE')
if __name__=='__main__': main()
