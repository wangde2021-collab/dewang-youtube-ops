#!/usr/bin/env python3
"""V3 acceleration uploads + accelerate existing V2 schedule.
- For V2 scheduled videos (private+publishAt): pull publishAt forward
  (vending.en & cat.ja already public; the rest move to next 2 evenings).
- Upload V3 batch as private+scheduled, or immediate public if publish_at is past.
Ledger: output/v3/UPLOAD_RESULTS_V3.json (append-safe, never recreates a video).
"""
import json, os, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
ROOT = Path(__file__).resolve().parent.parent
TOKEN_FILE = ROOT/'token.json'
LEDGER = ROOT/'output/v3/UPLOAD_RESULTS_V3.json'
CATEGORY_ID = '27'
def atomic_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name+'.tmp')
    fd = os.open(str(tmp), os.O_WRONLY|os.O_CREAT|os.O_TRUNC, 0o600)
    with os.fdopen(fd,'w',encoding='utf-8') as fh: fh.write(text)
    os.replace(tmp,path); os.chmod(path,0o600)
def load_token(): return json.loads(TOKEN_FILE.read_text())
def save_token(t): atomic_write(TOKEN_FILE, json.dumps(t,ensure_ascii=False,indent=2)+'\n')
def parse_expiry(v): return datetime.fromisoformat(v.replace('Z','+00:00'))
def ensure_fresh(s,t):
    if parse_expiry(t['expiry']) <= datetime.now(timezone.utc)+timedelta(minutes=5):
        r=s.post('https://oauth2.googleapis.com/token',timeout=30,data={'client_id':t['client_id'],'client_secret':t['client_secret'],'refresh_token':t['refresh_token'],'grant_type':'refresh_token'})
        r.raise_for_status(); d=r.json()
        t['token']=d['access_token']
        if d.get('refresh_token'): t['refresh_token']=d['refresh_token']
        if d.get('scope'): t['scopes']=d['scope'].split()
        t['expiry']=(datetime.now(timezone.utc)+timedelta(seconds=int(d.get('expires_in',3600)))).isoformat()
        save_token(t)
    return t
def H(t): return {'Authorization': f"Bearer {t['token']}"}
def api_err(r):
    try:
        e=r.json().get('error',{}); parts=[]
        for it in e.get('errors',[])[:3]:
            if it.get('reason'): parts.append(it['reason'])
            if it.get('message'): parts.append(it['message'])
        return ' | '.join(parts) or e.get('message') or f'HTTP {r.status_code}'
    except Exception: return f'HTTP {r.status_code}'
def verify_channel(s,t):
    r=s.get('https://www.googleapis.com/youtube/v3/channels',params={'part':'snippet','mine':'true','maxResults':50},headers=H(t),timeout=30); r.raise_for_status()
    m=[i for i in r.json().get('items',[]) if i.get('snippet',{}).get('title')=='de wang' and i.get('snippet',{}).get('customUrl')=='@dewang-w4t']
    assert len(m)==1, f'channel match {len(m)}'
    return m[0]['id']
def get_video(s,t,vid):
    r=s.get('https://www.googleapis.com/youtube/v3/videos',params={'part':'snippet,status,processingDetails','id':vid},headers=H(t),timeout=30); r.raise_for_status()
    items=r.json().get('items',[]); return items[0] if items else {}
def insert_video(s,t,entry):
    body={'snippet':{'title':entry['title'],'description':entry['desc'],'tags':entry['tags'],'categoryId':CATEGORY_ID},
          'status':{'privacyStatus':'private','publishAt':entry['publish_at_utc']}}
    path=Path(entry['video_path']); size=path.stat().st_size
    headers={**H(t),'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Length':str(size),'X-Upload-Content-Type':'video/mp4'}
    r=s.post('https://youtube.googleapis.com/upload/youtube/v3/videos',params={'uploadType':'resumable','part':'snippet,status'},headers=headers,json=body,timeout=30)
    if r.status_code not in (200,201): raise RuntimeError(f'start upload: {api_err(r)}')
    loc=r.headers.get('Location'); assert loc
    with path.open('rb') as fh:
        up=s.put(loc,data=fh,headers={'Content-Type':'video/mp4','Content-Length':str(size)},timeout=300)
    if up.status_code not in (200,201): raise RuntimeError(f'upload: {api_err(up)}')
    vid=up.json().get('id'); assert vid
    return vid
def wait_processing(s,t,vid,timeout_seconds=300):
    deadline=time.time()+timeout_seconds; last=''
    while time.time()<deadline:
        v=get_video(s,t,vid); ps=v.get('processingDetails',{}).get('processingStatus',''); us=v.get('status',{}).get('uploadStatus','')
        last=ps or us
        if ps=='succeeded' or us=='processed': return True,last
        if ps in ('failed','rejected') or us in ('failed','rejected'): return False,last
        time.sleep(5)
    return False,last or 'timeout'
