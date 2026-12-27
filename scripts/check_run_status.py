#!/usr/bin/env python3
"""静默轮次状态核查：查定时公开是否到期、已公开视频播放、频道订阅。
只读 YouTube API，不上传、不改隐私。输出 RUN_LOG 条目追加到 logs/run_log.jsonl（gitignored 的 output 下）。
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'scripts'))
try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
except ImportError:
    print('missing google api client; pip install google-api-python-client google-auth')
    raise SystemExit(2)
creds = Credentials.from_authorized_user_file(str(ROOT/'token.json'), scopes=['https://www.googleapis.com/auth/youtube.readonly','https://www.googleapis.com/auth/youtube.upload'])
yt = build('youtube','v3',credentials=creds)
data = json.load(open(ROOT/'output/v2/UPLOAD_RESULTS_V2.json'))
ids = [v['video_id'] for v in data.values()]
r = yt.videos().list(part='status,snippet,statistics', id=','.join(ids)).execute()
rows=[]
for it in r.get('items',[]):
    rows.append({'id':it['id'],'privacy':it['status']['privacyStatus'],'publishAt':it['status'].get('publishAt'),'title':it['snippet']['title'],'views':it.get('statistics',{}).get('viewCount'),'publishedAt':it['snippet'].get('publishedAt')})
ch = yt.channels().list(part='statistics', mine=True).execute()
subs = ch['items'][0]['statistics'].get('subscriberCount') if ch.get('items') else None
print(json.dumps({'subs':subs,'videos':rows},ensure_ascii=False,indent=2))
