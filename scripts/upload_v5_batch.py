#!/usr/bin/env python3
"""V5 uploads: shinkansen punctuality sequel EN/JA, scheduled private. Ledger append-safe."""
import json, sys, time
from datetime import datetime, timezone
from pathlib import Path
import importlib.util
ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('up3', ROOT/'scripts/upload_v3_batch.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
LEDGER=ROOT/'output/v5/UPLOAD_RESULTS_V5.json'
m.LEDGER=LEDGER
V4=[
 dict(file='13_shinkansen2.ja.mp4', lang='ja', title="新幹線は遅れない？！🚅", desc="新幹線はほとんど遅れません。平均の遅延は1分未満。何百万人の利用者でも時間通りです。フォローしてね。#Shorts", tags=['新幹線','遅延','shorts']),
 dict(file='13_shinkansen2.en.mp4', lang='en', title="Japan's trains are NEVER late?! 🚅", desc="Average delay under one minute. Millions of passengers. Still on time. Only in Japan. Follow for more. #Shorts", tags=['shinkansen','punctual','japan facts','shorts']),
]
SCHED={'13_shinkansen2.ja.mp4':'2027-01-04T10:00:00Z','13_shinkansen2.en.mp4':'2027-01-04T23:00:00Z'}
def main():
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    s=requests.Session(); retry=Retry(total=3,connect=3,read=3,backoff_factor=1,status_forcelist=(500,502,503,504),allowed_methods=frozenset(['GET'])); s.mount('https://',HTTPAdapter(max_retries=retry))
    t=m.ensure_fresh(s,m.load_token()); cid=m.verify_channel(s,t); print('Channel',cid,flush=True)
    led=json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    for e in V4:
        f=e['file']
        if led.get(f,{}).get('video_id'): print('skip',f,led[f]['video_id']); continue
        pub=SCHED[f]; entry={**e,'video_path':str(ROOT/'output/v5'/f),'thumbnail_path':str(ROOT/'thumbnails/v5'/Path(f).with_suffix('.png')),'publish_at_utc':pub,'requested_privacy':'private'}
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
