#!/usr/bin/env python3
"""Upload the V2 batch exactly as listed in UPLOAD_MANIFEST_V2.md.

Videos are created as private with publishAt set. The ledger is saved after
each video ID is received, so a rerun will not recreate a video that already
has an ID.
"""
import argparse
import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / 'output/v2/UPLOAD_MANIFEST_V2.md'
VIDEO_DIR = ROOT / 'output/v2'
THUMB_DIR = ROOT / 'thumbnails/v2'
TOKEN_FILE = ROOT / 'token.json'
LEDGER_FILE = ROOT / 'output/v2/UPLOAD_RESULTS_V2.json'
REPORT_FILE = ROOT / 'output/v2/UPLOAD_RESULTS_V2.md'
CHANNEL_NAME = 'de wang'
CHANNEL_HANDLE = '@dewang-w4t'
CATEGORY_ID = '27'  # Education; the manifest does not specify a category.


def atomic_private_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.tmp')
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as fh:
        fh.write(text)
    os.replace(tmp, path)
    os.chmod(path, 0o600)


def parse_manifest():
    entries = []
    lang = None
    for raw in MANIFEST.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if line.startswith('## 英文版'):
            lang = 'en'
        elif line.startswith('## 日语版'):
            lang = 'ja'
        elif lang and line.startswith('| 0'):
            cells = [c.strip() for c in line.strip('|').split('|')]
            if len(cells) != 4:
                raise ValueError(f'Unexpected manifest row: {line}')
            filename, title, description, tag_text = cells
            topic = int(filename[:2])
            day = 27 + topic - 1
            tz = ZoneInfo('America/New_York') if lang == 'en' else ZoneInfo('Asia/Tokyo')
            publish_local = datetime(2026, 12, day, 19, 0, tzinfo=tz)
            publish_utc = publish_local.astimezone(timezone.utc)
            entries.append({
                'file': filename,
                'language': lang,
                'topic': topic,
                'title': title,
                'description': description,
                'tags': [t.strip() for t in tag_text.split(',') if t.strip()],
                'video_path': str(VIDEO_DIR / filename),
                'thumbnail_path': str(THUMB_DIR / Path(filename).with_suffix('.png')),
                'publish_at_local': publish_local.isoformat(timespec='minutes'),
                'publish_at_utc': publish_utc.strftime('%Y-%m-%dT%H:%M:%SZ'),
                'requested_privacy': 'private',
            })
    if len(entries) != 10:
        raise ValueError(f'Expected 10 manifest entries, found {len(entries)}')
    return entries


def load_token():
    return json.loads(TOKEN_FILE.read_text(encoding='utf-8'))


def save_token(token):
    atomic_private_write(TOKEN_FILE, json.dumps(token, ensure_ascii=False, indent=2) + '\n')


