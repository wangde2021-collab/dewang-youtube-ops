#!/usr/bin/env python3
"""2026-12-30 sprint reschedule: pull strong-topic sequels (capsule/shinkansen/vending)
before the 2027-01-04 +10-subs deadline; push weak/unproven (karaoke.en/toilet/tower/
pokemon/baggage/sushi/shinkansen2) back. Also upgrades 16_shinkansen3 descriptions
to series-CTA style. Token: token_v6.json. Read-back verifies every change."""
import json, sys
from pathlib import Path
import requests
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'scripts'))
import importlib.util
spec = importlib.util.spec_from_file_location('up3', ROOT/'scripts/upload_v3_batch.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.TOKEN_FILE = ROOT/'token_v6.json'

# video_id -> new publishAt (UTC). JA 10:00Z = 19:00 JST prime; EN 23:00Z = 18:00 ET prime.
MOVES = [
 # strong sequels pulled before Jan 4 deadline
 ('Qqf0EvR_HwI','2026-12-31T10:00:00Z','17_capsule3.ja'),
 ('Lkvecob6vmo','2026-12-31T23:00:00Z','17_capsule3.en'),
 ('nFUdmzDALLE','2027-01-01T10:00:00Z','16_shinkansen3.ja'),
 ('WjWoUc1Bga8','2027-01-01T23:00:00Z','16_shinkansen3.en'),
 ('_NnHkIyi0QM','2027-01-02T10:00:00Z','18_shinkansen4.ja'),
 ('pGDtIjQuUl0','2027-01-02T23:00:00Z','18_shinkansen4.en'),
 ('bWHXIP4G6kQ','2027-01-03T10:00:00Z','15_vending2.ja'),
 ('H1AH0qhAMKE','2027-01-03T23:00:00Z','15_vending2.en'),
 ('9O5c1U4Iq0g','2027-01-04T10:00:00Z','19_vending3.ja'),
 ('Y4fKCra_RF0','2027-01-04T23:00:00Z','19_vending3.en'),
 # weak/unproven pushed back
 ('2pdv9n3sQCM','2027-01-14T23:00:00Z','04_karaoke.en'),
 ('l56T1SqitwU','2027-01-08T10:00:00Z','09_toilet.ja'),
 ('QoDvRs2Wz7c','2027-01-08T23:00:00Z','09_toilet.en'),
 ('SEOXIPioyWI','2027-01-09T10:00:00Z','05_tower.ja'),
 ('SLvnvpY7er4','2027-01-09T23:00:00Z','05_tower.en'),
 ('1vN1V1vcQ_4','2027-01-10T10:00:00Z','10_pokemon.ja'),
 ('Mps5zu0GlfU','2027-01-10T23:00:00Z','10_pokemon.en'),
 ('oGvcClY6xbI','2027-01-11T10:00:00Z','11_baggage.ja'),
 ('v4bYGY-aK0s','2027-01-11T23:00:00Z','11_baggage.en'),
 ('9PHiO_YhkZk','2027-01-12T10:00:00Z','12_sushi.ja'),
 ('Svt2-QPdzLQ','2027-01-12T23:00:00Z','12_sushi.en'),
 ('8SpShVvnKDg','2027-01-13T10:00:00Z','13_shinkansen2.ja'),
 ('geqAyVgEbnY','2027-01-13T23:00:00Z','13_shinkansen2.en'),
]
DESC_FIX = {
 'nFUdmzDALLE': "時速320キロでも秒単位でぴったり止まる新幹線。逃しても数分で次の電車が来ます。\n\n👉 毎日「日本だけ？！」な発見を投稿中。フォローして続きの秘密を見てね。\n#Shorts #新幹線 #日本",
 'WjWoUc1Bga8': "320 km/h and it still stops on the exact second. Miss one? The next arrives in minutes.\n\n👉 A new 'Only in Japan?!' fact every day. Follow for the secret behind it.\n#Shorts #shinkansen #japanfacts",
}
def main():
    s = requests.Session()
    t = m.ensure_fresh(s, m.load_token())
    print('channel', m.verify_channel(s, t), flush=True)
    # 1) description upgrades first (snippet update preserves title/tags/category)
    for vid, desc in DESC_FIX.items():
        cur = m.get_video(s, t, vid); sn = cur['snippet']
        body = {'id': vid, 'snippet': {'title': sn['title'], 'description': desc,
                'tags': sn.get('tags', []), 'categoryId': sn.get('categoryId', '27'),
                'defaultLanguage': sn.get('defaultLanguage', 'ja' if vid == 'nFUdmzDALLE' else 'en')}}
        r = s.put('https://www.googleapis.com/youtube/v3/videos', params={'part': 'snippet'}, headers=m.H(t), json=body, timeout=30)
        print(f'DESC {vid} HTTP {r.status_code} {m.api_err(r) if r.status_code >= 400 else "ok"}', flush=True)
    # show capsule2 descs for verification record
    for vid in ('2ah9-jyWDy4', 'O1aAGZngKIg'):
        cur = m.get_video(s, t, vid)
        print(f'CAPSULE2 {vid} desc={cur["snippet"].get("description","")[:120]!r}', flush=True)
    # 2) reschedule
    results = {}
    for vid, new_at, label in MOVES:
        cur = m.get_video(s, t, vid); st = cur.get('status', {})
        old = st.get('publishAt')
        if st.get('privacyStatus') == 'public':
            print(f'SKIP public {label} {vid}', flush=True); continue
        t = m.ensure_fresh(s, t)
        r = s.put('https://www.googleapis.com/youtube/v3/videos', params={'part': 'status'}, headers=m.H(t),
                  json={'id': vid, 'status': {'privacyStatus': 'private', 'publishAt': new_at}}, timeout=30)
        ok = r.status_code == 200
        back = m.get_video(s, t, vid).get('status', {})
        verified = ok and back.get('publishAt') == new_at and back.get('privacyStatus') == 'private'
        results[label] = {'video_id': vid, 'old_publishAt': old, 'new_publishAt': new_at,
                          'http': r.status_code, 'verified': verified,
                          'readback_publishAt': back.get('publishAt'), 'readback_privacy': back.get('privacyStatus')}
        print(f'MOVE {label} {vid} {old} -> {new_at} HTTP {r.status_code} verified={verified}', flush=True)
    out = ROOT/'output/logs/reschedule_20261230.json'
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('WROTE', out, 'all_verified=', all(v['verified'] for v in results.values()), flush=True)
if __name__ == '__main__':
    main()
