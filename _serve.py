# -*- coding: utf-8 -*-
"""로컬 검증용 정적 서버 — _headers 의 CSP/보안 헤더를 그대로 붙여서 서빙합니다.
사용: python3 _serve.py [port]
"""
import http.server
import os
import socketserver
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765

# _headers 와 동일한 CSP (프로덕션 Cloudflare Pages 보안 헤더와 일치시켜 로컬 검증)
CSP = ("default-src 'self'; script-src 'self' https://static.cloudflareinsights.com https://www.googletagmanager.com; style-src 'self'; "
       "img-src 'self' data: blob: https://*.google-analytics.com https://*.googletagmanager.com; font-src 'self'; "
       "connect-src 'self' https://cloudflareinsights.com https://visit-counter.wisestar823.workers.dev "
       "https://yozmlook-inquiry.wisestar823.workers.dev https://api.open-meteo.com https://*.google-analytics.com "
       "https://*.analytics.google.com https://*.googletagmanager.com; object-src 'none'; base-uri 'self'; form-action 'none'; frame-ancestors 'self'")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def end_headers(self):
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


class Reuse(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    request_queue_size = 128  # 100컷 갤러리 동시 요청 대응
    daemon_threads = True


if __name__ == "__main__":
    with Reuse(("127.0.0.1", PORT), Handler) as httpd:
        print("serving %s on http://127.0.0.1:%d" % (ROOT, PORT), flush=True)
        httpd.serve_forever()