def set_thumb(s,t,vid,path):
    r=s.post('https://youtube.googleapis.com/upload/youtube/v3/thumbnails/set',params={'uploadType':'media','videoId':vid},headers={**H(t),'Content-Type':'image/png'},data=Path(path).read_bytes(),timeout=60)
    return ('set' if r.status_code==200 else f'failed: {api_err(r)}')
def load_ledger():
    return json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
def save_ledger(led): atomic_write(LEDGER, json.dumps(led,ensure_ascii=False,indent=2)+'\n')

V2_ACCEL = [
  # video_id, new publishAt UTC
  ('6dw7O-6tlnQ','2026-12-28T23:00:00Z'),  # cat.en -> tonight US evening (19:00 ET = 00:00Z next day? use 23:00Z=18:00ET)
  ('K0IyNydTCAk','2026-12-29T10:00:00Z'),  # snow.ja keep morning JP
  ('w4Md32Hxhx8','2026-12-29T23:00:00Z'),  # snow.en
  ('pBE8WxKAXY0','2026-12-30T10:00:00Z'),  # karaoke.ja
  ('2pdv9n3sQCM','2026-12-30T23:00:00Z'),  # karaoke.en
  ('SEOXIPioyWI','2026-12-31T10:00:00Z'),  # tower.ja
  ('SLvnvpY7er4','2026-12-31T23:00:00Z'),  # tower.en
]
V3 = [
 dict(file='06_shinkansen.ja.mp4', lang='ja', title='新幹線60年、死者ゼロの衝撃 🚅', desc='1964年から100億人以上を運び、衝突・脱線による死者はゼロ。時速320キロの新幹線の秘密とは？毎日新しい発見を投稿します。フォローしてね。#Shorts', tags=['新幹線','日本の事実','shorts']),
 dict(file='06_shinkansen.en.mp4', lang='en', title="Japan's bullet trains: 60 years, ZERO deaths?! 🚅", desc="10 BILLION passengers since 1964. Zero deaths from crashes. At 320 km/h. Only in Japan. Follow for a new fact every day. #Shorts", tags=['shinkansen','bullet train','japan facts','shorts']),
 dict(file='07_capsule.ja.mp4', lang='ja', title='カプセルホテルに泊まれる？ 🚀', desc='1979年、日本で世界初のカプセルホテルが誕生。ベッドとテレビがポッドの中に。今でも大人気です。フォローしてね。#Shorts', tags=['カプセルホテル','日本の事実','shorts']),
 dict(file='07_capsule.en.mp4', lang='en', title="Sleep in a POD?! Japan's capsule hotels 🚀", desc="1979: Japan put a bed, TV and alarm clock in a pod — and called it a hotel. Millions still sleep in them. Only in Japan. Follow for more. #Shorts", tags=['capsule hotel','japan facts','only in japan','shorts']),
 dict(file='08_noodles.ja.mp4', lang='ja', title='インスタントラーメンは日本発明？！ 🍜', desc='1958年、安藤百福氏が世界初のインスタントラーメンを発明。戦後の行列から生まれた発想とは？フォローしてね。#Shorts', tags=['インスタントラーメン','日本の発明','shorts']),
 dict(file='08_noodles.en.mp4', lang='en', title='Instant noodles were invented in JAPAN?! 🍜', desc='1958: Momofuku Ando invented instant noodles in Japan after watching ramen queues. Ramen in 3 minutes changed the world. Follow for more. #Shorts', tags=['instant noodles','ramen','japan facts','shorts']),
 dict(file='09_toilet.ja.mp4', lang='ja', title='日本のトイレは温かい？！ 🚽', desc='温かい便座と洗浄機能は1980年から。今では約80%の家庭に。一度使うと戻れない？フォローしてね。#Shorts', tags=['日本のトイレ','ウォシュレット','shorts']),
 dict(file='09_toilet.en.mp4', lang='en', title="Japan's toilets have HEATED SEATS?! 🚽", desc="Heated seats and washlets since 1980 — now in ~80% of Japanese homes. Could you go back to normal? Only in Japan. Follow for more. #Shorts", tags=['japan toilet','washlet','japan facts','shorts']),
 dict(file='10_pokemon.ja.mp4', lang='ja', title='ポケモンは日本生まれ？3億本 🎮', desc='1996年、虫取り好きの少年から生まれたポケモン。累計3億本以上を販売し世界最大のゲームシリーズに。フォローしてね。#Shorts', tags=['ポケモン','ゲーム','shorts']),
 dict(file='10_pokemon.en.mp4', lang='en', title='Pokémon started in Japan?! 300M copies 🎮', desc="Born in Japan in 1996 from a kid who loved catching bugs. 300M+ copies sold — the biggest game franchise on Earth. Follow for more. #Shorts", tags=['pokemon','video games','japan facts','shorts']),
]
# schedule: JA 19:00 JST (=10:00Z), EN 19:00 ET (=00:00Z next day; use 23:00Z = 18:00 ET same evening for accel)
V3_SCHEDULE = {
 '06_shinkansen.ja.mp4':'2026-12-28T12:15:00Z',  # tonight 21:15 JST prime
 '06_shinkansen.en.mp4':'2026-12-28T23:00:00Z',
 '07_capsule.ja.mp4':'2026-12-29T10:00:00Z',
 '07_capsule.en.mp4':'2026-12-29T23:00:00Z',
 '08_noodles.ja.mp4':'2026-12-30T10:00:00Z',
 '08_noodles.en.mp4':'2026-12-30T23:00:00Z',
 '09_toilet.ja.mp4':'2026-12-31T10:00:00Z',
 '09_toilet.en.mp4':'2026-12-31T23:00:00Z',
 '10_pokemon.ja.mp4':'2027-01-01T10:00:00Z',
 '10_pokemon.en.mp4':'2027-01-01T23:00:00Z',
}
def main():
    mode = sys.argv[1] if len(sys.argv)>1 else 'all'
    s=requests.Session()
    retry=Retry(total=3,connect=3,read=3,backoff_factor=1,status_forcelist=(500,502,503,504),allowed_methods=frozenset(['GET']))
    s.mount('https://',HTTPAdapter(max_retries=retry))
    t=ensure_fresh(s,load_token()); cid=verify_channel(s,t)
    print(f'Channel verified {cid}',flush=True)
    if mode in ('accel','all'):
        for vid,new_at in V2_ACCEL:
            cur=get_video(s,t,vid)
            print(f"V2 {vid} privacy={cur.get('status',{}).get('privacyStatus')} publishAt={cur.get('status',{}).get('publishAt')} -> {new_at}",flush=True)
            if cur.get('status',{}).get('privacyStatus')=='public':
                print('  already public, skip',flush=True); continue
            body={'id':vid,'status':{'privacyStatus':'private','publishAt':new_at}}
            r=s.put('https://www.googleapis.com/youtube/v3/videos',params={'part':'status'},headers=H(t),json=body,timeout=30)
            print(f'  update HTTP {r.status_code} {api_err(r) if r.status_code>=400 else "ok"}',flush=True)
    if mode in ('upload','all'):
        led=load_ledger()
        for e in V3:
            f=e['file']
            if led.get(f,{}).get('video_id'):
                print(f"skip existing {f} {led[f]['video_id']}",flush=True); continue
            pub=V3_SCHEDULE[f]
            now=datetime.now(timezone.utc)
            pub_dt=datetime.fromisoformat(pub.replace('Z','+00:00'))
            immediate = pub_dt <= now
            entry={**e,'video_path':str(ROOT/'output/v3'/f),'thumbnail_path':str(ROOT/'thumbnails/v3'/Path(f).with_suffix('.png')),'publish_at_utc':pub,'requested_privacy':'private'}
            led[f]=entry; save_ledger(led)
            print(f"Uploading {f} -> {pub} immediate={immediate}",flush=True)
            try:
                t=ensure_fresh(s,t)
                vid=insert_video(s,t,entry)
                led[f]['video_id']=vid; save_ledger(led)
                print(f"  id https://youtu.be/{vid}",flush=True)
                ok,st=wait_processing(s,t,vid)
                led[f]['processing_status']=st; print(f'  processing {st} ok={ok}',flush=True)
                if ok and Path(entry['thumbnail_path']).exists():
                    led[f]['thumbnail_status']=set_thumb(s,t,vid,entry['thumbnail_path'])
                    print(f"  thumb {led[f]['thumbnail_status']}",flush=True)
                if immediate and ok:
                    r=s.put('https://www.googleapis.com/youtube/v3/videos',params={'part':'status'},headers=H(t),json={'id':vid,'status':{'privacyStatus':'public'}},timeout=30)
                    led[f]['made_public_http']=r.status_code
                    print(f"  made public HTTP {r.status_code} {api_err(r) if r.status_code>=400 else ''}",flush=True)
                v=get_video(s,t,vid)
                led[f]['api_privacy']=v.get('status',{}).get('privacyStatus')
                led[f]['api_publishAt']=v.get('status',{}).get('publishAt')
                save_ledger(led)
            except Exception as exc:
                led[f]['error']=str(exc)[:500]; save_ledger(led)
                print(f"  FAILED {exc}",flush=True)
    print('DONE',flush=True)
if __name__=='__main__':
    main()
