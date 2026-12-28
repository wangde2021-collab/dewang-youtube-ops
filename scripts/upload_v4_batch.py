#!/usr/bin/env python3
"""V4 uploads: baggage + sushi EN/JA, scheduled private. Ledger append-safe."""
import json, sys, time
from datetime import datetime, timezone
from pathlib import Path
import importlib.util
ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('up3', ROOT/'scripts/upload_v3_batch.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
LEDGER=ROOT/'output/v4/UPLOAD_RESULTS_V4.json'
m.LEDGER=LEDGER
V4=[
 dict(file='11_baggage.ja.mp4', lang='ja', title="日本の空港で荷物が消えない？！✈️", desc="日本の空港では荷物がほとんど無くなりません。数分で届いてきれいに並んでいます。毎日新しい発見を投稿します。フォローしてね。#Shorts", tags=['日本の空港','荷物','shorts']),
 dict(file='11_baggage.en.mp4', lang='en', title="Japan's airports NEVER lose your bag?! ✈️", desc="Bags arrive in minutes. Wrapped, stacked, perfect — even after thousands of flights. Only in Japan. Follow for more. #Shorts", tags=['japan airport','baggage','japan facts','shorts']),
 dict(file='12_sushi.ja.mp4', lang='ja', title="寿司がベルトで流れてくる？！🍣", desc="日本では寿司がベルトに乗って流れてきます。好きな皿を選んで食べる。会計は皿の数です。フォローしてね。#Shorts", tags=['回転寿司','寿司','shorts']),
 dict(file='12_sushi.en.mp4', lang='en', title="Sushi on a conveyor belt?! Japan 🍣", desc="Pick a plate. Eat it. Your bill counts the plates. Simple genius. Only in Japan. Follow for more. #Shorts", tags=['conveyor sushi','japan food','japan facts','shorts']),
]
SCHED={'11_baggage.ja.mp4':'2027-01-02T10:00:00Z','11_baggage.en.mp4':'2027-01-02T23:00:00Z','12_sushi.ja.mp4':'2027-01-03T10:00:00Z','12_sushi.en.mp4':'2027-01-03T23:00:00Z'}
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
        pub=SCHED[f]; entry={**e,'video_path':str(ROOT/'output/v4'/f),'thumbnail_path':str(ROOT/'thumbnails/v4'/Path(f).with_suffix('.png')),'publish_at_utc':pub,'requested_privacy':'private'}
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