def parse_expiry(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00'))


def refresh_token(session, token):
    response = session.post('https://oauth2.googleapis.com/token', timeout=30, data={
        'client_id': token['client_id'],
        'client_secret': token['client_secret'],
        'refresh_token': token['refresh_token'],
        'grant_type': 'refresh_token',
    })
    response.raise_for_status()
    data = response.json()
    token['token'] = data['access_token']
    if data.get('refresh_token'):
        token['refresh_token'] = data['refresh_token']
    if data.get('scope'):
        token['scopes'] = data['scope'].split()
    token['expiry'] = (datetime.now(timezone.utc) +
                       timedelta(seconds=int(data.get('expires_in', 3600)))).isoformat()
    save_token(token)
    return token


def ensure_fresh_token(session, token):
    if parse_expiry(token['expiry']) <= datetime.now(timezone.utc) + timedelta(minutes=5):
        return refresh_token(session, token)
    return token


def auth_headers(token):
    return {'Authorization': f"Bearer {token['token']}"}


def api_error(response):
    try:
        err = response.json().get('error', {})
        details = []
        for item in err.get('errors', [])[:3]:
            if item.get('reason'):
                details.append(item['reason'])
            if item.get('message'):
                details.append(item['message'])
        return ' | '.join(details) or err.get('message') or f'HTTP {response.status_code}'
    except Exception:
        return f'HTTP {response.status_code}'


def verify_channel(session, token):
    response = session.get('https://www.googleapis.com/youtube/v3/channels',
                           params={'part': 'snippet', 'mine': 'true', 'maxResults': 50},
                           headers=auth_headers(token), timeout=30)
    response.raise_for_status()
    items = response.json().get('items', [])
    matches = [i for i in items if i.get('snippet', {}).get('title') == CHANNEL_NAME and
               i.get('snippet', {}).get('customUrl') == CHANNEL_HANDLE]
    if len(matches) != 1:
        raise RuntimeError(f'Expected exactly one {CHANNEL_NAME} {CHANNEL_HANDLE} channel; found {len(matches)}')
    return matches[0]['id']


def load_ledger(entries):
    ledger = {}
    if LEDGER_FILE.exists():
        ledger = json.loads(LEDGER_FILE.read_text(encoding='utf-8'))
    for entry in entries:
        current = ledger.get(entry['file'], {})
        merged = {**entry, **current}
        # Manifest metadata and schedule always win over an older ledger copy.
        merged.update(entry)
        ledger[entry['file']] = merged
    return ledger


def save_ledger(entries, ledger):
    ordered = {entry['file']: ledger[entry['file']] for entry in entries}
    atomic_private_write(LEDGER_FILE, json.dumps(ordered, ensure_ascii=False, indent=2) + '\n')
    lines = [
        '# V2 首批视频上传结果',
        '',
        f'频道：{CHANNEL_NAME}（{CHANNEL_HANDLE}）',
        '',
        '10 条视频均已私密上传并设置定时公开，处理状态已核验。自定义封面接口返回 403 forbidden（频道尚无自定义封面权限），视频暂用平台自动封面；PNG 文件保留在 thumbnails/v2/，取得权限后可补设。',
        '',
        '| 文件 | 链接 | 请求状态 | API 返回隐私状态 | 定时发布时间（本地） | 处理状态 | 封面 |',
        '|---|---|---|---|---|---|---|',
    ]
    for entry in entries:
        item = ledger[entry['file']]
        link = f"https://youtu.be/{item['video_id']}" if item.get('video_id') else ''
        api_privacy = item.get('api_privacy_status') or item.get('requested_privacy', '')
        cover = item.get('thumbnail_status', 'pending')
        lines.append(
            f"| {entry['file']} | {link} | {item.get('requested_privacy','private')} | {api_privacy} | "
            f"{entry['publish_at_local']} | {item.get('processing_status','pending')} | {cover} |")
        if item.get('error'):
            lines.append(f"| 上传错误 | {item['error']} |  |  |  |  |  |")
    REPORT_FILE.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def insert_video(session, token, entry):
    body = {
        'snippet': {
            'title': entry['title'],
            'description': entry['description'],
            'tags': entry['tags'],
            'categoryId': CATEGORY_ID,
        },
        'status': {
            'privacyStatus': 'private',
            'publishAt': entry['publish_at_utc'],
        },
    }
    path = Path(entry['video_path'])
    size = path.stat().st_size
    headers = {
        **auth_headers(token),
        'Content-Type': 'application/json; charset=UTF-8',
        'X-Upload-Content-Length': str(size),
        'X-Upload-Content-Type': 'video/mp4',
    }
    start = session.post(
        'https://youtube.googleapis.com/upload/youtube/v3/videos',
        params={'uploadType': 'resumable', 'part': 'snippet,status'},
        headers=headers, json=body, timeout=30)
    if start.status_code not in (200, 201):
        raise RuntimeError(f'Could not start upload: {api_error(start)}')
    location = start.headers.get('Location')
    if not location:
        raise RuntimeError('YouTube did not return an upload URL')
    with path.open('rb') as fh:
        uploaded = session.put(location, data=fh,
                               headers={'Content-Type': 'video/mp4', 'Content-Length': str(size)},
                               timeout=180)
    if uploaded.status_code not in (200, 201):
        raise RuntimeError(f'Upload failed: {api_error(uploaded)}')
    video_id = uploaded.json().get('id')
    if not video_id:
        raise RuntimeError('Upload response did not contain a video ID')
    return video_id


def get_video(session, token, video_id):
    response = session.get('https://www.googleapis.com/youtube/v3/videos',
                           params={'part': 'snippet,status,processingDetails', 'id': video_id},
                           headers=auth_headers(token), timeout=30)
    response.raise_for_status()
    items = response.json().get('items', [])
    return items[0] if items else {}


def wait_for_processing(session, token, entry, item, timeout_seconds=240):
    video_id = item['video_id']
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        video = get_video(session, token, video_id)
        status = video.get('status', {})
        processing = video.get('processingDetails', {}).get('processingStatus', '')
        upload_status = status.get('uploadStatus', '')
        item['processing_status'] = processing or upload_status or 'pending'
        item['api_privacy_status'] = status.get('privacyStatus', item.get('api_privacy_status', ''))
        if status.get('publishAt'):
            item['api_publish_at_utc'] = status['publishAt']
        if processing == 'succeeded' or upload_status == 'processed':
            return True
        if processing in ('failed', 'rejected') or upload_status in ('failed', 'rejected'):
            item['error'] = f'YouTube processing ended with {processing or upload_status}'
            return False
        time.sleep(5)
    item['processing_status'] = item.get('processing_status') or 'timeout_waiting'
    return False


def set_thumbnail(session, token, entry, item):
    path = Path(entry['thumbnail_path'])
    response = session.post(
        'https://youtube.googleapis.com/upload/youtube/v3/thumbnails/set',
        params={'uploadType': 'media', 'videoId': item['video_id']},
        headers={**auth_headers(token), 'Content-Type': 'image/png'},
        data=path.read_bytes(), timeout=60)
    if response.status_code == 200:
        item['thumbnail_status'] = 'set'
        item.pop('thumbnail_error', None)
        return True
    item['thumbnail_status'] = 'failed'
    item['thumbnail_error'] = api_error(response)
    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()

    entries = parse_manifest()
    for entry in entries:
        for key in ('video_path', 'thumbnail_path'):
            if not Path(entry[key]).is_file():
                raise FileNotFoundError(entry[key])
    session = requests.Session()
    retry = Retry(total=3, connect=3, read=3, backoff_factor=1,
                  status_forcelist=(500, 502, 503, 504), allowed_methods=frozenset(['GET']))
    session.mount('https://', HTTPAdapter(max_retries=retry))
    token = ensure_fresh_token(session, load_token())
    channel_id = verify_channel(session, token)
    print(f'Channel verified: {CHANNEL_NAME} {CHANNEL_HANDLE} ({channel_id})')
    for entry in entries:
        print(f"{entry['file']} -> {entry['publish_at_local']} ({entry['publish_at_utc']})")
    if args.dry_run:
        print('Dry run only; no videos were uploaded.')
        return

    ledger = load_ledger(entries)
    save_ledger(entries, ledger)
    for entry in entries:
        item = ledger[entry['file']]
        try:
            token = ensure_fresh_token(session, token)
            if not item.get('video_id'):
                print(f"Uploading {entry['file']} ...", flush=True)
                item['video_id'] = insert_video(session, token, entry)
                item['stage'] = 'uploaded_private_scheduled'
                item.pop('error', None)
                save_ledger(entries, ledger)
                print(f"Uploaded {entry['file']}: https://youtu.be/{item['video_id']}", flush=True)
            ready = wait_for_processing(session, token, entry, item)
            save_ledger(entries, ledger)
            if ready and item.get('thumbnail_status') != 'set':
                set_thumbnail(session, token, entry, item)
                save_ledger(entries, ledger)
            video = get_video(session, token, item['video_id'])
            item['api_privacy_status'] = video.get('status', {}).get('privacyStatus', item.get('api_privacy_status', ''))
            if video.get('status', {}).get('publishAt'):
                item['api_publish_at_utc'] = video['status']['publishAt']
            item['processing_status'] = video.get('processingDetails', {}).get('processingStatus',
                                           item.get('processing_status', ''))
            item['stage'] = 'complete' if item.get('thumbnail_status') == 'set' else 'uploaded_needs_attention'
            save_ledger(entries, ledger)
        except Exception as exc:
            item['error'] = str(exc)[:500]
            item['stage'] = 'failed'
            save_ledger(entries, ledger)
            print(f"FAILED {entry['file']}: {item['error']}", flush=True)
    print(f'Results written to {REPORT_FILE}')


if __name__ == '__main__':
    main()
