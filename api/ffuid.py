# api/ffuid.py
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
import re
import base64
import urllib.request
import urllib.error
import ssl

TARGET_URL = base64.b64decode(
    'aHR0cHM6Ly96b21sb3B1cC1pbmZvLnZlcmNlbC5hcHAv'
).decode('utf-8')

ACCESS_TOKEN = (
    'goH0dW7zKw7pTiK0j6o5Psm3vCjvGHgpYa5bi320UOyElcEvF27jkK9edBTqyk9VFfxyGZ9qhkC9HLVi6wxSaUPyhNmbu0tkAdNpN66BbtmTSpfJ4358rN9E939Wkxw7n79dWFWKfnHmM6Na7jM4jdv8Kp2XnQ7mR4tY9wBc6DgH1jFk5Ls0Ua3ZeN7iOp2Vx4Qm8Tn6Yr1Wk9Pc5Hb3Jd0Fg7Ls2Xa8Mv4Qe1Zy6Nt9Kp3Rc5Uw7Bh0Jm2Xd8Va4Qs6Yt1Ne9Lp5Kr3Wz7Bg0Hf2Mc8Xa4Jv6Qn1Ts9Ye5Rd3Wp7Kz0Bh2Fm8Nc4Xa6'
)

CREATE_CREDIT = 'XTRIO TEAM'


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        qs = parse_qs(urlparse(self.path).query)
        raw = (qs.get('info') or qs.get('id') or qs.get('uid') or [''])[0]
        uid = raw.strip() if isinstance(raw, str) else ''

        if not re.fullmatch(r'\d{6,15}', uid):
            self._json(400, {
                'error': True,
                'status': 400,
                'msg': 'invalid_uid',
                'hint': 'Pass ?info=123456789 (6-15 digits)',
                'create': CREATE_CREDIT,
            })
            return

        payload = json.dumps({'id': uid, '_token': ACCESS_TOKEN}).encode('utf-8')

        req = urllib.request.Request(
            TARGET_URL,
            data=payload,
            headers={
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest',
                'Accept': 'application/json',
            },
            method='POST',
        )

        ctx = ssl.create_default_context()

        try:
            with urllib.request.urlopen(req, timeout=20, context=ctx) as resp:
                status = resp.status
                body = resp.read().decode('utf-8', errors='replace')
        except urllib.error.HTTPError as e:
            status = e.code
            body = e.read().decode('utf-8', errors='replace')
        except Exception as e:
            self._json(502, {
                'error': True,
                'status': 502,
                'msg': 'service_unavailable',
                'create': CREATE_CREDIT,
                'detail': str(e),
            })
            return

        try:
            data = json.loads(body)
        except Exception:
            self._json(status or 502, {
                'error': True,
                'status': status,
                'msg': 'invalid_upstream_response',
                'create': CREATE_CREDIT,
            })
            return

        if not isinstance(data, dict):
            self._json(status or 502, {
                'error': True,
                'status': status,
                'msg': 'invalid_upstream_response',
                'create': CREATE_CREDIT,
            })
            return

        data['create'] = CREATE_CREDIT
        data['status'] = status
        self._json(status or 200, data)

    def _json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
