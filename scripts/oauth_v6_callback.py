#!/usr/bin/env python3
"""V6 re-authorization: expanded scopes, writes token_v6.json ONLY (token.json untouched until verified).
Scopes: youtube (full manage: update/thumbnail) + yt-analytics.readonly + youtube.upload + youtube.readonly.
Redirect URI is the already-registered web callback (client_secret_web.json). Never uploads.
"""
import base64
import hashlib
import hmac
import json
import os
import secrets
import threading
import time
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit

import requests

ROOT = Path(__file__).resolve().parent.parent
CLIENT = ROOT / 'client_secret_web.json'
TOKEN_OUT = ROOT / 'token_v6.json'
URL_FILE = ROOT / 'output/v6/OAUTH_URL_V6.txt'
STATUS_FILE = ROOT / 'oauth_state_status_v6.json'
REDIRECT = 'https://9391-iz8vy1y4s48ptqgvyith2-f2e062ba.sg4.manus.computer/oauth/callback'
SCOPES = ['https://www.googleapis.com/auth/youtube',
          'https://www.googleapis.com/auth/yt-analytics.readonly',
          'https://www.googleapis.com/auth/youtube.upload',
          'https://www.googleapis.com/auth/youtube.readonly']
TTL = 3600


def private_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.tmp')
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write(data)
    os.replace(tmp, path)
    os.chmod(path, 0o600)


client = json.loads(CLIENT.read_text(encoding='utf-8'))['web']
assert REDIRECT in client['redirect_uris'], 'redirect URI not registered in client file'
state = secrets.token_urlsafe(32)
verifier = secrets.token_urlsafe(64)
challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode('ascii')).digest()).decode('ascii').rstrip('=')
expires = time.time() + TTL
params = {'client_id': client['client_id'], 'redirect_uri': REDIRECT,
          'response_type': 'code', 'scope': ' '.join(SCOPES),
          'access_type': 'offline', 'prompt': 'consent',
          'login_hint': 'wangde2021@gmail.com', 'state': state,
          'code_challenge': challenge, 'code_challenge_method': 'S256'}
auth_url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urlencode(params)
lock = threading.Lock()
finished = False


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass  # The callback query contains a code and must never be logged.

    def send_page(self, code, body):
        encoded = ('<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
                   '<meta name="viewport" content="width=device-width,initial-scale=1">'
                   '<title>YouTube Ops 授权 V6</title><body><p>' + body +
                   '</p></body></html>').encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(encoded)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        global finished
        parsed = urlsplit(self.path)
        if parsed.path == '/health':
            self.send_page(200, '授权服务已就绪。')
            return
        if parsed.path != '/oauth/callback':
            self.send_page(404, '页面不存在。')
            return
        values = parse_qs(parsed.query, keep_blank_values=True)
        supplied = values.get('state', [])
        if time.time() > expires or len(supplied) != 1 or not hmac.compare_digest(supplied[0], state):
            self.send_page(400, '授权请求已过期或无效，请重新生成链接。')
            return
        with lock:
            if finished:
                self.send_page(409, '此授权请求已处理。')
                return
            if 'error' in values:
                private_write(STATUS_FILE, json.dumps({'status': 'denied'}, ensure_ascii=False))
                self.send_page(400, '未完成授权，请返回 Cue。')
                return
            codes = values.get('code', [])
            if len(codes) != 1 or not codes[0]:
                self.send_page(400, '授权回复无效，请返回 Cue。')
                return
            try:
                response = requests.post('https://oauth2.googleapis.com/token', timeout=25,
                    data={'code': codes[0], 'client_id': client['client_id'],
                          'client_secret': client['client_secret'], 'redirect_uri': REDIRECT,
                          'grant_type': 'authorization_code', 'code_verifier': verifier})
                response.raise_for_status()
                data = response.json()
                granted = data.get('scope', '').split()
                if not data.get('access_token') or not data.get('refresh_token') or not set(SCOPES).issubset(granted):
                    private_write(STATUS_FILE, json.dumps({'status': 'incomplete_scope_or_refresh', 'granted': granted}))
                    self.send_page(400, '授权未包含所需权限，请返回 Cue。')
                    return
                expiry = (datetime.now(timezone.utc) + timedelta(seconds=int(data.get('expires_in', 0)))).isoformat()
                token = {'token': data['access_token'], 'refresh_token': data['refresh_token'],
                         'token_uri': 'https://oauth2.googleapis.com/token',
                         'client_id': client['client_id'], 'client_secret': client['client_secret'],
                         'scopes': granted, 'expiry': expiry}
                private_write(TOKEN_OUT, json.dumps(token, ensure_ascii=False))
                private_write(STATUS_FILE, json.dumps({'status': 'authorized_v6', 'granted_scopes': granted}))
                finished = True
                self.send_page(200, '扩权授权完成。请返回 Cue。')
                threading.Thread(target=self.server.shutdown, daemon=True).start()
            except Exception:
                private_write(STATUS_FILE, json.dumps({'status': 'exchange_failed'}))
                self.send_page(500, '授权处理失败，请返回 Cue。')


if __name__ == '__main__':
    server = ThreadingHTTPServer(('0.0.0.0', 9391), Handler)
    private_write(URL_FILE, auth_url + '\n')
    private_write(STATUS_FILE, json.dumps({'status': 'waiting', 'expires_at_utc': datetime.fromtimestamp(expires, timezone.utc).isoformat()}))
    print('OAuth V6 callback ready on port 9391; expires in one hour.', flush=True)
    server.timeout = 5
    while not finished and time.time() < expires:
        server.handle_request()
    server.server_close()
