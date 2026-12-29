#!/usr/bin/env python3
"""V6 uploads: winner-topic sequels EN/JA, scheduled private after V5 queue (Jan 5-7). Ledger append-safe.
Reuses upload_v3_batch helpers (token.json readonly+upload scopes are sufficient for insert)."""
import json, sys, time
from datetime import datetime, timezone
from pathlib import Path
import importlib.util
ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('up3', ROOT/'scripts/upload_v3_batch.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
LEDGER=ROOT/'output/v6/UPLOAD_RESULTS_V6.json'
m.LEDGER=LEDGER
V6=[
 dict(file='14_capsule2.ja.mp4', lang='ja', title="カプセルホテル1ドル？！泊まってみたい？ 🚀", desc="テレビ、明かり、目覚まし時計まで全部入りの小さなポッドがホテルの部屋。フォローして続きも見てね。#Shorts", tags=['カプセルホテル','日本','shorts']),
 dict(file='14_capsule2.en.mp4', lang='en', title="Sleep in a $1 hotel pod?! 🚀", desc="TV, lights and alarm clock — all inside one tiny pod. Would you sleep here? Follow for part 2. #Shorts", tags=['capsule hotel','japan','shorts']),
 dict(file='15_vending2.ja.mp4', lang='ja', title="自販機でピザ？！🍕", desc="日本の自販機は熱いピザも売ってます。スープ、生卵、傘まで。フォローしてね。#Shorts", tags=['自動販売機','日本','shorts']),
 dict(file='15_vending2.en.mp4', lang='en', title="Hot pizza from a vending machine?! 🍕", desc="Japan's vending machines sell everything — hot pizza, soup, even umbrellas. Follow for more. #Shorts", tags=['vending machine','japan facts','shorts']),
 dict(file='16_shinkansen3.ja.mp4', lang='ja', title="時速320キロでぴったり止まる？！🚅", desc="新幹線は時計のように正確。逃しても数分で次の電車が来ます。フォローしてね。#Shorts", tags=['新幹線','日本','shorts']),
 dict(file='16_shinkansen3.en.mp4', lang='en', title="320 km/h... and NEVER late?! 🚅", desc="Japan's bullet train runs like clockwork. Miss one? The next arrives in minutes. Follow for more. #Shorts", tags=['shinkansen','japan facts','shorts']),
]
SCHED={'14_capsule2.ja.mp4':'2027-01-05T10:00:00Z','14_capsule2.en.mp4':'2027-01-05T23:00:00Z',
'15_vending2.ja.mp4':'2027-01-06T10:00:00Z','15_vending2.en.mp4':'2027-01-06T23:00:00Z',
'16_shinkansen3.ja.mp4':'2027-01-07T10:00:00Z','16_shinkansen3.en.mp4':'2027-01-07T23:00:00Z'}
def main():
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    s=requests.Session(); retry=Retry(total=3,connect=3,read=3,backoff_factor=1,status_forcelist=(500,502,503,504),allowed_methods=frozenset(['GET'])); s.mount('https://',HTTPAdapter(max_retries=retry))
    t=m.ensure_fresh(s,m.load_token()); cid=m.verify_channel(s,t); print('Channel',cid,flush=True)
    led=json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    for e in V6:
        f=e['file']
        if led.get(f,{}).get('video_id'): print('skip',f,led[f]['video_id']); continue
        pub=SCHED[f]; entry={**e,'video_path':str(ROOT/'output/v6'/f),'thumbnail_path':str(ROOT/'thumbnails/v6'/Path(f).with_suffix('.png')),'publish_at_utc':pub,'requested_privacy':'private'}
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
