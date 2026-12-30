#!/usr/bin/env python3
"""V7 uploads: series follow-up sequels EN/JA, scheduled private Jan 7-9.
Uses token_v6.json (full youtube scope). Ledger append-safe; never recreates a video.
"""
import json, sys, time
from datetime import datetime, timezone
from pathlib import Path
import importlib.util
ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('up3', ROOT/'scripts/upload_v3_batch.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
# point helpers at v6 token
m.TOKEN_FILE=ROOT/'token_v6.json'
LEDGER=ROOT/'output/v7/UPLOAD_RESULTS_V7.json'
m.LEDGER=LEDGER
V7=[
 dict(file='17_capsule3.ja.mp4', lang='ja', title="第3弾？！1ドルのカプセルの秘密 🚀", desc="駐車場より小さいポッドに、ベッド・テレビ・明かり・目覚ましが全部入り。明日は「泊まる？」を大公開。\n\n👉 シリーズ第3弾。前回は1000回再生！\n👉 毎日「日本だけ？！」な発見を投稿中。フォローして第4弾も見てね。\n#Shorts #カプセルホテル #日本", tags=['カプセルホテル','日本','shorts']),
 dict(file='17_capsule3.en.mp4', lang='en', title="Part 3?! The $1 pod secret 🚀", desc="Smaller than a parking space — bed, TV, lights and alarm clock inside. Tomorrow: would YOU sleep here?\n\n👉 Part 3 of the series. The first capsule video got 1,000 views!\n👉 A new 'Only in Japan?!' fact every day. Follow so you don't miss part 4.\n#Shorts #capsulehotel #japanfacts", tags=['capsule hotel','japan','shorts']),
 dict(file='18_shinkansen4.ja.mp4', lang='ja', title="時速320キロで秒単位？！パート2 🚅", desc="時速320キロでも秒単位でぴったり止まる新幹線。平均の遅延は1分未満。明日はその秘密を大公開。\n\n👉 毎日「日本だけ？！」な発見を投稿中。フォローしてパート2を見てね。\n#Shorts #新幹線 #日本", tags=['新幹線','日本','shorts']),
 dict(file='18_shinkansen4.en.mp4', lang='en', title="320 km/h on the SECOND?! Part 2 🚅", desc="320 km/h and it still stops on the exact second. Average delay under one minute. Tomorrow: the secret revealed.\n\n👉 A new 'Only in Japan?!' fact every day. Follow for part 2.\n#Shorts #shinkansen #japanfacts", tags=['shinkansen','japan facts','shorts']),
 dict(file='19_vending3.ja.mp4', lang='ja', title="ピザ自販機？！パート2 🍕", desc="熱いピザ、熱いスープ、生卵、傘まで売る日本の自販機。明日は一番びっくりなアイテムを大公開。\n\n👉 毎日「日本だけ？！」な発見を投稿中。フォローしてパート2を見てね。\n#Shorts #自動販売機 #日本", tags=['自動販売機','日本','shorts']),
 dict(file='19_vending3.en.mp4', lang='en', title="Hot pizza machine?! Part 2 🍕", desc="Hot pizza, hot soup, fresh eggs, even umbrellas. Tomorrow: the strangest vending item of all.\n\n👉 A new 'Only in Japan?!' fact every day. Follow for part 2.\n#Shorts #vendingmachine #japanfacts", tags=['vending machine','japan facts','shorts']),
]
SCHED={'17_capsule3.ja.mp4':'2027-01-07T10:00:00Z','17_capsule3.en.mp4':'2027-01-07T23:00:00Z',
'18_shinkansen4.ja.mp4':'2027-01-08T10:00:00Z','18_shinkansen4.en.mp4':'2027-01-08T23:00:00Z',
'19_vending3.ja.mp4':'2027-01-09T10:00:00Z','19_vending3.en.mp4':'2027-01-09T23:00:00Z'}
def main():
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    s=requests.Session(); retry=Retry(total=3,connect=3,read=3,backoff_factor=1,status_forcelist=(500,502,503,504),allowed_methods=frozenset(['GET'])); s.mount('https://',HTTPAdapter(max_retries=retry))
    t=m.ensure_fresh(s,m.load_token()); cid=m.verify_channel(s,t); print('Channel',cid,flush=True)
    led=json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    for e in V7:
        f=e['file']
        if led.get(f,{}).get('video_id'): print('skip',f,led[f]['video_id']); continue
        pub=SCHED[f]; entry={**e,'video_path':str(ROOT/'output/v7'/f),'thumbnail_path':str(ROOT/'thumbnails/v7'/Path(f).with_suffix('.png')),'publish_at_utc':pub,'requested_privacy':'private'}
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
